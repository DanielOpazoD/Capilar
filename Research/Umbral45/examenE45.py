"""Evaluación final de E con los mismos temporizadores y controles de referencia."""
from hashlib import sha256
import json
from unittest.mock import patch
import examenD45 as d
from examen45 import HERE
from examenB45 import isolated
from final45 import NAME,IDS,BASE
from banco45 import ROOT,save,load_track
from consenso45 import event
from entradas45 import prior_seq
from politica45 import observations


def check():
    d.check()
    for name,folder in [('codigoE45',HERE),('consenso45',ROOT)]:
        for line in (HERE/(name+'.sha256')).read_text().splitlines():
            digest,k = line.split()
            assert sha256((folder/k).read_bytes()).hexdigest()==digest


def run():
    with patch.multiple(d,NAME=NAME,IDS=IDS,BASE=BASE):
        check()
        for r in d.test():
            k = r['key']
            z = load_track(BASE/'estable'/(k+'.npz'))
            inputs = json.loads((BASE/'entradas'/(k+'.json')).read_text())
            views = observations(prior_seq(NAME,r),inputs)
            e = event(r['predictions']['44']['value'],views,z)
            r['predictions']['45E'] = isolated(e,r)
            yield r


if __name__=='__main__':
    from resumen43 import metrics,compare
    data = list(run())
    assert len(data)==384
    save(BASE/'resultados.json',data)
    for k in data[0]['predictions']:
        print(k,metrics(data,k))
    print(compare(data,'44','45E'))
