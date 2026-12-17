"""Auditoría sin identidades de nube. El cliente espera más tiempo que el bucle de entrenamiento."""
from pathlib import Path
import json
from hashlib import sha256
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]/'build/r61'
GPU=ROOT/'gpu'

def summary():
    d=json.loads((GPU/'timing.json').read_text())
    device=json.loads(next(s for s in (ROOT/'mac.log').read_text().splitlines() if s.startswith('{"device"')))
    d['mac']=device
    sec=0.
    seen=0
    files=[]
    for k in d['stages']:
        name=k['phase']
        models=[]
        secs=[]
        for j in range(3):
            entry=json.loads((GPU/(name+str(j)+'.json')).read_text())
            k['gpu']=entry['gpu']
            k['torch']=entry['torch']
            if name=='pre' and j==0:
                assert entry['batch']==device['batch']==128
                a=entry['models'][0]['history'][1]
                b=device['history'][1]
                assert a['step']==b['step']==40
                d.update(gpuRate=a['rate'],macRate=b['rate'],factor=a['rate']/b['rate'])
            secs.append(sum(m['seconds'] for m in entry['models']))
            for m in entry['models']:
                f=GPU/m['name']
                assert sha256(f.read_bytes()).hexdigest()==m['sha256']
                files.append(f.name)
                models.append({x:v for x,v in m.items() if x!='history'})
        sec+=k['client']*k['jobs']
        k['models']=models
        k['readings']=sum(m['seen'] for m in models)
        k['longest']=max(secs)
        seen+=k['readings']
    assert len(files)==len(set(files))==24
    d['seen']=seen
    d['frames']=64*seen
    d['cloudRunUSD']=sec*(.00036522+20*.000018+80*.000002)
    d['buildUSD']=d['build']/60.*.006
    d['estimateUSD']=d['cloudRunUSD']+d['buildUSD']
    return d

if __name__=='__main__':
    d=summary()
    (HERE/'Gpu.json').write_text(json.dumps(d,indent=2)+'\n')
    print(d['seen'],d['frames'],d['estimateUSD'],d['factor'])
    for k in d['stages']:print(k['phase'],k['readings'],round(k['longest'],1),round(k['client'],1))
