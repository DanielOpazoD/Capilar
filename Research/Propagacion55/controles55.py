"""Análisis complementario posterior. No selecciona el lector ni modifica el sello."""
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
import os,json
import numpy as np
from resumen55 import read,dump,overview,compare
from banco55 import BANK,files,ROOT,pool_init
from candidato55 import decide,first,TIME,clock
from examenB45 import isolated
from campo55 import encode,BASE
from muestras55 import frames
from examen55 import sealed

def permutations(rows):
    # Los mismos 25 parches, con el mismo orden aleatorio durante todo el prefijo.
    jobs = [(files(BANK[r['bank']][0],r)[1],[r['reader']['calls'][0]['at']])
        for r in rows if r['reader']['calls']]
    data = [p[0] for p in map(frames,jobs) if p[0]]
    rgb,aux = map(np.stack,zip(*data))
    rng = np.random.default_rng(5512)
    changes,geometry = [],[]
    for i in range(0,len(data),64):
        a,b = rgb[i:i+64],aux[i:i+64]
        p = a.copy()
        p[:,:,:25] = a[:,:,rng.permutation(25)]
        q = abs(encode(a,b)-encode(p,b))
        changes.append(q[:,:,:BASE].max())
        geometry.extend(q[:,:,BASE:].max((1,2)))
    assert max(changes)<.0001
    return dict(prefijos=len(geometry),max_temporal=float(max(changes)),
        con_cambio_espacial=int(np.sum(np.array(geometry)>.0001)))

def main():
    pool_init()
    banks = read()
    for k,rows in banks.items():
        for r in rows:
            m = r['reader']
            assert not r['reordered']
            e,_ = decide(first(files(BANK[k][0],r)[0],m,TIME),True,TIME)
            r['predictions']['sin'] = isolated(e,r)
            for j,pair in enumerate(m['estimaciones']):
                if pair:
                    p,u = m['calls'][j],m['trust'][j]
                    a,b = pair['espacio'],pair['onda']
                    assert clock(p,u,a,b)==clock(dict(p,has=False,veto=0.,p=0.,v0=0.,p0=0.),dict(u,accept=0.),a,b)
    all_rows = sum(banks.values(),[])
    z = dict(permutacion=permutations(banks['ondas']),por_banco={})
    for k,rows in [*banks.items(),('conjunto',all_rows)]:
        z['por_banco'][k] = dict(resumen=overview(rows,('sin','55')),
            con_mapa_vs_sin=compare(rows,'55','sin'),sin_mapa_vs_54=compare(rows,'sin','54'))
    print(z['permutacion'],z['por_banco']['conjunto']['resumen'],flush=True)
    dump('Controles.json',z)

def frozen():
    d = json.loads((ROOT/'placebo.json').read_text())
    assert d['seal']==sealed()
    rows = d['rows']
    result = dict(parejas=len(rows),cruces_previos=sum(r['seen'] for r in rows))
    for key in ['flat','shine']:
        result[key] = dict(actual=sum(r[key] for r in rows),previo=sum(r['previous_'+key] for r in rows),
            nuevos=sum(r[key] and not r['previous_'+key] for r in rows),
            falsos_sin_cruce=sum(r[key] and not r['seen'] for r in rows),
            motivos=dict(Counter(r['why_'+key] for r in rows)))
    print(result)
    dump('Congelados.json',result)

if __name__=='__main__':
    import sys
    frozen() if 'congelados' in sys.argv else main()
