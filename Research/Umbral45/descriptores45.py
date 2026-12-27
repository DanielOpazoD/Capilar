"""Evidencia conjunta disponible en una visita. No contiene el color de reposo."""
import numpy as np
from politica41 import clock
from evidencia45 import proof


def features(x,m,z,beta):
    if not x or not x.get('net') or not x.get('signal') or not z or not m:
        return None
    c,n,s,h,q = [x[k] for k in ('color','net','signal','light','q')]
    node = x['m']
    era = abs(m['onset']-node['onset'])
    gap = np.linalg.norm(np.subtract(m['contact'],node['contact']))/min(m['radius'],node['radius_px'])
    if era>.25 or gap>.65 or h['exc']<.025 or z['last']<6.:
        return None
    t = clock(x,beta) if x.get('other') else .5*(c['t']+n['tt'])
    if not 4.5<t<z['last']-.35:
        return None
    prev = proof(z,t-2.)
    near = proof(z,t)
    if not prev:
        return None
    a = z['info']
    d = {k:v for k,v in z.items() if k not in ('info','rank','cross','prob_t')}
    d.update({'rank_'+k:v for k,v in z['rank'].items()})
    d.update({prefix+k:v for prefix,block in (
          ('red_',n),('luz_',h),('color_',c),('fase_',s),('calidad_',q))
          for k,v in block.items() if k in ('active','done','passed','passage','drop','low','stalled',
                'absence','absent','support','early','debt','change','sigma','glare','glareBody',
                'rebound','steady','limit','witness','signal','rel_sd','sd','width','d',
                'std','shape','resid','swing','optical_sd','noise','rate','exc')})
    d.update(loc=float(gap),onset=era,agree=abs(c['t']-n['tt']),color=c['t']-t,net=n['tt']-t,
             ct=(z['cross'] or -1.)-t,pt=(z['prob_t'] or -1.)-t,signal=(s['t90'] or -1.)-t)
    for tag,r in [('pre',prev),('mid',near)]:
        for k in ('d','p','delta','err','scatter','core','edge','field','chroma','near','far','tip','halt'):
            d[tag+'_'+k] = r[k] if r else -1.
    # Contrastes a distintas escalas, con fecha real de las muestras conservadas.
    for lag,count in ((2,2),(4,3),(8,4),(16,5)):
        start = np.searchsorted(a[:,0],a[-1,0]-lag)
        sub = a[start:start+count]
        for k,j in [('leve',1),('step',3),('field',8),('tip',9),('rank',16)]:
            d[k+str(lag)] = float(np.mean(sub[:,j]))
    d['late_step'] = (d['step4']-d['step2'])
    d['front'] = prev['delta']-.5*prev['err']
    d['beyond'] = (near['delta']-.5*near['err']) if near else -1.
    d['field_delta'] = prev['field']/max(z['amp'],.035)
    d['brightness'] = abs(prev['near'])+abs(prev['far'])
    d['peak'] = float(np.quantile(a[-min(len(a),12):,1],.8))
    d['width'] = float(np.mean(a[-5:,15]))
    d.pop('last',None)
    d.pop('first',None)
    # El modelo no recibe la hora del archivo ni la fecha del cruce.
    if not all(v is not None and np.isfinite(v) for v in d.values()):
        return None
    return dict(t=t,end=z['last'],data={k:float(v) for k,v in d.items()})


def vectorize(seq,m,profiles,beta):
    dest = {}
    for x in seq:
        k = str(x['m']['tick'])
        a = features(x,m,profiles.get(k),beta)
        if a:
            dest[k] = a
    return dest
