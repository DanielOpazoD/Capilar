"""Análisis exploratorio a tiempos fijos, sin reajustar el lector ni sus umbrales."""
import numpy as np
from bancos132 import CACHE, ROOT, folder, read, write


def main():
    rows=read(ROOT/'r137/LecturasEstres.json')
    rr={(r['seed'],r['slot']):r for r in rows}
    f=np.load(CACHE/'trayectorias/estres.npz')
    ix={k:i for i,k in enumerate(f['keys'])}
    u=np.load(folder('estres137')/'134.npz')
    hands=sorted({r['seed'] for r in rows})
    values=[]
    # Comparación a un mismo instante del perfil para cada gemelo.
    for h in hands:
        for j in range(0,8,2):
            a,b=[rr[h,j+k] for k in (0,1)]
            assert 6 <= a['T'] < 8 and b['T'] is None
            ia,ib=a['idx'],b['idx']
            assert ia is not None and ib is not None
            x=f['recovery'][ix[a['key']]]-f['recovery'][ix[b['key']]]
            shift=np.array([r['onset']-r['start'] for r in (a,b)])
            for i in (21,25,29,33):
                center=.5+.25*i
                end=center+.125+shift.max()
                assert center+1+shift.max() <= 10
                q=u['q'][[ia,ib],i,2,1]
                p=u['prob'][[ia,ib],i,2,0]
                # Conservar desfase del seguimiento como parte del error del lector.
                diff=np.interp(center+1,f['seconds'],x)
                same=np.max(np.abs(x[f['seconds'] <= end])) < 1e-6
                values.append([h, j, center, diff, q[1]-q[0], p[0]-p[1],
                               same, abs(shift[0]-shift[1])])
    v=np.asarray(values)
    assert v.shape==(1536,8)
    out={}
    for t in np.unique(v[:,2]):
        z=v[v[:,2]==t]
        def rank(d):
            return np.where(abs(d)<1e-6,.5,(d>0).astype(float))
        def summarize(z):
            if not len(z): return None
            correct=rank(z[:,4])
            hand=np.array([correct[z[:,0]==h].mean() for h in np.unique(z[:,0])])
            rng=np.random.default_rng(136)
            interval=np.quantile(rng.choice(hand,(10000,len(hand))).mean(1),[.025,.975])
            return dict(n=len(z), hands=len(hand), gap=float(z[:,3].mean()),
                        estimate=float(z[:,4].mean()), win=float(hand.mean()),
                        ci=interval.tolist(), probWin=float(rank(z[:,5]).mean()),
                        ties=int((correct==.5).sum()),maxShift=float(z[:,7].max()))
        out[str(t)]=dict(all=summarize(z),same=summarize(z[z[:,6]==1]),
                         different=summarize(z[z[:,6]==0]))
    write(ROOT/'r137/Gemelos.json',out)
    for t,r in out.items():print(t,r['all'],r['same'] and r['same']['n'])


if __name__=='__main__':
    main()
