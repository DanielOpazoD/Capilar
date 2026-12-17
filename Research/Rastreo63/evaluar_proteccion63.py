"""Análisis posterior a la primera prueba y confirmación en otras manos."""
import json,numpy as np
from ajustar63 import predictions,apply63,save,HERE,ROOT
from inferir63 import OUT
from proteccion63 import check,protect,second_lock
from examen63 import reduce,csv_file,intervals
from evaluar61 import score

def evaluate(name,policy):
    rows,z,_,base,q,raw=predictions(name)
    first=apply63(rows,z,base,q,policy)
    protected=protect(z,raw[1],q,base,first)
    change=[];rec=[]
    for r,a,b,c in zip(rows,base,first,protected):
        assert c==a or c==b
        if a:assert a==b==c
        s=score(r,c)
        change.append((dict(r,base=a),b,c))
        rec.append(dict(banco=name,mano=r['seed'],clip=r['key'],sha256=r['sha'],tipo=r.get('view',''),
               objetivo=r['T'],ancla=r['reason'],t62=a and a['t90'],original=b and b['t90'],
               conProteccion=c and c['t90'],veto=int(b is not None and c is None),
               acierto=int(s['hit']),falso=int(s['fp']),error=s['error']))
    print(name,len(rows),'vetadas',sum(c['veto'] for c in rec),flush=True)
    return change,rec

def compare(items):
    a=[(r,b) for r,b,c in items]
    b=[(r,c) for r,_,c in items]
    return dict(original=reduce(a),protected=reduce(b))

def main():
    p=check()
    files=[];results={};bright=[];total=[]
    for name in ('coincide','brillo','giro','usual'):
        v,csv=evaluate(name,p)
        files.extend(csv)
        results[name]=compare(v)
        if name!='coincide':
            total.extend(v)
            if name!='usual':bright.extend(v)
    results['intenso']=compare(bright)
    results['total']=compare(total)
    save(ROOT/'revision.json',results)
    import time
    for _ in range(260):
        if 'rev replica' in (ROOT/'replica.log').read_text():break
        time.sleep(3)
    v,csv=evaluate('replica',p)
    assert len(v)==320 and {r['seed'] for r,_,_ in v}==set(range(1910001,1910081))
    assert len({r['sha'] for r,_,_ in v})==320
    assert not {r['sha256'] for r in csv}&{r['sha256'] for r in files}
    new={k:compare([t for t in v if t[0]['view']==k]) for k in sorted(set(r['view'] for r,_,_ in v))}
    new['global']=compare(v)
    summary=new['global']['protected']
    direct=new['en el cruce']['protected']['added']
    original=results['coincide']['protected']['added']
    qualified=(not summary['newfp'] and direct['valid']==direct['hit'] and
            new['tardío']['protected']['added']['hit']>0 and
            summary['candidate']['precision']>=summary['base']['precision'] and original['valid']==original['hit'])
    doc=dict(retrospective=results,fresh=new,passes=bool(qualified),lock=second_lock(),
             uncertainty=intervals([(r,c) for r,b,c in v]))
    save(HERE/'Proteccion.json',doc)
    csv_file(OUT/'Replica.csv',csv)
    csv_file(OUT/'ProteccionRetrospectiva.csv',files)
    print('Confirmación de la protección',qualified,flush=True)

if __name__=='__main__':main()
