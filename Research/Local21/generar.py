"""Ensayo con resolución nativa, pausas a cadencia constante y dos recodificaciones."""
import os, sys, random, subprocess, json
from dataclasses import dataclass, replace, asdict
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Factores15.escenas import Take, plan, generate

@dataclass(frozen=True)
class CameraTake(Take):
    native:int=1

SEED=4011000041
def scenes(seed=SEED):
    rng=random.Random(seed+123)
    setups=[(scale,slow,steady) for scale in [1,2] for slow in [0,0,0,1] for steady in [0,1]]*50
    rng.shuffle(setups)
    for (_,i,b),(scale,slow,steady) in zip(plan('prueba',seed),setups,strict=True):
        if steady:
            b=replace(b,light='fija',noise=0,motion=0,crf=8,gain=1.15)
        t=CameraTake(**asdict(replace(b,repeat=rng.choice([.12,.18,.24]) if slow else 0,
            motion=b.motion*scale,variant='nativa'+str(scale))),native=scale)
        yield ('original',i,t)

def stamps(p):
    cmd=['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height:packet=pts_time','-of','json',p]
    d=json.loads(subprocess.check_output(cmd))
    return d['streams'],sorted(float(r['pts_time']) for r in d['packets'])

def copy(i):
    p=Path('build/original',f'{i:04d}.mp4')
    ref=stamps(p)
    for name,args in [('hevc',['-c:v','libx265','-x265-params','pools=none:frame-threads=1:log-level=error','-tag:v','hvc1','-preset','ultrafast','-crf','18']),
                      ('h264',['-c:v','libx264','-threads','1','-preset','veryfast','-crf','20'])]:
        out=Path('build',name,p.name)
        subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-i',p,*args,out],check=True)
        if stamps(out)!=ref: raise ValueError('Geometría o reloj alterados')

if __name__=='__main__':
    seed=int(sys.argv[1]) if len(sys.argv)>1 else SEED
    generate('original',list(scenes(seed)))
    for f in ['hevc','h264']: Path('build',f).mkdir()
    with ThreadPoolExecutor(int(os.getenv('THREADS','5'))) as pool:
        for i,_ in enumerate(pool.map(copy,range(0,800,4)),1):
            if i%50==0: print('Pares',i,flush=True)
