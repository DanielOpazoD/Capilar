"""Auditar cada MP4 generado antes de compartir resultados agregados."""
from hashlib import sha256
from simular35 import ROOT,SETS,LUZ
from laboratorio35 import manifest,save


def check():
    summaries={}
    hashes=set()
    for bank in SETS:
        rows=manifest(bank)
        for r in rows.values():
            path=ROOT/bank/'clips'/(r['key']+'.mp4')
            v=sha256(path.read_bytes()).hexdigest()
            if r['sha256']!=v:
                raise ValueError('Se alteró un MP4 de '+bank)
            if v in hashes:
                raise ValueError('Archivo duplicado')
            hashes.add(v)
        summaries[bank]=dict(files=len(rows),families=len({r['seed'] for r in rows.values()}),
                             positives=sum(bool(r['T']) and not r['replica'] for r in rows.values()),
                             controls=sum(not r['T'] for r in rows.values()),
                             repetitions=sum(r['replica'] for r in rows.values()))
    save(ROOT/'inventario.json',{k:v for k,v in summaries.items() if k not in LUZ})
    save(ROOT/'inventario-luz.json',{k:v for k,v in summaries.items() if k in LUZ})
    print('MP4 únicos',len(hashes))


if __name__=='__main__':
    check()
