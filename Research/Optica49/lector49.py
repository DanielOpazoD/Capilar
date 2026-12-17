"""Leer un video con el laboratorio óptico y verificar su primer cierre."""
from pathlib import Path
import argparse,json
import numpy as np
import torch
from banco47 import read,decode,initial_frame
from analizar47 import measure,matches
from motor49 import ARMS,decide

def run(t,im,raw,rest):
    if len(t)<2 or not np.isfinite(t).all() or np.any(np.diff(t)<=0.) or t[-1]<7.:
        return dict.fromkeys(ARMS),dict(motivo='sin anclaje disponible')
    z = read(t,im,raw,rest)
    n = len(t) if not z else np.searchsorted(t,z['m']['onset']+10.+1.e-7,side='right')
    old = measure(t[:n],im[:n],raw[:n],rest)[0]['47']
    return decide(old,z)

def analyze(path,arm):
    t,im,raw = decode(path)
    rest = initial_frame(path)
    events,h = run(t,im,raw,rest)
    e = events[arm]
    ans = dict(motor=arm,uso='Investigación sin validación clínica',t90_s=None,
               estado='sin cruce confirmado en la ventana')
    if not e and arm=='49':
        ans['motivo'] = h['motivo']
    if e:
        n = np.searchsorted(t,e['at']+1.e-7,side='right')
        replay,_ = run(t[:n],im[:n],raw[:n],rest)
        if not matches(e,replay[arm]):
            return dict(ans,estado='cierre no reproducible')
        ans.update(t90_s=e['t90'],estado='estimación experimental de T90 óptico',
                   retirada_en_video_s=e['onset'],emision_desde_retirada_s=e['at']-e['onset'],
                   via=e['branch'],ajuste49_s=e.get('ajuste49',0.),contacto_en_90x160=e['contact'])
        if 'q10' in e:
            ans['cuantiles_descriptivos_red_s'] = [e['q10'],e['q90']]
        if 'mezcla_sd' in e:
            ans['dispersion_del_ajuste_s'] = e['mezcla_sd']
    return ans

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video',type=Path)
    parser.add_argument('--motor',choices=ARMS,default='48T')
    args = parser.parse_args()
    torch.set_num_threads(1)
    print(json.dumps(analyze(args.video,args.motor),ensure_ascii=False,allow_nan=False,indent=2))
