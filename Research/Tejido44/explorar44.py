"""Comparar el primer lector y las dos extensiones rechazadas. Solo desarrollo."""
import json
from pathlib import Path
from banco44 import ROOT,save
from continuidad44 import candidate
from examen44 import score
from piloto44 import develop
from historico44 import historical
from politica44 import config,timeline
from resumen43 import metrics,compare


def run():
    cfg = config()
    summary = {}
    for label,source in [('desarrollo',develop()),('historicos',historical())]:
        rows = []
        for r,z,seq,rest in source:
            ps = {'44':score(r,timeline(seq,z,rest,cfg))}
            for m in ('continuidad','repeticion','44B'):
                ps[m] = score(r,candidate(seq,z,rest,cfg,m))
            rows.append(dict(r,predictions=ps))
        summary[label] = {m:dict(metrics(rows,m),new_fp=compare(rows,'44',m)['new_fp'])
                        for m in ('44','continuidad','repeticion','44B')}
        print(label,[(m,p['accepted'],p['hits'],p['large'],p['fp']) for m,p in summary[label].items()],flush=True)
    save(ROOT/'Exploracion44.json',summary)


if __name__=='__main__':
    run()
