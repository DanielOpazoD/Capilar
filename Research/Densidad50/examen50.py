"""Comparar sondeos forzados y poner a prueba las nuevas decisiones desde MP4."""
import json,tempfile,sys,time
from hashlib import sha256
from pathlib import Path
import numpy as np
import torch
from banco50 import ROOT,HERE,EXAM,verify
from extraer50 import execute
from preparar50 import prepare,dataset
from candidato50 import propose,run,models,matches
from banco45 import load_track
from examenB45 import isolated
from referencia36 import cut
from sondas50 import summarize

def sealed():
    verify()
    for line in (HERE/'codigo.sha256').read_text().splitlines():
        h,name = line.split()
        assert sha256((HERE/name).read_bytes()).hexdigest()==h,name

def evaluate():
    torch.set_num_threads(1)
    sealed()
    d,rows,total = dataset('examen')
    s = summarize(d,models())
    np.savez(ROOT/'estimaciones.npz',**s)
    for r in total:
        r['predictions']['50'] = r['predictions']['49']
    tested = 0
    for i,r in enumerate(rows):
        old = r['predictions']['49']['value']
        if r['score']<.98 or r['reason']!='recuperación ambigua':
            continue
        track = load_track(EXAM[0]/(r['key']+'.npz'))
        args = (old,r['reason'],r['score'],d['at'][i],d['onset'][i])
        inputs = (s['t'][i],s['sd'][i],s['scores'][i],track['m'])
        e = propose(*args,d['has'][i],*inputs)
        if not e or e['branch']!='densidad 50':
            continue
        assert propose(*args,False,*inputs)==old
        path = EXAM[0]/'clips'/(r['key']+'.mp4')
        assert matches(e,run(path)),r['key']
        assert e['at']<=r['start']+10.+1.e-7
        with tempfile.TemporaryDirectory() as tmp:
            sub = Path(tmp)/'corte.mp4'
            cut(path,sub,round(e['at']*r['fps'])+1)
            assert matches(e,run(sub)),r['key']
        r['predictions']['50'] = isolated(e,r)
        tested += 1
    (ROOT/'resultados.json').write_text(json.dumps(total,allow_nan=False,ensure_ascii=False))
    print('Nuevas decisiones reproducidas',tested,flush=True)

if __name__=='__main__':
    sealed()
    if '--leer' in sys.argv:
        execute('examen')
        prepare('examen')
    evaluate()
