"""Verificación sin cámara. Conserva las salidas originales y recalcula en un directorio temporal."""
from pathlib import Path
import csv,json,shutil,subprocess,sys,tempfile,contextlib,io
import comparar as C
from resumen import assess
import puntos
from real import read
src=Path('Research/Segmenta/final')
def eq(a,b):
 assert a.read_bytes()==b.read_bytes(),str(a)+' diferente'
def main():
 work=Path(tempfile.mkdtemp(dir='build',prefix='revisar215.'))
 print('Recalculando en',work)
 with contextlib.redirect_stdout(io.StringIO()):
  for version in ['V1','V2','V3']:
   dest=work/version;dest.mkdir()
   ref=src/'iteraciones'/version
   # Las versiones anteriores solo evaluaban dos motivos de rechazo.
   keys=C.pairs
   if version!='V3':
    C.pairs=[(g,x['id'])for g in C.BATCH for x in read(C.base/(g+'-detalle.csv'))if x['motivo_ahora'].startswith(('El movimiento no coincide','Una mitad del pulpejo'))]
   shutil.copyfile((src if version=='V3'else ref)/'filtro.jsonl',dest/'filtro.jsonl')
   C.compare(dest,'delta')
   C.pairs=keys
   for fn in ['historico-resumen.csv','historico-cambios.csv']:eq(dest/fn,ref/fn)
  for g in ['banco5','sala5','campo5']:shutil.copyfile(src/'reserva215'/(g+'.jsonl'),work/(g+'.jsonl'))
  assess(work,src/'reserva214',src/'reserva214')
  for fn in ['reserva-resumen.csv','reserva-cambios.csv']:eq(work/fn,src/'reserva215'/fn)
  puntos.evaluate(src/'map214',src/'map215',src/'extra214',src/'extra215',work)
  eq(work/'centros.csv',src/'centros.csv')
  eq(Path('Sources/Pulp.swift'),src/'iteraciones/V3/Pulp.swift')
  ids={};names=set()
  for x in json.load(open(src/'real.json')):
   assert x['sha256']not in names;names.add(x['sha256'])
   assert ids.setdefault(x['group'],x['set'])==x['set']
  assert len(ids)==95 and len(names)==2348
 print('Comparaciones, 117 marcas, partición de imágenes y motor verificados.')
if __name__=='__main__':main()
