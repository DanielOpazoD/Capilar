"""Desafío nuevo restringido a la frontera 88–91 %."""
from hashlib import sha256
import json
from unittest.mock import patch
from banco45 import load_track,save,ROOT
from frontera45 import BASE,NAME,IDS
from entradas45 import prior_seq,seal
from examen45 import HERE,forecast,score,observations
from examenB45 import fingerprint,isolated
from analizarB45 import predict,config
from doble45 import decide,scale


def check():
    fingerprint()
    for name,folder in [('codigoD45',HERE),('doble45',ROOT)]:
        for line in (HERE/(name+'.sha256')).read_text().splitlines():
            digest,k = line.split()
            assert sha256((folder/k).read_bytes()).hexdigest()==digest
    assert json.loads((BASE/'sellos.json').read_text())==seal()


def test():
    for seed in IDS:
        for r in json.loads((BASE/'manos'/f'{seed}.json').read_text()):
            seq = prior_seq(NAME,r)
            inputs = json.loads((BASE/'entradas'/(r['key']+'.json')).read_text())
            paths,diag = forecast(seq,inputs,config())
            views = observations(seq,inputs)
            old = paths['44'][-1]['event']
            b = predict(paths['44'],views,inputs['m'])['45B']
            z = load_track(BASE/'estable'/(r['key']+'.npz'))
            d = decide(old,views,z,scale())
            with patch('doble45.veto',return_value=False):
                ablation = decide(old,views,z,scale())
            ps = {m:score(r,paths[m]) for m in ('44','45')}
            for m,e in [('45B',b),('sin_huella',ablation),('45D',d)]:
                ps[m] = isolated(e,r)
            yield dict(r,bank=NAME,predictions=ps,evidence=diag)


if __name__=='__main__':
    from resumen43 import metrics,compare
    check()
    rows = list(test())
    assert len(rows)==192
    save(BASE/'resultados.json',rows)
    for k in rows[0]['predictions']:
        print(k,metrics(rows,k))
    print(compare(rows,'44','45D'))
