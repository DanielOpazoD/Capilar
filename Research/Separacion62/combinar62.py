"""Tercera prueba. Evaluación de una regla complementaria de consenso fuera de muestra."""
import csv,json,sys
from hashlib import sha256
import numpy as np
import torch
from inferir62 import HERE,ROOT,OUT,read_bank,guard,old,weights,forward,fields,prior,inherit,LEGACY,save,digest
from reposo62 import vet,check2,lock2
from decision62 import estimate,apply,accept
from evaluar62 import table
from evaluar61 import score
from lectura61 import summary,choose
from confirmar62 import arm,write
from unionbanco62 import MIX

def lock():
    h=sha256(lock2().encode())
    for f in ('unionbanco62.py','combinar62.py','Combinacion.md'):
        h.update((HERE/f).read_bytes())
    return h.hexdigest()

def agree(a,b,g):
    t=b['estimate']
    return (choose(a,g,LEGACY)&(t>=5.5)&(t<=9.1)&(b['event']>=.80)&(b['initial']>.25)&
            (b['upper']<.10)&(np.abs(a['estimate']-t)<.50))

def check():
    check2()
    if lock()!=(HERE/'tercero.sha256').read_text().strip():raise ValueError('Cambió la regla de combinación.')

def one(name):
    rows,z=read_bank(name)
    _,first,n=MIX[name]
    assert {r['seed'] for r in rows}==set(range(first,first+n)) and len(rows)==12*n
    assert all(digest(ROOT/name/'clips'/(r['key']+'.mp4'))==r['sha'] for r in rows)
    config=arm()
    x=z['x']
    raw=forward(x,weights(),old.DEVICE)
    early=prior(x,old.DEVICE)
    np.savez(ROOT/f'pred-{name}.npz',**raw,old=early)
    a=summary(early)
    b=estimate(fields(raw,config['family']))
    g=vet(z)
    v60=[r['base'] for r in rows]
    v61=inherit(rows,z,guard(z),early)
    v62=apply(rows,z,v60,b,g,config)
    permit=agree(a,b,g)
    joint=list(v62)
    ids={i:j for j,i in enumerate(z['index'])}
    for j,i in enumerate(z['index']):
        if not permit[j] or joint[i] or not v61[i]:continue
        assert old.allow(rows[i]['why'])
        joint[i]=dict(v61[i],t90=float(.5*(a['estimate'][j]+b['estimate'][j])))
        assert 0<joint[i]['t90']<=joint[i]['at']-joint[i]['onset']<=10.
    records=[]
    for i,r in enumerate(rows):
        extra=joint[i] is not None and not v62[i]
        v=dict(banco=name,mano=r['seed'],clip=r['key'],sha256=r['sha'],tipo=r['kind'],T90_real=r['T'],
               giro=r['dynamic'],guante=r['glove'],brillo=r['spec'],complemento=int(extra))
        if v62[i]:assert v62[i]==joint[i]
        for name0,e in [('60',v60[i]),('61',v61[i]),('62',v62[i]),('union',joint[i])]:
            q=score(r,e)
            v.update({k+'_'+name0:u for k,u in zip(['T90','error','FP','acierto'],
                                      [q['seconds'],q['error'],int(q['fp']),int(q['hit'])])})
        records.append(v)
    take=[j for i,j in ids.items() if joint[i] and not v60[i]]
    if take:
        cpu=estimate(forward(x[take],weights(),device='cpu',batch=8))
        ref=summary(prior(x[take],'cpu'))
        inp={k:v[take] for k,v in g.items()}
        assert np.max(np.abs(cpu['estimate']-b['estimate'][take]))<.01
        assert (accept(cpu,inp,config)|agree(ref,cpu,inp)).all()
    return rows,v61,v62,joint,records

def compare(batch):
    rows,a,b,c,data=batch
    def new(y):return sum(r['FP_union'] and not r[y] for r in data)
    from62=[dict(r,base=q) for r,q in zip(rows,b)]
    return dict(v61=table(rows,a),revised=table(rows,b),combined=table(rows,c),increment=table(from62,c),
                newVs60=new('FP_60'),newVs61=new('FP_61'))

def run():
    check()
    torch.set_num_threads(2)
    collection=[[],[],[],[],[]]
    report={'banks':{},'hash':lock()}
    for name in MIX:
        batch=one(name)
        for target,source in zip(collection,batch):target.extend(source)
        report['banks'][name]=compare(batch)
        print(name,report['banks'][name]['combined']['total']['added'],flush=True)
    data=collection[-1]
    assert len({r['sha256'] for r in data})==1152
    for f in ('Decisiones','Confirmacion','Controles'):
        with (OUT/(f+'.csv')).open(encoding='utf-8-sig') as src:
            prev=list(csv.DictReader(src))
        assert {r['sha256'] for r in data}.isdisjoint(r['sha256'] for r in prev)
        assert {r['mano'] for r in data}.isdisjoint(int(r['mano']) for r in prev)
    report['all']=compare(collection)
    check()
    write('Combinacion',data)
    save(HERE/'Combinacion.json',report)
    for k in ('total','lentos'):
        g=report['all']
        print(k,[ (q['valid'],q['hit'],q['mae'],q['fp']) for q in [g['combined'][k]['base']]+
                        [g[m][k]['candidate'] for m in ('v61','revised','combined')]])
        print('nuevas',g['increment'][k]['added'])

if __name__=='__main__':
    if '--fijar' in sys.argv:
        check2()
        with (HERE/'tercero.sha256').open('x') as f:f.write(lock()+'\n')
    else:run()
