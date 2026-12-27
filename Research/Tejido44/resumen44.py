"""Resumen reproducible, con denominadores independientes para cierres, exactitud y cobertura."""
from collections import Counter
import csv
import json
from pathlib import Path
import numpy as np
from banco44 import ROOT,save
from examen44 import check,MODES
from resumen43 import metrics,compare
from politica44 import config
from fija44 import BASE

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2]/'outputs'/'Capilar-44'
LIMITS = (1.,3.,4.5,10.)


def get(name,base=ROOT):
    return json.loads((base/(name+'.json')).read_text())


def groups(rows):
    return dict(total=rows,breves=[r for r in rows if r['bank'].startswith('breves')],
        mixto=[r for r in rows if r['bank'].startswith('mixto')],
        normal=[r for r in rows if r['group']=='normal'],
        parcial=[r for r in rows if r['group']=='parcial'],control=[r for r in rows if r['group']=='control'],
        retoma=[r for r in rows if r['group']=='retoma'],supera=[r for r in rows if r['group']=='supera'],
        guante=[r for r in rows if r['glove']],piel=[r for r in rows if not r['glove']],
        dos=[r for r in rows if r['n']==2],tres=[r for r in rows if r['n']==3],
        uno=[r for r in rows if r['T'] and r['T']<2.],dos_s=[r for r in rows if r['T'] and 2<=r['T']<3.],
        tres_s=[r for r in rows if r['T'] and 3<=r['T']<=4.],
        rapidos=[r for r in rows if r['T'] and r['T']<=4.],
        medio=[r for r in rows if r['T'] and 4<r['T']<=10.],
        lentos=[r for r in rows if r['T'] and r['T']>10.],
        larga=[r for r in rows if r['T'] and r['T']>18.])


def report(rows,m):
    v = metrics(rows,m)
    ok = [(r,r['predictions'][m]) for r in rows if r['predictions'][m]['ok']]
    q = [p for _,p in ok if p['value']['branch']=='rápido']
    v.update(negative_fp=v['fp']-v['early'],abstain=v['n']-v['accepted']-v['fp'],
          coverage=v['accepted']/v['positive'] if v['positive'] else None,
          effective=v['hits']/v['positive'] if v['positive'] else None,
          rate=v['hits']/v['accepted'] if v['accepted'] else None,
          clock=len(q),clock_hits=sum(z['hit'] for z in q),
          clock_mae=float(np.mean([p['error'] for p in q])) if q else None,
          clock_fp=sum(p['fp'] and p['value']['branch']=='rápido' for p in (r['predictions'][m] for r in rows)),
          constant_accepted=sum(abs(r['T']-2.5)<.5 for r,p in ok),
          constant_complete=sum(bool(r['T']) and abs(r['T']-2.5)<.5 for r in rows),
          limits={str(w):[sum(p['late']<=w+1.e-7 for _,p in ok),
                    sum(p['late']<=w+1.e-7 and p['hit'] for _,p in ok)] for w in LIMITS})
    return v


def summarize(rows,modes,contrasts):
    subs = {k:v for k,v in groups(rows).items() if v}
    return dict(hands=len({r['seed'] for r in rows}),clips=len(rows),
       metrics={k:{m:report(a,m) for m in modes} for k,a in subs.items()},
       paired={k:{a+'_'+b:compare(subs[k],a,b) for a,b in contrasts}
               for k in ('total','breves','mixto','lentos') if k in subs},
       errors=[dict(seed=r['seed'],kind=r['group'],level=r['level'],T=r['T'],bank=r['bank'],
                    at=p['value']['at'],clock=p['value']['t90'],branch=p['value']['branch'],
                    previous=[m for m in ('41C','43') if r['predictions'][m]['fp']])
                    for r in rows if (p:=r['predictions']['44'])['fp']],
       reasons=dict(Counter(r['predictions']['44']['reason'] for r in rows if
                r['T'] and not r['predictions']['44']['value'])),
       anchor=sum(r['anchor'] for r in rows),window=sum(r['clock'] for r in rows))


def all_rows():
    return get('cierres'),get('replica'),get('tercero',BASE)


def results():
    check()
    a,b,c = all_rows()
    d = get("seguridad")
    assert len({r["seed"] for r in a+b+c+d})==1020
    assert len({r["key"] for r in a+b+c+d})==3180
    assert len(set(r['seed'] for r in a+b+c))==900
    assert len(set(r['key'] for r in a+b+c))==2820
    comparisons = [('41C','44'),('43','44'),('sin_rapido','44')]
    brief = [r for r in a+b+c if r['bank'].startswith('breves')]
    report = dict(main=summarize(a+b,MODES,comparisons),first=summarize(a,MODES,comparisons[:2]),
                  second=summarize(b,MODES,comparisons[:2]),
                  third=summarize(c,('41C','43','44','44C'),[('41C','44'),('43','44'),('44','44C')]),
                  brief=summarize(brief,MODES,comparisons),
                  all=summarize(a+b+c+d,MODES,comparisons),rapid=summarize(brief+d,MODES,comparisons),
                  fourth=summarize(d,('41C','43','44','44C','44S'),[('41C','44S'),('43','44S'),('44C','44S')]),
                  identityS=dict(issued=sum('identidadS' in r for r in d),
                         correct=sum(r['identidadS']['correct'] for r in d if 'identidadS' in r)),
                  final_audit=get('comprobacionS'),fourth_checks=[get('original4'),get('fija4')],centers4=get('centros4'),
                  spatial=get('espacial'),identity2=get('identidad2'),stress=get('reto'),
                  audit=[get('comprobacion'),get('comprobacion2'),get('comprobacion44',BASE),
                         get('comprobacionC',BASE)],fixed=get('resultados',BASE),
                  training=get('formacion'),development=get('desarrollo'),calibration=config()['calibration'],
                  fixed_calibration=get('politica',BASE)['calibration'])
    save(ROOT/'Resultados44.json',report)
    return report


def export(rows):
    OUT.mkdir(exist_ok=True,parents=True)
    with (OUT/'Mediciones44.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f)
        w.writerow(['serie','mano','id','situación','guante','dedos','motor','retirada_real_s','T90_real_s',
              'resultado','T90_estimado_s','error_absoluto_s','error_menor_0.5','retirada_detectada_s',
              'confirmación_en_video_s','espera_desde_T90_real_s','semiancho_descriptivo_s','vía','motivo',
              'estado_terminado_incorrecto'])
        for r in rows:
            for m,x in r['predictions'].items():
                e = x['value'] or {}
                state = ('válido' if x['ok'] else 'prematuro' if x['early'] else
                         'falso positivo' if x['fp'] else 'sin cifra')
                w.writerow([r['bank'],r['seed'],r['key'],r['group'],int(r['glove']),r['n'],m,r['start'],
                     r['T'],state,e.get('t90'),x['error'],int(x['hit']) if x['ok'] else None,e.get('onset'),
                     e.get('at'),x['late'],e.get('interval'),e.get('branch'),x['reason'],int(x['wrong_state'])])


if __name__=='__main__':
    d = results()
    export(sum(all_rows(),[])+get('seguridad'))
    for trial in ('main','first','second','brief','third','fourth','rapid','all'):
        print(trial,[(m,p['accepted'],p['hits'],p['fp'],round(p['mae'] or 0.,3))
                      for m,p in d[trial]['metrics']['total'].items()])
