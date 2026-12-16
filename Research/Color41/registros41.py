"""Emparejar las lecturas congeladas y separar la información del simulador."""
import json
import numpy as np
from red41 import ROOT,hashes
from politicaC39 import first as older
from politicaC40 import admit
from perfil41 import profile
from inferir40 import hashes as old_hashes
from contraste40 import proposals
from referencia41 import source,DEV,TEST,CAL


def load(p):
    return json.loads(p.read_text())


def link(hist,previous,values):
    # Emparejar visita por visita. Incluso si falta señal de 40, la respuesta
    # de color puede evaluarse independientemente de la decisión de medir.
    proposed = {r['meta']['tick']:tag for r,tag in proposals(hist)}
    it = iter(values)
    out = []
    for row,old in zip(hist,previous,strict=True):
        m = row['meta']
        assert m==old['m']
        if m['reason']:
            out.append(dict(m=m))
            continue
        key = m['tick']
        c = admit(row,proposed[key],old) if key in proposed else None
        out.append(dict(old,color=next(it),baseline=c))
    assert next(it,None) is None
    return out


def add_profiles(seq,grids):
    it = iter(grids)
    for x in seq:
        if not x['m']['reason']:
            grid = next(it)
            if 'net' in x and x['q']['signal']>2. and x['q']['witness']>1.5:
                x['profile'] = profile(grid,x['color'])
    assert next(it,None) is None
    return seq


def bank(name,trial=False,details=False,profiles=True):
    if trial and name not in DEV:
        raise ValueError(name)
    base,specs = source(name)
    dest = (ROOT/'prueba' if trial else ROOT)/'salidas'
    if load(base/'red.json')!=old_hashes():
        raise ValueError('Comparador de 40 alterado')
    if not trial and load(dest/'red.json')!=hashes():
        raise ValueError('Pesos de 41 alterados')
    for s in specs:
        name_json = s['key']+'.json'
        with np.load(base/'vistas'/(s['key']+'.npz'),allow_pickle=False) as f:
            hist = json.loads(str(f['history']))
            cuts = json.loads(str(f['cuts'])) if details else None
            if profiles:
                grids = f['x']
        values = load(dest/name/name_json)
        previous = load(base/'modelo'/name_json)
        seq = link(hist,previous,values)
        if profiles:
            add_profiles(seq,grids)
        yield s,seq,older(hist) if details else None,cuts


def training(trial=False):
    for name in DEV:
        for s,seq,_,_ in bank(name,trial):
            yield s,seq
