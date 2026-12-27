"""La verdad solo entra después de las cuatro decisiones independientes."""
import json,sys
from collections import Counter
from candidato53 import decide,prior,legacy
from examenB45 import isolated
from resumen49 import overview,compare
from banco53 import ROOT,save

ARMS = ('52','reloj','espera','53')

def evaluate(r):
    m = r['reader']
    baseline,prev = prior(legacy(m,m['calls']))
    chosen,d = decide(m)
    values = {'52':baseline,'reloj':decide(m,False,False)[0],'espera':decide(m,True,False)[0],'53':chosen}
    assert bool(baseline)==bool(values['reloj'])
    if baseline:
        assert baseline['at']==values['reloj']['at']
    pred = {k:isolated(e,r) for k,e in values.items()}
    return dict(r,predictions=pred,diag=d,before=prev)

def pilot(name):
    assert name in ('historia','piloto')
    rows = [evaluate(r) for r in json.loads((ROOT/f'{name}-consejo.json').read_text())]
    print(name)
    for k,v in overview(rows,ARMS).items():
        print(k,*[round(v[f],5) if v[f] is not None else None for f in ['ok','hits','fp','early','mae']],
               'aciertos rápidos',sum(r['predictions'][k]['hit'] and r['predictions'][k]['late']<5 for r in rows))
    print(compare(rows,'53','52'))
    print(Counter((r['diag']['route'],r['predictions']['53']['hit']) for r in rows if r['predictions']['53']['value']))
    save(ROOT/f'resultados-{name}.json',rows)

if __name__=='__main__':
    for name in sys.argv[1:]:
        pilot(name)
