"""Medir por separado el cambio de reloj, la espera y la ampliación."""
import json,sys
from collections import Counter
from examenB45 import isolated
from resumen49 import overview,compare
from banco52 import ROOT,save
from candidato52 import decide

ARMS = ('51','relojes','espera','52')

def evaluate(r):
    meta = r['reader']
    event,d = decide(meta)
    values = {'51':meta['e51'],'relojes':decide(meta,False,False)[0],
              'espera':decide(meta,True,False)[0],'52':event}
    pred = {k:isolated(v,r) for k,v in values.items()}
    return dict(r,predictions=pred,diag=d)

def print_table(rows):
    for k,v in overview(rows,ARMS).items():
        print(k,[(f,round(v[f],4) if type(v[f])==float else v[f]) for f in ['ok','hits','fp','early','mae']])
    print(compare(rows,'52','51'))
    print(Counter((r['diag']['route'],r['diag'].get('mix')) for r in rows if r['reader']['calls']))
    print(Counter((r['group'],r['diag']['why']) for r in rows if r['diag']['wait']))

def pilot(name):
    if name not in ('piloto','control'):
        raise ValueError('Usar examen52 para los bancos sellados')
    rows = [evaluate(r) for r in json.loads((ROOT/(name+'-prueba.json')).read_text())]
    print(name)
    print_table(rows)
    save(ROOT/('resultados-'+name+'.json'),rows)

if __name__=='__main__':
    for name in sys.argv[1:]:
        pilot(name)
