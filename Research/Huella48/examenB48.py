"""Cierre independiente con lectura desde MP4, seguimiento almacenado y verificación de cifras nuevas."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from hashlib import sha256
from collections import Counter
import csv,json,os,sys,tempfile
import torch
from banco48 import ROOT,HERE,OUT,save,records
from examen48 import sealed,load_track,apply,describe,weights,isolated,identity,adjusted
from resumen47 import summarize,compare
from analizarB48 import run,initial_frame,matches,decode
from referencia36 import cut
from replica48 import REPLICA,PAIRS
from nucleo48 import validate

TEST = {'replica':REPLICA,'limite':(PAIRS,)}
ARMS = ('47','ajuste','48','48B')

def check():
    sealed()
    for row in (HERE/'revision.sha256').read_text().splitlines():
        digest,name = row.split()
        assert sha256((HERE/name).read_bytes()).hexdigest()==digest
    ids = [v for _,r in REPLICA+(PAIRS,) for v in r]
    assert len(set(ids))==len(ids)==840 and min(ids)>1487600

def physical(path,e,fps):
    n = round(e['at']*fps)+1
    with tempfile.TemporaryDirectory() as tmp:
        q = Path(tmp)/'toma.mp4'
        cut(path,q,n)
        prefix = decode(q)
        assert len(prefix[0])==n
        value,_ = run(*prefix,initial_frame(q))
    assert matches(e,value)
    return True

def job(item):
    torch.set_num_threads(1)
    folder,r = item
    path = folder/'clips'/(r['key']+'.mp4')
    assert sha256(path.read_bytes()).hexdigest()==r['sha256']
    z = load_track(folder/(r['key']+'.npz'))
    old = r['cuts']['10']['47']
    e,d = apply(old,z,describe(z),weights())
    b,h = validate(old,z,e,d,weights())
    new = b and b['branch']=='huella 48'
    if b:
        assert b['at']-b['onset']<=10.+1.e-7 and b['at']<=r['start']+10.+1.e-7
    cut_ok = physical(path,b,r['fps']) if new else None
    predictions = {name:isolated(value,r) for name,value in zip(ARMS,(old,adjusted(old),e,b),strict=True)}
    return dict(r,predictions=predictions,diag=h,source=folder.name,checked=cut_ok,site=identity(r,b) if b else None)

def evaluate(name):
    check()
    slots = list(records(TEST[name]))
    with ProcessPoolExecutor(int(os.getenv('NCPU','5'))) as pool:
        rows = list(pool.map(job,slots,chunksize=8))
    assert len({v['sha256'] for v in rows})==len(rows)
    save(ROOT/(name+'-48B.json'),rows)
    print(name,len(rows),'completo',flush=True)

def read(name):
    return json.loads((ROOT/(name+'-48B.json')).read_text())

def report(rows):
    b = '48B'
    new = [r for r in rows if r['checked']]
    sites = [r['site'] for r in rows if r['site']]
    active = [r for r in rows if r['T']]
    def stats(x):
        return {a:summarize(x,a) for a in ('47',b)}
    return dict(hands=len({r['seed'] for r in rows}),summary={a:summarize(rows,a) for a in ARMS},
        differences={a:compare(rows,a,'47') for a in ARMS[1:]},
        cause=dict(Counter(r['diag']['motivo'] for r in active if not r['predictions'][b]['value'])),
        new=summarize(new,b),verified=len(new),
        sites=dict(n=len(sites),correct=sum(x['correct'] for x in sites),neighbor=sum(x['neighbor'] for x in sites)),
        errors=[dict(key=r['key'],seed=r['seed'],kind=r.get('variant',r['group']),
                  early=r['predictions'][b]['early'],old=r['predictions']['47']['fp'])
                  for r in rows if r['predictions'][b]['fp']],
        by={k:{str(v):stats([r for r in rows if r[k]==v]) for v in sorted({r[k] for r in rows},key=str)}
                  for k in ('group','glove','n','neighbor','spec','variant') if all(k in r for r in rows)},
        time={str(x):stats([r for r in active if x<=r['T']<y])
                for x,y in ((0,2),(2,3),(3,4),(4,5),(5,6),(6,8),(8,10))})

def total():
    check()
    tests = {k:read(k) for k in TEST}
    rows = sum(tests.values(),[])
    assert len(rows)==len({r['sha256'] for r in rows})==2160
    out = {k:report(v) for k,v in {**tests,'total':rows}.items()}
    (HERE/'datos').mkdir(exist_ok=True)
    (HERE/'datos'/'Replica48B.json').write_text(json.dumps(out,ensure_ascii=False,allow_nan=False,indent=2)+'\n')
    with (OUT/'Replica48B.csv').open('w',newline='',encoding='utf-8-sig') as f:
        wr = csv.writer(f)
        wr.writerow(['serie','mano','video','variante','dedos','guante','brillo','T90_simulado_s']+
            [label+'_'+k for k in ARMS for label in ['T90_s','FP','prematuro','error_s','acierto','demora_s']]+
            ['control_48B','indice_espacial','indice_central','sensibilidad_s','prefijo_nuevo_verificado','sha256'])
        for r in rows:
            line = [r['source'],r['seed'],r['key'],r.get('variant',r['group']),r['n'],r['glove'],r['spec'],r['T']]
            for k in ARMS:
                q = r['predictions'][k]
                line.extend([(q['value'] or {}).get('t90'),int(q['fp']),int(q['early']),q['error'],int(q['hit']),q['late']])
            z = r['diag']
            wr.writerow(line+[z.get(k) for k in ('motivo','indice','apoyo_central','sensibilidad_s')]+[r['checked'],r['sha256']])
    for k,x in out.items():
        print(k,[(a,u['ok'],u['hits'],u['fp'],u['early'],round(u['mae'],4)) for a,u in x['summary'].items()])
        print(x['differences']['48B'])

if __name__=='__main__':
    for name in sys.argv[1:] or [*TEST,'total']:
        if name=='total':
            total()
        else:
            evaluate(name)
