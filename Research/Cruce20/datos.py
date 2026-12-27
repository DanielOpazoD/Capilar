"""Datos sintéticos de desarrollo. No leer la reserva ni usar el nombre de archivo como rasgo."""
import csv,gzip,json,math,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).parent
sys.path.insert(0,str(ROOT))
from Research.Fuentes19.entrenar import vector,export
SERIES=('prueba','replica','cierre','campo_a','campo_b','guia','largas','lenta','destellos')

def pack():
    root=ROOT/'build/cifras17'
    data=[]
    for group in SERIES:
        lab={l['id']:l for l in csv.DictReader(open(root/'build'/(group+'.csv')))}
        for r in map(json.loads,open(root/'base'/(group+'.jsonl'))):
            if r.get('state')!='estable' or not r.get('colorFeatures'):continue
            l=lab[r['id']]
            if l['registro'] not in ('completo','corte','control'):raise ValueError('Etiqueta')
            data.append([int(l['seed']),r['seconds'],r['colorFeatures'],
                         float(l['t90_visible']) if l['registro']=='completo' else None])
    (HERE/'historico17.json.gz').write_bytes(gzip.compress(json.dumps(data,separators=(',',':'),allow_nan=False).encode(),mtime=0))

def training():
    for src in ('Color16/historico.jsonl.gz','Cifras17/desarrollo16.jsonl.gz'):
        for row in map(json.loads,gzip.open(ROOT/'Research'/src)):
            r,l=row['obs'],row['lab']
            if r.get('state')!='estable' or not r.get('colorFeatures'):continue
            fps,t=float(l['fps']),float(l['release'])
            target=float(l['t90'])+t-math.ceil(t*fps)/fps if l['registro']=='completo' else None
            yield int(l['seed']),r['seconds'],r['colorFeatures'],target
    yield from json.load(gzip.open(HERE/'historico17.json.gz'))

def development():
    for path in sorted(Path('salida').glob('dev_*.jsonl.gz')):
        name=path.name.split('.')[0][4:]
        lab={l['id']:l for l in csv.DictReader(open(ROOT/'build/r19/build'/(name.split('_')[0]+'.csv')))}
        for r in map(json.loads,gzip.open(path)):
            l=lab[r['id']]
            yield dict(r,src=name,truth=float(l['t90_visible']) if l['registro']=='completo' else None,
                       family=l['familia'],seed=l['seed'])
if __name__=='__main__':pack()
