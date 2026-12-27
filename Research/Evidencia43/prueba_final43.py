"""Puntuar la última cohorte una sola vez. Se conservan las tres etapas por separado."""
from hashlib import sha256
from pathlib import Path
import json
import os
from concurrent.futures import ProcessPoolExecutor
from banco43 import save
from examen43 import check,score
from confirmacion43 import load,DEST
from adaptativo43 import adaptive,config,inspect_adaptive
from verificar_video43 import twins,recheck
from comprobar40 import replay
from resumen43 import metrics


def measure(r,seq,cfg):
    # Usar el mismo formato de resultados que los otros lectores.
    v = list(adaptive(seq,cfg))
    e = v[-1]['event']
    end = r['start']+r['T'] if r['T'] else None
    ok = bool(e and end and e['at']>=end-1.e-7)
    error = abs(e['t90']-r['T']) if ok else None
    return dict(value=e,ok=ok,fp=bool(e and not ok),early=bool(e and end and not ok),
                error=error,hit=ok and error<.5,late=e['at']-end if ok else None,
                wrong_state=any(z['state']==1 and (not end or z['at']<end-1.e-7) for z in v),
                state=v[-1]['state'],reason=v[-1]['reason'],
                trace=[[z['at'],z['state'],z['reason'],bool(z['event'])] for z in v])


def repeat(job):
    mode,row,root = job
    if mode=='43A':
        return dict(replay(row,inspect_adaptive,root),mode=mode)
    return recheck(job)


def run():
    check()
    here = Path(__file__).resolve().parent
    for file in ('replica43.sha256','final43.sha256'):
        for line in (here/file).read_text().splitlines():
            digest,name = line.split()
            assert sha256((here/name).read_bytes()).hexdigest()==digest,name
    cfg = config()
    rows = []
    by = {}
    for r,seq in load():
        preds = {k:score(r,seq,k,cfg) for k in ('41C','43','43+')}
        preds['43A'] = measure(r,seq,cfg)
        row = dict(r,bank='examen',multi=r['n']>1,predictions=preds)
        by.setdefault(r['seed'],{})[r['group']] = row
        rows.append(row)
    assert len(rows)==300 and len(by)==90 and sum(bool(r['T']) for r in rows)==165
    save(DEST/'cierres.json',rows)
    for k in ('41C','43','43+','43A'):
        print(k,metrics(rows,k),flush=True)
    todo = [(k,dict(key=r['key'],bank=r['bank'],value=r['predictions'][k]['value']),DEST)
            for r in rows for k in ('41C','43A') if r['predictions'][k]['value']]
    pairs = [(g[k],g['parcial'],DEST) for g in by.values() for k in ('normal','retoma') if k in g]
    with ProcessPoolExecutor(int(os.getenv('NCPU','10'))) as pool:
        matched = list(pool.map(twins,pairs))
        for a,b,_ in pairs:
            at = a['start']+a['stop']+(a['delay'] if a['group']=='retoma' else 0.)
            for k in ('43+','43A'):
                x,y = [[v for v in r['predictions'][k]['trace'] if v[0]<=at+1.e-7] for r in (a,b)]
                assert x==y
        assert all(z['same'] for z in matched)
        save(DEST/'pares.json',matched)
        clips = []
        for i,z in enumerate(pool.map(repeat,todo),1):
            clips.append(z)
            if i%10==0:
                print(i,len(todo),flush=True)
        save(DEST/'relectura.json',clips)
        assert all(z['matches'] and z['shortened'] and z['tail'] for z in clips)
        print('Verificadas',len(clips),flush=True)


if __name__=='__main__':
    run()
