"""Comparación secundaria congelada. Separar la evaluación retrospectiva y las manos nuevas."""
import csv,json,sys
from collections import Counter
import numpy as np
import torch
from inferir62 import (ROOT,HERE,OUT,check,digest,save,old,weights,read_bank,fields,forward,prior,inherit,guard)
from reposo62 import check2,lock2,vet,delta
from evaluar62 import table
from evaluar61 import score
from decision62 import estimate,accept,apply
from contraste62 import FRESH
from negativos62 import HANDS
from banco62 import TEST

def arm():
    return json.loads((HERE/'Politica.json').read_text())['selected']

def case(name):
    rows,z=read_bank(name)
    if name in TEST:
        with np.load(ROOT/f'pred-{name}.npz',allow_pickle=False) as f:raw=dict(f)
        previous=raw.pop('old')
    else:
        assert name in FRESH
        _,first,n=FRESH[name]
        assert len(rows)==12*n and {r['seed'] for r in rows}==set(range(first,first+n))
        raw=forward(z['x'],weights(),old.DEVICE)
        previous=prior(z['x'],old.DEVICE)
        np.savez(ROOT/f'pred-{name}.npz',**raw,old=previous)
    p=arm()
    pred=estimate(fields(raw,p['family']))
    baseline=[r['base'] for r in rows]
    layer=inherit(rows,z,guard(z),previous)
    first=apply(rows,z,baseline,pred,guard(z),p)
    final=apply(rows,z,baseline,pred,vet(z),p)
    changes=delta(z)
    idx={i:j for j,i in enumerate(z['index'])}
    tab=[]
    for i,r in enumerate(rows):
        assert final[i] is None or final[i]==first[i]
        assert not baseline[i] or final[i]==baseline[i]
        j=idx.get(i)
        u=dict(banco=name,mano=r['seed'],clip=r['key'],sha256=r['sha'],tipo=r['kind'],T90_real=r['T'],
               retirada_real=r['start'],giro=r['dynamic'],brillo=r['spec'],guante=r['glove'],crf=r['crf'],
               diferencia_reposo=float(changes[j]) if j is not None else None,
               veto_adicional=int(first[i] is not None and not final[i]))
        for label,e in [('60',baseline[i]),('61',layer[i]),('62_inicial',first[i]),('62_final',final[i])]:
            v=score(r,e)
            u.update({a+'_'+label:b for a,b in zip(['T90','emision','error','acierto','FP','anticipada'],
                [v['seconds'],e['at'] if e else None,v['error'],int(v['hit']),int(v['fp']),int(v['early'])])})
        tab.append(u)
    if name in TEST:
        inherited=json.loads((ROOT/f'out-{name}.json').read_text())
        assert first==inherited['direct'] and layer==inherited['v61']
    return rows,layer,first,final,tab

def write(name,rows):
    with (OUT/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)

def result(inputs):
    rows,layer,first,final,data=inputs
    counts=Counter('FP' if v['FP_62_inicial'] else 'acierto' if v['acierto_62_inicial'] else 'error'
                   for v in data if v['veto_adicional'])
    report=dict(v61=table(rows,layer),initial=table(rows,first),revised=table(rows,final),removed=dict(counts))
    report['newVs61']=sum(v['FP_62_final'] and not v['FP_61'] for v in data)
    return report

def block(names):
    joined=([],[],[],[],[])
    groups={}
    sha={}
    for name in names:
        inp=case(name)
        groups[name]=result(inp)
        for a,b in zip(joined,inp):a.extend(b)
        sha[name]=[digest(ROOT/(name+'.'+ext)) for ext in ('npz','json')]
        print(name,groups[name]['revised']['total']['added'],flush=True)
    assert len({r['sha'] for r in joined[0]})==len(joined[0])
    return dict(banks=groups,all=result(joined),hashes=sha),joined[-1]

def control():
    rows,z=read_bank('contraprueba')
    assert len(rows)==600 and {r['seed'] for r in rows}==set(HANDS) and all(not r['T'] for r in rows)
    p=arm()
    v=estimate(forward(z['x'],weights(),old.DEVICE))
    before=accept(v,guard(z),p)
    after=accept(v,vet(z),p)
    assert np.all(~after|before)
    idx={i:j for j,i in enumerate(z['index'])}
    records=[]
    for i,r in enumerate(rows):
        records.append(dict(mano=r['seed'],clip=r['key'],sha256=r['sha'],tipo=r['kind'],anclaje=r['reason'],
                     FP_inicial=int(i in idx and before[idx[i]]),FP_final=int(i in idx and after[idx[i]])))
    write('Controles',records)
    return dict(n=len(rows),hands=len(HANDS),visible=len(idx),first=int(before.sum()),final=int(after.sum()),
                hash=digest(ROOT/'contraprueba.npz'))

def run():
    check2()
    torch.set_num_threads(2)
    checkup=control()
    print('Controles',checkup,flush=True)
    later,tab=block(FRESH)
    retro,open_tab=block(TEST)
    assert {r['mano'] for r in tab}.isdisjoint(r['mano'] for r in open_tab)
    assert {r['sha256'] for r in tab}.isdisjoint(r['sha256'] for r in open_tab)
    assert len(tab)==1536 and len(open_tab)==3264
    write('Confirmacion',tab)
    write('Retrospectiva',open_tab)
    ok=not checkup['final'] and all(g['revised']['pass'] for g in [later['all'],*later['banks'].values()])
    check2()
    save(HERE/'Confirmacion.json',dict(fresh=later,retrospective=retro,controls=checkup,passes=ok,hash=lock2()))
    for title,source in [('Nueva',later),('Retrospectiva',retro)]:
        for k in ('total','lentos','reflejo','conGiro','ambos'):
            base=source['all']['revised'][k]['base']
            a,b,c=(source['all'][p][k]['candidate'] for p in ('v61','initial','revised'))
            print(title,k,[(v['valid'],v['hit'],v['fp'],round(v['mae'] or 0.,4)) for v in [base,a,b,c]])

if __name__=='__main__':
    if '--fijar' in sys.argv:
        check()
        target=HERE/'segundo.sha256'
        with target.open('x') as f:f.write(lock2()+'\n')
        print('Regla fijada',lock2())
    else:run()
