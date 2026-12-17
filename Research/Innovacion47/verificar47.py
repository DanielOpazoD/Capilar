"""Comprobar las cifras publicadas releyendo las dos tablas portátiles."""
from collections import Counter
import csv,json,zipfile
from banco47 import OUT

def check():
    totals = Counter()
    wrong = {}
    d = json.loads((OUT/'Resultados47.json').read_text())
    for path,n in [('Ventana.csv',3840),('Replica.csv',5760)]:
        with (OUT/path).open(encoding='utf-8-sig') as f:
            rows = list(csv.DictReader(f))
        assert len(rows)==n
        for r in rows:
            k = r['motor']
            if k not in ('46','47'):
                continue
            h = r['limite_s']
            key = (r['video'],h,k)
            assert key not in wrong
            is_false = r.get('resultado') in ('falso','prematuro') or r.get('falso')=='True'
            wrong[key] = is_false
            if r['emision_desde_retirada_s']:
                assert float(r['emision_desde_retirada_s'])<=int(h)+1.e-6
            if is_false:
                totals[h,k,'fp'] += 1
            elif r['error_abs_s']:
                totals[h,k,'ok'] += 1
                totals[h,k,'hits'] += float(r['error_abs_s'])<.5
            else:
                totals[h,k,'silent'] += 1
    assert len(wrong)==1920*4
    assert all(wrong[v,h,'46']==wrong[v,h,'47'] for v,h,k in wrong)
    for (h,k,name),value in totals.items():
        assert d['conjunto_corto'][h]['todos']['arms'][k][name]==value
    for k in ('examen','reflejo','replica'):
        a = d[k]['audit']['47']
        assert a['n']==a['cut']==a['trace']==a['correct'] and a['tail']==a['altered']
    with zipfile.ZipFile(OUT.with_suffix('.zip')) as f:
        assert f.testzip() is None
        for p in f.namelist():
            assert f.read(p)==(OUT.parent/p).read_bytes()
    print('Tablas, ventanas, falsos emparejados, recortes y archivo verificados.')

if __name__=='__main__':
    check()
