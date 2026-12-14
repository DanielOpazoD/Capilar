"""Auditoría ciega emparejada. Las referencias se abren después de ejecutar el motor."""
import sys,math,csv,json,statistics as st,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Palmar'))
import audit as A
def ma(z):return round(st.mean(abs(x) for x in z),5) if z else ''
def perc(z):
 return round(sorted(map(abs,z))[math.ceil(len(z)*.9)-1],5) if z else ''
many={'vecino','vecino_azul','tres_dedos','dedo_derecha','doble_campo','pequeno','otro_dedo','dos_pulsos','dos_dedos','vecino_cambia','doble_flash','doble_asimetrico'}
def groups(table):
 return [('total',table),('con_guante',[r for r in table if r['guante']]),('sin_guante',[r for r in table if not r['guante']]),('varios_dedos',[r for r in table if r['escena'] in many]),('guante_y_varios',[r for r in table if r['escena'] in many and r['guante']]),('rechazo_zonas_213',[r for r in table if r['motivo_antes'].startswith(('Los cuadrantes','Una mitad','La señal de las cuatro','La recuperación conjunta'))])]
def summary(key,run,z):
 pos=[r for r in z if r['valida']];neg=[r for r in z if not r['valida']]
 result=dict(lote=key,subgrupo=run,maniobras=len(pos),controles=len(neg))
 for k in ['antes','ahora']:
  ok=[r for r in pos if r['mide_'+k]]
  errs=[r['error_'+k] for r in ok];paired=[r for r in ok if r['mide_antes'] and r['mide_ahora']]
  r=dict(cobertura=len(ok),fp=sum(r['mide_'+k]for r in neg),completos=sum(r['completo_'+k]for r in ok),mae=ma(errs),sesgo=round(st.mean(errs),5) if ok else '',p90=perc(errs),comunes=len(paired),mae_comunes=ma([r['error_'+k]for r in paired]),mae_visible=ma([r['errvisible_'+k]for r in ok]),mae_inicio=ma([r['errinicio_'+k] for r in ok]),errores_gt_05=sum(abs(v)>.500001 for v in errs),fuera=sum(r['distancia_'+k]>.35 for r in ok),solapa=sum(r['solapa_'+k]>0 for r in ok))
  result.update({field+'_'+k:v for field,v in r.items()})
 result.update(recuperadas=sum(1 for r in pos if r['mide_ahora'] and not r['mide_antes']),perdidas=sum(1 for r in pos if r['mide_antes'] and not r['mide_ahora']),fp_nuevos=sum(1 for r in neg if r['mide_ahora'] and not r['mide_antes']))
 return result
def audit(d,g,base,labels,details=True):
 d=Path(d);file=g+'.jsonl'
 lab=A.read(Path(labels)/(g+'.csv'))
 assert len(lab)==len({x['id']for x in lab})
 compare=[]
 for p in [Path(base)/file,d/file]:
  x=A.preds(p);assert len(x)==len(p.read_text().splitlines())==len(lab)
  compare.append(A.score(lab,x))
 table=[]
 gl={'azul','blanco','negro','gris','vecino_azul','guante_estatico','operador_claro','mano_oscura','guante_sin_palidez','guante_lateral'}
 for lab,a,b in zip(lab,*compare):
  pos=a['objetivo'];assert a['id']==b['id']==lab['id']
  row=dict(id=a['id'],escena=a['escena'],guante=int(lab.get('operator',lab['scene'])in gl),aspecto=lab.get('operator',''),valida=pos,grados=a['giro'],referencia_s=a['duracion_ref_s'],inicio_s=a['retirada_ref_s'])
  for k,r in [('antes',a),('ahora',b)]:
   e=''
   if pos and r['pulpejo211']:
    t=float(lab['t90']);power=float(lab['power']);lag=max(0,r['despeje_s']-float(lab['release']))
    vis=(lag**power+t**power)**(1/power)-1/float(lab['fps'])
    e=r['estimado_s']-vis
   row.update({name+'_'+k:r[c]for name,c in [('mide','pulpejo211'),('completo','completo'),('duracion','estimado_s'),('error','error_s'),('errinicio','desfase_s'),('despeje','despeje_s'),('pico','pico_s'),('fin','retorno_s'),('distancia','distancia_max_radio'),('solapa','circulo_solapa'),('motivo','motivo'),('avisos','aviso')]})
   row['errvisible_'+k]=e
  table.append(row)
 items=[summary(g,k,sub) for k,sub in groups(table) if sub]
 for op in sorted({r['aspecto'] for r in table if r['aspecto']}):
  items.append(summary(g,'operador_'+op,[r for r in table if r['aspecto']==op]))
 for k in sorted({r['escena']for r in table}):items.append(summary(g,'escena_'+k,[r for r in table if r['escena']==k]))
 if details:
  A.write(d/(g+'-detalle.csv'),table);A.write(d/(g+'-resumen.csv'),items)
 r=items[0]
 print(g,'objetivo',r['maniobras'],'controles',r['controles'],'cifras, correctas, fp, mae, mae parejas, mae visible, p90',*[tuple(r[m+'_'+k]for m in ('cobertura','completos','fp','mae','mae_comunes','mae_visible','p90'))for k in ('antes','ahora')],'FP nuevos',r['fp_nuevos'])
 return items,table
if __name__=='__main__':
 for g in sys.argv[4:]:audit(sys.argv[1],g,sys.argv[2],sys.argv[3])
