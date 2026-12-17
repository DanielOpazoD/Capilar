"""Separar observabilidad, abstención, marca inicial y selección entre candidatos."""
from collections import Counter
from pathlib import Path
import json
import numpy as np
from banco59 import HERE,ROOT,EXAMS,pool_init,save
from examen59 import results,sealed
from lectura59 import SELECTED,tag
from banco59b import ROOT as SECOND,EXAMS as B
from candidato59 import decide
from muestras58 import extract
from banco45 import load_track
from lateral59 import FOLDER
from espacial59 import data

def blocks():
    h = sealed()
    for k in EXAMS:
        yield results(k,h)
    h = tag()
    for k in B:
        d = json.loads((SECOND/f'resultados-{k}.json').read_text())
        assert d['seal']==h
        yield d['rows']

def main():
    pool_init()
    missing = Counter()
    for row in data():
        z = load_track(FOLDER/(row['key']+'.npz'))
        if not z:
            missing['sin_registro'] += 1
        elif not extract(z,None):
            missing['sin_plazo' if max(z['at'])<z['m']['onset']+9.8-1.e-7 else 'sin_muestras'] += 1
        else:
            missing['uso'] += 1
    tally,why,neg = Counter(),Counter(),Counter()
    time = []
    opportunity = []
    for seq in blocks():
        for r in seq:
            p = r['predictions'][SELECTED]
            m = r['reader']
            v,l,x,w = (r.get(k) for k in ('obs56','obs57','x','w'))
            e,d = decide(m,v,l,x,w,SELECTED)
            assert e==p['value']
            if p['fp']:
                neg[('antes' if p['early'] else 'sin')+'_'+r['variant']] += 1
            if not r['T']:
                continue
            if p['early']:
                tally['antes']+=1
            elif p['ok']:
                tally['acierto' if p['hit'] else 'error']+=1
                original = e['t90']-r['T']
                delta = e['onset']-r['start']
                time.append([original,delta,original+delta])
            else:
                why[d['why']] += 1
                if not m['m']:
                    tally['sin_mapa']+=1
                elif not w or not w.get('cal'):
                    tally['sin_estimacion_alineada']+=1
                else:
                    tally['con_estimacion_sin_permiso']+=1
                    times = [w['t'],w['post'][0],x['campo']['time'],x['media']['time'],
                             l['clean']['time'],l['raw']['time'],v['memoria']['time'],v['testigo']['time']]
                    seen = r['start']+r['T']<=w['at']+1.e-7
                    if seen:
                        opportunity.append(np.abs(np.array(times)-r['T']))
    b = np.stack(time)
    a = np.stack(opportunity)
    summary = dict(lateral=missing,flujo=tally,causas=why,falsos=neg,
        inicio=dict(n=len(b),mae=np.abs(b).mean(0).tolist(),hits=(np.abs(b)<.5).sum(0).tolist(),
                  p90=np.percentile(np.abs(b),90,axis=0).tolist()),
        abstencion=dict(n=len(a),candidatos=(a<.5).sum(0).tolist(),alguno=int((a<.5).any(1).sum())))
    save(HERE/'datos/Causas.json',summary)
    print(summary)

if __name__=='__main__':
    main()
