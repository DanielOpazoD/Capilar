"""Descompone el error de las simulaciones, nunca modifica las etiquetas."""
import csv
import json
import math
from pathlib import Path
from statistics import mean, median, stdev

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT/'Research/Segmenta/final'
OUT = ROOT/'build/T90'
BINS = (0, 0.8, 1.2, 1.6, 2, 2.5, math.inf)

def data(labels, estimates, groups):
    for group in groups:
        with (estimates/(group+'.jsonl')).open() as f:
            pred = {r['id']: r for r in map(json.loads, f)}
        with (labels/(group+'.csv')).open() as f:
            for r in csv.DictReader(f):
                z = pred.pop(r['id'])
                if not int(r['expected']):
                    continue
                frame = 1/float(r['fps'])
                # La primera imagen con desplazamiento es una muestra tras release.
                T, release, p = (float(r[k]) for k in ('t90','release','power'))
                row = dict(lote=group, id=r['id'], fps=r['fps'], referencia=T-frame)
                if 'seconds' in z:
                    h = max(0, z['first']-release)
                    peak = max(0, z['peak']-release)
                    t = [item[0]-release for item in z['coords']]
                    def ideal(at, base=0):
                        return T*(-math.log10(0.1 * 10**(-(at/T)**p) + 0.9*base))**(1/p)
                    base = median(10**(-(q/T)**p) for q in t if q>=t[-1]-0.38)
                    row.update(error=z['seconds']-(T-frame), visible=z['seconds']-(ideal(h)-frame),
                               inicio=release+frame-z['onset'], oculto=ideal(h)-T,
                               pico=ideal(peak)-ideal(h), cola=ideal(peak,base)-ideal(peak),
                               restante=z['end']-release-ideal(peak,base),
                               hasta_despeje=z['first']-z['onset'], hasta_pico=z['peak']-z['onset'])
                    assert abs(row['error']-sum(row[k] for k in ('inicio','oculto','pico','cola','restante'))) < 1e-9
                yield row
        assert not pred

def summarize(group, rows):
    measured = [r for r in rows if 'error' in r]
    out = dict(grupo=group,maniobras=len(rows),con_tiempo=len(measured))
    if not measured:
        return out
    for k in ('error','visible','inicio','oculto','pico','cola','restante'):
        out[k+'_s'] = round(mean(r[k] for r in measured), 6)
    e = [r['error'] for r in measured]
    out['mae_s'] = round(mean(map(abs,e)), 6)
    if len(e)>1:
        out.update(de_s=round(stdev(e),6), limite_inferior_s=round(mean(e)-1.96*stdev(e),6),
                   limite_superior_s=round(mean(e)+1.96*stdev(e),6))
    for k in ('hasta_despeje','hasta_pico'):
        out[k+'_mediana_s'] = round(median(r[k] for r in measured),6)
    return out

def report(rows, output):
    results = [summarize('total',rows)]
    for lo, hi in zip(BINS, BINS[1:]):
        results.append(summarize(f'[{lo},{hi})', [r for r in rows if lo<=r['referencia']<hi]))
    for fps in sorted(set(r['fps'] for r in rows), key=float):
        results.append(summarize(fps+' fps',[r for r in rows if r['fps']==fps]))
    with output.open('w', newline='') as f:
        w = csv.DictWriter(f,fieldnames=results[0],lineterminator='\n')
        w.writeheader()
        w.writerows(results)
    return results

if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    rows = list(data(BASE/'reserva214',BASE/'reserva215',['banco5','sala5','campo5']))
    results = report(rows, OUT/'desglose-215.csv')
    assert (len(rows),results[0]['con_tiempo'])==(720,356)
    print(results[0])
