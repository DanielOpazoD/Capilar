"""Comparación de la referencia Python y la app Swift en video, sin etiquetas en el proceso Swift."""
import sys, json, gzip, os, subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from regla import addition, support

def verify(batch):
    output=subprocess.check_output([sys.argv[1],*[v[0] for v in batch]],text=True)
    for (path,expected),r in zip(batch,map(json.loads,output.splitlines()),strict=True):
        if expected!=r:
            raise ValueError(str((path,expected,r)))

if __name__=='__main__':
    for key in ('CAPILAR_REFERENCE_215','PULP_DIAG','CAPILAR_PAUSAS'):
        os.environ.pop(key,None)
    cases=[]
    for fmt in sys.argv[2:]:
        file=Path('salida',fmt+'.jsonl.gz')
        for r in map(json.loads,gzip.open(file)):
            if 't' not in r:continue
            extra=addition(r)
            supported = 'z' in r and support(r['times'],r['z'],r['rgb'],r['t'])
            expected={k:r[k] for k in ('id','t','old','onset','point')}
            cases.append((Path('build',fmt,r['id']+'.mp4'),dict(expected,extra=extra,supported=supported)))
    if not cases:raise ValueError('Sin mediciones')
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(verify,[cases[i:i+12] for i in range(0,len(cases),12)]))
    print('Salidas idénticas',len(cases))
