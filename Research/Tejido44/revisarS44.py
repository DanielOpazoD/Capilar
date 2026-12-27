"""Auditoría de las salidas de 44 y 44C en el último banco."""
from banco44 import ROOT,save
from comprobar44 import run
from corteC44 import physical
from espacial44 import identity,thin
from resumen44 import get


if __name__=='__main__':
    rows = get('seguridad')
    checks = {}
    for m in ('44','44C'):
        items = [identity(r,r['predictions'][m]['value']) for r in rows if r['predictions'][m]['value']]
        checks[m] = dict(total=len(items),correct=sum(u['correct'] for u in items),
            neighbor=sum(u['neighbor'] for u in items),distance=thin([u['distance'] for u in items]))
    save(ROOT/'centros4.json',checks)
    run(ROOT/'seguridad.json',ROOT/'original4.json')
    alt = [dict(r,predictions={'44':r['predictions']['44C']}) for r in rows]
    save(ROOT/'relecturaC4.json',alt)
    run(ROOT/'relecturaC4.json',ROOT/'fija4.json',physical)
