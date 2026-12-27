"""Búsqueda de reglas en desarrollo. Nunca se cambia un límite a partir del examen."""
from combinaciones51 import common,clocks,load
import numpy as np

def candidates(rows,view):
    for r in rows:
        if not r['clocks'] or r['prior']:
            continue
        p = r['clocks'][view]
        h = r['legacy']
        if not p['has'] or h['motivo']!='recuperación ambigua' or p['span']<9.8-1.e-7:
            continue
        valid = r['T'] and p['at']>=r['start']+r['T']-1.e-7
        yield [h['indice'],p['p'],p['sd'],p['wide'],p['contrast'],p['clock'],p['net'],p['raw'],
             r['T'] if valid else 0.]

def development(rows,j):
    m = np.array(list(candidates(rows,j)))
    h,p,sd,wide,amp,t,net,raw,y = m.T
    passable = (amp>4.)&(sd<1.4)
    err = abs(.5*(t+net)-y)
    print('consenso previo x centro, válidas/falsas y media',len(m))
    for q in (.8,.9,.95,.97,.98):
        a = []
        for g in (.70,.80,.85,.9,.925,.95,.975,.99):
            k = (h>=q)&(p>=g)&passable
            s = k&(y>0)
            a.append((int(s.sum()),int((k&~s).sum()),round(float(np.mean(err[s])),2) if s.any() else None))
        print(q,a)
    risk = (h>=.8)&(p>=.70)&passable&(y==0)
    print('falsos potenciales (previo, veto, sd, ancho, amp, bosque, espacial, directo)')
    print(np.round(m[risk][:10],2))
    x = np.stack([clocks(r['clocks'][j]) for r in rows if common(r)])
    target = np.array([r['T'] for r in rows if common(r)])
    span = np.array([r['clocks'][j]['span'] for r in rows if common(r)])
    print('ponderación de ajuste y red')
    a = x[:,0]
    for coef in (0.,.4,.7,1.):
        print(coef,end=' ')
        for share in (0.,.15,.25,.35,.45,.60):
            b = (1.-coef)*a+coef*x[:,1]
            c = (1.-share)*b+share*x[:,-1]
            e = abs(a+np.clip(c-a,-.85,.85)-target)
            print('%d %.3f'%(int((e<.50).sum()),e.mean()),end=' | ')
        print()
    for label,k in [('breve',span<9.8),('largo',span>=9.8),('T<3',target<3.),('3 a 6',(target>=3.)&(target<6.)),('6+',target>=6.)]:
        if k.any():
            print(label,k.sum(),np.round(np.mean(abs(x[k]-target[k,None]),0),3))

if __name__=='__main__':
    for name in ('piloto','desafio'):
        print(name)
        development(load(name),0)
