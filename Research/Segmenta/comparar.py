"""Reconstruir la comparación pareada y validar la lista que llegó al binario."""
import sys,json,collections,csv,contextlib,io
from pathlib import Path
sys.path.insert(0,'Research/Optica')
from balance import BATCH
from evaluar import audit,A,groups,summary
base=Path('Research/Optica/final')
pairs=[(g,x['id'])for g in BATCH for x in csv.DictReader((base/(g+'-detalle.csv')).open()) if x['motivo_ahora'].startswith(('El movimiento no coincide','Una mitad del pulpejo','No se distingue el dedo que se retira.'))]
def prepare():
 d=Path('build/filtro');d.mkdir(exist_ok=True)
 paths=[]
 for g,n in pairs:
  f=d/(g+'-'+n+'.mp4')
  orig=Path('build')/g/(n+'.mp4')
  assert orig.is_file()
  if not f.exists():f.symlink_to(orig.absolute())
  assert f.samefile(orig)
  paths.append(str(f))
 Path('build/filtro.list').write_text('\n'.join(paths)+'\n')
 print('Seleccionados',len(paths))
def compare(d,mode):
 d=Path(d);rows=[]
 if mode=='delta':
  z=list(map(json.loads,(d/'filtro.jsonl').read_text().splitlines()))
  assert [r['id']for r in z]==[g+'-'+n for g,n in pairs]
  repl={(g,n):dict(r,id=n)for (g,n),r in zip(pairs,z)}
 for g in BATCH:
  if mode=='delta':
   with (d/(g+'.jsonl')).open('w')as f:
    for line in (base/(g+'.jsonl')).read_text().splitlines():
     v=json.loads(line);r=repl.get((g,v['id']))
     print(json.dumps(r,ensure_ascii=False,sort_keys=True) if r else line,file=f)
  with contextlib.redirect_stdout(io.StringIO()):_,items=audit(d,g,base,base,False)
  rows.extend([dict(lote=g,**v)for v in items])
 report(d,rows,'historico')
def report(d,rows,lot):
 changes=[v for v in rows if v['mide_antes']!=v['mide_ahora']or v['duracion_antes']!=v['duracion_ahora']]
 group=[summary(lot,k,a)for k,a in groups(rows)if a and k!='rechazo_zonas_213']
 for key in ['apertura_segmentada','mitades_segmentadas']:
  group.append(summary(lot,key,[v for v in rows if key in v['avisos_ahora']]))
 for op in sorted({v['aspecto']for v in rows if v['aspecto']}):
  group.append(summary(lot,'operador_'+op,[v for v in rows if v['aspecto']==op]))
 A.write(d/(lot+'-resumen.csv'),group)
 if changes:A.write(d/(lot+'-cambios.csv'),changes)
 for x in group[:7]:
  print(x['subgrupo'],*[x[k]for k in ('maniobras','controles','cobertura_antes','cobertura_ahora','completos_antes','completos_ahora','fp_antes','fp_ahora','mae_ahora','errores_gt_05_ahora','fuera_ahora','solapa_ahora')])
 print('Cambios',len(changes),'Fallos recuperados',[(x['lote'],x['id'],x['escena'],x['error_ahora'])for x in changes if not x['completo_ahora']][:12])
if __name__=='__main__':
 if len(sys.argv)==1:prepare()
 else:compare(sys.argv[1],sys.argv[2])
