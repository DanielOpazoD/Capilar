"""Evaluación posterior al cierre de las predicciones. Ejecutar en el directorio del ensayo."""
import csv
import json
import statistics
from collections import Counter
from pathlib import Path
from scipy.stats import beta
from generar import SEEDS

MULTI = {'vecino', 'doble_campo', 'dedo_derecha', 'tres_dedos'}

def require(value, message):
    if not value:
        raise ValueError(message)

def load(names):
    records, seen, hashes = [], set(), set()
    pairs = 0
    for name in names:
        path = name + '.jsonl'
        data = Path('despues', path).read_bytes()
        if name in ('lenta_a', 'lenta_b', 'general'):
            require(data == Path('antes', path).read_bytes(), 'Discrepancia en ' + name)
            pairs += len(data.splitlines())
        with open(Path('build', name+'.csv')) as f:
            labels = list(csv.DictReader(f))
        require(len(labels) == (800 if name == 'general' else 400), name)
        for i, (x, y) in enumerate(zip(labels, map(json.loads, data.splitlines()), strict=True)):
            require(y['id'] == x['id'] == f'{i:04}', 'ID ' + name)
            require(x['seed'] not in seen and x['sha_rgb'] not in hashes, 'Caso duplicado')
            seen.add(x['seed'])
            hashes.add(x['sha_rgb'])
            require(y['kind'] in ('rechazo', 'reflejo', 'intervalo', 'cifra'), 'Salida inesperada')
            require(y['kind']=='rechazo' or bool(y['sha']), 'Sin huella')
            if 'extra' in y:
                require(y['kind']=='intervalo' and 5 <= y['t'] <= 10, 'Cambio de política')
            records.append(dict(x, **y, lote=name))
    return records, pairs

def accurate(r):
    v, target = r['t'], float(r['t90_visible'])
    return max(abs(v-target), abs(round(v,2)-target)) <= max(.15,.05*target)

def precision(rows):
    n = len(rows)
    k = sum(map(accurate,rows))
    errors = [abs(r['t'] - float(r['t90_visible'])) for r in rows]
    return dict(n=n, aciertos=k, mae=statistics.mean(errors) if n else None,
                inferior95=float(beta.ppf(.025,k,n-k+1)) if k else 0.)

def summary(rows):
    pos = [r for r in rows if r['registro']=='completo']
    point = [r for r in pos if r['kind']=='cifra']
    extra = [r for r in pos if 'extra' in r]
    intervals = [r for r in pos if r['kind']=='intervalo']
    def count(group):
        a = [r for r in rows if r['registro']==group]
        return dict(n=len(a), cifras=sum(r['kind']=='cifra' for r in a),
                    intervalos=sum(r['kind']=='intervalo' for r in a),
                    extras=sum('extra' in r for r in a))
    def inside(r):
        return round(r['lo'],2) <= float(r['t90_visible']) <= round(r['hi'],2)
    return dict(completos=len(pos), cifras=precision(point), extras=precision(extra),
                combinadas=precision(point+extra), intervalos=len(intervals),
                dentro=sum(map(inside,intervals)), sin_lectura=len(pos)-len(point)-len(intervals),
                controles=count('control'), cortes=count('corte'),
                motivos=Counter(r.get('reason','Veto de reflejo') for r in pos
                                if r['kind'] in ('reflejo','rechazo')).most_common(4),
                limites=Counter(l for r in intervals for l in r['limits']).most_common(5))

def report(rows,pairs):
    slow = [r for r in rows if r['lote']!='general']
    groups = {'total':rows, 'general':[r for r in rows if r['lote']=='general'],
              'lentos':slow, 'base':[r for r in slow if r['variante']=='base'],
              'camara':[r for r in slow if r['variante']=='camara']}
    for glove in [False,True]:
        for multi in [False,True]:
            key = ('guante' if glove else 'desnudo')+('_varios' if multi else '_solo')
            groups[key]=[r for r in rows if (r['operator']!='sin_guante')==glove
                         and (r['scene'] in MULTI)==multi and r['registro']=='completo']
    for i in range(10):
        groups[str(i)] = [r for r in rows if r['registro']=='completo' and int(float(r['t90']))==i]
    result = {k:summary(v) for k,v in groups.items()}
    result['pares'] = pairs
    for key in ['familia','retencion','fps']:
        def by_factor(label):
            group = [r for r in rows if r['registro']=='completo' and r[key]==label]
            return dict(n=len(group), cifras=precision([r for r in group if r['kind']=='cifra']),
                        extras=precision([r for r in group if 'extra' in r]),
                        intervalos=sum(r['kind']=='intervalo' for r in group))
        result[key] = {v:by_factor(v) for v in sorted(
            {r[key] for r in rows if r['registro']=='completo'})}
    result['extra_por_metodo'] = {k:precision([r for r in rows if r['registro']=='completo'
        and r.get('extra')==k]) for k in ('color_repetido','cruce_y_ajuste')}
    result['controles_aceptados'] = [{k:r[k] for k in ['lote','id','scene','brillo','kind']}
        for r in rows if r['registro']=='control' and r['kind'] in ('cifra','intervalo')]
    a,s = result['total'],result['lentos']
    result['criterios'] = dict(
        sin_extras_en_controles_ni_cortes=not (a['controles']['extras']+a['cortes']['extras']),
        sin_fallos_extra=a['extras']['aciertos']==a['extras']['n'],
        suficientes=s['extras']['n']>=60, confianza=s['extras']['inferior95']>=.90,
        mae_lentos=s['combinadas']['mae']<=s['cifras']['mae'],
        mae_total=a['combinadas']['mae']<=a['cifras']['mae'])
    return result

if __name__=='__main__':
    report_data = report(*load(SEEDS))
    print(json.dumps(report_data,indent=2,ensure_ascii=False,allow_nan=False))
