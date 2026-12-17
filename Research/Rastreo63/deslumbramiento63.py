"""Sonda óptica independiente sin emisión. Compara la red intacta con una resta especular moderada."""
import json
import numpy as np
import torch
from inferir63 import HERE,ROOT,paths,save,read,cached,predict,old,estimate
from ajustar63 import verify

@torch.inference_mode()
def subtract(x,raw):
    from torch.nn.functional import grid_sample
    # Interpolar el mapa predicho a la posición de cámara donde se observó cada muestra.
    # No se rellena ningún píxel recortado. La estimación nunca entra en una lectura.
    h,w=32,24
    grid=torch.stack(torch.meshgrid(torch.linspace(-1+1/h,1-1/h,h),torch.linspace(-1+1/w,1-1/w,w),indexing='ij'),-1).flip(-1)
    out=[]
    for j in range(0,len(x),12):
        sl=slice(j,j+12)
        rgb=torch.from_numpy(x[sl]).float().reshape(-1,h,w,3)
        field=torch.from_numpy(raw['flow'][sl]).reshape(-1,8,6,2).permute(0,3,1,2)
        spec=torch.from_numpy(raw['spec'][sl]*raw['valid'][sl]).reshape(-1,1,8,6)
        def at(v,g):return grid_sample(v,g,align_corners=False,padding_mode='border').permute(0,2,3,1)
        m=grid.expand(len(rgb),-1,-1,-1)
        g=m
        for _ in range(3):g=m-at(field,g)/torch.tensor([w/2,h/2])
        light=at(spec,g)
        intensity=(rgb/255.).pow(2.2)
        # Acotar la sustracción para no crear colores saturados por inversión.
        subtractable=torch.minimum(light*.8,intensity.amin(-1,True)*.7)
        corrected=(intensity-subtractable).clamp(0.,1.).pow(1./2.2)*255.
        clean=torch.where(rgb.amax(-1,True)>=248,rgb,corrected)
        out.append(clean.round().byte().numpy().reshape(-1,64,h,w,3))
    return np.concatenate(out)

def main():
    verify()
    torch.set_num_threads(2)
    rows,z=read('coincide',True)
    branch=cached('coincide','fin')
    result=predict(subtract(z['z'],branch),paths(),old.DEVICE)
    assert z['z'].dtype==np.uint8
    idx={(rows[i]['seed'],rows[i]['view']):j for j,i in enumerate(z['index'])}
    ids=sorted(set(a for a,b in idx))
    pairs=[(idx[i,'sin barrido'],idx[i,'en el cruce']) for i in ids if all((i,k) in idx for k in ('sin barrido','en el cruce'))]
    a,b=np.array(pairs).T
    y=z['y'][a]
    assert np.all(y==z['y'][b]) and np.all(y>0)
    t=estimate(branch)['estimate']
    t2=estimate(result)['estimate']
    def stats(t):
        diff=np.abs(t-y)
        return dict(n=len(y),hit=int(np.sum(diff<.5)),mae=float(np.mean(diff)),median=float(np.median(diff)))
    out=dict(mate=stats(t[a]),original=stats(t[b]),subtracted=stats(t2[b]),closer=int((abs(t2[b]-y)<abs(t[b]-y)).sum()))
    print(out,flush=True)
    save(HERE/'Sonda.json',out)
if __name__=='__main__':main()
