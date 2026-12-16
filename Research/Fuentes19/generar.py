"""Prueba de formatos con escenas nuevas. Usar un directorio vacío."""
import sys, os, subprocess, json
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Factores15.escenas import plan, generate

SEEDS={'diversa':3811000041,'lenta':3821000041}
FORMATS=('hevc','giro','comprimido')

def scenes(name):
    result=[]
    for _,i,t in plan('prueba' if name=='diversa' else 'largas',SEEDS[name]):
        if name=='diversa' and i%3==1 and t.kind=='completo':
            t=replace(t,light='fija',gain=1.2,noise=0,motion=0,crf=8)
        result.append((name,i,t))
    return result

def convert(src):
    def encode(a,b,opts):
        subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-i',a,*opts,b],check=True)
    def check(file):
        info = json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-of','json',
            '-show_entries','stream=nb_frames,avg_frame_rate,start_time:stream_side_data=rotation',file]))['streams'][0]
        return (info['nb_frames'], info['avg_frame_rate'], info['start_time'],info.get('side_data_list',[{}])[0].get('rotation',0))
    root=src.parent
    target=[root.parent/(root.name+'_'+ext)/src.name for ext in FORMATS]
    opts=['-threads','1','-c:v','libx264','-preset','veryfast']
    encode(src,target[0],['-c:v','libx265','-x265-params','pools=none:frame-threads=1:log-level=error',
                          '-preset','ultrafast','-crf','20','-tag:v','hvc1'])
    tmp=root.parent/(root.name+src.stem+'tmp.mp4')
    encode(src,tmp,['-vf','transpose=clock',*opts,'-crf','12'])
    subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-display_rotation:v:0','90',
                    '-i',tmp,'-c:v','copy',target[1]],check=True)
    tmp.unlink()
    encode(src,target[2],[*opts,'-crf','24'])
    ref=check(src)
    for p,angle in zip(target,(0,90,0)):
        if check(p)!=(*ref[:3],angle):raise ValueError(str(p))
    return src.name

if __name__=='__main__':
    for name in SEEDS:
        if not Path("build",name+".csv").exists():generate(name,scenes(name))
        for ext in FORMATS: (Path('build')/(name+'_'+ext)).mkdir()
        files=sorted(Path('build',name).glob('*.mp4'))[::4]
        with ThreadPoolExecutor(int(os.getenv('THREADS','5'))) as worker:
            for i,k in enumerate(worker.map(convert,files),1):
                if i%50==0:print(name,'formatos',i,flush=True)
