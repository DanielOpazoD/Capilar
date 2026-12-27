"""Compara pendientes sólo en escenas con ambas parejas admitidas."""
from pathlib import Path
import sys
import json
import numpy as np
from variable29 import register as register_variable
from inicio29 import NAME,CONFIG,register,design
from banco29 import deficit
from evaluar29 import response,group_by_scene,bootstrap,ci,export,table,avg,summarize
from integridad29 import validate,cases

PAIR=(('libre2','libre3'),('comun2','comun3'))


def verify(group):
    if set(group)!={a+str(i) for a in ('libre','comun') for i in range(2,5)}:
        raise ValueError('Faltan variantes')
    if len({r['lit'] for r in group.values() if not r['control']})!=1:
        raise ValueError('Se cambió el foco')
    short,long=group['comun2'],group['comun3']
    for t in np.linspace(0.,3.,49):
        if deficit(t,short)!=deficit(t,long):
            raise ValueError('La recuperación inicial difiere')
    for r in (short,long):
        t=r['cfg']['t90']
        # El mínimo de la derivada temporal está en 3 s o en T90.
        end=1./7.55+2.*(1.-t/7.55)/(t-3.)
        if not end>0 or abs(deficit(t,r)-.10)>1.e-7:
            raise ValueError('Reloj no monótono o T90 incorrecto')
        if abs(deficit(3.,r)-deficit(3.,short))>1.e-9:
            raise ValueError('Discontinuidad temporal')


def contrast(groups):
    complete=[group for group in groups if all('time29' in group[k]['p'] for pair in PAIR for k in pair)]
    if not complete:
        raise ValueError('No hay cuartetos completos')
    w=bootstrap(complete,(NAME,))
    out=dict(n=len(groups),quartets=len(complete))
    for key,pair in zip(['free','common'],PAIR,strict=True):
        out[key]=response(complete,w,[pair])
    delta=np.array([g['libre3']['cfg']['t90']-g['libre2']['cfg']['t90'] for g in complete])
    out['meanDelta']=avg(delta)
    def slopes(k):
        num=np.array([[(g[b]['p'][k]-g[a]['p'][k])*d for a,b in PAIR]
                      for g,d in zip(complete,delta,strict=True)])
        return num.sum(0)/(delta@delta), (w@num)/(w@(delta**2))[:,None]
    values={}
    for key in ['clean','combined','time29','simple','base','par','yema','doble','color','masa','rgb','cola','bosque']:
        beta,rep=slopes(key)
        values[key]=beta,rep
        out[key]=dict(slope=beta.round(5).tolist(),drop=round(float(beta[0]-beta[1]),5),
                      dropCI=ci(rep[:,0]-rep[:,1]))
    beta,rep=values['time29']
    old,samples=values['clean']
    out['commonGain']=round(float(beta[1]-old[1]),5)
    out['commonGainCI']=ci(rep[:,1]-samples[:,1])
    return out


def evaluate(g,h,out):
    register_variable()
    register()
    integrity=validate(g,h)[NAME]
    rows=cases(g,NAME)
    groups=group_by_scene(rows)
    expected={r['key']:r for r in design()}
    if len(groups)!=CONFIG[1]:
        raise ValueError('Número de familias incorrecto')
    for r in rows:
        if any(r[k]!=expected[r['key']][k] for k in ('curve','slot','variant','cfg','lit','equal')):
            raise ValueError('Asignación incorrecta')
    for group in groups:
        verify(group)
    params=json.loads((g/'modelo29.json').read_text())
    report=summarize(rows,NAME,params,(NAME,))
    report.update(integrity=integrity,paired=contrast(groups))
    for status in [0,1,2]:
        # 0 sin recorte, 1 todos recortados, 2 mixtos. No extraer conclusiones
        # de una pendiente calculada con menos de diez familias completas.
        def clipped(g):
            flags={g[k]['p'].get('clipped') for pair in PAIR for k in pair}
            return 2 if len(flags)>1 else int(bool(flags.pop()))
        subset=[g for g in groups if all('time29' in g[k]['p'] for pair in PAIR for k in pair) and clipped(g)==status]
        report['clipped'+str(status)]=contrast(subset) if len(subset)>=10 else dict(quartets=len(subset))
    for light in [False,True]:
        report['lamp'+str(int(light))]=contrast([g for g in groups if g['libre2']['lit']==light])
    for equal in [False,True]:
        report['curve'+str(int(equal))]=table([r for r in rows if not r['control'] and r['equal']==equal])
    export(out/'InicioComun.csv',rows,params)
    (out/'InicioComun.json').write_text(json.dumps(report,indent=2,allow_nan=False,ensure_ascii=False)+'\n')
    print('Inicio común',report['paired']['quartets'],report['paired']['time29'])


if __name__=='__main__':
    evaluate(*map(Path,sys.argv[1:4]))
