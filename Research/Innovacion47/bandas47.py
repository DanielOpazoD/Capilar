"""Corregir la escala del color con errores vencidos. No modifica ningún T90."""
from hashlib import sha256
import json
import numpy as np
import torch
from banco47 import ROOT,save
from banco45 import load_track
from intervencion47 import TRIAL,IDS
from calibrar47 import calibration,mask,crps
from ciclo47 import predict
from senal47 import LAGS,TICKS,packet

def bands(s,p):
    if not s:
        return {}
    b = calibration()[:,0,16:]
    original = p['scale']*b[None,:,:]
    q = np.ones((len(TICKS),len(LAGS)))
    # Error absoluto de Laplace dividido por su escala. Resumir las cuatro
    # zonas a la vez evita contar canales correlacionados como cuatro visitas.
    for i in np.flatnonzero(s['issued']):
        for j,n in enumerate(LAGS):
            # La última observación de cada bloque debe ser anterior o igual
            # a la fecha de emisión. No reciclar bloques solapados.
            ends = np.arange(i,n-1,-n)[:5]
            ends = ends[s['issued'][ends]&s['issued'][ends-n]]
            if not len(ends):
                continue
            differences = s['y'][ends]-s['y'][ends-n]-p['delta'][ends-n,j]
            ratios = np.median(np.abs(differences)/original[ends-n,j].clip(.01),axis=1)
            w = np.exp(-(i-ends)/7.)
            # Una observación inicial neutra evita sobrerreaccionar al primer error.
            recent = (1.+w@ratios.clip(0.,8.))/(1.+w.sum())
            q[i,j] = np.clip(recent,1.,3.)
    return dict(original=original,adaptive=original*q[...,None],factor=q)

def score(s,p,intervention):
    rows = {}
    if not s:
        return rows
    scale = bands(s,p)
    for j,n in enumerate(LAGS):
        a = mask(s['issued'],n)
        for region,w in [('todo',a),('inicio',a[(TICKS[a]<=intervention)&(TICKS[a+n]>intervention)]),
                         ('despues',a[(TICKS[a]>intervention)&(TICKS[a]<intervention+7)])]:
            if not len(w):
                continue
            err = np.abs(s['y'][w+n]-s['y'][w]-p['delta'][w,j])
            values = {}
            for kind in ('original','adaptive'):
                b = scale[kind][w,j]
                width = b*np.log(10.)
                values[kind] = [float(np.mean(err<=width)),float(2*width.mean()),float(crps(err,b).mean())]
            rows[f'{region}_{n//2}'] = values
    return rows

def verify():
    from pathlib import Path
    for line in Path(__file__).with_name('bandas.sha256').read_text().splitlines():
        digest,name = line.split()
        assert sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()==digest

def evaluate():
    verify()
    torch.set_num_threads(1)
    groups = {}
    count = 0
    matches = 0
    for seed in IDS:
        a = json.loads((TRIAL/f'{seed}.json').read_text())
        count += a['count']
        history = []
        groups[seed] = []
        for r in a['records']:
            s = packet(load_track(TRIAL/(r['key']+'.npz')),39.94)
            p = predict(s)
            t = r['switch']+r['start']
            ids = np.flatnonzero(s['issued']&(TICKS<=t)) if s else []
            group = score(s,p,t)
            groups[seed].append(group)
            history.append((ids,bands(s,p)['adaptive'][ids] if len(ids) else []))
        assert np.array_equal(history[0][0],history[1][0])
        assert np.allclose(history[0][1],history[1][1],atol=1.e-6,rtol=0.)
        matches += len(history[0][0])
    out = dict(frames=count,matched=matches,groups={})
    for key in sorted({k for parts in groups.values() for s in parts for k in s}):
        same = [p for p in groups.values() if all(key in s for s in p)]
        out['groups'][key] = dict(n=len(same))
        for i,regime in enumerate(('base','destello')):
            if same:
                out['groups'][key][regime] = {m:np.mean([v[i][key][m] for v in same],axis=0).tolist()
                                               for m in ('original','adaptive')}
    save(TRIAL/'resumen.json',out)
    save(TRIAL/'por_mano.json',groups)

if __name__=='__main__':
    evaluate()
