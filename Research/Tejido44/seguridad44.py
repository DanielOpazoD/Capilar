"""44S. Ensayo de añadir únicamente el reloj rápido fijo a las cifras de 43."""
import argparse
import json
from pathlib import Path
import numpy as np
import torch
from analizarC44 import config
from banco43 import decode,initial_frame
from comparar44 import cached
from politica43 import timeline as original
from politica44 import rapid,DONE,UNKNOWN
from politica41 import LABELS
from estable44 import read
from consistencia44 import gates
from fija44 import infer


def timeline(seq,z,rest,cfg):
    # La vía auxiliar nunca activa una propuesta de la otra política.
    base = {v['at']:v for v in original(seq,cfg['prior'])}
    frames = {x['m']['tick']:x for x in seq}
    times = set(base)
    if z:
        times.update(int(k) for k in z['clock'])
    last = None
    for tick in sorted(times):
        out = base.get(tick,dict(state=UNKNOWN,event=None,at=tick,reason='sin nueva visita anatómica'))
        if out['event']:
            yield out
            return
        x = frames.get(tick)
        if x:
            last = x if 'net' in x else None
        if last and out['state'] in (UNKNOWN,DONE):
            e = rapid(z,rest,last,tick,cfg)
            if e:
                yield dict(out,event=e,state=DONE,at=tick,reason=e['branch'])
                return
        yield out


def process(t,im,precise,rest):
    seq = cached(t,im,precise,rest)
    for x in seq:
        if 'inc' in x:
            x['inc'] = np.asarray(x['inc'],dtype='f').reshape(-1,4)
    z = read(t,im,precise,rest)
    return list(timeline(seq,infer(z,t[-1]),gates(z,t[-1]),config()))


def inspect(t,im,precise,rest):
    visits = process(t,im,precise,rest)
    if visits and visits[-1]['event']:
        at = visits[-1]['at']
        n = np.searchsorted(t,at+1.e-7,side='right')
        if n<len(t):
            two = process(t[:n],im[:n],precise[:n],rest)
            a,b = visits[-1]['event'],two[-1]['event'] if two else None
            if not b or any(a[k]!=b[k] for k in ('at','contact','branch','onset')) or abs(a['t90']-b['t90'])>.0001:
                return [dict(at=at,event=None,state=UNKNOWN,reason='cierre no reproducible')]
            return two
    return visits


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('archivo',type=Path)
    torch.set_num_threads(1)
    file = cli.parse_args().archivo
    history = inspect(*decode(file),initial_frame(file))
    event = history[-1]['event'] if history else None
    print(json.dumps(dict(experimental=True,modo='44S',aviso='Sin validación clínica.',
          t90_s=event['t90'] if event else None,via=event['branch'] if event else None,
          confirmacion_en_archivo_s=event['at'] if event else None),ensure_ascii=False,indent=2))
