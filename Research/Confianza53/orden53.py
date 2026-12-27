"""Corrección posterior al sello de 53. No permitir que un lector tardío reemplace una emisión."""
from pathlib import Path
import tempfile,subprocess
import numpy as np
from banco47 import decode
from candidato53 import analyze,decide
from senal52 import EPS

def conflict(meta):
    first = meta.get('calls',[])
    inherited = meta.get('e51')
    return bool(first and inherited and first[0]['at']+EPS<inherited['at'])

def chronological(path,meta):
    if not conflict(meta):
        return meta
    at = meta['calls'][0]['at']
    t = decode(path)[0]
    n = int(np.searchsorted(t,at+EPS,side='right'))
    if not 0<n<len(t):
        raise ValueError('No se pudo aislar el control anterior.')
    with tempfile.TemporaryDirectory() as folder:
        prev = Path(folder)/'primer-corte.mp4'
        subprocess.run(['ffmpeg','-nostdin','-v','error','-i',str(path),'-map','0:v:0',
               '-frames:v',str(n),'-c:v','copy',str(prev)],check=True)
        times = decode(prev)[0]
        if len(times)!=n or not np.allclose(times,t[:n],atol=.0001,rtol=0.):
            raise ValueError('No se pudo verificar el control anterior.')
        packet = analyze(prev)
        event,info = decide(packet)
        if event is not None or info['wait']:
            return packet
    return meta

def run(path):
    return decide(chronological(path,analyze(path)))
