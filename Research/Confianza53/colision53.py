"""Regresión de orden. Inyectar una segunda propuesta en la réplica sin modificar el video."""
import json
from concurrent.futures import ProcessPoolExecutor
from preparar51 import files,pool_init
from candidato53 import decide
from verificar53 import equivalent
from orden53 import chronological,conflict
from replica53 import FOLDER,HANDS
from resumen53 import pretty,DATA

def one(r):
    m = r['reader']
    p = m['calls'][0]
    assert not conflict(m)
    goal = r['predictions']['53']['value']
    event = dict(at=p['at']+.04,onset=m['m']['onset'],t90=.01,instant=m['m']['onset']+.01)
    late = dict(m,e51=event)
    assert conflict(late)
    restored = chronological(files(FOLDER,r)[0],late)
    if goal:
        q,d = decide(restored)
        assert equivalent(q,goal) and q['at']<event['at'],r['key']
    else:
        assert restored is late
    return dict(key=r['key'],first=bool(goal))

def main():
    rows = [r for s in HANDS for r in json.loads((FOLDER/'prueba'/f'{s}.json').read_text())['rows']
        if r['reader']['calls'] and r['reader']['calls'][0]['span']>=9.8-1.e-7
        and r['start']+10.-r['reader']['calls'][0]['at']>=.04]
    yes = [r for r in rows if r['predictions']['53']['value']]
    no = [r for r in rows if not r['predictions']['53']['value']][:len(yes)]
    assert yes and no
    with ProcessPoolExecutor(3,initializer=pool_init) as pool:
        tests = list(pool.map(one,yes+no))
    data = dict(preserved=len(yes),unchanged=len(no),tests=tests)
    pretty(DATA/'Colisiones.json',data)
    print(len(yes),len(no))

if __name__=='__main__':
    main()
