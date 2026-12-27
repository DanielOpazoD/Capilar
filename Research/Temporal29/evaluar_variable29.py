"""Auditoría de la prueba complementaria de colas independientes del entrenamiento."""
import json
from pathlib import Path
import sys
import numpy as np
from variable29 import NAME,register,CONFIG,design
from integridad29 import validate,cases
from evaluar29 import export,summarize,group_by_scene,response,bootstrap,table


def evaluate(g,h,out):
    register()
    integrity=validate(g,h)[NAME]
    rows=cases(g,NAME)
    expected={r['key']:r for r in design()}
    groups=group_by_scene(rows)
    for r in rows:
        if any(r[k]!=expected[r['key']][k] for k in ('fraction','fast','curve','slot','variant','cfg','lit')):
            raise ValueError('Cambió una intervención')
    rates=[]
    for group in groups:
        if set(group)!={c+str(i) for c in ('base','luz') for i in range(1,5)}:
            raise ValueError('Escena incompleta')
        a,k=group['base1']['fraction'],group['base1']['fast']
        rate=-np.log((.1-a*np.exp(-k))/(1.-a))
        if not 0.<rate<k or any((r['fraction'],r['fast'])!=(a,k) for r in group.values()):
            raise ValueError('Tasas incompatibles')
        rates.append(rate)
    if len(set(rates))!=CONFIG[1]:
        raise ValueError('Se repitieron las constantes de la cola')
    params=json.loads((g/'modelo29.json').read_text())
    d=summarize(rows,NAME,params,(NAME,))
    d.update(integrity=integrity,rates=[min(rates),max(rates)],
             slowSlope=response(groups,bootstrap(groups,(NAME,)),[('base2','base3'),('luz2','luz3')]))
    for flag in [0,1]:
        d['fastDominant'+str(flag)]=table([r for r in rows if int(r['fraction']>=.55)==flag])
    export(out/'DosFases.csv',rows,params)
    (out/'DosFases.json').write_text(json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    print('Dos fases',[(k,d['bands']['6+'][k]['hits']) for k in ('clean','simple','time29')])


if __name__=='__main__':
    evaluate(*map(Path,sys.argv[1:4]))
