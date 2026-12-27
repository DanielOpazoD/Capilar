"""Diagnóstico posterior a la prueba. No modifica tiempos ni umbrales."""
from pathlib import Path
from statistics import median,mean
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Seguimiento.escenas import Experiment
from evaluar import load,selected,write,stats,band,BANDS

def decompose(label,truth,a):
    T=float(label['t90'])
    scene=Experiment(int(label['seed']),label['familia'],label['luz'],int(label['debil']),int(label['parches']))
    release=float(label['release'])
    assert abs(scene.recovery(1)-.1)<1e-9
    def latent(s):
        return scene.recovery(max(0,s-release)/T)
    def inverse(level):
        lo,hi=0.,100*T
        for _ in range(60):
            mid=(lo+hi)/2
            if scene.recovery(mid/T)>level:lo=mid
            else:hi=mid
        return (lo+hi)/2
    times=[x[0] for x in a['coords']]
    width=.76 if a['rescued'] else .38
    tail=median([latent(x) for x in times if x>=times[-1]-width])
    visible=latent(a['peak'])
    censored=inverse(visible*.1)
    finite=inverse(visible*.1+tail*.9)
    clock=release+T-a['onset']-truth
    hidden=censored-T
    plateau=finite-censored
    other=a['seconds']-(release+finite-a['onset'])
    assert abs(clock+hidden+plateau+other-a['seconds']+truth)<1e-6
    return dict(reloj=clock,pico=hidden,cola=plateau,resto=other,
                ideal=clock+hidden+plateau,final=a['seconds']-truth)

def run(names):
    out=[]
    for group in names:
        data=load(group)
        for kind in ('completo','corte'):
            rows=[(label,truth,a,decompose(label,truth,a)) for label,truth,b,a in selected(data,kind)
                  if 'seconds'in a]
            for segment in ['total','puntuales','repeticion','sin_repeticion']+BANDS:
                if segment=='total':part=rows
                elif segment=='puntuales':part=[r for r in rows if r[2]['point']]
                elif segment in BANDS:part=[r for r in rows if band(r[1])==segment]
                else:part=[r for r in rows if r[2]['sparse']==(segment=='repeticion')]
                if not part:continue
                result=dict(lote=group,registro=kind,grupo=segment,n=len(part))
                for k in ('reloj','pico','cola','resto','ideal','final'):
                    values=[r[3][k] for r in part]
                    result['media_'+k+'_s']=round(mean(values),6)
                    result['mae_'+k+'_s']=round(mean(map(abs,values)),6)
                out.append(result)
    write('descomposicion',out)

if __name__=='__main__':run(['prueba','pareado'])
