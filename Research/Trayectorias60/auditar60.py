"""Auditoría posterior por archivo único, inicio de retirada, circunstancia y reloj."""
from collections import Counter
from pathlib import Path
import csv,json
import numpy as np
from banco60 import HERE,OUT,save
from candidato60 import LABELS,ARMS
from elegido60 import SELECTED,tag
from informe60 import main,replica,sealed,read,summary,overview,changes

def errors(a):
    return dict(n=len(a),aciertos=int((a<.5).sum()),media=float(a.mean()),mediana=float(np.median(a)),
                p90=float(np.quantile(a,.9)))

def audit(group,arm):
    p = [r['predictions'][arm] for r in group]
    values = [(r,d['value']) for r,d in zip(group,p) if d['ok']]
    delta = np.array([[e['onset']-r['start'],e['t90']-r['T'],e['instant']-r['start']-r['T']] for r,e in values])
    flow = Counter()
    for r,d in zip(group,p):
        if not r['T']:
            continue
        if d['ok']:
            item = 'acierto' if d['hit'] else 'fuera_de_tolerancia'
        elif d['early']:
            item = 'prematura'
        elif r.get('pack'):
            item = 'sin_permiso'
        elif not r['reader'].get('m'):
            item = 'sin_mapa'
        elif not (r.get('w') or {}).get('cal'):
            item = 'sin_relojes_alineados'
        else:
            item = 'veto_o_espera'
        flow[item] += 1
    seen = [r for r in group if r.get('pack') and r['predictions']['59']['ok']]
    v = [r['pack']['local'] for r in seen]
    clocks,w,risk,hit = (np.array([u[k] for u in v]) for k in ['c','weights','risk','hit'])
    truth = np.array([r['T'] for r in seen])
    err = abs(clocks-truth[:,None])
    idx = np.argmax(w,1)
    chosen = np.array([u['age'] for u in v])
    detail = {k:dict(**errors(err[:,j]),peso=float(w[:,j].mean()),predomina=int((idx==j).sum()),
                    estimado=float(hit[:,j].mean()),frecuencia=float((err[:,j]<.5).mean())) for j,k in enumerate(LABELS)}
    hard = err[np.arange(len(idx)),idx]
    risk_groups = {}
    for lo,hi in [(0.,.4),(.4,.6),(.6,.8),(.8,1.01)]:
        subset = (hit[:,0]>=lo)&(hit[:,0]<hi)
        if subset.any():
            risk_groups[str(lo)] = dict(n=int(subset.sum()),score=float(hit[subset,0].mean()),
                observado=float((err[subset,0]<.5).mean()),acierto_mezcla=float((abs(chosen-truth)[subset]<.5).mean()))
    neg = [r for r in group if not r['T']]
    almost = [r for r in neg if r['bank'] in ('desafio','final') and r['variant']=='parcial'
             and .10<r['level']<=.120001]
    def false(rows):
        return dict(n=len(rows),anterior=sum(r['predictions']['59']['fp'] for r in rows),
                    actual=sum(r['predictions'][arm]['fp'] for r in rows))
    return dict(terminal=flow,tiempos={k:errors(abs(delta[:,j])) for j,k in enumerate(('retirada','duracion','instante'))},
               controles=false(neg),detenciones_88_90=false(almost),sin_registro_adicional=sum(not r.get('pack') for r in group),
               visibilidad=sum(bool(r.get('pack')) for r in group),recalculadas=sum(r.get('replay57',False) for r in group),
               falsos_por_tipo=Counter(r['variant'] for r,d in zip(group,p) if d['fp']),
               cruce_ya_ocurrido=dict(relojes=detail,mezcla=errors(abs(chosen-truth)),mayor_peso=errors(hard),
                    media_simple=errors(abs(clocks.mean(1)-truth)),oraculo=errors(err.min(1)),riesgo=risk_groups))

def main_report():
    a,b=[sum(read(bank,h).values(),[]) for bank,h in ((main,sealed()),(replica,tag()))]
    group = a+b
    unique = list({r['sha256']:r for r in group}.values())
    assert len(unique)==4316
    arms = tuple(dict.fromkeys(('59',SELECTED)))
    out = dict(sello=tag(),eleccion=SELECTED,unicos=summary(unique,arms,SELECTED),total=audit(group,SELECTED),
               examen=audit(a,SELECTED),replica=audit(b,SELECTED))
    save(HERE/'datos/Auditoria.json',out)
    with (OUT/'Relojes.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f)
        w.writerow(['muestra','mano','video','T90_simulado_s','cruce_al_corte','toma_admitida_59','toma_admitida_60',
                    'ventana_s','reloj','estimacion_interna_s','peso','riesgo_estimado_s','puntaje_acierto',
                    'apoyo_zonas','solo_investigacion'])
        for r in group:
            if not r.get('pack'):
                continue
            p = r['pack']
            v = p['local']
            for j,k in enumerate(LABELS):
                w.writerow(['examen' if r['seed']<1619001 else 'replica',r['seed'],r['key'],r['T'],
                    int(bool(r['T'] and r['T']+r['start']<=p['at']+1.e-7)),
                    int(bool(r['predictions']['59']['value'])),int(bool(r['predictions'][SELECTED]['value'])),
                    p['at']-p['onset'],k,v['c'][j],v['weights'][j],v['risk'][j],v['hit'][j],v['stability'][0],1])
    print(out['total']['terminal'],out['total']['controles'],out['total']['detenciones_88_90'])

if __name__=='__main__':
    main_report()
