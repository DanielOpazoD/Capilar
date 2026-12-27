"""Intervención posterior al examen. Bifurcar el MISMO flujo RGB entre dos codificadores."""
from concurrent.futures import ProcessPoolExecutor
from contextlib import ExitStack
from unittest.mock import patch
from hashlib import sha256
from pathlib import Path
import os,time,tempfile,subprocess,json
import numpy as np
import torch
from camara49 import Camera,design,profile
from base49 import ROOT,SENSOR,save
from banco47 import decode,read,initial_frame,save_track
from analizar47 import measure
from examen49 import job,sealed

HIGH = ROOT/'detalle'
SCENES = ('camara','ambos','reanuda','parcial','nulo')
encoder = subprocess.Popen

class Tee:
    def __init__(self,cmd,original,capture,**kw):
        self.buffers = capture
        self.a = encoder(cmd[:-1]+[str(original)],**kw)
        alt = list(cmd)
        alt[cmd.index('-crf')+1] = '12'
        self.b = encoder(alt,**kw)
        self.stdin = self
    def __enter__(self):
        self.stack = ExitStack()
        self.stack.enter_context(self.a)
        self.stack.enter_context(self.b)
        return self
    def write(self,data):
        if self.buffers is not None:
            self.buffers.append(data)
        self.a.stdin.write(data)
        return self.b.stdin.write(data)
    def __exit__(self,*args):
        self.stack.__exit__(*args)
        self.returncode = self.a.returncode or self.b.returncode

def work(seed):
    torch.set_num_threads(1)
    dest = HIGH/f'{seed}.json'
    if dest.exists():
        return
    folder = SENSOR[0]
    before = {r['variant']:r for r in json.loads((folder/f'{seed}.json').read_text())}
    items = list(design('sensor',seed))
    hand = Camera(items[0])
    rows = []
    proof = {}
    with tempfile.TemporaryDirectory() as tmp:
        original = Path(tmp)/'original.mp4'
        for v in items:
            k = v['variant']
            if k not in SCENES:
                continue
            frames = [] if seed==1504028 and k in ('reanuda','parcial') else None
            with patch.object(subprocess,'Popen',lambda cmd,**kw:Tee(cmd,original,frames,**kw)):
                r = hand.render(v,HIGH/'clips')
            assert sha256(original.read_bytes()).hexdigest()==before[k]['sha256'],(seed,k)
            if frames is not None:
                proof[k] = np.array([np.frombuffer(a,dtype='uint8') for a in frames])
            path = HIGH/'clips'/(r['key']+'.mp4')
            t,im,raw = decode(path)
            rest = initial_frame(path)
            save_track(HIGH/(r['key']+'.npz'),read(t,im,raw,rest))
            old = measure(t,im,raw,rest)[0]['47']
            rows.append(job((HIGH,dict(r,crf=12,original_crf=v['crf'],cuts={'10':{'47':old}}))))
    if proof:
        a,b = (proof[v] for v in ('reanuda','parcial'))
        delta = np.abs(a.astype('i2')-b)
        frames = np.flatnonzero((delta>0).any(axis=1))
        assert len(frames)
        result = dict(raw_unequal_frames=len(frames),raw_changed_channels=int((delta>0).sum()),
            max_change=int(delta.max()),first_diff_s=float(frames[0]/r['fps']-r['start']),
            frames=len(a),original_equal=before['reanuda']['sha256']==before['parcial']['sha256'])
        result['crf12_equal'] = rows[2]['sha256']==rows[3]['sha256']
        result['raw_hash'] = {k:sha256(v.tobytes()).hexdigest() for k,v in proof.items()}
        save(HIGH/'prueba.json',result)
        print(result,flush=True)
    save(dest,rows)

if __name__=='__main__':
    sealed()
    (HIGH/'clips').mkdir(exist_ok=True,parents=True)
    tag = HIGH/'sello'
    h = sha256(Path(__file__).read_bytes()).hexdigest()
    if not tag.exists():
        tag.write_text(h)
    assert tag.read_text()==h
    start = time.monotonic()
    keys = sorted(SENSOR[1],key=lambda k:k!=1504028)
    with ProcessPoolExecutor(int(os.getenv('NCPU','8'))) as pool:
        for i,_ in enumerate(pool.map(work,keys),1):
            if i%12==0:
                print(i,round(time.monotonic()-start,1),flush=True)
