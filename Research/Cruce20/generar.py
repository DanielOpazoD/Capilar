"""Una maniobra por semilla y dos copias de la mitad de los originales."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Factores15.escenas import plan,generate

SEED=3931000041
FORMATS=('original','hevc','h264')
def scenes(seed=SEED):
    rows=[]
    for _,i,t in plan('prueba',seed):
        if t.kind=='completo' and (i//4)%2==0:
            t=replace(t,crf=8,light='fija',gain=1.2,motion=0,noise=0)
        rows.append(('original',i,t))
    return rows

def transcode(src,second=False):
    def timeline(path):
        data = subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
                 'packet=pts_time','-of','json',path])
        return sorted(float(r['pts_time']) for r in json.loads(data)['packets'])
    ref=timeline(src)
    hard=int(src.stem)%4==2
    for fmt in FORMATS[1:]:
        path=Path('build',fmt,src.name)
        codec=['-c:v','libx265','-x265-params','pools=none:frame-threads=1:log-level=error',
               '-preset','ultrafast','-tag:v','hvc1','-crf','20' if hard else '14'] if fmt=='hevc' else [
               '-c:v','libx264','-threads','1','-preset','veryfast','-crf','24' if hard else '16']
        if second and not hard:
            codec[-1]='16' if fmt=='hevc' else '12'
            codec=['-vf','scale=324:576:flags=bicubic',*codec]
        subprocess.run(['ffmpeg','-loglevel','error','-nostdin','-i',src,*codec,path],check=True)
        if timeline(path)!=ref:raise ValueError('Reloj distinto '+str(path))

if __name__=='__main__':
    seed=int(sys.argv[1]) if len(sys.argv)>1 else SEED
    generate('original',scenes(seed))
    for fmt in FORMATS[1:]: Path('build',fmt).mkdir()
    with ThreadPoolExecutor(int(os.getenv('THREADS','5'))) as pool:
        for i,_ in enumerate(pool.map(lambda p:transcode(p,seed==3941000041),sorted(Path('build/original').glob('*.mp4'))[::2]),1):
            if i%100==0:print('copias',i,flush=True)
