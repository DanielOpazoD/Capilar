"""Visor autónomo. Las escenas se muestrean por número, sin filtrar por rendimiento."""
from hashlib import sha256
from pathlib import Path
import base64
import sys
import json

from evaluar26 import group_by_scene
from integridad29 import cases
from inverso29 import register
from variable29 import register as supplemental
from inicio29 import register as common
from calibrar29 import interval


def write(g,out):
    register()
    supplemental()
    common()
    params=json.loads((g/'modelo29.json').read_text())
    results=json.loads((out/'Resultados.json').read_text())
    results['colas29']=json.loads((out/'DosFases.json').read_text())
    results['inicio29']=json.loads((out/'InicioComun.json').read_text())
    results['sensor29']=json.loads((out/'Sensor.json').read_text())
    gallery=[]
    for name in ('lentos','inverso','colas29','inicio29'):
        groups=group_by_scene(cases(g,name))
        step=13 if name=='inicio29' else len(groups)//20
        for group in groups[::step]:
            first=next(iter(group.values()))
            cfg=first['cfg']
            scene=dict(series=name,index=first['group'][1]+1,camera=first['camera'],neighbor=cfg['neighbor'],
                       glove=cfg['glove'],onset=first['onset'],shifted=first['shifted'],videos={})
            for tag,r in group.items():
                clip=(g/name/'clips'/(r['key']+'.mp4')).read_bytes()
                if sha256(clip).hexdigest()!=r['hash']:
                    raise ValueError('MP4 alterado')
                p=r['p']
                scene['videos'][tag]=dict(id=r['key'],control=r['control'],t=None if r['control'] else r['cfg']['t90'],
                          mode=r.get('tempo') or int(r['lit']),base64=base64.b64encode(clip).decode(),
                          interval=interval(p,params),**{k:p.get(k) for k in ['clean','time29','strict29']})
            gallery.append(scene)
    bundle=dict(results=results,cases=gallery)
    raw=Path(__file__).with_name('visor29.html').read_text()
    encoded=json.dumps(bundle,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')
    (out/'Capilar.html').write_text(raw.replace('@@DATA@@',encoded))
    print('Visor',len(gallery),'escenas',sum(len(g['videos']) for g in gallery),'clips')


if __name__=='__main__':
    write(*map(Path,sys.argv[1:3]))
