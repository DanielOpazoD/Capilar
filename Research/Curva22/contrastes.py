"""Efecto pareado de cada intervención. El denominador de identidad incluye las abstenciones."""
import json,sys,math
from pathlib import Path
from statistics import median,mean
def summarize(root):
    def load(name):return json.loads((root/(name+'.json')).read_text())
    labels=load('pares')
    a,b=load('previos'),load('campos')
    n=len(a)
    assert n==32 and len(b)==32 and len(labels)==n*9
    result={}
    if 'target_x' in labels[0]:
        def hit(data,l):
            row=data[str(l['scene'])][l['variant']]
            return row is not None and math.hypot(row['x']-l['target_x'],row['y']-l['target_y'])<l['radius']
        result['identidad']={v:[sum(hit(d,l) for l in labels if l['variant']==v) for d in (a,b)] for v in b['0']}
    for v in ('temblor','vecino','exposicion','gradiente'):
        result['saltos_'+v]=[sum(1 for g in d.values() if not g[v] or not g['base'] or abs(g[v]['x']-g['base']['x'])>=g['base']['r']) for d in (a,b)]
    for k,v,sign in [('light','exposicion',1),('movement','temblor',1),('neighbor','vecino',1),
                     ('delay','gradiente',1),('chroma','destello',-1),('amplitude','sin_respuesta',-1),('corrected90','mas_lento',1)]:
        diff=[g[v][k]-g['base'][k] for g in b.values() if g[v] and g['base'] and g[v][k]!=None and g['base'][k]!=None]
        result[v]=dict(n=len(diff),direccion=sum(d*sign>0 for d in diff),mediana=median(diff) if diff else None)
    for tag in ['raw90','corrected90']:
        diff=[abs(g['exposicion'][tag]-g['base'][tag])for g in b.values() if g['exposicion'] and g['base'] and
              g['exposicion'][tag] is not None and g['base'][tag] is not None]
        err=[abs(b[str(l['scene'])]['exposicion'][tag]-l['target']) for l in labels if l['variant']=='exposicion'
             and b[str(l['scene'])]['exposicion'] and b[str(l['scene'])]['exposicion'][tag] is not None]
        result[tag]=dict(n=len(diff),desplazamiento=median(diff),mae=mean(err))
    result['iguales']=sum(g['base'] is not None and g['base']==g['luz_equivalente'] for g in b.values())
    return result
if __name__=='__main__':
    print(json.dumps([summarize(Path(p)) for p in sys.argv[1:]],indent=2,allow_nan=False))
