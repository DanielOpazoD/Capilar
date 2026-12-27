"""Lector local 48B de investigación para un solo MP4 con seguimiento del pulpejo."""
from pathlib import Path
import argparse,json
import numpy as np
import torch
from banco47 import decode,initial_frame,read
from analizar47 import measure,matches
from nucleo48 import decide_b as decide

def run(t,im,raw,rest):
    if len(t)<2 or not np.isfinite(t).all() or np.any(np.diff(t)<=0.) or t[-1]<7.:
        return None,dict(motivo='sin anclaje disponible')
    z = read(t,im,raw,rest)
    n = len(t)
    if z:
        n = np.searchsorted(t,z['m']['onset']+10.+1.e-7,side='right')
    old = measure(t[:n],im[:n],raw[:n],rest)[0]['47']
    return decide(old,z)

def analyze(path):
    t,im,raw = decode(path)
    rest = initial_frame(path)
    e,diag = run(t,im,raw,rest)
    result = dict(uso='Investigación en video. Sin validación clínica.',t90_s=None,
                estado='sin cruce confirmado en la ventana',lectura_espacial=diag)
    if e:
        n = np.searchsorted(t,e['at']+1.e-7,side='right')
        replay,_ = run(t[:n],im[:n],raw[:n],rest)
        if not matches(e,replay):
            result['estado'] = 'cierre no reproducible'
            return result
        result.update(estado='estimación experimental del T90 óptico',t90_s=e['t90'],
            retirada_en_video_s=e['onset'],emision_desde_retirada_s=e['at']-e['onset'],
            contacto_en_90x160=e['contact'],via=e['branch'],ajuste_s=e.get('ajuste48',0.),
            semiancho_descriptivo_s=e['interval'])
    return result

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video',type=Path)
    args = parser.parse_args()
    torch.set_num_threads(1)
    print(json.dumps(analyze(args.video),ensure_ascii=False,allow_nan=False,indent=2))
