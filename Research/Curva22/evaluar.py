import json,gzip,sys,math
from pathlib import Path
from collections import Counter
import joblib
import numpy as np
from scipy.stats import beta
from riesgo import read,screen,predict,values,scale,nail_scores,TRAIN,CAL
from banco import design,SEEDS

def summary(rows):
    pos=[a for a in rows if a['kind']=='completo']
    controls=[a for a in rows if a['kind']=='control']
    cuts=[a for a in rows if a['kind']=='corte']
    out=dict(n=len(pos),controles=len(controls),cortes=len(cuts),lecturas=sum(a['read'] for a in pos),
          trazas=sum(a['trace'] for a in pos))
    for k in ['antes','explorar','estricto','union','adiciones']:
        cases=[r for r in pos if r[k]]
        errors=[r['error0'] if k=='antes' or (k=='union' and r['antes']) else r['error'] for r in cases]
        fp=sum(r[k] for r in controls)
        out[k]=dict(n=len(cases),ok=sum(float(e)<.50 for e in errors),
                  mae=float(np.mean(errors)) if cases else None,maximo=max(errors,default=None),
                  fp=fp,cortes=sum(r[k] for r in cuts),
                  fp_superior95=float(beta.ppf(.95,fp+1,len(controls)-fp)) if fp<len(controls) else None)
    eligible=[r for r in pos if r['explorar']]
    out['intervalo']=dict(n=len(eligible),dentro=sum(a['dentro'] for a in eligible),
      ancho_mediano=float(np.median([2*a['radio'] for a in eligible])) if eligible else None)
    return out

def evaluate(name,fmt,model):
    a=read(name,fmt)
    forest,risk,k,keys=model
    if not np.array_equal(a['keys'],keys):raise ValueError('Rasgos incompatibles')
    raw=predict(forest,a);m=values(a,raw)
    gate=screen(a,raw,nail_scores(name,fmt))
    radius=k*scale(risk,a,raw)
    baseline=map(json.loads,gzip.open(Path(name)/'salida'/(fmt+'.jsonl.gz')))
    lab=design(int(name))[::1 if fmt=='original' else 4]
    rows=[]
    for i,(l,b,(_,index,t)) in enumerate(zip(a['labels'],baseline,lab,strict=True)):
        if (int(l['seed'])!=t.seed or l['id']!=b['id'] or int(l['id'])!=index or
             l['registro']!=t.kind or t.site!=l['scene']):raise ValueError('Identidad')
        old=bool(b.get('panel21',False));y=a['y'][i]
        ok=bool(gate[i]);strict=ok and radius[i]<=.49
        err0=max(abs(b['t']-y),abs(float(b['shown'].replace(',','.'))-y)) if old else None
        err=max(abs(m[i]-y),abs(round(float(m[i]),2)-y))
        rows.append(dict(kind=l['registro'],read='t' in b,trace=bool(a['info'][i,0]>0),antes=old,explorar=ok,
            estricto=bool(strict),union=bool(old or strict),adiciones=bool(strict and not old),
            error0=err0,error=err,radio=radius[i],dentro=bool(abs(m[i]-y)<=radius[i]),
            gloved=l['operator']!='sin_guante',long=y>=5,paused=float(l['retencion'])>0,
            multiple=l['scene'] in ('tres_dedos','doble_campo','dedo_derecha','vecino')))
    return rows

def report(model):
    banks={str(i):evaluate(str(i),'original',model) for i in SEEDS}
    novel=[l['seed'] for k in banks for l in read(k)['labels']]
    used={l['seed'] for k in (*TRAIN,CAL,'r19') for l in read(k)['labels']}
    if len(set(novel))!=len(novel) or set(novel)&used:raise ValueError('Solapamiento de entrenamiento')
    allrows=sum(banks.values(),[])
    banks['originales']=allrows
    banks['pareados']=banks[str(SEEDS[0])][::4]
    for f in ['hevc','h264']:banks[f]=evaluate(str(SEEDS[0]),f,model)
    out={k:summary(r) for k,r in banks.items()}
    for key in ('read','long','multiple','paused','gloved'):
        out[key]={str(b):summary([r for r in allrows if r[key]==b]) for b in [False,True]}
    for k in ('rechazados','intervalos'):
        out[k]=summary([r for r in allrows if not r['antes'] and r['read']==(k=='intervalos')])
    def passed(row):
        u,b=row['union'],row['antes']
        return u['ok']>=5*b['ok'] and u['ok']*b['n']>=b['ok']*u['n'] and not row['adiciones']['fp'] and not row['adiciones']['cortes']
    out['objetivo']=all(passed(out[str(seed)]) for seed in SEEDS)
    out['permite_activar']=out['objetivo'] and all(not a['adiciones']['fp'] and not a['adiciones']['cortes'] and
           a['adiciones']['n']==a['adiciones']['ok'] for a in (out['originales'],out['hevc'],out['h264']))
    return out
if __name__=='__main__':
    print(json.dumps(report(joblib.load('motor.joblib')),indent=2,allow_nan=False,ensure_ascii=False))
