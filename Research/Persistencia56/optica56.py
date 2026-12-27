"""Auditoría fuera del lector. Medir las mismas ondas con luz quieta, ausente y en ambos sentidos."""
from collections import defaultdict
import json,sys,csv
import numpy as np
from scipy.ndimage import gaussian_filter1d
from banco56 import ROOT,OUT,HERE,BANK,old,onda54,pool_init,files,save
from banco45 import load_track
from muestras56 import shot
from reflejo56 import light,encode,lag
from memoria56 import predict
from examen56 import results,sealed,ARMS

def fields(a,b):
    # En este diagnóstico ambos vectores usan la misma malla, tiempos y operador de retardo.
    c = np.log((a.astype('f')/65535.).clip(.025,.98))*100.
    c -= np.median(c[:,-4:],1,keepdims=True)
    c = c[:,:,:25]-.5*(np.median(c[:,:,50:68],2)+np.median(c[:,:,68:86],2))[:,:,None]
    r,g,blue = gaussian_filter1d(c,.85,axis=1,mode='nearest').transpose(3,0,1,2)
    raw = blue-r+.45*(g-r)
    sat,angle,w = light(a)
    projected = 100.*sat[:,:,:25]
    return raw,projected,r,w[:,:,:25]

def describe(seq):
    a,b = np.stack([s[1] for s in seq]),np.stack([s[2] for s in seq])
    mat = encode(a,b)
    raw,projected,r,w = fields(a,b)
    x,y = [lag(c,b[:,:,0]).sum(1) for c in (raw,projected)]
    v,u = [predict(mat,name,True) for name in ('memoria','testigo')]
    return [dict(time=t.tolist(),raw=i.tolist(),projected=j.tolist(),memoria=k,testigo=l)
            for t,i,j,k,l in zip(b[:,:,0],x,y,v,u,strict=True)]

def observed(rows,folder):
    maps = {}
    for i in range(0,len(rows),72):
        part = rows[i:i+72]
        data,keys = [],[]
        for r in part:
            z = load_track(files(folder,r)[1])
            obs = shot(z,None)
            if obs:
                data.append(obs)
                keys.append((r['key'],z['m']['onset']))
        if data:
            for (key,onset),item in zip(keys,describe(data),strict=True):
                maps[key] = dict(item,onset=onset)
    return maps

def truth(hand,r,t):
    return old.fractions(hand,r,t)[3]

def stats(x):
    if not x:
        return dict(n=0)
    v = np.asarray(x)
    return dict(n=len(v),media=float(v.mean()),mediana=float(np.median(v)),
                maximo=float(v.max()),hasta_025=int(sum(v<=.25)),hasta_05=int(sum(v<=.50)))

def agreement(blocks,k,keep=None,first=1,last=2):
    pairs,one,two,silent = [],0,0,0
    for a in blocks:
        x,y = [a[j]['predictions'][k] for j in (first,last)]
        if x['ok'] and y['ok']:
            if keep and not all(a[j]['predictions'][keep]['ok'] for j in (first,last)):
                continue
            pairs.append(abs(x['value']['t90']-y['value']['t90']))
        elif x['ok']:
            one += 1
        elif y['ok']:
            two += 1
        else:
            silent += 1
    return dict(stats(pairs),solo_ida=one,solo_vuelta=two,ninguna=silent)

def report(k,rows,maps):
    banks = defaultdict(dict)
    for r in rows:
        banks[r['seed']][r['slot']] = r
    actual = list(banks.values())
    out = dict(manos=len(actual),videos=len(rows),mapas=len(maps),
           tiempos={arm:agreement(actual,arm) for arm in ARMS},
           comunes={arm:agreement(actual,arm,'55' if arm=='56' else '56') for arm in ('55','56')})
    for a in actual:
        assert set(a)==set(range(8))
        assert all(a[i]['T']==a[0]['T'] for i in [1,2,3])
        assert all(a[i]['T'] is None for i in range(4,8))
    pairs = [[maps[a[j]['key']] for j in (1,2)] for a in actual if all(a[j]['key'] in maps for j in (1,2))]
    out['inversiones'] = dict(pares=len(pairs),**{k:sum(float(np.dot(x[k],y[k]))<0. for x,y in pairs)
                for k in ('raw','projected')})
    info = []
    for a in actual:
        hand = onda54.geometry(a[0],0.)[0]
        for j,r in sorted(a.items()):
            if r['key'] not in maps:
                continue
            v = maps[r['key']]
            d = truth(hand,r,np.asarray(v['time'])+v['onset']-r['start'])
            if r['T']:
                assert abs(truth(hand,r,np.array([r['T']]))[0]-.1)<1.e-6
            for name in ('memoria','testigo'):
                p = v[name]
                v[name]['error'] = float(abs(d-p['debt']).mean())
                info.append([r['seed'],r['key'],j,name,p['error'],p['visible'],p['glare'],p['time'] if r['T'] else None,r['T']])
    for name in ('memoria','testigo'):
        p = [r for r in info if r[3]==name]
        metrics = {}
        for label,idx in dict(sin=[0],movil=[1,2],fijo=[3],nulo=[4,5],parcial=[6,7]).items():
            sel = [r for r in p if r[2] in idx]
            errors = [abs(r[7]-r[8]) for r in sel if r[8]]
            metrics[label] = dict(n=len(sel),error_curva=float(np.mean([r[4] for r in sel])),
                    tiempo_interno=stats(errors))
        for kind,shift in [('nulo',3),('parcial',5),('luz',-1)]:
            u = []
            for a in actual:
                for j in (1,2):
                    z = j+shift if shift>0 else 0
                    i,o = [maps.get(a[ix]['key']) for ix in (j,z)]
                    if i and o:
                        score = 'visible' if shift>0 else 'glare'
                        u.append(i[name][score]>o[name][score])
            metrics['ordena_'+kind] = [sum(u),len(u)]
        metrics['sentidos'] = stats([abs(x[name]['time']-y[name]['time']) for x,y in pairs])
        out[name] = metrics
    if k=='luz':
        (HERE/'datos').mkdir(exist_ok=True)
        save(HERE/'datos/Luz.json',out)
        with (OUT/'Optica.csv').open('w',newline='') as f:
            w = csv.writer(f)
            w.writerow(['mano','video','condicion','modelo','error_fraccion_pendiente','apoyo_cruce','apoyo_luz','T90_interno_sin_autorizar','T90_simulado'])
            w.writerows(info)
    return out

if __name__=='__main__':
    pool_init()
    k = sys.argv[1] if len(sys.argv)>1 else 'luz'
    assert k in ('ensayo','luz')
    rows = results(k,'piloto' if k=='ensayo' else sealed())
    maps = observed(rows,BANK[k][0])
    out = report(k,rows,maps)
    save(ROOT/f'optica-{k}.json',maps)
    print(json.dumps(out,ensure_ascii=False))
