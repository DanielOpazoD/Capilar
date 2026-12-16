"""Prueba posterior al examen. Decodificar de nuevo cada MP4 sin cuadros futuros."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import tempfile

import cv2 as cv
import numpy as np
import torch
from analizar35 import read,protect
from decidir35 import load
from evaluar35 import apply
from laboratorio35 import ROOT,gather,manifest,save


def cut(args):
    torch.set_num_threads(1)
    key,fps,start,t90,margin=args
    source=ROOT/'examen/clips'/(key+'.mp4')
    limit=start+t90+margin
    count=int(np.floor(limit*fps))+1
    with tempfile.TemporaryDirectory() as folder:
        path=Path(folder)/'clip.mp4'
        # Los MP4 de este banco no usan cuadros B. Copia exacta sin recompresión.
        subprocess.run(['ffmpeg','-v','error','-nostdin','-i',str(source),
                        '-frames:v',str(count),'-c:v','copy',str(path)],check=True)
        v=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
        try:
            if int(v.get(cv.CAP_PROP_FRAME_COUNT))!=count or abs(v.get(cv.CAP_PROP_FPS)-fps)>.001:
                raise ValueError('Número de cuadros o frecuencia inesperada')
        finally:
            v.release()
        out,_=read(path,full_window=False)
    return dict(key=key,T=t90,margin=margin,duration=(count-1)/fps-start,
                protected='t90_s' in protect(out),reason=out.get('motivo',''),value=out.get('t90_s'),
                warning=out.get('intervalo_excede_seguimiento',False))


def summary(rows):
    read=[r for r in rows if r['value'] is not None]
    return dict(total=len(rows),read=len(read),protected=sum(r['protected'] for r in read),warnings=sum(r['warning'] for r in read),
                hits=sum(abs(r['value']-r['T'])<.5 for r in read),
                unflaggedErrors=sum(abs(r['value']-r['T'])>=.5 and not r['warning'] for r in read),
                reasons=dict(Counter(r['reason'] for r in rows if r['reason'])))


def run():
    truth=manifest('examen')
    rows=[r for r in apply(gather('examen'),load()) if r['T']>=6. and not r['rep'] and 'final' in r]
    full=[dict(protected='t90_s' in protect(dict(t90_s=r['final'],ultimo_dato_s=r['obs']['luz'][8])),value=r['final'],T=r['T'],warning=bool(r['final']+r['radius']>r['obs']['luz'][8]),
               reason='') for r in rows]
    jobs=[(r['key'],truth[r['key']]['fps'],r['start'],r['T'],d) for r in rows for d in (-1,1)]
    with ProcessPoolExecutor(int(os.getenv('NCPU','4'))) as pool:
        results=list(pool.map(cut,jobs,chunksize=4))
    (ROOT/'recorte.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in results))
    stats={'completo':summary(full)}
    for d,k in [(-1,'antes'),(1,'despues')]:
        stats[k]=summary([r for r in results if r['margin']==d])
    save(ROOT/'recorte.json',stats)
    print(stats)


if __name__=='__main__':
    run()
