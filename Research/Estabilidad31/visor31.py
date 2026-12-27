"""Informe autónomo con filtros de duración y ejemplos por pares de ruido."""
from pathlib import Path
from hashlib import sha256
import json
import base64
import sys
from comprobar31 import read


def value(v):
    return float(v) if v else None


def create(d,out):
    specs=[('Mediciones',['T90_30_s','T90_31_s','T90_testigo_s','T90_pareado_s']),
           ('Ventanas',['r30_14','r30_24','r31_14','r31_24']),
           ('Adaptacion',['T31_14','T31_24','T_fijo','T_adaptado'])]
    sets=[]
    for name,fields in specs:
        sets.append([[value(r['T90_simulado_s']),*[value(r[k]) for k in fields]] for r in read(out,name)])
    main={r['id']:r for r in read(out,'Mediciones')}
    copies=read(out,'Repeticiones')
    review=[]
    conditions=[('Ambas lecturas acertadas',lambda a,b,t:a and b and t>=6 and max(abs(a-t),abs(b-t))<.5),
                ('Una repetición sin cifra',lambda a,b,t:(a is None)!=(b is None)),
                ('El ruido cambia el resultado',lambda a,b,t:a and b and abs(a-b)>1.5),
                ('Relleno lento subestimado',lambda a,b,t:a and b and t>=8 and max(a,b)<t-1.5)]
    seen=set()
    for label,condition in conditions:
        for c in copies:
            a=main[c['original']]
            t=value(a['T90_simulado_s'])
            if t is None or a['id'] in seen or not condition(value(a['T90_31_s']),value(c['T90_31_s']),t):
                continue
            seen.add(a['id'])
            folder=d/a['banco']
            with (folder/'truth.jsonl').open() as f:
                v=next(z for z in map(json.loads,f) if z['key']==a['id'])
            videos=[]
            for r in (a,c):
                raw=(folder/'clips'/(r['id']+'.mp4')).read_bytes()
                if sha256(raw).hexdigest()!=r['sha256']:
                    raise ValueError('Video cambiado')
                videos.append(dict(old=value(r['T90_30_s']),new=value(r['T90_31_s']),
                                   data=base64.b64encode(raw).decode()))
            review.append(dict(name=label,T=t,onset=v['onset'],videos=videos))
            break
    if len(review)!=4:
        raise ValueError('Falta un ejemplo')
    report=json.loads((out/'Resultados.json').read_text())
    data=dict(sets=sets,review=review,rep=report['repeat'],late=report['late']['all'])
    page=Path(__file__).with_name('visor31.html').read_text()
    txt=json.dumps(data,allow_nan=False,separators=(',',':')).replace('<',r'\u003c')
    (out/'Capilar31.html').write_text(page.replace('@@DATA@@',txt))


if __name__=='__main__':
    create(*map(Path,sys.argv[1:3]))
