"""Prueba posterior en el examen. Ponderación específica, sesgo y pesos intercambiados."""
from concurrent.futures import ProcessPoolExecutor
import json,os
import numpy as np
from banco60 import HERE,ROOT,files,save,pool_init
from examen60 import main,results,sealed
from candidato60 import prev,earlier,BASE,proxies,register,infer,blend

def one(job):
    key,r = job
    path = files(ROOT/key,r)[0]
    t,im,raw = prev.decode(path)
    m,v,l,x,w = [r[k] for k in ('reader','obs56','obs57','x','w')]
    e,_ = earlier(m,v,l,x,w,BASE)
    c,f,g = (np.asarray(k)[None] for k in proxies(m,e,v,l,x,w))
    a = register(t,raw,prev.read(t,im,raw,prev.initial_frame(path)),w['at'])
    clocks,pred,_,_ = infer(a,w,c,f,g,True)
    age,weights,_,_ = blend(clocks,pred)
    view = r['pack']['local']
    assert np.allclose(weights[0],view['weights'],atol=1.e-9,rtol=0)
    assert abs(age[0]-view['age'])<1.e-9
    assert abs(e['at']-w['at'])<1.e-7 and abs(e['onset']-w['onset'])<1.e-7
    return (r['seed'],r['T'],clocks[0],weights[0],pred[0,0],
            w['at']-w['onset'],r['predictions']['60']['value']['t90'])

def report(samples):
    rows = sorted(samples,key=lambda v:v[0])
    seed,t,c,w,bias,end,issued = [np.asarray(v) for v in zip(*rows)]
    base = c[:,0]
    shift = 1.1*bias-.075*np.clip((base-1.5)/4.,0.,1.)
    def estimate(weight,offset=shift):
        step = .45*(weight*(c-c[:,:1])).sum(1)+offset
        z = base+np.clip(step,-.54,.54)
        return np.where((z>0)&(z<=np.minimum(end,10.)),z,base)
    assert np.allclose(estimate(w),issued,atol=1.e-9,rtol=0.)
    fixed = np.asarray(json.loads((HERE/'datos/Desarrollo.json').read_text())['a0']['pesos_medios'])
    assert abs(fixed.sum()-1.)<1.e-8
    strategies = dict(lector59=base,solo_correccion=estimate(w*0),
        solo_ponderacion=estimate(w,0.),pesos_fijos=estimate(fixed),individual=issued)
    hands,count = np.unique(seed,return_counts=True)
    ids = np.repeat(np.arange(len(hands)),count)
    rng = np.random.default_rng(601711)
    def blocks(arr):
        return np.bincount(ids,weights=arr)
    draws = rng.multinomial(len(hands),[1./len(hands)]*len(hands),size=4000)
    n = draws@count
    def test(z):
        err,ref = abs(z-t),abs(issued-t)
        delta = draws@blocks(ref-err)/n
        hit = draws@blocks((ref<.5).astype(float)-(err<.5))
        return dict(mae=float(err.mean()),aciertos=int((err<.5).sum()),
               ic_mae_individual_menos_opcion=np.quantile(delta,[.025,.975]).tolist(),
               ic_aciertos_individual_menos_opcion=np.quantile(hit,[.025,.975]).tolist())
    # Desplazamiento circular por videos agrupados por mano. Evita
    # transferir los pesos entre dos tomas de la misma identidad.
    shuffled = []
    for i in range(int(count.max()),len(rows)-int(count.max())+1):
        assert (np.roll(seed,i)!=seed).all()
        err = abs(estimate(np.roll(w,i,axis=0))-t)
        shuffled.append([err.mean(),(err<.5).sum()])
    return dict(n=len(t),manos=len(hands),resultados={k:test(z) for k,z in strategies.items()},
            intercambios=len(shuffled),promedio_mae_aciertos=np.mean(shuffled,axis=0).tolist(),
            percentiles=np.percentile(shuffled,[2.5,97.5],axis=0).tolist())

if __name__=='__main__':
    h = sealed()
    jobs = [(k,r) for k in main.EXAMS for r in results(ROOT,k,h)
            if r['predictions']['59']['ok'] and r.get('pack')]
    with ProcessPoolExecutor(int(os.getenv('NCPU','4')),initializer=pool_init) as pool:
        samples = list(pool.map(one,jobs,chunksize=3))
    out = report(samples)
    print(out)
    save(HERE/'datos/Asignacion.json',dict(sello=h,**out))
