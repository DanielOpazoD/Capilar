"""Panel portátil con todos los videos del ensayo final. Sin dependencias de red."""
from pathlib import Path
import base64
import json
import sys
from hashlib import sha256
from evaluar26 import group_by_scene
from validar28 import load
from recuperacion28 import register,NAME,TAGS


def write(h,out):
    register()
    groups=group_by_scene(load(h))
    results=json.loads((out/'Correccion.json').read_text())
    cases=[]
    for g in groups:
        r=g['AA']
        cfg=r['cfg']
        scene=dict(index=r['group']+1,camera=r['camera'],glove=cfg['glove'],neighbor=cfg['neighbor'],
                   shifted=r['shifted'],onset=r['onset'],t90=cfg['t90'],videos={})
        for tag in TAGS:
            a=g[tag]
            data=(h/NAME/'clips'/(a['key']+'.mp4')).read_bytes()
            if sha256(data).hexdigest()!=a['hash']:
                raise ValueError('Video modificado')
            p=a['p']
            scene['videos'][tag]=dict(id=a['key'],control=a['control'],tip=a.get('bump'+tag[0]),
                                     shaft=a.get('bump'+tag[1]),base64=base64.b64encode(data).decode(),
                                     **{k:p.get(k) for k in ['clean','combined','transient','flash','sharedC',
                                                            'guardD','strictD','doubleD','shaftC','baseWeight']})
        cases.append(scene)
    bundle=dict(results=results,cases=cases,summary=json.loads((out/'Resumen.json').read_text()))
    raw=Path(__file__).with_name('visor28.html').read_text()
    (out/'Capilar.html').write_text(raw.replace('@@DATA@@',json.dumps(bundle,separators=(',',':'),allow_nan=False)))


if __name__=='__main__':
    write(*map(Path,sys.argv[1:3]))
