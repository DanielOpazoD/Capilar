"""Dos segundos de confirmación adicional para las cifras nuevas, sin mirar al futuro."""
import json
from pathlib import Path
from hashlib import sha256
from politica41 import ROOT,config as original,aligned,visit,UNKNOWN,ACTIVE,STALLED,EMPTY


def timeline(seq,cfg):
    prev = pending = None
    for x in seq:
        out = visit(x,prev,cfg)
        e = out['event']
        if cfg['mode']=='41S':
            if out['state'] in (STALLED,ACTIVE,EMPTY) or not out['observed']:
                pending = None
            if pending and not aligned(pending[0],x):
                pending = None
            if pending and not x['baseline'] and out['at']-pending[1]['at']>=2.:
                again = visit(x,prev,dict(cfg,rule='continua'))
                other = again['event']
                if (other and x['color']['done']>=.90 and x['color']['low']>=.80 and
                        abs(other['instant']-pending[1]['instant'])<=1.):
                    out = again
                    out['reason'] = other['branch'] = 'color confirmado dos veces'
                    other['proposed_at'] = pending[1]['at']
                    yield out
                    return
            if e and not x['baseline']:
                if not pending:
                    pending = (x,e)
                out = dict(out,event=None,state=UNKNOWN,reason='falta confirmar el mismo cruce')
        yield out
        if out['event']:
            return
        if 'net' in x:
            prev = x


def config(mode='41S'):
    path = ROOT/'salvaguarda.json'
    expected = (Path(__file__).parent/'salvaguarda41.sha256').read_text().split()[0]
    if sha256(path.read_bytes()).hexdigest()!=expected:
        raise ValueError('Ha cambiado la salvaguarda')
    return dict(original(),**json.loads(path.read_text())[mode])


if __name__=='__main__':
    from registros41 import bank,CAL
    from incertidumbre41 import quantile_by_hand
    from observar39 import save
    base = original()
    data = [row for name in CAL for row in bank(name)]
    assert len(data)==368
    settings = {}
    for mode in ('41S','41C'):
        extra = dict(mode=mode,rule=base['rule'] if mode=='41S' else 'confirmar')
        scores = []
        false = 0
        for s,seq,*_ in data:
            e = list(timeline(seq,base | extra))[-1]['event']
            if not e:
                continue
            if not s['T'] or e['at']<s['start']+s['T']-1.e-7:
                false += 1
                continue
            scores.append((s['seed'],abs(e['t90']-s['T'])/e['spread']))
        settings[mode] = dict(extra,temporal=quantile_by_hand(scores),
                calibration=dict(n=len(data),false=false,stops=len(scores)+false))
    print(settings)
    save(ROOT/'salvaguarda.json',settings)
