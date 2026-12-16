"""Auditoría de primer cierre, clasificación de estado e identidad de prefijos en cada par."""
import csv
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import numpy as np
from banco42 import ROOT,path,records,curve
from comprobar40 import frame_scan
from salvaguarda41 import config,timeline as earlier
from observar39 import save
from politica41 import DONE,STALLED,UNKNOWN

ARMS = ('41C','42')


def assess(r,seq,reader,cfg):
    history = list(reader(seq,cfg))
    v = history[-1]['event']
    true = r['T']
    start = r['start']
    stop = start+true if true is not None else None
    bad = bool(v and (stop is None or v['at']<stop-1.e-7))
    valid = bool(v and not bad)
    err = abs(v['t90']-true) if valid else None
    wrong = any(z['state']==DONE and (stop is None or z['at']<stop-1.e-7) for z in history)
    held = any(z['state']==STALLED and r['type'] in ('retoma','parcial')
               and start+r['pause']+2.<=z['at']<=start+r['resume'] for z in history)
    out = dict(issued=bool(v),false=bad,valid=valid,err=err,hit=bool(valid and err<.50),
               severe=bool(valid and err>=1.),time=v['t90'] if v else None,at=v['at'] if v else None,
               wait=v['at']-stop if valid else None,wrong_state=wrong,held=held,
               blocked=sum(bool(z.get('blocked')) for z in history))
    return out,history


def summarize(rows,k,margin=None):
    all_obs = [r[k] for r in rows]
    valid = [v for v in all_obs if v['valid'] and (margin is None or v['wait']<=margin+1.e-7)]
    return dict(files=len(rows),positive=sum(r['T'] is not None for r in rows),
                valid=len(valid),hits=sum(z['hit'] for z in valid),severe=sum(z['severe'] for z in valid),
                mae=float(np.mean([z['err'] for z in valid])) if valid else None,
                false=sum(z['false'] for z in all_obs),
                early=sum(r[k]['false'] and r['T'] is not None for r in rows),
                false_hands=len({r['hand'] for r in rows if r[k]['false']}),
                state_fp=sum(z['wrong_state'] for z in all_obs),held=sum(z['held'] for z in all_obs),
                blocked=sum(z['blocked']>0 for z in all_obs))


def compare(rows,arms=ARMS):
    out = {}
    for group in ('all','parcial','retoma','supera','normal','control','hasta10','mas10'):
        sub = [r for r in rows if (group=='all' or r['kind']==group or
               (r['kind']=='normal' and (group=='hasta10' and r['T']<=10 or group=='mas10' and r['T']>10)))]
        a = {k:summarize(sub,k) for k in arms}
        both = [r for r in sub if all(r[k]['valid'] for k in ARMS)]
        a['common'] = {k:summarize(both,k) for k in ARMS}
        a['lost'] = sum(r['41C']['valid'] and not r['42']['valid'] for r in sub)
        a['lost_hits'] = sum(r['41C']['hit'] and not r['42']['valid'] for r in sub)
        a['delayed'] = sum(r['42']['at']>r['41C']['at'] for r in both)
        a['windows'] = {str(dt):{k:summarize([r for r in sub if r['T']],k,dt) for k in arms}
                        for dt in (1,3,4.5)}
        out[group] = a
    return out



def strata(rows,pairs,arms):
    out = {}
    for key in ['floor','delay']:
        for value in sorted(set(round(p[key],2) for p in pairs)):
            hands = {p['hand'] for p in pairs if round(p[key],2)==value}
            out[f'{key}_{value}'] = {k:dict(
                before=sum(p[k]['issued'] for p in pairs if p['hand'] in hands),
                n=len(hands),over=sum(r[k]['valid'] for r in rows if r['kind']=='supera' and r['hand'] in hands),
                resumed=sum(r[k]['valid'] for r in rows if r['kind']=='retoma' and r['hand'] in hands))
                for k in arms}
    return out


def differences(rows):
    rng = np.random.default_rng(421906)
    out = {}
    for label,items in [('all',rows),('normal',[r for r in rows if r['kind']=='normal'])]:
        hands = sorted(set(r['hand'] for r in items))
        samples = rng.integers(len(hands),size=(5000,len(hands)))
        result = {}
        for metric in ('valid','hit','false'):
            by_hand = np.array([[sum(int(r['42'][metric])-int(r['41C'][metric]) for r in items
                                      if r['hand']==h),sum(r['hand']==h for r in items)] for h in hands])
            total,n = by_hand[samples].sum(1).T
            result[metric] = dict(pp=float(100*by_hand[:,0].sum()/len(items)),
                      ci=np.quantile(100*total/n,[.025,.975]).tolist())
        out[label] = result
    return out

def run():
    from politica42 import READERS
    cfg = config('41C')
    all_rows = []
    pairs = []
    for seed,items in groupby(records(),key=lambda r:r['seed']):
        family = list(items)
        histories = {}
        for r in family:
            assert sha256(path(r).read_bytes()).hexdigest()==r['sha256']
            seq = json.loads((ROOT/'observaciones'/(r['key']+'.json')).read_text())
            a = dict(key=r['key'],hand=seed,kind=r['type'],T=r['T'],start=r['start'],
                     floor=r['floor'] if 'pause' in r else None,glove=r['glove'])
            histories[r['type']] = {}
            for arm,reader in READERS.items():
                a[arm],history = assess(r,seq,reader,cfg)
                histories[r['type']][arm] = history
            if a['42']['issued']:
                assert a['41C']['issued'] and a['41C']['at']<=a['42']['at']
            if a['42']['false']:
                assert a['41C']['false']
            all_rows.append(a)
        if 'parcial' not in histories:
            continue
        a,b,c = family
        assert a['type']=='parcial' and b['type']=='retoma'
        end = a['start']+a['resume']
        frames = frame_scan([path(a),path(b)],end,a['fps'])
        pair = dict(hand=seed,frames=frames,end=end,delay=a['resume']-a['pause'],floor=a['floor'])
        for k in READERS:
            x,y = [[v for v in histories[t][k] if v['at']<=end+1.e-7] for t in ('parcial','retoma')]
            assert x==y
            pair[k] = dict(shared=len(x),issued=any(v['event'] for v in x),
                           done=any(v['state']==DONE for v in x),
                           held=any(v['state']==STALLED and v['at']>=a['start']+a['pause']+2 for v in x))
        pairs.append(pair)
    assert len(pairs)==36 and len(all_rows)==180 and len({r['hand'] for r in all_rows})==72
    result = compare(all_rows,READERS)
    result['comparison'] = differences(all_rows)
    result['strata'] = strata(all_rows,pairs,READERS)
    result['pairs'] = dict(n=len(pairs),frames=sum(p['frames'] for p in pairs),
                   **{k:{field:sum(r[k][field] for r in pairs) for field in ('issued','held','done','shared')}
                      for k in READERS})
    save(ROOT/'resultados.json',result)
    save(ROOT/'lecturas.json',all_rows)
    save(ROOT/'pares.json',pairs)
    out = ROOT.parents[2]/'outputs'/'Capilar-42'/'Mediciones42.csv'
    out.parent.mkdir(exist_ok=True,parents=True)
    with out.open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f,delimiter=';')
        w.writerow(['video','mano','escena','T90 real (s)','guante']+
                   [k+' '+v for k in READERS for v in ('T90 (s)','confirmación (s)','cierre falso','error absoluto (s)','acierto <0,5 s')])
        for r in all_rows:
            line = [r['key'],r['hand'],r['kind'],r['T'],r['glove']]
            for k in READERS:
                line.extend(r[k][v] for v in ('time','at','false','err','hit'))
            w.writerow([f'{v:.7f}'.replace('.',',') if type(v)==float else int(v) if type(v)==bool else v for v in line])
    for k in ARMS:
        print(k,result['all'][k])


if __name__=='__main__':
    run()
