"""La extracción recibe solo las imágenes. Se abren las parejas al terminar."""
import json,sys,os
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from campo import describe
from functools import partial
if __name__=='__main__':
    previous='--anterior' in sys.argv
    paths=sorted(Path('build/pares').glob('*.mp4'))
    with ProcessPoolExecutor(int(os.getenv('THREADS','5'))) as pool:
        fields=dict(zip([p.stem for p in paths],pool.map(partial(describe,contact=not previous),paths,chunksize=4),strict=True))
    rows=json.loads(Path('pares.json').read_text())
    assert len(fields)==len(rows)==288
    table={}
    for row in rows:
        table.setdefault(row['scene'],{})[row['variant']]=fields[row['id']]
    for group in table.values():
        if group['base']!=group['luz_equivalente']:raise ValueError('Se distinguieron píxeles idénticos')
    Path('previos.json' if previous else 'campos.json').write_text(json.dumps(table,allow_nan=False))
