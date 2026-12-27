"""Repetir cada emisión en el MP4 conservando solo los cuadros recibidos al responder."""
from pathlib import Path
import tempfile
import numpy as np
from referencia36 import cut
from analizar47 import matches
from preparar51 import files

def same(a,b):
    if not matches(a,b):
        return False
    if not a:
        return True
    return (a.get('via51')==b.get('via51') and
            np.allclose(a.get('centro51',[0.,0.]),b.get('centro51',[0.,0.]),rtol=0.,atol=.0001))

def check(pair):
    from candidato51 import run
    folder,r = pair
    path,_ = files(folder,r)
    e = r['predictions']['51']['value']
    if not e:
        return
    key = r['key']
    assert e['instant']<=e['at']+1.e-7 and 0.<e['t90']<=e['at']-e['onset']+1.e-7<=10.+2.e-7,key
    assert e['at']<=r['start']+10.+1.e-7,key
    with tempfile.TemporaryDirectory() as tmp:
        q = Path(tmp)/'corte.mp4'
        cut(path,q,int(np.floor(e['at']*r['fps']+1.e-6))+1)
        timed = run(q)
        assert same(e,timed),(key,'recorte',e,timed)
        if e.get('via51'):
            full = run(path)
            assert same(e,full) and same(full,timed),(key,'completo',e,full,timed)
    return key
