"""Auditar los once relojes como salidas internas. Ningún dato de esta tabla decide la emisión."""
import numpy as np
from banco60 import HERE,save
from informe60 import read,main,replica,sealed
from elegido60 import tag,SELECTED
from fusion60 import LABELS

def group(sel):
    valid = [r for r in sel if r['predictions']['59']['ok'] and r.get('pack')]
    if not valid:
        return None
    a = [r['pack']['local'] for r in valid]
    end = np.array([r['pack']['at']-r['pack']['onset'] for r in valid])
    t = np.array([r['T'] for r in valid])
    c,w = (np.array([v[k] for v in a]) for k in ('c','weights'))
    err = abs(c-t[:,None])
    use = (c>0)&(c<=end[:,None])&(c<=10.)
    hit = (err<.50)&use
    weight = w.mean(0)
    assert np.max(abs(w.sum(1)-1.))<.00001
    assert np.allclose(c[:,0],[r['predictions']['59']['value']['t90'] for r in valid])
    take = np.argmax(w,1)
    def line(name,j):
        return dict(nombre=name,peso=float(weight[j]),principal=int((take==j).sum()),
             aciertos=int(hit[:,j].sum()),internos=int((err[:,j]<.50).sum()),
             fuera=int((~use[:,j]).sum()),mae=float(err[:,j].mean()))
    personal = [r['predictions'][SELECTED] for r in valid]
    assert all(v['ok'] for v in personal)
    est = np.array([v['value']['t90'] for v in personal])
    good = abs(est-t)<.50
    any_valid = hit.any(1)
    return dict(n=len(t),manos=len(set(r['seed'] for r in valid)),tabla=[line(k,i) for i,k in enumerate(LABELS)],
        lector=dict(aciertos=int(good.sum()),mae=float(np.mean(abs(est-t)))),
        uno_o_mas=int(any_valid.sum()),posibles_perdidos=int((~good&any_valid).sum()),
        solo_mezcla=int((good&~any_valid).sum()),sin_acierto=int((~good&~any_valid).sum()),
        mayor_peso=int(hit[np.arange(len(t)),take].sum()))

def parts(items):
    tests = [('Todos',lambda r:True),('Con reflejo',lambda r:r['spec']),('Sin reflejo',lambda r:not r['spec']),
        ('Con guante',lambda r:r['glove']),('Sin guante',lambda r:not r['glove']),
        ('Tres dedos',lambda r:r['n']==3),('Pausa y reanudación',lambda r:r['variant']=='reanuda'),
        ('Menos de 3 s',lambda r:r['T'] and r['T']<3),
        ('De 3 a menos de 5 s',lambda r:r['T'] and 3<=r['T']<5),('De 5 a 10 s',lambda r:r['T'] and 5<=r['T'])]
    return {name:group([r for r in items if test(r)]) for name,test in tests}

if __name__=='__main__':
    a,b = [sum(read(k,h).values(),[]) for k,h in ((main,sealed()),(replica,tag()))]
    all_rows = a+b
    unique = list({r['sha256']:r for r in all_rows}.values())
    assert len(unique)==4316
    g = [parts(v) for v in (all_rows,a,b,unique)]
    assert g[0]==g[3]
    save(HERE/'datos/Relojes.json',dict(sello=tag(),grupos=g[:3]))
    for k,u in g[0].items():
        print(k,u['n'],u['lector']['aciertos'],u['uno_o_mas'],u['posibles_perdidos'],u['solo_mezcla'],
              max((r['aciertos'],r['nombre']) for r in u['tabla']))
