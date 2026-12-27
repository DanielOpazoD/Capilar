"""Separar el efecto de intervenir con destellos y sin ellos en las mismas escenas."""
import csv
import sys
from pathlib import Path
import json
import numpy as np
from sklearn.metrics import roc_auc_score
from evaluar26 import read,group_by_scene,avg
from evaluar28 import integrity,labeled,table,contrast
from evaluar_destellos28 import coherence
from recuperacion28 import NAME,CONFIG,TAGS,register
from banco28 import PAIRS

NAMES=['combined','fixed','adapted','context','transient','always','clean','guardD','strictD','doubleD']


def load(h):
    rows=labeled(h,NAME)
    pred=read(h/NAME/'pred28D.jsonl',len(rows))
    for r in rows:
        p=pred[r['key']]
        if any(p[k]!=v for k,v in r['p'].items()) or ('clean' in p)!=('combined' in p):
            raise ValueError('Admisión o referencia distinta')
        if 'clean' in p:
            if not (0<=p['flash']<=1 and min(p['always'],p['transient'])-1.e-6<=p['clean']<=max(p['always'],p['transient'])+1.e-6):
                raise ValueError('Extrapolación inesperada')
            for raw,filtered in [('guarded','guardD'),('strict','strictD'),('both','doubleD')]:
                if (raw in p)!=(filtered in p) or (filtered in p and p[filtered]!=p['clean']):
                    raise ValueError('Cambió un filtro de seguridad')
        r['p']=p
    for g in group_by_scene(rows):
        if set(g)!=set(TAGS) or any(r['control']!=t.endswith('_n') for t,r in g.items()):
            raise ValueError('Falta una intervención')
        if any(r[k]!=g['AA'][k] for r in g.values() for k in ('cfg','onset','camera','truthXY','strength',
               'shifted','skew','echo','peak','bumpA','bumpB','width','lightA','lightB','lightShape','tint','rho','amount')):
            raise ValueError('Cambió la escena')
    return rows


def report(rows):
    groups=group_by_scene(rows)
    seed,n,_=CONFIG
    weights=np.random.default_rng(seed+8).multinomial(n,np.full(n,1./n),10000)
    def section(part):
        selected=group_by_scene(part)
        active=[r['p'] for r in part if not r['control'] and 'clean' in r['p']]
        return dict(total=table(part,NAMES),meanFlash=avg([p['flash'] for p in active]),
                    meanDelta=avg([abs(p['clean']-p['transient']) for p in active]),
                    change={k:contrast(selected,k,weights,'clean') for k in
                            ['transient','always','context','adapted','combined']})
    sig=[r for r in rows if not r['control'] and 'flash' in r['p']]
    result=dict(total=section(rows),coherence=coherence(groups),
                aucFlash=round(float(roc_auc_score([r['variant'] in PAIRS for r in sig],[r['p']['flash'] for r in sig])),5),
                withFlash=section([r for r in rows if r['variant'] in PAIRS]),
                withoutFlash=section([r for r in rows if r['variant'] in ('continuo','limpio')]),
                variant={k:table([g[k] for g in groups],NAMES) for k in TAGS},
                shifted={str(flag):table([r for r in rows if r['shifted']==flag],NAMES) for flag in [True,False]})
    return result


def export(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['escena','id','variante','camara','sensor_modificado','guante','vecino','control','T90_s',
                    'pico_yema_s','pico_falange_s','coincidencia28','coincidencia28C','indice_destello',
                    'pesoS_28C','peso27','27_s','mezcla_fija_s','28_s','28B_s','28C_s','corregir_siempre_s',
                    '28D_s','veto_s','estricto_s','doble_s','sha256'])
        for r in rows:
            t,c=r['variant'],r['cfg']
            w.writerow([r['group']+1,r['key'],t,r['camera'],int(r['shifted']),int(c['glove']),int(c['neighbor']),
                        int(r['control']),None if r['control'] else c['t90'],r.get('bump'+t[0]),r.get('bump'+t[1]),
                        *[r['p'].get(k) for k in ['shared','sharedC','flash','shaftC','baseWeight']+NAMES],r['hash']])


def evaluate(h,z,out):
    register()
    integrity(h,z)
    rows=load(h)
    summary=report(rows)
    export(out/'Correccion.csv',rows)
    (out/'Correccion.json').write_text(json.dumps(summary,indent=2,allow_nan=False,ensure_ascii=False)+'\n')
    for name in ('total','withFlash','withoutFlash'):
        block=summary[name]
        print(name,block['change']['transient'],block['meanFlash'])
        print([(k,p['read'],p['hits'],p['mae'],p['fp']) for k,p in block['total'].items()],flush=True)


if __name__=='__main__':
    evaluate(*map(Path,sys.argv[1:4]))
