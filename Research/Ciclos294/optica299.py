"""Crear copias cromáticas y volver a rastrearlas sin transferir el origen al lector."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import subprocess
import numpy as np
from rutas282 import BUILD, T, read
import lector292

CACHE = BUILD/"ciclos294"
DEST = CACHE/"optica"


def extract(path):
    def capture(a, raw):
        return [dict(raw=raw, **a)]
    with patch.object(lector292,"batch",capture):
        item = lector292.analyze(path)
    if "raw" not in item:
        return {}
    return item


def jobs():
    old = read(T/"entradas/Restres.json")
    fresh = [r for seed in range(24100001,24100013)
             for r in read(CACHE/"examen/reto"/f"{seed}.json")]
    for mode in ("local","ramp","neutral","moving","placebo"):
        new = mode in ("moving","placebo")
        source = CACHE/"examen/reto/clips" if new else T/"confirmacion/banco/estres/reto/clips"
        for r in (fresh if new else old[:96]):
            yield source/(r["key"]+".mp4"), r["start"],mode


def process(job):
    path,start,mode=job
    dest=DEST/(path.stem+"-"+mode+".npz")
    if dest.exists():
        return
    if not path.is_file():
        raise FileNotFoundError(path)
    slope=f"{0 if mode in ('neutral','placebo') else .04}*clip((T-{start})/9.9,0,1)"
    if mode == "local":
        slope+="*exp(-5*((X/W-0.5)^2+(Y/H-0.5)^2))"
    if mode == "moving":
        slope+=f"*exp(-9*((X/W-0.42-0.12*sin((T-{start})*0.8))^2+(Y/H-0.41)^2))"
    expr=f"format=gbrp,geq=r='r(X,Y)*(1+{slope})':g='g(X,Y)*(1-{slope})':b='b(X,Y)',format=yuv420p"
    with TemporaryDirectory(dir=DEST) as temp:
        f=Path(temp)/"video.mp4"
        subprocess.run(["ffmpeg","-nostdin","-loglevel","error","-threads","1","-i",str(path),
             "-filter_threads","1","-vf",expr,"-an","-c:v","libx264","-crf","14","-threads","1",str(f)],check=True)
        data=extract(f)
        tmp=dest.with_suffix(".tmp.npz")
        np.savez(tmp,**data)
        tmp.replace(dest)


if __name__=="__main__":
    DEST.mkdir(exist_ok=True)
    with ProcessPoolExecutor(7) as pool:
        for i,_ in enumerate(pool.map(process,jobs()),1):
            if i%24==0:
                print(i,flush=True)
