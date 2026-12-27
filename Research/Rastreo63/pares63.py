"""Contrafactuales complementarios por mano, separados de calibración y del examen primario."""
from banco63 import (ROOT,SETS,design,render,read,labels,visit,decide,pack,pool_init,ProcessPoolExecutor,
                     sha256,Path,json,np,os)
SETS['pares']=(1907001,64)
VIEWS=('original','sin señal','sin giro local','mate','giro contrario','desfasado','saturado')

def work(seed):
    folder=ROOT/'pares'
    cfg,hand=design('giro',seed)
    rng=np.random.default_rng([63801,seed])
    y=float(rng.uniform(6.,9.2))
    kind=['simple','doble','pausa'][seed%3]
    rows=[];data=[]
    for j,view in enumerate(VIEWS):
        key=sha256(f'63/{seed}/{j}'.encode()).hexdigest()[:24]
        rec=dict(cfg,key=key,law61=kind,goal=y,virtual=y,limit61=.11)
        if j==1:rec.update(law61='nulo',goal=None,virtual=2.)
        if j==2:rec.update(tilt=0.,depth62=0.)
        if j==3:rec.update(sweep=0.,shine62=0.,spot=0.)
        if j==4:rec.update(tilt=-cfg['tilt'])
        if j==5:rec.update(peak62=cfg['peak62']-3.5,peak=cfg['peak']-3.5)
        if j==6:rec.update(sweep=2.1,radius=13.,shine62=.65,peak=y,peak62=y,light_seconds=.74)
        meta,cam,truth=render(folder/'clips',hand,rec)
        path=folder/'clips'/(key+'.mp4')
        row=dict(key=key,sha=meta['sha256'],seed=seed,kind=rec['law61'],start=rec['start'],T=rec['goal'],
                  view=view,glove=bool(hand.glove),spec=j!=3,dynamic=j!=2,crf=rec['crf'],fps=rec['fps'])
        e,info=decide(*visit(path),'60')
        row.update(base={k:float(e[k]) for k in ('onset','at','t90')} if e else None,why=info['why'])
        obs,row['reason']=read(path)
        if obs:
            f,a,unit=labels(rec,hand,cam,truth,obs['geom'])
            item={k:obs[k] for k in ('z','zr','x','rest','q','support','visible','qr')}
            data.append(dict(item,index=j,y=rec['goal'] or -1.,aux=a,flow=f,unit=unit))
            row.update(onset=obs['onset'],at=obs['at'])
        rows.append(row)
    if data:np.savez(folder/f'{seed}.npz',**{k:np.stack([v[k] for v in data]) for k in data[0]})
    (folder/f'{seed}.json').write_text(json.dumps(dict(rows=rows)))

if __name__=='__main__':
    (ROOT/'pares/clips').mkdir(parents=True,exist_ok=True)
    first,n=SETS['pares']
    with ProcessPoolExecutor(int(os.getenv('NCPU','4')),initializer=pool_init) as pool:
        for i,_ in enumerate(pool.map(work,range(first,first+n))):
            if i%8==7:print(i+1,flush=True)
    pack('pares')
