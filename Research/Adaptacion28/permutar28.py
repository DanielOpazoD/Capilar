"""Control negativo propuesto en revisión. Mantener la escena y permutar decisiones."""
from pathlib import Path
import json
import sys
import joblib
import numpy as np
from banco28 import PAIRS
from evaluar26 import group_by_scene
from recuperacion28 import register,NAME
import contexto28,transitorios28,limpiar28
import confirmar28,evaluar_destellos28,validar28


def states(h,s):
    keys,hashes,x=transitorios28.load(h,s)
    q=transitorios28.scores(joblib.load(h/'pulso.joblib'),x)
    return {k:(d,v) for k,d,v in zip(keys,hashes,q,strict=True)}


def counterfactual(r,donor,target,mode):
    p=r['p'].copy()
    if 'shared' in mode:
        p['shared']=donor['p']['shared']
    # Sólo se usa la decisión de recorte ya observada. Mantener el foco
    # y las dos ramas originales del receptor en todas las permutaciones.
    quality=np.full(594,0. if p['clipped'] else 1.)
    contexto28.apply(p,p['focus'],quality)
    if target!='context':
        transitorios28.adjust(p,donor['q'] if 'q' in mode else r['q'])
    if target=='clean':
        limpiar28.adjust(p,p['cleanP'],p['cleanS'])
    return p[target]


def compare(rows,tags,target,mode,seed):
    groups=group_by_scene(rows)
    matrix=[]
    for g in groups:
        # Se necesita la decisión en todos los donantes, nunca se exige que
        # todos hayan superado la admisión de tiempo.
        if any('shared' not in g[k]['p'] for k in tags):
            continue
        selected=[g[k] for k in tags if target in g[k]['p']]
        if not selected:
            continue
        totals=np.zeros(5)
        for r in selected:
            y=r['cfg']['t90']
            v=r['p'][target]
            if abs(counterfactual(r,r,target,mode)-v)>1.e-6:
                raise ValueError('La identidad no conserva el T90')
            observed=abs(v-y)
            # Para una pérdida aditiva, promediar todos los donantes equivale
            # exactamente al promedio de las n! permutaciones, con identidad.
            placebo=np.array([abs(counterfactual(r,g[k],target,mode)-y) for k in tags])
            totals+=[observed,placebo.mean(),1.,float(observed<.5),(placebo<.5).mean()]
        matrix.append(totals)
    n=len(matrix)
    weights=np.random.default_rng(seed).multinomial(n,np.full(n,1/n),10000)
    scores=weights@np.asarray(matrix)
    low,high=np.quantile((scores[:,1]-scores[:,0])/scores[:,2],[.025,.975])
    a,b,count,hits,fake=np.sum(matrix,axis=0)
    return dict(groups=n,read=int(count),actual=round(float(a/count),5),permuted=round(float(b/count),5),
                gain=round(float((b-a)/count),5),ci=[round(float(low),5),round(float(high),5)],
                hits=int(hits),permutedHits=round(float(fake),2))


def evaluate(h,out):
    register()
    result={}
    for s,rows,target in [('contraste28',confirmar28.load(h,'contraste28'),'context'),
                          ('repuntes',evaluar_destellos28.load(h,'repuntes'),'transient'),
                          (NAME,validar28.load(h),'clean')]:
        modes=[('shared',)]
        if target!='context':
            values=states(h,s)
            for r in rows:
                if 'shared' in r['p']:
                    d,r['q']=values[r['key']]
                    if d!=r['hash']:
                        raise ValueError('Estados asignados al video incorrecto')
            modes.extend([('q',),('shared','q')])
        variants=[('factorial',PAIRS)]
        if s==NAME:
            variants.append(('incluye_lisos',(*PAIRS,'continuo','limpio')))
        for key,tags in variants:
            label=s+'_'+key
            result[label]={'+'.join(mode):compare(rows,tags,target,mode,28558) for mode in modes}
            print(label,result[label],flush=True)
    (out/'Permutaciones.json').write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+'\n')


if __name__=='__main__':
    evaluate(*map(Path,sys.argv[1:3]))
