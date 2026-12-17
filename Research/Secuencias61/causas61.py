"""Repetición diagnóstica posterior al bloqueo. No entrena ni selecciona."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from unittest.mock import patch
from pathlib import Path
import tempfile
from resolver61 import *
from banco61 import sim,field,schedule,pool_init
from pixeles61 import observe
from candidato60 import visit,decide

def repeat(task):
    name,row,filter_name,crf=task
    seed=row['seed']
    with patch.dict(sim.prev.old.BANK,banco61=(ROOT/name,range(seed,seed+1))):
        sample=list(sim.series('banco61',seed))[2+seed%2]
    hand,_,spot,axis=sim.geometry(sample,0.)
    rng=np.random.default_rng([611,seed])
    cfg=dict(sample,delay54=float(rng.uniform(.10,.75)),direction=float(rng.uniform(-np.pi,np.pi)),
             tau54=2.,shape54=1.,wave=True,spot_xy=spot.tolist(),axis_xy=axis.tolist(),
             power61=float(rng.uniform(.8,1.85)))
    if name=='estres':
        cfg.update(crf=int(rng.choice([23,27])),power61=float(rng.uniform(.7,2.15)),
                   spec=True,sweep=float(rng.uniform(.18,.48)),peak=float(rng.uniform(7.4,9.65)))
    entry=next(v for v in schedule(name,seed) if v[1]==row['T'])
    kind,x,virtual,limit=entry
    cfg.update(key=row['key'],law61=kind,goal=x,virtual=virtual,limit61=limit)
    if filter_name=='sinReflejo':
        cfg.update(spec=False,sweep=0.)
    if filter_name=='sinMovimiento':
        cfg.update(roll51=0.,zoom51=0.,move=0.,rotation=False)
    if filter_name=='sinAdaptacion':
        cfg.update(auto=False,wb=0.,pulse=0.,flicker=0.)
    if crf is not None:cfg.update(crf=crf)
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        with patch.object(sim,'fields',field):
            record=sim.render(hand,cfg,Path(tmp),sim.CameraMotion(cfg))
        if filter_name=='original' and crf is None:assert record['sha256']==row['sha']
        path=Path(tmp)/(row['key']+'.mp4')
        z,reason=observe(path)
        e,d=decide(*visit(path),'60')
    result=dict(bank=name,key=row['key'],variant=filter_name,crf=cfg['crf'],spec=bool(cfg['spec']),
           T=x,start=cfg['start'],base=e['t90'] if e else None,prior=d['why'],reason=reason)
    return result,z

def main(names):
    assert seal()==(HERE/'candado.sha256').read_text().strip()
    jobs=[]
    for name in names:
        rows=json.loads((ROOT/(name+'0.json')).read_text())
        extras=json.loads((ROOT/(name+'-adicionales.json')).read_text())
        for ext in extras:
            if not ext['T'] or abs(ext['T']-ext['new']['t90'])<.5:continue
            row=next(r for r in rows if r['key']==ext['key'])
            for v in ['original','sinReflejo','sinMovimiento','sinAdaptacion']:
                if v=='sinReflejo' and not row['spec']:continue
                for crf in ([None,12] if v=='sinReflejo' else [None,12,22,27] if v=='original' else [None]):
                    if row['crf']==crf:continue
                    jobs.append((name,row,v,crf))
    with ProcessPoolExecutor(3,initializer=pool_init) as pool:
        items=list(pool.map(repeat,jobs))
    if items:
        policy=json.loads((HERE/'Politica.json').read_text())['selected']
        assert policy['family']=='temporal'
        seen=[z for _,z in items if z is not None]
        obs={k:np.stack([z[k] for z in seen]) for k in ('x','q','rest','support')}
        g=optical(**obs)
        q=summary(read_net(obs['x'],weights()[:4]))
        admitted=choose(q,g,policy)
        j=0
        for r,z in items:
            if z is None:continue
            r.update(t0=z['onset'],estimate=float(q['estimate'][j]),sd=float(q['sd'][j]),
                      score=float(q['score'][j]),reference=bool(g['ok'][j]),wouldPass=bool(admitted[j] and
                        allow(r['prior']) and r['base'] is None))
            print(r['bank'],r['variant'],r['crf'],round(r['T'],2),r['estimate'],round(r['score'],3),
                    r['wouldPass'],flush=True)
            j+=1
    save(HERE/('Causas-'+names[0]+'.json'),[r for r,_ in items])
if __name__=='__main__':
    import sys
    torch.set_num_threads(1)
    main(sys.argv[1:])
