"""Tres huellas en la misma mano, con centro verdadero y centros del lector."""
from base64 import b64encode
from hashlib import sha256
import cv2 as cv
from contraste_centro50 import load,effect,HERE,ROOT,OUT,SHIFTS,json,np
from centro50 import geometry,motion,FOLDER
from banco45 import load_track
from malla50 import lattice,frame

def example(seed):
    _,groups = load('desplazado')
    g = groups[seed,'camara']
    rows = json.loads((FOLDER/f'{seed}.json').read_text())
    clips = []
    for row in rows:
        if row['variant']!='camara':
            continue
        dx = row['shift']
        pos = g[dx]
        m = pos['geo']
        z = load_track(FOLDER/(row['key']+'.npz'))
        b = frame(z)
        ids = (z['at']<=b['at']+1.e-7)&(z['support']>=.4)&(z['spread']<1.25)
        t = z['at'][ids]-row['start']
        loc = lattice(z['m'])[544]+z['delta'][ids]
        shifts = motion(t,row)
        times = np.c_[t,loc,shifts].round(5).tolist()
        _,field,spot,axis = geometry(row,dx)
        contours = cv.findContours((field>=.5).astype('uint8'),cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)[0]
        edge = (max(contours,key=cv.contourArea).reshape(-1,2)+.5)*90./row['width']-.5
        movie = (FOLDER/'clips'/(row['key']+'.mp4')).read_bytes()
        assert sha256(movie).hexdigest()==row['sha256']
        clips.append(dict(src='data:video/mp4;base64,'+b64encode(movie).decode(),axis=axis.tolist(),
                  spot=spot.tolist(),rot=z['m']['pose'][2],r=m['radius'],fps=row['fps'],
                  offset=pos['diagnostic']['delta'],edge=edge.tolist(),timing=times,start=row['start']))
    return dict(seed=seed,fingers=rows[0]['n'],glove=rows[0]['glove'],T=rows[0]['T'],
                clips=clips,score=effect(g).tolist())

if __name__=='__main__':
    data = [example(k) for k in (1511094,1511067,1511025)]
    (OUT/'Centro.html').write_text((HERE/'Centro.html').read_text().replace('/*DATOS*/',
          json.dumps(data,separators=(',',':'),ensure_ascii=False,allow_nan=False)))
