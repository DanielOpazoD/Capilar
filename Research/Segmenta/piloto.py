"""Ensayo retrospectivo de veto más corto. Solo puede quitar mediciones existentes."""
import csv,json,sys
from pathlib import Path
from real import read,write
def prepare():
 d=Path('build/prueba_corta');d.mkdir(exist_ok=True)
 paths=[]
 for name in ['banco5','sala5','campo5']:
  root=Path('Research/Segmenta/final/reserva215')
  for v in map(json.loads,open(root/(name+'.jsonl'))):
   if 'seconds'not in v:continue
   f=Path('build')/name/(v['id']+'.mp4')
   target=d/(name+'-'+f.name)
   if not target.exists():target.symlink_to(f.absolute())
   assert target.samefile(f)
   paths.append(str(target))
 Path('build/piloto.list').write_text('\n'.join(paths)+'\n')
 print('Piloto',len(paths))
def assess(folder):
 folder=Path(folder)
 flags={}
 for name in ['banco5','sala5','campo5']:
  for row in read(folder/(name+'-detalle.csv')):
   if row['mide_ahora']=='1':flags[name+'-'+row['id']]=row
 out=list(map(json.loads,open(folder/'piloto.jsonl')))
 assert len(out)==len(flags)
 for x in out:
  r=flags[x['id']]
  assert abs(x['seconds']-float(r['duracion_ahora']))<1e-6
  if r['valida']=='0':print(x)
 pos=sum(int(r['valida'])for r in flags.values());total=sum(int(r['completo_ahora'])for r in flags.values())
 stats=[]
 for threshold in [.30,.25,.20,.15,.10,.05]:
  drop=[flags[x['id']]for x in out if x['racha']>=threshold]
  stats.append(dict(minimo_s=threshold,lecturas=pos-sum(int(x['valida'])for x in drop),completas=total-sum(int(x['completo_ahora'])for x in drop),fp=len(flags)-pos-sum(x['valida']=='0' for x in drop),recuperadas_perdidas=sum(x['mide_antes']=='0'for x in drop)))
 print(stats);write(folder/'piloto.csv',stats)
if __name__=='__main__':
 if len(sys.argv)>1:assess(sys.argv[1])
 else:prepare()
