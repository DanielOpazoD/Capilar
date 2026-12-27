"""Releer cada video que entregó un intervalo o una cifra, sin enviar etiquetas al motor."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,gzip,os,subprocess,sys
from puente import accept,addition

def check(batch):
    observed=subprocess.check_output([sys.argv[1],*[p for p,_ in batch]],text=True)
    for (path,expected),r in zip(batch,map(json.loads,observed.splitlines()),strict=True):
        if expected!=r: raise ValueError((path,expected,r))

if __name__=='__main__':
    for k in ['CAPILAR_REFERENCE_215','PULP_DIAG','CAPILAR_PAUSAS']:
        os.environ.pop(k,None)
    cases=[]
    for path in sys.argv[2:]:
        f=Path(path)
        fmt=f.name.split('.')[0]
        for r in map(json.loads,gzip.open(f)):
            if 't' not in r:continue
            old=r['old'] or addition(r)
            expected={k:r[k] for k in ('id','t','onset','point')}
            cases.append((f.parents[1]/'build'/fmt/(r['id']+'.mp4'),dict(expected,old=old,extra=not old and accept(r))))
    if not cases:raise ValueError('Sin mediciones')
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(check,[cases[i:i+10] for i in range(0,len(cases),10)]))
    print('Salidas idénticas',len(cases))
