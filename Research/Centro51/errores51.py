"""Auditoría descriptiva de errores tras el examen. Ningún resultado toca los pesos o filtros."""
from collections import defaultdict,Counter
import json,csv
from hashlib import sha256
import numpy as np
import cv2 as cv
from banco51 import ROOT,BANK,HERE,OUT
from resumen51 import read
from combinaciones51 import clocks,common

def equivalent(pair):
    folder = BANK['examen'][0]/'clips'
    a,b = sorted(pair,key=lambda r:bool(r['T']))
    assert a['variant']=='parcial' and b['variant']=='reanuda'
    assert a['fps']==b['fps'] and a['start']==b['start'] and a['shift']==b['shift']
    def event(r):
        return r['predictions']['51']['value']
    end = event(a)['at']
    assert end==event(b)['at']
    captures = [cv.VideoCapture(str(folder/(x['key']+'.mp4')),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1]) for x in (a,b)]
    h = [sha256(),sha256()]
    i = 0
    try:
        while True:
            (ok,left),(ok2,right) = [cap.read() for cap in captures]
            if not ok or not ok2 or not np.array_equal(left,right):
                break
            if i/a['fps']<=end+1.e-7:
                h[0].update(left.tobytes())
                h[1].update(right.tobytes())
            i += 1
    finally:
        for cap in captures:
            cap.release()
    count = int((end+1.e-7)*a['fps'])+1
    assert ok and ok2 and i>=count and h[0].digest()==h[1].digest()
    return dict(hand=a['seed'],keys=[a['key'],b['key']],frames=count,identical=i,sha256=h[0].hexdigest(),
            at=end-a['start'],until=i/a['fps']-a['start'],t90=event(a)['t90'],trueT=b['T'],
            stop=b['stop'],resume=b['resume'],fps=b['fps'])

def classify(r):
    u = r['predictions']['51']
    if u['early']:
        return 'prematuro'
    if u['fp']:
        return 'sin cruce'
    if not u['value']:
        return 'abstención con cruce' if r['T'] else 'abstención sin cruce'
    if u['hit']:
        return 'acierto'
    return 'subestima' if u['value']['t90']<r['T'] else 'sobreestima'

def family(rows):
    out = {}
    for name,test in [('continuo',lambda r:r['variant']=='normal'),('pausa',lambda r:r['variant']=='reanuda'),
              ('con reflejo',lambda r:r['spec']),('sin reflejo',lambda r:not r['spec']),
              ('sitio cercano',lambda r:r['site']['optico']['relative']<.25),
              ('sitio lejano',lambda r:r['site']['optico']['relative']>=.25)]:
        sel = [r for r in rows if common(r) and test(r)]
        a = np.stack([clocks(r['clocks'][0])[[0,1,2,4]]-r['T'] for r in sel])
        failed = (abs(a)>=.5).all(1)
        out[name] = dict(n=len(a),all_wrong=int(failed.sum()),all_early=int((a<=-.5).all(1).sum()),
            all_late=int((a>=.5).all(1).sum()),mae=abs(a).mean(0).tolist(),
            hits=(abs(a)<.5).sum(0).tolist())
    return out

def main():
    rows = read('examen')
    incidents = defaultdict(list)
    for r in rows:
        if r['predictions']['51']['fp']:
            incidents[r['seed']].append(r)
    twins = [equivalent(pair) for pair in incidents.values() if len(pair)==2]
    with (OUT/'Errores.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['mano','id','grupo','guante','dedos','reflejo','giro','T90_real','T90_50','T90_51',
            'emision_desde_retirada_real','error_con_signo','clase','decision','via_original',
            'error_del_sitio_radios','deriva_radios','emision_con_prefijo_identico'])
        for r in rows:
            p = r['predictions']['51']
            if not p['value'] or p['hit']:
                continue
            s = r.get('site')
            writer.writerow([r['seed'],r['key'],r['variant'],r['glove'],r['n'],r['spec'],r['rotation'],r['T'],
                (r['prior'] or {}).get('t90'),p['value']['t90'],p['value']['at']-r['start'],
                p['value']['t90']-r['T'] if r['T'] else None,classify(r),r['why'],
                (r['prior'] or {}).get('branch'),s and s['optico']['relative'],s and s['optico']['drift'],
                any(r['seed']==q['hand'] for q in twins)])
    counts = {k:dict(Counter(classify(r) for r in rows if r['variant']==k)) for k in sorted(set(r['variant'] for r in rows))}
    report = dict(twins=twins,counts=counts,order=['previo','correccion','cruce','red espacial'],family=family(rows),
            branches=dict(Counter(r['prior']['branch'] for r in rows if r['predictions']['51']['fp'] and r['prior'])))
    (HERE/'datos'/'errores.json').write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n')
    print(twins,counts)

if __name__=='__main__':
    main()
