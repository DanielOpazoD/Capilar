from collections import defaultdict
from pathlib import Path
import json
import sys
import numpy as np
from puntuar24 import join,stats,q,avg,pose_score


def score(rows):
    groups = defaultdict(dict)
    for r in rows:
        groups[r['group']][r['condition']] = r
    if len(groups)!=72 or any(len(g)!=12 for g in groups.values()):
        raise ValueError('Parejas incompletas')
    result = dict(pose=pose_score(rows))
    for k in ('previous','value','adapted','orthogonal','fixed'):
        movements = [g['lento']['p'][k]-g['rapido']['p'][k] for g in groups.values()
                     if all(g[c]['p'].get(k) for c in ('rapido','lento'))]
        result[k] = dict(all=stats(rows,k),paired=len(movements),drift=q(np.abs(movements)),
                         signed=avg(movements),conditions={c:stats([g[c] for g in groups.values()],k)
                                                          for c in next(iter(groups.values()))})
    paired = [r for r in rows if r['p'].get('previous') and r['p'].get('adapted') and not r['cfg']['control']]
    result['common'] = [stats(paired,k) for k in ('previous','adapted')]
    return result


if __name__=='__main__':
    w = Path(sys.argv[1])
    rows = join(w/'confirmacion',w/'confirmacion.jsonl',864)
    used = {row['cfg']['seed'] for split in ['prueba','piloto','calibracion','pares']
            for row in map(json.loads,(w/split/'truth.jsonl').read_text().splitlines())}
    if any(r['cfg']['seed'] in used for r in rows):
        raise ValueError('Semillas repetidas')
    result = score(rows)
    Path(sys.argv[2]).write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    for k in ['previous','value','adapted','orthogonal','fixed']:
        print(k,result[k]['all'],result[k]['paired'],result[k]['drift'])
