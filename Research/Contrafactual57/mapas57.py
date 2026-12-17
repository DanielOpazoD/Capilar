"""Ilustraciones de tres estados con idéntica mano, cámara y luz. Selección posterior a las métricas."""
import json
import numpy as np
from banco57 import HERE,OUT,pool_init
from banco_gradiente57 import FOLDER,NEW
from gradiente57 import ALL,grids,signals,field
from patrones57 import source,infer,seal

def generate():
    pool_init()
    seal()
    z,q = source('reserva')
    pred = infer(z)
    index = {(s,d,l):i for i,(s,d,l) in enumerate(zip(q['seed'],q['side'],q['label']))}
    triplets = [(int(s),int(d),[index[s,d,k] for k in (0,2,1)]) for s,d,l in index
                if l==0 and (s,d,1) in index and (s,d,2) in index]
    with np.load(FOLDER/'reserva.npz') as f:
        time = f['b'][:,:,0]
        data = signals(f['u'],f['a'],f['b'])
    confidence,th = pred['tejido']['adaptativa49']
    final,b = pred['completo']['adaptativa49']
    choices = []
    def example(title,score,subset):
        s,d,ids = max((r for r in triplets if subset(*r) and not any(p['seed']==r[0] for p in choices)),
                      key=lambda r:score(r[2]))
        folder = NEW['doble' if s>=1588001 else 'luz'][0]
        raw = json.loads((folder/f'{s}.json').read_text())
        items = []
        for i in ids:
            r = next(r for r in raw if r['key']==q['keys'][i])
            with np.load(folder/(r['key']+'.npz')) as track:
                onset = json.loads(str(track['m']))['onset']
            modes = {}
            for name,j in grids(data[i]).items():
                a,_,edges,_,w = field(data[i],j)
                _,light,color = edges
                projection = (light*color).sum(1)/(1.+(light**2).sum(1))
                isolated = a[2]-projection[:,None]*(a[1]-(a[1]@w)[:,None])
                signal = np.concatenate([a,isolated[None]])
                values,limit = pred['tejido'][name]
                modes[name] = dict(ids=j.tolist(),signal=signal.astype(float).round(3).tolist(),
                      average=(signal@w).round(3).tolist(),score=float(values[i]),threshold=limit)
            items.append(dict(times=(time[i]+onset-r['start']).tolist(),modes=modes,
                     key=r['key'][:8],truth=r['T'],kind=r['variant'],peak=r['peak56']))
        print(title,s,d,confidence[ids].round(3),final[ids].round(3))
        choices.append(dict(title=title,seed=s,items=items,direction=d))
    example('Respuesta con un destello',lambda j:min(confidence[j[:2]])-confidence[j[2]],lambda s,d,j:s<1588001)
    example('Respuesta con dos destellos',lambda j:confidence[j[0]]-confidence[j[2]],lambda s,d,j:s>=1588001)
    example('Señal difícil',lambda j:confidence[j[2]]-confidence[j[0]],lambda *args:True)
    example('Recuperación parcial',lambda j:final[j[1]]-final[j[0]],lambda *args:True)
    page = (HERE/'Gradientes.html').read_text()
    packet = dict(cases=choices,xy=ALL.tolist())
    (OUT/'Gradientes.html').write_text(page.replace('/*MAPAS*/',json.dumps(packet,allow_nan=False,separators=(',',':'))))

if __name__=='__main__':
    generate()
