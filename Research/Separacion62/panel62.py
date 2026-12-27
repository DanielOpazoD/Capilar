"""Panel sin red. Solo simulaciones. Los mapas de diagnóstico proceden de la revisión 3D."""
import json,base64,shutil
import numpy as np
from balance62 import assemble
from inferir62 import OUT,HERE,ROOT,weights,forward,old,digest,check
from evaluar61 import score
from banco62 import TEST

def load(k):return json.loads((HERE/(k+'.json')).read_text())

def compact(source):
    d={}
    for k,u in source['direct'].items():
        if not isinstance(u,dict) or 'candidate' not in u:continue
        d[k]=[u['base'],source['v61'][k]['candidate'],u['candidate'],source['combined'][k]['candidate']]
    return dict(values=d,ci=source['direct']['intervalo'],gain=source['direct']['lentos']['added'],
                extra=source['direct']['total']['added'],cause=source['rejectedSlow'],forced=source['forced'])

def prepare():
    check()
    rows,z,raw,_,dec=assemble()
    idx={i:j for j,i in enumerate(z['index'])}
    hit=[];miss=[];false=[];lost=[];ref=[]
    for i,r in enumerate(rows):
        if i not in idx:continue
        e=dec['direct'][i]
        v=score(r,e)
        if v['fp'] or score(r,dec['v61'][i])['fp']:false.append(i)
        elif r['base'] is None and e:
            (hit if v['hit'] else miss).append(i)
        elif not e and r['kind']=='detenido' and r['dynamic'] and r['spec']:lost.append(i)
        elif r['base'] and v['hit'] and r['T']>=6.:ref.append(i)
    def order(i):
        r=rows[i]
        return (not r['dynamic'],not r['spec'],not r['glove'],i)
    ids=sorted(hit,key=order)+sorted(miss,key=order)+false+sorted(ref,key=order)[:2]
    if lost:ids.append(lost[0])
    assert len(set(ids))==len(ids)
    ids=[i for i in ids if rows[i]['kind']!='nulo']
    data=[]
    sample=set()
    files=[]
    for start in range(0,len(ids),24):
        block=ids[start:start+24]
        x=z['x'][[idx[i] for i in block]]
        out=forward(x,weights([3]),old.DEVICE,maps=True)
        maps=out['maps'].mean(0).mean(-1)
        # Amplitud fotométrica de cada componente por celda. Movimiento respecto de su propia media temporal.
        maps[:,:,2]-=maps[:,:,2].mean(1,keepdims=True)
        for pos,i in enumerate(block):
            j=idx[i];r=rows[i];e=dec['direct'][i]
            status=('Falso positivo' if score(r,e)['fp'] else
                    'Falso de 61 evitado' if score(r,dec['v61'][i])['fp'] and not e else
                    'Abstención' if not e else 'Heredado de 60' if r['base'] else
                    'Acierto adicional' if score(r,e)['hit'] else 'Fuera de tolerancia')
            filename=None
            if status not in sample:
                sample.add(status)
                filename=f'ejemplo-{len(sample):02d}.mp4'
                src=ROOT/r['bank']/'clips'/(r['key']+'.mp4')
                assert r['sha']==digest(src)
                shutil.copy2(src,OUT/filename)
                files.append(filename)
            def b64(arr):return base64.b64encode(arr.tobytes()).decode('ascii')
            def quant(a):return b64((a.clip(0.,25.5)*10).round().astype('uint8'))
            data.append(dict(bank=r['bank'],type=r['kind'],glove=r['glove'],shine=r['spec'],turn=r['dynamic'],
                status=status,code=r['key'],file=filename,truth=r['T'],time=e['t90'] if e else None,
                observed=(e['at']-e['onset']) if e else None,old=dec['v61'][i]['t90'] if dec['v61'][i] else None,
                reason=dec['reason'][i],rgb=b64(x[pos].copy()),fields=quant(abs(maps[pos,:,:3])),
                trueD=z['aux'][j,:,0].astype(float).round(4).tolist(),
                est=out['d'][:,pos].mean(0).astype(float).round(4).tolist()))
    banks={k:compact(load(k if k!='todos' else 'Balance')) for k in ['todos',*TEST]}
    followup=load('Confirmacion')
    def combined(d):
        groups={}
        for k,r in d['revised'].items():
            if not isinstance(r,dict) or 'candidate' not in r:continue
            groups[k]=[r['base'],d['v61'][k]['candidate'],d['initial'][k]['candidate'],r['candidate']]
        return dict(values=groups,ci=d['revised']['intervalo'],gain=d['revised']['lentos']['added'])
    studies={}
    for f in ['fresh','retrospective']:
        block=followup[f]
        studies[f]=dict(todos=combined(block['all']),**{n:combined(v) for n,v in zip(TEST,block['banks'].values())})
    another=load('Combinacion')
    def combo(d):
        groups={}
        for k,r in d['combined'].items():
            if not isinstance(r,dict) or 'candidate' not in r:continue
            groups[k]=[r['base'],d['v61'][k]['candidate'],d['revised'][k]['candidate'],r['candidate']]
        return dict(values=groups,ci=d['combined']['intervalo'],gain=d['combined']['lentos']['added'])
    studies['union']=dict(todos=combo(another['all']),**{n:combo(v) for n,v in zip(TEST,another['banks'].values())})
    import csv
    with (OUT/'Retrospectiva.csv').open(encoding='utf-8-sig') as f:
        review={r['clip']:r for r in csv.DictReader(f)}
    for c in data:
        row=review[c['code']]
        c['revised']=float(row['T90_62_final']) if row['T90_62_final'] else None
        c['veto']=int(row['veto_adicional'])
        if c['veto']:c['status']+=' · vetado'
    payload=dict(studies=studies,control=followup['controls'],passed=followup['passes'],banks=banks,cases=data,pairs=load('Pares'),gpu={k:load('Gpu')[k] for k in
                 ['diagnostic','revision','estimateUSD','seen']},policy=load('Balance')['selected'])
    html=(HERE/'Panel62.html').read_text().replace('__PAYLOAD__',json.dumps(payload,ensure_ascii=False,
                allow_nan=False,separators=(',',':')).replace('</','<\\/'))
    (OUT/'Informe.html').write_text(html)
    (ROOT/'samples.json').write_text(json.dumps(files))
    print(len(ids),'casos',files,len(html))
if __name__=='__main__':prepare()
