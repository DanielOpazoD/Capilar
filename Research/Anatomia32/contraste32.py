"""Análisis de señuelos, cambios de duración y comprobación de integridad."""
import csv
import json
from pathlib import Path
import sys
from collections import defaultdict

import numpy as np
from scipy.stats import beta


def read(out,name):
    with (out/(name+'.csv')).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def contrast(out):
    rows = read(out,'factorial')+read(out,'solo_vecino')
    null = [r for r in rows if r['kind']=='senuelo']
    assert len(null)==len({v['seed'] for v in null})==2000
    new = sum(bool(r['final32']) and not r['base'] for r in null)
    cases = [r for r in null if r['final32']]
    report = dict(solo=dict(n=len(null),antes=sum(bool(r['base']) for r in null),despues=len(cases),
                 nuevas=new,limite95=float(beta.ppf(.95,new+1,len(null)-new)),
                 intervalo95=beta.ppf([.025,.975],[len(cases),len(cases)+1],
                                      [len(null)-len(cases)+1,len(null)-len(cases)]).tolist(),
                 fallos=[{k:r[k] for k in ('key','seed','glove','n','direction','target','base','final32',
                                            'decoy','final32_t90_neighbor','new_wrong','net_wrong')} for r in cases]))
    g = defaultdict(dict)
    for r in rows:
        g[r['seed']][r['kind']] = r
    transfer = defaultdict(list)
    for r in read(out,'transferencia'):
        transfer[r['seed']].append(r)
    assert len(transfer)==120
    for k in ['base','verificada','final32']:
        paired = [(a['senal'],a['ambos']) for a in g.values() if 'ambos' in a and a['senal'][k] and a['ambos'][k]]
        both = [r for r in rows if r['kind']=='ambos' and r[k]]
        shift = np.array([float(b[k])-float(a[k]) for a,b in paired])
        same = []
        diff = []
        for a,b,c in transfer.values():
            assert a['T']==b['T'] and a['target']==c['target'] and a['target']!=b['target']
            if a[k] and b[k]:
                same.append(abs(float(a[k])-float(b[k])))
            if a[k] and c[k]:
                diff.append((float(c[k])-float(a[k]))*np.sign(float(c['T'])-float(a['T'])))
        report[k] = dict(ambos=len(both),cerca_vecino=sum(abs(float(r[k])-float(r['decoy']))<
            abs(float(r[k])-float(r['T'])) for r in both),vecino_en_recorrido=sum(r[k+'_t90_neighbor']=='True' for r in both),
            pares_con_y_sin=len(shift),cambio_mediano=float(np.median(abs(shift))),
            cambio_grande=int(sum(abs(shift)>=.5)),dedos=len(same),dedos_mediana=float(np.median(same)),
            duraciones=len(diff),orden_correcto=int(sum(np.array(diff)>0)),cambio_duracion=float(np.median(diff)))
    print(json.dumps(report,indent=2))
    (out/'Contraste.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    contrast(Path(sys.argv[1]))
