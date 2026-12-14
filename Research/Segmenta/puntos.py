"""Compara localizaciones solo en los centros preseleccionados con marca. No mide FP por vídeo."""
from pathlib import Path
import csv,json,sys,statistics as st
from real import read,write
def evaluate(v1,v2,u1,u2,d):
 out=[]
 for a,b,k in [(v1,v2,'previos'),(u1,u2,'nuevos')]:
  file='extra.csv'if k=='nuevos' else 'localizacion.csv'
  q=read(a/file);p=read(b/file)
  assert len(q)==len(p)
  for x,y in zip(q,p):
   assert [x[key] for key in ['fuente','t_s','dedo']]==[y[key]for key in ['fuente','t_s','dedo']]
   im=x['fuente']in ['im','IMICRO1']
   row=dict(video='I-MICRO' if im else 'Allen',muestra=k,instante_s=x['t_s'],dedo=x['dedo'],x=x.get('x',x.get('x_manual')),y=x.get('y',x.get('y_manual')),ancho=x['ancho'],alto=x['alto'],tolerancia_px=30 if im else 10)
   for label,r in [('214',x),('215',y)]:
    for short,key in [('localizado','unico'),('correcto','centro_cercano'),('dentro','anotacion_dentro'),('otra_punta','error_otra_punta'),('error','error_px')]:
     row[short+'_'+label]=r.get(short,r.get(key))
   if k=='previos':
    file=('im'if im else'al')+('2'if y['serie']=='adicional'else'')+'.jsonl'
    z=json.loads((b/file).read_text())['regions']
    row['red']=int(any(r.get('learned') and r['digit']==int(y['dedo'])and abs(r['t']-float(y['t_s']))<.04 for r in z))
   else:row['red']=int(y['red'])
   out.append(row)
 assert len(out)==117
 write(d/'centros.csv',out)
 for video in ['I-MICRO','Allen','ambos']:
  for muestra in ['previos','nuevos','todos']:
   z=[r for r in out if(video=='ambos'or r['video']==video) and(muestra=='todos'or r['muestra']==muestra)]
   print(video,muestra,len(z),*(sum(int(r['dentro_'+k])for r in z)for k in ['214','215']),'red',sum(r['red']for r in z),'otra punta',sum(int(r['otra_punta_215'])for r in z))
if __name__=='__main__':evaluate(*map(Path,sys.argv[1:]))
