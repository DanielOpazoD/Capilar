"""Prueba integral desde MP4 individuales. Recalcula tiempos sin consultar las etiquetas."""
from pathlib import Path
import sys
import json
import math
import torch
from analizar29 import analyze
from integridad29 import ALL,cases
from inverso29 import register
import inicio29,variable29,sensor29
from calibrar29 import interval


def verify(g,h):
    register()
    for bank in (inicio29,variable29,sensor29):
        bank.register()
    torch.set_num_threads(2)
    params=json.loads((g/'modelo29.json').read_text())
    seen=set()
    checks=0
    for s in (*ALL,variable29.NAME,inicio29.NAME,sensor29.NAME):
        rows=cases(g,s)
        tests=[lambda r,p:'time29' in p and r['control'],
               lambda r,p:'time29' not in p and r['control'],
               lambda r,p:'time29' not in p and not r['control'],
               lambda r,p:'strict29' not in p and 'time29' in p and not r['control'],
               lambda r,p:'time29' in p and r['cfg']['glove'] and r['cfg']['neighbor'],
               lambda r,p:'time29' in p and p['clipped'],
               lambda r,p:'strict29' in p and not r['control'] and r['cfg']['t90']>=6.,
               lambda r,p:'strict29' in p and not r['control'] and r['cfg']['t90']<3.]
        for cond in tests:
            row=next((r for r in rows if r['key'] not in seen and cond(r,r['p'])),None)
            if row is None:
                continue
            key=row['key']
            seen.add(key)
            p=row['p']
            result=analyze(g/s/'clips'/(key+'.mp4'),h.parent,g)
            def match(a,b):
                nonlocal checks
                if a!=b and (a is None or b is None or not math.isclose(a,b,abs_tol=.0001)):
                    raise ValueError((s,key,a,b,result))
                checks+=1
            for field,raw in [('tiempo27_s','combined'),('tiempo28D_s','clean'),('tiempo29_s','time29'),
                              ('con_filtro_s','veto29'),('estricto_s','strict29'),('doble_filtro_s','both29')]:
                match(result[field],p.get(raw))
            expected=interval(p,params)
            actual=result['intervalo_experimental_s'] or (None,None)
            for a,b in zip(actual,expected,strict=True):
                match(a,b)
        print(s,len(seen),checks,flush=True)
    if len(seen)<40:
        raise ValueError('Cobertura insuficiente de la prueba directa')


if __name__=='__main__':
    verify(*map(Path,sys.argv[1:3]))
