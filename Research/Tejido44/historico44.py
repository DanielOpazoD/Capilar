"""Revisar los errores históricos. Este conjunto se usa solo para desarrollo."""
from concurrent.futures import ProcessPoolExecutor
import json
import os
import time
import torch
from diferencias43 import load as original
from replica43 import load as second,DEST
from confirmacion43 import load as third,DEST as LAST
from banco43 import ROOT as OLD,decode,initial_frame,save
from banco44 import ROOT
from estable44 import read
from ventanas44 import packet,windows
from consistencia44 import gates


def cases():
    for folder,bank,gen in ((OLD,'examen',original('examen43')),(OLD,'suave',original('suave')),
                            (DEST,'examen',second()),(LAST,'examen',third())):
        index = {r['key']:r['predictions'] for r in json.loads((folder/'cierres.json').read_text())}
        for r,seq in gen:
            p = index[r['key']]
            if (folder==OLD or r.get('duration',100.)<=4.5 or p['41C']['value'] or p['43']['value']):
                yield r,seq,folder/bank/'clips'/(r['key']+'.mp4')


def job(item):
    torch.set_num_threads(1)
    key,file = item
    target = ROOT/'historico'/(key+'.json')
    if target.exists():
        return
    t,im,raw = decode(file)
    z = read(t,im,raw,initial_frame(file))
    save(target,dict(win=windows(packet(z),t[-1]),rest=gates(z,t[-1])))


def historical():
    for r,seq,_ in cases():
        v = json.loads((ROOT/'historico'/(r['key']+'.json')).read_text())
        yield r,v['win'],seq,v['rest']


if __name__=='__main__':
    (ROOT/'historico').mkdir(exist_ok=True)
    jobs = [(r['key'],path) for r,_,path in cases()]
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','5'))) as pool:
        for i,_ in enumerate(pool.map(job,jobs),1):
            if i%50==0 or i==len(jobs):
                print(i,len(jobs),round(time.monotonic()-start,1),flush=True)
