"""Regla ciega. El instante del cruce y la retirada no se corrigen."""
import sys,statistics
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Cruce20'))
from regla import addition,score
from statistics import median

def evidence(t,zones,rgb,c):
    # Separar diferencias de amplitud de diferencias del tiempo de llegada.
    left=[i for i,x in enumerate(t) if c-.40<=x<=c-.18]
    right=[i for i,x in enumerate(t) if c+.18<=x<=c+.40]
    if min(len(left),len(right))<3:return False
    if any(t[i]-t[i-1]>.105 for i in range(left[0]+1,right[-1]+1)):return False
    votes=[]
    for z,p in zip(zones,rgb,strict=True):
        if median(z[i] for i in left)<.103 or median(z[i] for i in right)>.097:continue
        j=next((i for i,y in enumerate(z) if y<=.10),0)
        if not j:continue
        tc=t[j-1]+(t[j]-t[j-1])*(z[j-1]-.10)/(z[j-1]-z[j])
        if abs(tc-c)>.20:continue
        # Exigir color nuevo a ambos lados en la misma zona.
        fresh=[t[i] for i in range(max(1,left[0]),right[-1]+1)
               if any(abs(a-b)>1e-5 for a,b in zip(p[i],p[i-1]))]
        l=max((u for u in fresh if u<=c),default=-100)
        h=min((u for u in fresh if u>c),default=100)
        if h-l<=.32 and max(c-l,h-c)<=.25:votes.append(tc)
    if len(votes)<3:return False
    center=median(votes)
    return abs(center-c)<=.10 and median(abs(v-center) for v in votes)<=.10

def accept(r):
    if not r.get('x') or r['state']!='estable' or r.get('light') is not False:return False
    if r['follow']!='sin_patron' or r['spatial'] not in ('sin_patron','desigual') or not r['longEnough']:return False
    if set(r['limits'])-{'cruce_y_ajuste','color_repetido','contraste_desigual'}:return False
    x,c=r['x'],r['t']
    if not .5<=c<=10 or x[21]!=1 or x[20] not in (0,1,2) or not 0<=x[0]<=.30:return False
    if abs(x[12])>.06 or not 0<=x[16]<=.05 or abs(x[7])*c>.40:return False
    if score(x,c)<(.92 if x[23] or c>5 else .87):return False
    return evidence(r['times'],r['z'],r['rgb'],c)
