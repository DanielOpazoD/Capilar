"""Prueba final de las cinco reglas con las mismas series de manos y fechas."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from collections import Counter
import os,json,csv,sys,tempfile
import numpy as np
import torch
from banco48 import ROOT,HERE,OUT,records,save
from bancoC48 import FINAL,LIMIT
from examenB48 import check,load_track,isolated,identity
from referencia48 import variants
from lector48 import run,decode,initial_frame,matches,analyze
from referencia36 import cut
from resumen47 import summarize,compare

TEST = {'corta':FINAL,'detenciones':(LIMIT,)}
ARMS = ('47','48T','48','48B','48C')

def sealed():
    check()
    for line in (HERE/'final.sha256').read_text().splitlines():
        digest,path = line.split()
        assert sha256((HERE/path).read_bytes()).hexdigest()==digest
    ids = [i for _,span in FINAL+(LIMIT,) for i in span]
    assert len(set(ids))==len(ids)==840 and min(ids)>1490600

def replay(path,e,fps):
    n = round(e['at']*fps)+1
    with tempfile.TemporaryDirectory() as tmp:
        clipped = Path(tmp)/'corte.mp4'
        cut(path,clipped,n)
        sample = decode(clipped)
        assert len(sample[0])==n
        v,_ = run(*sample,initial_frame(clipped))
        assert matches(v['48C'],e)
    assert abs(analyze(path,'48C')['t90_s']-e['t90'])<1.e-4

def job(item):
    torch.set_num_threads(1)
    folder,r = item
    path = folder/'clips'/(r['key']+'.mp4')
    assert sha256(path.read_bytes()).hexdigest()==r['sha256']
    z = load_track(folder/(r['key']+'.npz'))
    events,h = variants(r['cuts']['10']['47'],z)
    c = events['48C']
    assert set(events)==set(ARMS)
    assert not events['47'] or events['48T']
    assert c==events['48B'] or c==events['48T']
    if c:
        assert c['instant']<=c['at']+1.e-7 and c['at']-c['onset']<=10.+1.e-7
        assert c['at']<=r['start']+10.+1.e-7
    new = bool(c and c['branch']=='huella 48')
    if new:
        assert len(h['prueba_reposo'])==4 and min(h['prueba_reposo'])>=.90
        replay(path,c,r['fps'])
        without = {k:v for k,v in z.items() if not k.startswith('rest')}
        assert variants(None,without)[0]['48C'] is None
        changed = dict(z,rgb=z['rgb'].copy())
        changed['rgb'][z['at']>c['at']] = np.nan
        assert variants(None,changed)[0]['48C']==c
    pred = {k:isolated(v,r) for k,v in events.items()}
    return dict(r,predictions=pred,diag=h,source=folder.name,checked=new,
                site=identity(r,c) if c else None)

def evaluate(name):
    sealed()
    with ProcessPoolExecutor(int(os.getenv('NCPU','5'))) as pool:
        rows = list(pool.map(job,records(TEST[name]),chunksize=6))
    save(ROOT/(name+'-48C.json'),rows)
    print(name,len(rows),flush=True)

def read(name):
    return json.loads((ROOT/(name+'-48C.json')).read_text())

def report(rows):
    def sub(a):
        return {k:summarize(a,k) for k in ('47','48C')}
    new = [r for r in rows if r['checked']]
    positive = [r for r in rows if r['T']]
    sites = [r['site'] for r in rows if r['site']]
    s = {k:summarize(rows,k) for k in ARMS}
    for a in s.values():
        assert a['silent']+a['ok']+a['fp']==a['n']
    diff = {a:compare(rows,a,'47') for a in ARMS[1:]}
    return dict(hands=len(set(r['seed'] for r in rows)),summary=s,differences=diff,
         new=summarize(new,'48C'),checked=len(new),additional=compare(rows,'48C','48T'),
         sites=dict(n=len(sites),correct=sum(x['correct'] for x in sites),neighbor=sum(x['neighbor'] for x in sites)),
         errors=[dict(key=r['key'],mano=r['seed'],variante=r.get('variant',r['group']),
                      early=r['predictions']['48C']['early'],old=r['predictions']['47']['fp'])
                  for r in rows if r['predictions']['48C']['fp']],
         reasons=dict(Counter(r['diag']['motivo'] for r in positive if not r['predictions']['48C']['value'])),
         by={k:{str(v):sub([r for r in rows if r[k]==v]) for v in sorted({r[k] for r in rows},key=str)}
                  for k in ('group','glove','n','neighbor','spec','variant') if all(k in r for r in rows)},
         time={str(x):sub([r for r in positive if x<=r['T']<y])
                for x,y in ((0,2),(2,3),(3,4),(4,5),(5,6),(6,8),(8,10))})

def total():
    sealed()
    series = {name:read(name) for name in TEST}
    rows = sum(series.values(),[])
    assert len(rows)==len({r['sha256'] for r in rows})==2160 and len(set(r['seed'] for r in rows))==840
    out = {k:report(v) for k,v in {**series,'total':rows}.items()}
    (HERE/'datos'/'Final48C.json').write_text(json.dumps(out,ensure_ascii=False,allow_nan=False,indent=2)+'\n')
    with (OUT/'Final48C.csv').open('w',newline='',encoding='utf-8-sig') as f:
        wr = csv.writer(f)
        wr.writerow(['serie','mano','video','variante','dedos','guante','brillo','T90_simulado_s']+
            [label+'_'+k for k in ARMS for label in ['T90_s','FP','prematuro','error_s','acierto','demora_s']]+
            ['motivo','indice_minimo_perturbado','prefijo_nuevo_verificado','sha256'])
        for r in rows:
            line = [r['source'],r['seed'],r['key'],r.get('variant',r['group']),r['n'],r['glove'],r['spec'],r['T']]
            for k in ARMS:
                p = r['predictions'][k]
                line.extend([(p['value'] or {}).get('t90'),int(p['fp']),int(p['early']),p['error'],int(p['hit']),p['late']])
            h = r['diag']
            wr.writerow(line+[h['motivo'],min(h.get('prueba_reposo',[]),default=None),r['checked'],r['sha256']])
    for name,v in out.items():
        print(name,[(k,u['ok'],u['hits'],u['fp'],u['early'],round(u['mae'],4)) for k,u in v['summary'].items()])
        print(v['differences']['48C'])

if __name__=='__main__':
    for key in sys.argv[1:] or [*TEST,'total']:
        total() if key=='total' else evaluate(key)
