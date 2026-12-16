"""Uniones exclusivas de laboratorio. El motor nunca importa este módulo."""
import json
import numpy as np
from series33 import ROOT,source,HIST
from inferir33 import read
from red33 import ARMS

DEV=('elige','desarrollo','elige30','seleccion31')
EXAM=('examen','reto')
REPLAY=('mezcla31','final31','camara31','habitual31','negativos31')


def records(bank):
    records=list(map(json.loads,(source(bank)/'truth.jsonl').read_text().splitlines()))
    rows={r['key']:r for r in records}
    if len(rows)!=len(records):
        raise ValueError('Claves duplicadas')
    return rows


def label(r):
    return (r['T'] if 'T' in r else None if r['control'] else r['cfg']['t90']) or 0.


def read_bank(bank,baseline_only=False):
    rows=records(bank)
    with np.load(ROOT/'series'/(bank+'.npz')) as f:
        keys,reasons,info,hashes=(f[k] for k in ('keys','reasons','info','hashes'))
    if set(rows)!=set(keys) or len(keys)!=len(rows):
        raise ValueError('Faltan archivos')
    for k,h in zip(keys,hashes,strict=True):
        r=rows[k]
        if r.get('sha256',r.get('hash'))!=h:
            raise ValueError('Video cambiado')
    ok=reasons==''
    keys_ok=keys[ok]
    with np.load(ROOT/'series'/(bank+'-base.npz')) as f:
        base=dict(f)
    if not np.array_equal(base['keys'],keys_ok):
        raise ValueError('Desalineación del lector inicial')
    if not baseline_only:
        preds,seeds=read(bank,keys_ok)
    out=[]
    j=0
    for k,why in zip(keys,reasons,strict=True):
        r=rows[k]
        original=r.get('original')
        hist=bank in HIST
        data=dict(key=str(k),bank=bank,group=r.get('seed',r.get('group')),kind=r.get('kind',r.get('variant')),
                  T=label(r),glove=r['cfg']['glove'] if hist else r['glove'],rep=bool(original or r.get('replica')),
                  original=original,w=r.get('width'),neighbor=r.get('neighbor',False),n=r.get('n'),reason=str(why),
                  start=r.get('start',r.get('onset')),sha256=r.get('sha256',r.get('hash')),keep=False,rescue=False)
        if not why:
            data.update(prior=float(base['prior'][j]),keep=bool(base['keep'][j]),score=float(base['score'][j]),
                        info=info[j],onset=float(info[j,0]))
            if not baseline_only:
                data.update(pred=preds[j],seeds=seeds[j])
            j+=1
        out.append(data)
    return out


def arrays(rows):
    if any(r['reason'] for r in rows):
        raise ValueError('No hay señal anatómica')
    return tuple(np.asarray([r[k] for r in rows]) for k in ('prior','keep','score','info','pred','T'))


def finite(x):
    return None if not len(x) else float(np.mean(x))


def quantile(x,p=.95):
    return None if not len(x) else float(np.quantile(x,p))


def metrics(y,t):
    y,t=map(lambda a:np.asarray(a,dtype=float),(y,t))
    pos=t>0
    m=np.isfinite(y)&pos
    e=y[m]-t[m]
    good=abs(e)<.50
    return dict(n=int(pos.sum()),read=int(m.sum()),hits=int(good.sum()),
                coverage=float(m.sum()/pos.sum()) if pos.any() else None,
                yieldAll=float(good.sum()/pos.sum()) if pos.any() else None,accuracy=finite(good),
                mae=finite(abs(e)),median=quantile(abs(e),.50),p95=quantile(abs(e)),bias=finite(e),
                over1=int((abs(e)>=1.).sum()),controls=int(sum(~pos)),fp=int(np.isfinite(y[~pos]).sum()))


def report(rows,method):
    return metrics([r.get(method) for r in rows],[r['T'] for r in rows])


def save(path,d):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False)+'\n')


def confirm(rows,added):
    from reposo33 import rest
    answer=np.zeros(len(rows),bool)
    for j in np.flatnonzero(added):
        bank,k=rows[j]['bank'],rows[j]['key']
        if bank in HIST:
            # El histórico no tiene el testigo de contacto guardado.
            continue
        with np.load(ROOT/'trazas'/bank/(k+'.npz')) as f:
            answer[j]=rest(source(bank)/'clips'/(k+'.mp4'),f)
    return answer
