"""Análisis posterior a la ejecución ciega. La aplicación nunca recibe etiquetas."""
from pathlib import Path
import math,csv,json,sys,statistics as st,collections
def read(p):return list(csv.DictReader(open(p)))
def preds(p):return {r['id']:r for r in map(json.loads,open(p))}
def write(path,rows):
 with open(path,'w',newline='') as f:
  w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
def score(labels,results,old=None):
 rows=[]
 assert len(labels)==len(results) and (old is None or len(results)==len(old))
 for r in labels:
  z=results[r['id']]; a=int('seconds' in z);p=int(r['expected'])
  original=int('seconds' in old[r['id']]) if old is not None else ''
  f=lambda k:float(r[k])
  start=f('release')+1/f('fps')
  target=f('t90')-1/f('fps') if p else ''
  error=delay=distance=occluded=over=''
  if a and p:
   error=z['seconds']-target;delay=z['onset']-start; distance=occluded=over=0
   for t,x,y,w,h in z['coords']:
    # ccw describe la matriz de presentación FFmpeg. Deshacerla sobre
    # las coordenadas de cada cuadro, incluido el tamaño del círculo.
    ccw=int(r.get('ccw','0'))
    assert ccw in (0,90,180,270)
    if ccw==90:x,y,w,h=1-y,x,h,w
    elif ccw==180:x,y=1-x,1-y
    elif ccw==270:x,y,w,h=y,1-x,h,w
    q=t-f('release')
    u=1-math.exp(-1.5*max(q,0))
    dx=x*162-f('x')-f('speed')*u;dy=y*288-f('y')-f('speedY')*u
    distance=max(distance,math.hypot(dx,dy)/f('r'))
    # Distancia desde el centro de medida a la semirrecta del operador,
    # restando radio del dedo compresor y del círculo de integración.
    U=f('dir')*dx;V=dy
    cos=math.cos(f('ang'));sin=math.sin(f('ang'))
    offset=max(0,(f('rest')-t)/.13,q/f('lag'))
    rad=math.hypot(min(0,U*cos+V*sin-f('rr')*offset),V*cos-U*sin)
    if rad<f('rr'):occluded+=1
    if rad<f('rr')+w*162/2:over+=1
  good=int(p and a and distance<=.35 and over==0 and abs(delay)<=.100001 and abs(error)<=.500001)
  rows.append(dict(id=r['id'],giro=int(r.get('ccw','0')),escena=r['scene'],semilla=r['seed'],objetivo=p,pulpejo210=original,pulpejo211=a,
   completo=good,fp211=int(a and not p),fp_nuevo=int(a and not p and original==0) if original!='' else '',
   retirada_ref_s=start if p else '',duracion_ref_s=target,retirada_s=z.get('onset',''),despeje_s=z.get('first',''),
   pico_s=z.get('peak',''),retorno_s=z.get('end',''),estimado_s=z.get('seconds',''),desfase_s=delay,error_s=error,
   distancia_max_radio=distance,centro_en_operador=occluded,circulo_solapa=over,zonas=z.get('zones',''),aviso=z.get('flags',''),motivo=z.get('reason','')))
 return rows
def summary(name,rows):
 valid=[r for r in rows if r['objetivo']];bad=[r for r in rows if not r['objetivo']]
 ok=[r for r in valid if r['pulpejo211']]
 def mae(key):return round(st.mean(abs(z[key])for z in ok),4) if ok else ''
 def legacy(r):return sum(z['pulpejo210'] for z in r) if rows[0]['pulpejo210']!='' else ''
 return dict(grupo=name,maniobras=len(valid),controles=len(bad),cifras210=legacy(valid),fp210=legacy(bad),cifras211=len(ok),
  ganadas=sum(z['pulpejo210']==0 and z['pulpejo211'] for z in valid),perdidas=sum(z['pulpejo210']==1 and not z['pulpejo211'] for z in valid),
  fp211=sum(z['fp211'] for z in bad),fp_adicional=sum(z['fp_nuevo'] or 0 for z in rows),completos=sum(z['completo'] for z in ok),
  error_abs_inicio_s=mae('desfase_s'),error_abs_duracion_s=mae('error_s'),zona_fuera=sum(z['distancia_max_radio']>.35 for z in ok),
  error_mayor_05=sum(abs(z['error_s'])>.500001 for z in ok),
  solapa_operador=sum(z['circulo_solapa']>0 for z in ok),centro_en_operador=sum(z['centro_en_operador']>0 for z in ok))
def analyze(folder,key,old=None,labels="build"):
 d=Path(folder)
 pred=preds(d/(key+'.jsonl'))
 base=preds(Path(old)/(key+'.jsonl')) if old else None
 lab=read(Path(labels)/(key+'.csv'))
 assert len({r['id'] for r in lab})==len(lab)
 rows=score(lab,pred,base)
 if old:
  pair=score(lab,base)
  for z,o in zip(rows,pair):
   z['previo_completo']=o['completo'];z['previo_error_s']=o['error_s']
   z['previo_segundos']=o['estimado_s']
   z['previo_motivo']=o['motivo']
 write(d/(key+'-detalle.csv'),rows)
 items=[summary('total',rows)]

 if 'ccw' in lab[0]:
  for rot in [0,90,180,270]:
   items.append(summary(f'grados_{rot}',[z for z in rows if z['giro']==rot]))
 guantes={'azul','blanco','negro','gris','vecino_azul','guante_estatico','operador_claro','mano_oscura','guante_sin_palidez','guante_lateral'}
 for k,sub in [('guantes',guantes),('sin_guantes',{r['escena'] for r in rows}-guantes),('varios_dedos',{'vecino','vecino_azul','dedo_derecha','tres_dedos'})]:
  part=[z for z in rows if z['escena'] in sub]
  if part:items.append(summary(k,part))
 for k in sorted(set(r['escena'] for r in rows)):
  items.append(summary(k,[z for z in rows if z['escena']==k]))
 write(d/(key+'-resumen.csv'),items)
 if old:
  groups={'total':pair}
  for z in pair:
   groups.setdefault(z['escena'],[]).append(z)
   groups.setdefault('guantes' if z['escena'] in guantes else 'sin_guantes',[]).append(z)
   if z['escena'] in {'vecino','vecino_azul','dedo_derecha','tres_dedos'}:groups.setdefault('varios_dedos',[]).append(z)
   if 'ccw' in lab[0]:groups.setdefault('grados_'+str(z['giro']),[]).append(z)
  past=[summary(it['grupo'],groups[it['grupo']]) for it in items]
  fields=['maniobras','controles','cifras211','fp211','completos','error_abs_inicio_s','error_abs_duracion_s','zona_fuera','solapa_operador','error_mayor_05']
  both=[]
  for row,prior in zip(items,past):
   for v,item in [('2.1',prior),('2.1.1',row)]:
    k={'grupo':item['grupo'],'version':v};k.update({(j.replace('211','')):item[j] for j in fields});both.append(k)
  write(d/(key+'-comparacion.csv'),both)
 print(key,items[0])
 print('FP',[(r['id'],r['escena'])for r in rows if r['fp211']])
 return items
if __name__=='__main__':analyze(*sys.argv[1:])
