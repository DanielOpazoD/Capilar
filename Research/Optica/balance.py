"""Agrega los archivos auditados y mantiene vinculadas las apariencias por escena."""
import sys,random,math,collections,statistics
from pathlib import Path
from evaluar import summary,groups,A,many
BATCH='prueba frontera mosaico guardias reserva giro ciego contraste replica opuestos pares externo equilibrio nuevo guantes general manos variedad contraste2 mezcla2 claro banco reto campo2 reflejos sala serie3 neutro lampara final3 marfil luces4 mano4 grupo4 nieve'.split()
def load(folder,lab,g):
 a=A.read(folder/(g+'-detalle.csv'))
 b=A.read(lab/(g+'.csv'))
 assert len(a)==len(b)
 for r,info in zip(a,b):
  assert r['id']==info['id']
  for k in r:
   if k in ['valida','guante'] or k.startswith(('mide_','completo_','solapa_')):r[k]=int(r[k]or 0)
   elif k.startswith(('error_','errvisible_','errinicio_','distancia_')) and r[k]!='':r[k]=float(r[k])
  r['lote']=g
  r['bloque']=(g,info.get('seed',info['id']))
  r['reposo']=float(info.get('rest',0))>0
 return a
def sensitivity(z,name):
 # Selección por lote y escena. Repetir una semilla lleva consigo sus cinco apariencias.
 rng=random.Random(1382716)
 strata=collections.defaultdict(dict)
 for r in z:
  if not r['valida']:continue
  slot=strata[(r['lote'],r['escena'])].setdefault(r['bloque'],[0,0,0,0,0])
  slot[0]+=1
  slot[1]+=r['mide_ahora']-r['mide_antes']
  slot[2]+=r['completo_ahora']-r['completo_antes']
  if r['mide_antes'] and r['mide_ahora']:
   slot[3]+=1
   slot[4]+=abs(r['error_ahora'])-abs(r['error_antes'])
 pools=[list(x.values()) for x in strata.values()]
 coverage=[];complete=[];mae=[]
 for _ in range(5000):
  r=[a for p in pools for a in rng.choices(p,k=len(p))]
  n,m,s,k,e=map(sum,zip(*r))
  coverage.append(100*m/n);complete.append(100*s/n)
  if k:mae.append(e/k)
 o=dict(subgrupo=name,bloques=sum(map(len,pools)),iteraciones=5000)
 for key,w in [('cobertura_pp',coverage),('completos_pp',complete),('mae_comun_s',mae)]:
  w.sort()
  o[key+'_p025']=round(w[int(.025*len(w))],5)
  o[key+'_p975']=round(w[math.ceil(.975*len(w))-1],5)
 return o
def matched(folder,lab,g,z):
 params=collections.defaultdict(list)
 for info,r in zip(A.read(lab/(g+'.csv')),z):
  key=tuple(v for k,v in info.items() if k not in ('operator','id'))
  params[key].append(r)
 assert len(params)*5==len(z)
 table=[]
 for p in params.values():
  assert len(p)==5 and len({r['aspecto'] for r in p})==5
  row=dict(lote=g,primera=p[0]['id'],escena=p[0]['escena'],valida=p[0]['valida'],varios_dedos=int(p[0]['escena'] in many))
  for v in ['antes','ahora']:
   times=[float(r['duracion_'+v]) for r in p if r['mide_'+v]]
   row['lecturas_'+v]=len(times)
   row['aciertos_'+v]=sum(r['completo_'+v] for r in p)
   row['rango_cinco_s_'+v]=round(max(times)-min(times),5) if len(times)==5 else ''
  table.append(row)
 return table
def per_scene(rows):
 # Una misma semilla con cinco operadores constituye una sola escena.
 pos={r['bloque'] for r in rows if r['valida']}
 neg={r['bloque'] for r in rows if not r['valida']}
 d=dict(escenas_positivas=len(pos),escenas_negativas=len(neg))
 for k in ('antes','ahora'):
  d['escenas_fp_'+k]=len({r['bloque']for r in rows if not r['valida']and r['mide_'+k]})
  d['escenas_lectura_'+k]=len({r['bloque']for r in rows if r['valida']and r['mide_'+k]})
 return d
def main(folder,lab):
 data={g:load(folder,lab,g)for g in BATCH}
 out=[];changes=[];why=[];pairs=[]
 for group,names in [('prueba_nueva',['mano4','grupo4','nieve','luces4']),('comparable',['mano4','grupo4']),
                     ('segunda_prueba',['serie3','final3','neutro','lampara']),
                     ('primera_prueba',['reto','campo2','reflejos','sala']),('desarrollo',['claro','banco']),
                     ('prueba_anterior',['contraste2','mezcla2']),('historico',BATCH[:20]),('todos',BATCH)]:
  z=[r for g in names for r in data[g]]
  flash=[r for r in z if r['escena'] in ('flash_color','doble_flash')]
  extras=[('destellos_coloreados',flash),('sin_guante_varios',[r for r in z if r['escena'] in many and not r['guante']])]
  for sub,rows in groups(z)+extras:
   if not rows:continue
   out.append(dict(**summary(group,sub,rows),**per_scene(rows)))
   if group in ('prueba_nueva','comparable') and sub not in ('rechazo_zonas_213','destellos_coloreados'):changes.append(dict(lote=group,**sensitivity(rows,sub)))
   if sub not in ['total','con_guante','varios_dedos','guante_y_varios']:continue
   for v in ['antes','ahora']:
    counts=collections.Counter(r['motivo_'+v] for r in rows if r['valida'] and not r['mide_'+v])
    for reason,count in counts.most_common():why.append(dict(lote=group,subgrupo=sub,motor=v,motivo=reason,cantidad=count))
 for g,z in data.items():
  subsets=dict(groups(z))
  for a in A.read(folder/(g+'-resumen.csv')):
   k=a['subgrupo']
   if k.startswith('escena_'):continue
   rows=subsets[k] if k in subsets else [r for r in z if k=='operador_'+r['aspecto']]
   assert len(rows)==int(a['maniobras'])+int(a['controles'])
   out.append(dict(**a,**per_scene(rows)))
  if g in ('guantes','manos','contraste2','claro','banco','reto','reflejos','sala','serie3','neutro','lampara','marfil','luces4','mano4','nieve'):
   pairs.extend(matched(folder,lab,g,z))
   for key,sub in [('inicio_cubierto',[r for r in z if not r['reposo']]),('inicio_libre',[r for r in z if r['reposo']])]:
    out.append(dict(**summary(g,key,sub),**per_scene(sub)))
   for k in sorted({r['aspecto']for r in z}):
    rows=[r for r in z if r['aspecto']==k and r['escena'] in many]
    out.append(dict(**summary(g,'varios_'+k,rows),**per_scene(rows)))
 A.write(folder/'comparacion.csv',out)
 A.write(folder/'sensibilidad.csv',changes)
 A.write(folder/'rechazos.csv',why)
 A.write(folder/'consistencia.csv',pairs)
 files=[]
 for g,z in data.items():
  for r in z:
   if r['valida'] and r['mide_antes']==r['mide_ahora'] and r['duracion_antes']==r['duracion_ahora']:continue
   if not r['valida'] and not (r['mide_antes'] or r['mide_ahora']):continue
   files.append({k:r[k] for k in ['lote','id','escena','guante','aspecto','valida','mide_antes','mide_ahora','completo_antes','completo_ahora','duracion_antes','duracion_ahora','motivo_antes','motivo_ahora','avisos_ahora']})
 A.write(folder/'cambios.csv',files)
 for r in out:
  if r['subgrupo']=='total':print(*(r[k] for k in ['lote','maniobras','controles','cobertura_antes','cobertura_ahora','completos_antes','completos_ahora','fp_antes','fp_ahora','fp_nuevos','mae_comunes_antes','mae_comunes_ahora']))
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]))
