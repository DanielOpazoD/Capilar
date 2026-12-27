"""Releer tras la integración todas las cifras de ambos métodos y comparar el registro completo."""
import json
import os
from pathlib import Path
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

def check(group):
    files = [Path('build',name,r['id']+'.mp4') for name,r in group]
    env = dict(os.environ)
    for key in ['FUENTES_ALTA','CAPILAR_REFERENCE_215','PULP_DIAG','CAPILAR_PAUSAS']:
        env.pop(key,None)
    rows=subprocess.check_output([sys.argv[1],*files],text=True,env=env).splitlines()
    for result,(name,ref) in zip(rows,group,strict=True):
        if json.loads(result)!=ref:raise ValueError(name+' '+ref['id'])

if __name__=='__main__':
    selected = [(file.stem,r) for file in sorted(Path('salida').glob('*.jsonl')) if file.stem!='alta'
                for r in map(json.loads,file.read_text().splitlines()) if r.get('candidate') or r.get('point')]
    if not selected:raise ValueError('Faltan resultados')
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(check,[selected[i:i+12] for i in range(0,len(selected),12)]))
    print('Registros verificados',len(selected))
