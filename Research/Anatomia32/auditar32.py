"""Auditoría retrospectiva. No modifica ni entrena el lector."""
from pathlib import Path
import csv
import json
import sys

import numpy as np


def audit(root, data, dest):
    rows = list(csv.DictReader(data.open(encoding='utf-8-sig')))
    assert len(rows) == len({r['id'] for r in rows}) == 3480
    truth = {r['key']:r for bank in {x['banco'] for x in rows}
             for r in map(json.loads,(root/bank/'truth.jsonl').read_text().splitlines())}
    result = []
    for row in rows:
        key = row['id']
        r = truth[key]
        assert row['sha256'] == r['hash']
        if not row['T90_31_s']:
            continue
        with np.load(root/row['banco']/'cache'/(key+'.npz')) as f:
            dt = float(f['onset'])-r['onset']
            t = f['t']
            xy = f['xy']
            radius = f['tip'][2]
            dxdy = f['pose'][3:5]
        # truthXY se expresa desde el borde. cv.remap toma 0 como centro del primer píxel.
        end = float(row['T90_31_s'])
        ref = np.array(r['truthXY'])-.5
        axis = np.arange(len(ref))/r['cfg']['fps']
        ref = np.column_stack([np.interp(t+dt,axis,v) for v in ref.T])
        # Excluir los primeros 0,5 s reales por posible oclusión residual.
        segment = (t+dt>=.5)&(t<=end)
        j = np.argmin(abs(t-end))
        record = dict(id=key,control=r['control'],neighbor=r['cfg']['neighbor'],dt=dt,
                      delay=float(t[0]+dt),gap=float(np.diff(t).max()),lag=float(abs(t[j]-end)),
                      error=None if r['control'] else end-r['cfg']['t90'])
        for name,offset in [('pose',dxdy),('central',np.array([0,.13]))]:
            d = np.linalg.norm(xy+radius*offset-ref,axis=1)
            record[name] = dict(first=float(d[0]),end=float(d[j]),last=float(d[-1]),
                                worst=float(d[segment].max()) if segment.any() else None)
        result.append(record)
    (dest/'trayectorias31.json').write_text(json.dumps(result,allow_nan=False))
    out = {}
    for k,group in [('total',[v for v in result if not v['control']]),
                    ('vecino',[v for v in result if v['neighbor'] and not v['control']]),
                    ('fp',[v for v in result if v['control']])]:
        def summary(vals):
            a=np.abs(vals)
            return dict(n=len(a),mean=float(a.mean()),p95=float(np.quantile(a,.95)),max=float(a.max()))
        v=out[k]=dict(n=len(group),onset=summary([p['dt'] for p in group]),
                     delay=summary([p['delay'] for p in group]),gap=summary([p['gap'] for p in group]),
                     lag=summary([p['lag'] for p in group]))
        if k!='fp':
            v.update(duration=summary([p['error'] for p in group]),
                     end=summary([p['error']+p['dt'] for p in group]),
                     onset10=sum(abs(p['dt'])<=.10 for p in group),
                     end50=sum(abs(p['dt']+p['error'])<.50 for p in group))
        for grid in ['pose','central']:
            v[grid]={}
            for col in ['first','end','last','worst']:
                vals=np.array([p[grid][col] for p in group if p[grid][col] is not None])
                v[grid][col]=dict(summary(vals),close=int(sum(vals<=8)),far=int(sum(vals>16)))
        v['both']=sum(all(p[g]['worst'] is not None and p[g]['worst']<=8 for g in ['pose','central']) for p in group)
    (dest/'Auditoria31.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
    print(out['total'])


if __name__=='__main__':
    audit(*map(Path,sys.argv[1:]))
