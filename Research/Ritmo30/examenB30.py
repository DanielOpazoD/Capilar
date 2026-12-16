"""Segunda prueba en escenas que nunca participaron en el examen principal."""
import csv
import json
from pathlib import Path
import sys
import torch
from banco30 import TEST
from contraste30 import config
from datos30 import load
from integridad29 import cases
from predecir30 import estimates,apply
from brillo30 import passes
from evaluar30 import describe,bootstrap,transitions,verify

ARMS=('old','main','contrast','joint')


def sample(b,v,s,params):
    rows=cases(v,s)
    truth={r['key']:r for r in rows}
    keys,hashes,x=load(v,s)
    if any(truth[k]['hash']!=d for k,d in zip(keys,hashes,strict=True)):
        raise ValueError('Los archivos no corresponden')
    times,score,width=estimates(b,x)
    keep=passes(b,x,score[:,params['detector']])
    preds=apply(times,score,width,params)
    outputs={k:(p['main'],p['candidate'] if use else None)
             for k,p,use in zip(keys,preds,keep,strict=True)}
    for r in rows:
        main,contrast=outputs.get(r['key'],(None,None))
        old=r['p'].get('time29')
        if contrast is not None and main is not None and main!=contrast:
            raise ValueError('Un archivo admitido por ambos cambia de tiempo')
        r.update(old=old,main=main,contrast=contrast,joint=main if old is not None else None,
                 T=None if r['control'] else r['cfg']['t90'],tracked=r['key'] in outputs)
    return rows


def second(b,v,out,manifest):
    config()
    for file in ('brillo30.sha256','congelado30.sha256'):
        verify(b,manifest/file)
    params=json.loads((b/'modelo30.json').read_text())
    rows=[]
    for s in TEST:
        rows.extend(sample(b,v,s,params))
    if len(rows)!=3336 or len({r['key'] for r in rows})!=3336 or sum(r['control'] for r in rows)!=1344:
        raise ValueError('Tamaño del segundo examen incorrecto')
    groups={'total':rows,'slow':[r for r in rows if not r['control'] and r['T']>=6.]}
    groups.update({s:[r for r in rows if r['series']==s] for s in TEST})
    details={name:{k:describe(g,k) for k in ARMS} for name,g in groups.items()}
    changes={}
    ci={}
    for a,c in [('old','main'),('main','contrast'),('main','joint')]:
        records=[dict(r,old=r[a],main=r[c],same=r[a]) for r in rows]
        changes[a+'_'+c]=transitions(records)
        ci[a+'_'+c]=bootstrap(records)['mainDelta']
    report=dict(summary=details,changes=changes,delta=ci)
    out.mkdir(exist_ok=True,parents=True)
    with (out/'Comprobacion.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['banco','escena','id','variante','control','guante','vecino','T90_simulado_s',
                         'seguimiento30','T90_29_s','T90_30_s','T90_brillo_s','T90_interseccion_s','sha256'])
        for r in rows:
            writer.writerow([r['series'],r['group'][1]+1,r['key'],r['variant'],int(r['control']),
                             int(r['cfg']['glove']),int(r['cfg']['neighbor']),r['T'],int(r['tracked']),
                             *(r[k] for k in ARMS),r['hash']])
    (out/'Comprobacion.json').write_text(json.dumps(report,allow_nan=False,indent=2)+'\n')
    return report


if __name__=='__main__':
    torch.set_num_threads(2)
    report=second(*map(Path,sys.argv[1:4]),Path(sys.argv[4]) if len(sys.argv)>4 else Path(__file__).parent)
    for name,d in report['summary']['total'].items():
        print(name,*[d[k] for k in ['n','read','hits','mae','fp']])
