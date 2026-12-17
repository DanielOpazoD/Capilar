"""Auditar la réplica con la misma prioridad de emisión y registrar toda discrepancia."""
import os,json
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
from replica54 import batch,NEW,seal
from banco54 import ROOT,BANK,save
from preparar54 import pool_init,tag as previous,read
from examen54 import score,report
from orden54 import tag,fix,conflict
import verificar54

def test(job):
    k,r,h,original = job
    name,folder,ids = batch(k)
    with patch.dict(BANK,{name:(folder,ids)}):
        if conflict(r['reader']):
            return fix((name,r,h))
        proof = verificar54.check((name,r,original))
        r.update(proof=proof,corrected=False,conflict=False)
        r['predictions']['sellado'] = r['predictions']['54']
        return r

def replicas():
    extra = {}
    h = tag()
    for k in NEW:
        f = json.loads((ROOT/f'auditoria-{k}.json').read_text())
        assert f['seal']==h
        extra['replica_'+k] = f['rows']
    return extra

def main():
    pool_init()
    h = tag()
    stored = seal()
    with ProcessPoolExecutor(int(os.getenv('NCPU','6')),initializer=pool_init) as pool:
        for k in NEW:
            name,folder,ids = batch(k)
            f = ROOT/f'replica-{k}.json'
            if f.exists():
                packet = json.loads(f.read_text())
                assert packet['seal']==stored
                items = packet['rows']
            else:
                # Una comprobación antigua puede haberse detenido en un orden incorrecto.
                assert (folder/'sello').read_text()==stored
                with patch.dict(BANK,{name:(folder,ids)}):
                    items = score(name,read(name,previous()),pool)
            assert len(items)==len(ids)*(12 if k=='principal' else 4)
            rows = list(pool.map(test,[(k,r,h,stored) for r in items],chunksize=4))
            assert tag()==h
            save(ROOT/f'auditoria-{k}.json',dict(seal=h,rows=rows))
            report(k,rows)
if __name__=='__main__':
    main()
