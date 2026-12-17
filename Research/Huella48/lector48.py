"""Lector de investigación. Comparar la corrección temporal y el control de referencia."""
import argparse,json
from pathlib import Path
import numpy as np
import torch
from banco47 import read,decode,initial_frame
from analizar47 import measure,matches
from referencia48 import variants

def run(t,im,raw,rest):
    if len(t)<2 or not np.isfinite(t).all() or np.any(np.diff(t)<=0.) or t[-1]<7.:
        return dict.fromkeys(('47','48T','48','48B','48C')),dict(motivo='sin anclaje disponible')
    z = read(t,im,raw,rest)
    n = len(t)
    if z:
        n = np.searchsorted(t,z['m']['onset']+10.+1.e-7,side='right')
    old = measure(t[:n],im[:n],raw[:n],rest)[0]['47']
    return variants(old,z)

def analyze(path,arm):
    t,im,raw = decode(path)
    rest = initial_frame(path)
    events,detail = run(t,im,raw,rest)
    event = events[arm]
    ans = dict(motor=arm,uso='Investigación sin validación clínica',t90_s=None,
               estado='sin cruce confirmado en la ventana')
    if arm=='48C':
        ans['control_espacial'] = detail
    if event:
        n = np.searchsorted(t,event['at']+1.e-7,side='right')
        replay,_ = run(t[:n],im[:n],raw[:n],rest)
        if not matches(event,replay[arm]):
            ans['estado'] = 'cierre no reproducible'
            return ans
        ans.update(t90_s=event['t90'],estado='estimación experimental del T90 óptico',
               retirada_en_video_s=event['onset'],emision_desde_retirada_s=event['at']-event['onset'],
               via=event['branch'],ajuste_s=event.get('ajuste48',0.),contacto_en_90x160=event['contact'],
               semiancho_descriptivo_s=event['interval'])
    return ans

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video',type=Path)
    parser.add_argument('--motor',choices=('48T','48C'),default='48T')
    args = parser.parse_args()
    torch.set_num_threads(1)
    print(json.dumps(analyze(args.video,args.motor),ensure_ascii=False,allow_nan=False,indent=2))
