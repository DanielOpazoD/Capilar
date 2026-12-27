"""Verificar y exportar parámetros de los tres generadores. No se publican datos de las personas."""
import json,os,sys
from pathlib import Path
import torch
import numpy as np
from datos65 import HERE,ROOT,OUT,signature,save
from generar65 import Material
from piel65 import bundle

def package():
    dest=ROOT/'gpu'
    pack=dict(aggregate=json.loads((ROOT/'estadisticas.json').read_text()),models=[])
    log=[]
    for k in range(3):
        p=dest/f'atlas{k}.npz'
        card=json.loads(p.with_suffix('.json').read_text())
        assert card['index']==k and card['sha256']==signature(p)
        for field,src in [('input',ROOT/'estadisticas.json'),('program',HERE/'generar65.py'),('physics',HERE/'fisica_gpu.py')]:
            assert signature(src)==card[field]
        assert card['examples']==card['batch']*card['steps'] and card['maps']==120
        lib=bundle(k,False)
        assert all(np.isfinite(v).all() for v in lib.values())
        assert lib['det'].min()>.40 and np.all(lib['tau']>0)
        with np.load(p,allow_pickle=False) as f:
            state={key[4:]:f[key] for key in f if key.startswith('net_')}
        assert all(a.dtype==np.float32 and np.isfinite(a).all() for a in state.values())
        net=Material(pack['aggregate'],k)
        net.load_state_dict({name:torch.tensor(a) for name,a in state.items()},strict=True)
        pack['models'].append({name:w.tolist() for name,w in state.items()})
        card['minJacobian']=float(lib['det'].min())
        log.append(card)
    save(HERE/'Pesos65.json',pack)
    save(ROOT/'fichas.json',log)
    print('Se verificaron',sum(x['maps'] for x in log),'mapas y',sum(x['examples'] for x in log),'ejemplos de ajuste')

def report():
    info=json.loads((ROOT/'gpu/timing.json').read_text())
    cards=json.loads((ROOT/'fichas.json').read_text())
    rate=.00036522+20*.000018+80*.000002
    estimate=info['build']*.006/60+sum(p['jobs']*p['client'] for p in info['stages'])*rate
    save(HERE/'Nube.json',dict(cloud=info,estimateUSD=estimate,replicas=cards,
         examples=sum(q['examples'] for q in cards),maps=sum(q['maps'] for q in cards),
         restored=(ROOT/'nube/restored.ok').exists(),
         conditions='Estimación de cómputo usando el tiempo de cliente. Sin almacenamiento, tráfico, impuestos ni conversión. No equivale a un cargo observado.'))
if __name__=='__main__':(report if '--informe' in sys.argv else package)()
