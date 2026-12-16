"""Resumir la trayectoria verificada contra el simulador, sin alterar ninguna lectura."""
import csv
import json
import numpy as np
from datos34 import ROOT,save


def audit():
    truth=json.loads((ROOT/'sitios.json').read_text())
    with (ROOT/'principal.csv').open(encoding='utf-8-sig') as f:
        rows=[r for r in csv.DictReader(f) if r['rep']=='False' and float(r['T'])>0.]
    results={'prefijos':truth['identical']}
    for k in ['base','senal','contorno','total']:
        a=[truth['points'][r['key']] for r in rows if r[k]]
        if not a:
            results[k]={'n':0}
            continue
        assert all(a)
        frames=sum(r['frames'] for r in a)
        results[k]=dict(n=len(a),center=sum(r['center'] for r in a),neighbor=sum(r['neighbor'] for r in a),
                        both95=sum(r['support']>=.95 for r in a),minSupport=min(r['support'] for r in a),
                        first50=sum(r['first']>=.5 for r in a),last50=sum(r['last']>=.5 for r in a),
                        always50=sum(r['low']>=.5 for r in a),frames=frames,
                        frames50=sum(r['inside'] for r in a))
    return results


if __name__=='__main__':
    d=audit()
    save(ROOT/'sitio.json',d)
    print(d['total'])
