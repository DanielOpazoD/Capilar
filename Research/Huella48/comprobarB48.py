"""Reproducir la versión con control central y comprobar el recuento de la réplica."""
import json
import numpy as np
import torch
from examenB48 import check,read,ROOT,HERE,TEST,weights,load_track
from analizarB48 import analyze,run,matches
from banco47 import decode,initial_frame
from nucleo48 import central,decide_b,predict
from motor48 import describe
from resumen47 import summarize

def verify(name):
    check()
    torch.set_num_threads(1)
    rows = read(name)
    full = json.loads((HERE/'datos'/'Replica48B.json').read_text())[name]
    target = full['summary']['48B']
    assert summarize(rows,'48B')==target
    assert target['n']==target['ok']+target['fp']+target['silent']
    assert target['fp']==len(full['errors'])
    assert len({r['seed'] for r in rows})==full['hands']
    assert len({r['key'] for r in rows})==target['n']
    counted = 0
    denied = 0
    for r in rows:
        q = r['predictions']
        old = q['47']['value']
        candidate = q['48']['value']
        e = q['48B']['value']
        if not candidate or candidate['branch']!='huella 48':
            assert e==candidate
            continue
        folder = ROOT/r['source']
        z = load_track(folder/(r['key']+'.npz'))
        assert decide_b(old,z)[0]==e
        if not e or e['branch']!='huella 48':
            denied += 1
            continue
        assert candidate==e and r['checked']
        assert r['diag']['indice']>=.99 and r['diag']['apoyo_central']>=.96 and r['diag']['sensibilidad_s']<.50
        assert e['at']-e['onset']<=10.+1.e-7
        # El reposo veta pero ni el estimador central ni el completo lo usan para fechar.
        none = {k:v for k,v in z.items() if not k.startswith('rest')}
        for f in (describe,central):
            assert predict(f(z),weights())[:2]==predict(f(none),weights())[:2]
        assert not decide_b(None,none)[0]
        future = dict(z,rgb=z['rgb'].copy())
        future['rgb'][z['at']>e['at']] = .01
        assert decide_b(old,future)[0]==e
        if counted==0:
            path = folder/'clips'/(r['key']+'.mp4')
            u = analyze(path)
            assert abs(u['t90_s']-e['t90'])<.0001
            t,im,raw = decode(path)
            # Extender el archivo 1 s con cuadros de blanco puro sin mover la decisión.
            t = np.r_[t,t[-1]+np.arange(1,r['fps']+1)/r['fps']]
            def extra(a):
                return np.concatenate([a,np.full((r['fps'],*a.shape[1:]),255,dtype=a.dtype)])
            longer,_ = run(t,extra(im),extra(raw),initial_frame(path))
            assert matches(e,longer)
        counted += 1
    assert counted==full['verified']
    print(name,'propuestas estables',counted,'vetos',denied,flush=True)
    return dict(verified=counted,blocked=denied,extension=bool(counted))

if __name__=='__main__':
    tests = {k:verify(k) for k in TEST}
    (HERE/'datos'/'Pruebas48B.json').write_text(json.dumps(tests,indent=2)+'\n')
