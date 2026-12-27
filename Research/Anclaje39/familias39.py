"""Selección de política solo en desarrollo. La etiqueta se une después de estimar."""
from collections import defaultdict
import json
from banco39 import ROOT
from observar39 import examples,save
from historico39 import data
from politica39 import histories,first


def develop(mode='all',partial=False):
    tracks,extra,info = [],[],[]
    for bank in ('ajuste','riesgo','anterior'):
        it = data() if bank=='anterior' else examples(bank)
        if bank=='anterior' and mode=='base':
            continue
        for r,history in it:
            file = ROOT/bank/'pares'/(r['key']+'.json')
            if not file.is_file() and not partial:
                raise FileNotFoundError(file)
            extra.append(json.loads(file.read_text()) if file.exists() else [])
            info.append(dict(r,bank=bank))
            tracks.append(history)
    return [(r,views) for r,views in zip(info,histories(tracks,extra),strict=True)]


def profile(z,p,regular=False):
    totals = defaultdict(list)
    alarms = []
    for r,vs in z:
        event = first((v for v in vs if not regular or v['tick']%2==1),p)
        if event is None:
            continue
        t = r['T']
        if not t or event['at']<r['start']+t-1.e-7:
            alarms.append(dict(bank=r['bank'],group=r['seed'],kind=r['kind'],at=event['at']))
            continue
        if r['kind']!='positivo':
            continue
        error = event['t90']-t
        key = 'short' if t<=8. else 'middle' if t<=10. else 'long'
        totals[key].append(error)
        if key=='long' and r['bank']=='ajuste':
            for k,v in [('t90',t),('t99',r['rest'])]:
                for gap in (1.,3.,4.5):
                    end = r['start']+v+gap
                    if event['at']<=end<40.:
                        totals[k].append(error)
    def summary(e):
        return dict(n=len(e),hits=sum(abs(u)<.50 for u in e),
                    mae=sum(map(abs,e))/len(e) if e else None,
                    bias=sum(e)/len(e) if e else None)
    return dict(alarms=alarms,**{k:summary(totals[k]) for k in ('t90','t99','middle','short','long')})
