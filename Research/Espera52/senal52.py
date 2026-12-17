"""Una sola huella fijada con el prefijo. Las visitas tardías no vuelven a localizarla."""
import numpy as np
from seguir51 import motion,track,sample,frames,lattice,CORE,EPS
from curvas51 import temporal,veto,observe,deadline,checkpoint
from rasgos50 import describe

def dense(rgb,stamps,onset,at):
    """Contrastes de 49 posiciones fijas y dos controles. La cola no define el T90."""
    raw = 100.*np.log(rgb.clip(.025,.98))
    raw -= np.median(raw[-9:],axis=0)
    ref1,ref2 = np.median(raw[:,49:117],1),np.median(raw[:,-68:],1)
    r,g,b = (raw[:,:49]-.5*(ref1+ref2)[:,None]).transpose(2,0,1)
    c = .45*g+b-1.45*r
    # Cada posición conserva su peso durante toda la lectura.
    ok = np.all((rgb[:,:49]>.025)&(rgb[:,:49]<.97),2).mean(0)>=.96
    w = ok/(1.+(np.ptp(r,axis=0)/8.)**2)
    w = w/np.maximum(.01,w.sum())
    moments = (c-c@w[:,None])@((CORE*w[:,None]))
    inside = np.linalg.norm(CORE,axis=1)<=.249
    rr = r@w
    s = np.c_[c@w,np.median(c,1),(g-r)@w,(b-r)@w,rr,np.std(r,1),np.std(c,1),
         np.median(c[:,inside],1),np.median(c[:,~inside],1),moments,ref1-ref2,
         (c@w)-rr,((c*w)*r).sum(1)-rr*(c@w)]
    time = np.linspace(.6,at-onset-.14,91)
    u = np.stack([np.interp(time,stamps-onset,col) for col in s.T],1)
    return u.astype('f')

def points(v,shift):
    return np.vstack([shift+v['r']*CORE@v['turn'],v['shaft']])

def extra_signal(path,z,d):
    m = z['m']
    end = float(d['at'])
    result = frames(path,end,m['onset']+.40,m['index'])
    if not result:
        raise ValueError('No se reprodujo el registro inicial')
    t,images,_,_ = result
    idx = abs(t[:,None]-d['stamps']).argmin(0)
    assert abs(t[idx]-d['stamps']).max()<=.002
    v = dict(d,shaft=lattice(m)[1089:]-d['base'])
    rgb,_ = sample([images[i] for i in idx],d['mat'],points(v,d['shift']))
    return dense(rgb,d['stamps'],m['onset'],end)

def later(path,z,d,end):
    v = motion(path,z,end)
    if not v:
        return
    m = z['m']
    assert np.allclose(d['base'],v['base']) and np.allclose(d['turn'],v['turn'])
    k = len(d['mat'])
    assert np.allclose(d['mat'],v['mat'][:k],rtol=0.,atol=1.e-5)
    # La posición en el marco del tejido se conserva aunque el nuevo máximo se desplace.
    data = track(v,d['shift'])
    if not data:
        return
    rgb,rest,ix = data
    s,good = temporal(rgb)
    if good<.72 or not np.isfinite(s).all():
        return
    ids = v['ids']
    aux = [good,float((v['mat'][:,4]>0.).mean()),np.median(z['support'][ids]),
           np.median(z['spread'][ids]),v['end'],m['confidence']]
    x = np.r_[describe(s[None])[0],aux].astype('f')
    g = np.zeros((3,564),dtype='f')
    has = rest is not None and np.isfinite(z['rest']).all()
    if has:
        prev = np.median(z['rgb'][ids[ix],:86],1)
        has = np.isfinite(prev).all()
        if has:
            g = veto(prev,z['rest'][:86],rgb,rest)
    a,_ = sample(v['images'],v['mat'],points(v,d['shift']))
    return dict(at=end,onset=m['onset'],u=s,x=x,g=g,has=bool(has),
        dense=dense(a,z['at'][ids],m['onset'],end),stamps=z['at'][ids],mat=v['mat'])

def capture(path,z,e,first=None):
    at = deadline(z,e)
    if at is None:
        return {},'sin fecha'
    if first is None:
        d,reason = observe(path,z,at)
    else:
        d,reason = first,str(first['reason'])
    if not d or 'x' not in d:
        return {},reason
    assert abs(float(d['at'])-at)<EPS
    a = dict(x=d['x'][0],u=d['series'][0],g=d['g'][0],at=at,onset=float(d['onset']),
             has=bool(d['has']),dense=extra_signal(path,z,d),stamps=d['stamps'],mat=d['mat'])
    out = dict(shift=d['shift'],base=d['base'],radius=d['r'],spread=d['spread'],votes=d['votes'])
    out.update({'a_'+k:v for k,v in a.items()})
    stop = checkpoint(z)
    if stop is not None and stop>at+EPS:
        b = later(path,z,d,stop)
        if b:
            out.update({'b_'+k:v for k,v in b.items()})
    return out,reason

def visit(d,side):
    prefix = side+'_'
    return {key[2:]:value for key,value in d.items() if key.startswith(prefix)}
