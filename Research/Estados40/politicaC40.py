"""Modo de contraste. La red de fase solo veta, no altera el tiempo propuesto."""
from math import isfinite
from politicaC39 import timing


def admit(row,label,x):
    if 'net' not in x:
        return None
    n,p,m = x['net'],x['light'],x['m']
    old = row['ref'].get('38c')
    v = row.get('extra')
    if not v or not all(isfinite(f) for section in (v,n,p) for f in section.values()):
        return None
    if not (n['done']>.55 and n['stalled']<.19 and n['empty']<.15 and n['debt']<.10
            and p['exc']>.04 and p['support']>.8):
        return None
    if x.get('rest') is None:
        return None
    gap = abs(x['rest'])/max(.04,p['exc'])
    if label:
        if not gap<=.16:
            return None
        t = timing(v,old,'combinado')
        branch = 'fase y reloj 39C'
    else:
        if not (old is not None and old<20. and gap<=.10 and n['low']>=.55 and n['done']>=.82
                and n['sd']<=1. and abs(n['tt']-old)<=1.35 and v['delta']<=2.2):
            return None
        t,branch = old,'fase y reloj 38c'
    if not .25<t<p['end']-.25:
        return None
    spread = max(.35,.5*v['delta'],v['phase_std'],.5*abs(n['tt']-t),.5*n['sd'])
    return dict(at=m['tick'],t90=t,onset=m['onset'],instant=m['onset']+t,contact=m['contact'],
                radius=m['radius_px'],branch=branch,spread=spread)


def candidate(seq):
    for row,label,x in seq:
        event = admit(row,label,x)
        if event:
            return event
    return None


def config():
    from pathlib import Path
    from hashlib import sha256
    import json
    from politica40 import ROOT,policy
    file = ROOT/'politicaC.json'
    expected = (Path(__file__).parent/'congeladoC40.sha256').read_text().split()[0]
    cfg = json.loads(file.read_text())
    if sha256(file.read_bytes()).hexdigest()!=expected or policy()['hashes']!=cfg['hashes']:
        raise ValueError('Parámetros distintos de los evaluados')
    return cfg
