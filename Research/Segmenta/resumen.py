"""Compara dos motores que recibieron únicamente las rutas de los vídeos."""
from comparar import *
def assess(d,ref,labels):
 d=Path(d);ref=Path(ref);labels=Path(labels);rows=[]
 for g in ['banco5','sala5','campo5']:
  lab=A.read(labels/(g+'.csv'))
  fresh={v['seed']for v in lab}
  for h in BATCH:
   assert not fresh.intersection({v.get('seed') for v in A.read(base/(h+'.csv'))})
  z,one=audit(d,g,ref,labels)
  rows.extend([dict(lote=g,**v)for v in one])
 report(d,rows,'reserva')
 for k,dats in groups(rows):
  scenes={(v['lote'],u['seed']) for g in ['banco5','sala5','campo5'] for u in A.read(labels/(g+'.csv')) for v in [next((r for r in dats if r['lote']==g and r['id']==u['id']),None)] if v and not v['valida']}
  print(k,'escenas negativas',len(scenes))
if __name__=='__main__':assess(*sys.argv[1:])
