"""Preparar los dos primeros desafíos de frontera para el candidato E."""
from concurrent.futures import ProcessPoolExecutor
import json
from banco45 import ROOT,load_track,save
from politica45 import observations
from entradas45 import prior_seq
from residuo45 import reference,residual


def rows(r):
    k,name = r['key'],r['bank']
    inp = json.loads((ROOT/name/'entradas'/(k+'.json')).read_text())
    ref = reference(load_track(ROOT/name/'estable'/(k+'.npz')))
    vs = observations(prior_seq(name,r),inp)
    flags = {str(v['at']):residual(ref,v['at']) for v in vs if v['score']>.50}
    p = r.pop('predictions')
    del r['evidence']
    return dict(views=vs,flags=flags,original=p['44']['value'],r=r)


if __name__=='__main__':
    banks = ('umbral','replica')
    records = [r for b in banks for r in json.loads((ROOT/b/'resultados.json').read_text())]
    with ProcessPoolExecutor(3) as pool:
        items = list(pool.map(rows,records,chunksize=10))
    print(len(items))
    save(ROOT/'cursoE.json',items)
