"""Contabilidad sin credenciales y comparación de pasos calientes del entrenamiento."""
from pathlib import Path
from hashlib import sha256
import json,sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]/'build/r62'
GPU=ROOT/'gpu'

def mac():
    import torch,numpy as np
    from trabajo62 import train,BATCH
    torch.set_num_threads(1)
    blocks=[]
    for f in [ROOT.parent/'r61'/f'entrena{j}' for j in range(8)]+[ROOT/'entrena']:
        rows=json.loads(f.with_suffix('.json').read_text())
        with np.load(f.with_suffix('.npz'),allow_pickle=False) as data:
            blank=[rows[i]['kind']=='nulo' for i in data['index']]
            blocks.append(data['x'][blank])
    x=torch.as_tensor(np.concatenate(blocks),device='mps')
    _,hist,_=train(2,'mps',622001,x,bench=True)
    report=dict(batch=BATCH,device='MPS',backgrounds=len(x),history=hist,torch=str(torch.__version__))
    (ROOT/'mac.json').write_text(json.dumps(report))
    print(report)

def summary():
    import numpy as np
    info=json.loads((GPU/'timing.json').read_text())
    device=json.loads((ROOT/'mac.json').read_text())
    info['mac']=device
    used=set()
    seconds=seen=generated=0
    for phase in info['stages']:
        phase['models']=[]
        for idx in range(3):
            r=json.loads((GPU/f"{phase['phase']}{idx}.json").read_text())
            assert r['batch']==device['batch']==96 and r['backgrounds']==device['backgrounds']
            phase.update(gpu=r['gpu'],torch=r['torch'],cuda=r['cuda'],n=r['n'],backgrounds=r['backgrounds'])
            if phase['phase']=='pre' and idx==2:
                x,y=r['models'][0]['history'][1],device['history'][1]
                assert x['step']==y['step']==40
                info.update(gpuRate=x['rate'],macRate=y['rate'],factor=x['rate']/y['rate'])
            for m in r['models']:
                assert sha256((GPU/m['name']).read_bytes()).hexdigest()==m['sha256']
                assert m['name'] not in used
                used.add(m['name'])
                phase['models'].append({k:v for k,v in m.items() if k!='history'})
                seen+=m['seen']
                generated+=m['generated']
        seconds+=max(60.,phase['client'])*phase['jobs']
        phase['seen']=sum(m['seen'] for m in phase['models'])
    assert len(used)==15
    info.update(seen=seen,frames=seen*64,generated=generated,fromMP4=seen-generated,
                cloudRunUSD=seconds*(.00036522+20*.000018+80*.000002),buildUSD=info['build']/60.*.006)
    info['estimateUSD']=info['cloudRunUSD']+info['buildUSD']
    info['diagnostic']=np.mean([m['diagnostic'] for m in info['stages'][1]['models'] if m['name'].startswith('fin2')],axis=0).tolist()
    info['revision']=np.mean([m['diagnostic'] for m in info['stages'][2]['models']],axis=0).tolist()
    (HERE/'Gpu.json').write_text(json.dumps(info,indent=2,allow_nan=False)+'\n')
    print(info['seen'],info['factor'],info['estimateUSD'],np.round(info['diagnostic'],4))

if __name__=='__main__':
    if '--mac' in sys.argv:mac()
    else:summary()
