"""Genera un visor HTML sin red y un vídeo lateral con dos cámaras virtuales."""
import base64
import json
import subprocess
from pathlib import Path
import sys
import cv2 as cv
import numpy as np
from escena import Scene
from fisica import remaining

HERE = Path(__file__).parent


def jpeg(rgb):
    ok, data = cv.imencode('.jpg',rgb[:,:,::-1],[cv.IMWRITE_JPEG_QUALITY,87])
    if not ok:
        raise RuntimeError('JPEG')
    return 'data:image/jpeg;base64,'+base64.b64encode(data).decode('ascii')


def views():
    frames = []
    for yaw in range(-48,49,6):
        s = Scene(w=180, yaw=yaw, neighbor=False,auto=False,pitch=-6)
        rgb = s.render(.4)
        mask = np.isfinite(s.depth)
        normals = 255*(s.n*[.5,.5,-.5]+.5)
        depth = np.clip((134-s.depth)/15,0,1)
        maps = [rgb,normals,depth[...,None]*[90,235,214],
                (s.weight[...,None]*[220,114,66]+[34,53,70])]
        for m in maps[1:]:
            m[~mask] = [17,32,44]
        frames.append([jpeg(np.clip(m[:240],0,255).astype('uint8')) for m in maps])
    return frames


def demo(folder):
    w = 288
    common = dict(w=w, neighbor=True, glove=True, yaw=16, pitch=-4, pigment=.078, t90=4.)
    scenes = [Scene(**common,auto=False),Scene(**common,auto=True,flash=True,lamp=True)]
    fps = scenes[0].fps
    points = []
    cmd = ['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-r',str(fps),
           '-s',f'{2*w}x{w*16//9}','-i','pipe:0','-an','-c:v','libx264','-crf','17',
           '-pix_fmt','yuv420p','-movflags','+faststart',str(folder/'Comparacion.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for j in range(18*fps):
            t = j/fps-3
            raw = [s.render(t,True) for s in scenes]
            video = np.hstack([r[0] for r in raw])
            if j%4==0:
                rgb = []
                for scene, (img,_,_) in zip(scenes,raw):
                    roi = scene.active & (scene.weight>.87)
                    rgb.append(None if scene.mask[roi].any() else round(float(img[roi,1].mean()),2))
                points.append(dict(t=round(t,4),green=rgb,gain=round(float(raw[1][2][1]),3),
                            blood=round(float(1-remaining(t,4.,1)*np.clip((t+1.5)/.32,0,1)),4),
                            frame=jpeg(cv.resize(video,(360,320),interpolation=cv.INTER_AREA))))
            proc.stdin.write(video.tobytes())
    if proc.returncode:
        raise RuntimeError('No se pudo generar el vídeo')
    return points


if __name__=='__main__':
    folder = Path(sys.argv[1])
    folder.mkdir(exist_ok=True,parents=True)
    cache = Path(sys.argv[2])
    if '--reuse' not in sys.argv:
        cache.write_text(json.dumps(dict(points=demo(folder),views=views())))
    payload = json.loads(cache.read_text())
    payload['summary'] = json.loads((HERE/'resultados.json').read_text())
    payload['layers'] = json.loads((HERE/'capas.json').read_text())
    html = (HERE/'visor.html').read_text().replace('/*DATOS*/',json.dumps(payload,allow_nan=False))
    (folder/'Laboratorio.html').write_text(html)
