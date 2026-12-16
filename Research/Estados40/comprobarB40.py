"""Auditar físicamente los pares de la réplica y las cifras de 40B."""
import csv
import os
import json
import itertools
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from banco40 import ROOT
from replica40 import scenes
from observar39 import save
from comprobar40 import frame_scan,replay
from analizarB40 import inspect


def single(row):
    return replay(row,inspect)


def pairs():
    traces = defaultdict(list)
    with (ROOT/'estadosB.csv').open() as f:
        for r in csv.DictReader(f):
            if r['bank']=='gemelos':
                traces[r['key']].append((int(r['tick']),int(r['state']),r['reason'],r['t90']))
    for seed,group in itertools.groupby(scenes('gemelos'),lambda r:r['seed']):
        a,b = group
        end = a['start']+a['resume']
        left,right = a['key'],b['key']
        files = [ROOT/'gemelos'/'clips'/(s+'.mp4') for s in (left,right)]
        count = frame_scan(files,end,a['fps'])
        stops = [[v for v in traces[k] if v[0]<=end] for k in (left,right)]
        pause = [v for v in stops[0] if v[0]>=a['start']+a['pause']+2.]
        yield dict(seed=seed,a=left,b=right,end=end,common=count,ticks=len(stops[0]),
           identical=stops[0]==stops[1],premature=any(z[3] for seq in stops for z in seq),
           false_done=any(z[1]==1 for seq in stops for z in seq),pause=len(pause),
           recognized=any(z[1]==2 for z in pause),
           active=any(z[1]==0 and end<z[0]<a['start']+a['T'] for z in traces[left]),
           done=any(z[1]==1 and z[0]>=a['start']+a['T'] for z in traces[left]),
           stalled_after=any(z[1]==2 and z[0]>end for z in traces[right]))


if __name__=='__main__':
    jobs = [r for r in json.loads((ROOT/'cierresB.json').read_text()) if r['arm']=='40B' and r['value']]
    with ProcessPoolExecutor(int(os.environ.get('NCPU','8'))) as pool:
        result = pool.map(single,jobs)
        common = list(pairs())
        save(ROOT/'paresB.json',common)
        rows = list(result)
        save(ROOT/'relecturaB.json',rows)
    for group in (common,rows):
        if group:
            print(len(group),{k:sum(r[k] for r in group) for k,v in group[0].items()
                  if isinstance(v,bool) or k in ('common','ticks')})
