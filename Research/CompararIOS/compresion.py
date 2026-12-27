"""Prueba condicional de recodificación. No es una segunda muestra independiente."""
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from lote import NAME, outside, read_group, require


def times(movie):
    result = subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
        'frame=best_effort_timestamp_time','-of','json',movie])
    return [float(row['best_effort_timestamp_time']) for row in json.loads(result)['frames']]


PROFILES = {
    'hevc': ['-c:v','libx265','-tag:v','hvc1','-preset','ultrafast','-crf','16',
             '-x265-params','log-level=error:pools=1:frame-threads=1'],
    'h264': ['-c:v','libx264','-preset','fast','-threads','2','-crf','16'],
    'sin_perdida': ['-c:v','libx265','-tag:v','hvc1','-preset','ultrafast',
                    '-x265-params','log-level=error:pools=1:frame-threads=1:lossless=1'],
}


def digest(movie):
    data = subprocess.check_output(['ffmpeg','-nostdin','-loglevel','error','-i',movie,
                                    '-an','-pix_fmt','yuv420p','-f','rawvideo','-'])
    return hashlib.sha256(data).hexdigest()


def encode(job):
    profile, src = job
    dst = Path(profile, src.name)
    subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-n','-i',src,'-map','0:v:0','-an',
        *PROFILES[profile],'-pix_fmt','yuv420p','-fps_mode','passthrough',dst], check=True)
    before, after = times(src), times(dst)
    require(len(before) == len(after) and before and max(abs(x-y) for x,y in zip(before,after)) < .0001, 'Reloj')
    if profile == 'sin_perdida':
        require(digest(src) == digest(dst), 'Diferencia al recuperar los planos YUV')
    return dst


def run(profile):
    labels = {r['id']: r for r in csv.DictReader(Path('build',NAME+'.csv').open())}
    base = [r for r in map(json.loads,Path(NAME+'.jsonl').open()) if r.get('point') and not r['blocked']
            and labels[r['id']]['registro'] == 'completo']
    print(profile, flush=True)
    Path(profile).mkdir()
    with ThreadPoolExecutor(4) as workers:
        copies = list(workers.map(encode, [(profile,Path('build',NAME,r['id']+'.mp4')) for r in base]))
    results = read_group((Path('Lote.app/Contents/MacOS/Lote'), copies))
    record = Path(profile+'.jsonl')
    with record.open('x') as out:
        for b,r in zip(base,results):
            require(b['id'] == r['id'], 'Pareja incorrecta')
            ref = float(labels[b['id']]['t90_visible'])
            show = bool(r.get('point') and not r['blocked'])
            info = dict(id=b['id'], original=b['t90'], nueva_cifra=show, lectura='t90' in r and not r.get('blocked'),
                        visible=r['t90'] if show else None, anterior_en_margen=not outside(b['t90'],ref),
                        nueva_en_margen=show and not outside(r['t90'],ref))
            print(json.dumps(info), file=out)
    pairs = list(map(json.loads,record.open()))
    print('Originales',len(pairs))
    for key in ('lectura','nueva_cifra','anterior_en_margen','nueva_en_margen'):
        print(key,sum(r[key] for r in pairs))
    changes = [abs(r['original']-r['visible']) for r in pairs if r['nueva_cifra']]
    if changes:
        print('Cambio absoluto medio y máximo entre cifras',sum(changes)/len(changes),max(changes))


if __name__ == '__main__':
    for profile in sys.argv[1:] or PROFILES:
        if profile not in PROFILES:
            raise SystemExit('Perfil desconocido')
        run(profile)
