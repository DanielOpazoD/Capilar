"""Variación al remuestrear semillas enteras dentro de cada lote y tipo de escena."""
import sys,collections,random,math,csv
from pathlib import Path
from real import read,write
def main(path,lab):
 groups=collections.defaultdict(dict);controls=set();fp=set()
 for name in ['banco5','sala5','campo5']:
  a=read(path/(name+'-detalle.csv'));b=read(lab/(name+'.csv'))
  assert len(a)==len(b)
  for r,v in zip(a,b):
   assert r['id']==v['id']
   key=(name,v['seed'])
   if r['valida']=='0':
    controls.add(key)
    if int(r['mide_ahora']):fp.add(key)
    continue
   g=groups[(name,v['scene'])].setdefault(key,[0,0,0])
   g[0]+=1;g[1]+=int(r['mide_ahora'])-int(r['mide_antes']);g[2]+=int(r['completo_ahora'])-int(r['completo_antes'])
 pools=[list(x.values())for x in groups.values()]
 allrows=[g for v in pools for g in v]
 print('Escenas de maniobra',len(allrows),'controles',len(controls),'controles con FP',len(fp))
 rng=random.Random(581504)
 change=[[],[]];rows=[]
 for _ in range(5000):
  z=[a for v in pools for a in rng.choices(v,k=len(v))]
  n,x,y=map(sum,zip(*z));change[0].append(100*x/n);change[1].append(100*y/n)
 for j,name in enumerate(['lecturas','completas']):
  x=sorted(change[j])
  avg=sum(v[j+1] for v in allrows)*100/sum(v[0]for v in allrows)
  rows.append(dict(indicador=name,diferencia_pp=avg,p025=x[124],p975=x[4874],escenas_positivas=len(allrows),escenas_negativas=len(controls),escenas_fp=len(fp)))
 print(rows)
 write(path/'bloques.csv',rows)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
