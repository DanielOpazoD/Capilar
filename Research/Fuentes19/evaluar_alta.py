"""Ensayo independiente con la cadencia de cámara nativa."""
from evaluar import csv, json, Path, Counter, seeds, require, summary, metrics, SEEDS, scenes
from alta import high

def analyze(folder):
    labels=list(csv.DictReader(open('build/alta.csv')))
    predictions=map(json.loads,(Path(folder)/'salida/alta.jsonl').read_text().splitlines())
    used=seeds() | {t.seed for k in SEEDS for _,_,t in scenes(k)}
    rows=[]
    for (_,i,t),l,r in zip(high(),labels,predictions,strict=True):
        require(l['id']==r['id']==f'{i:04}' and int(l['seed'])==t.seed and int(l['fps'])==t.rate
                and t.seed not in used and l['registro']==t.kind,'Prueba de cadencia')
        used.add(t.seed)
        mae=err=None
        if 't' in r and t.kind=='completo':
            ref=float(l['t90_visible'])
            mae=abs(r['t']-ref)
            err=max(mae,abs(float(r['display'].replace(',','.'))-ref))
        point=r.get('point',False)
        proposed=r.get('high',False)
        rows.append(dict(l,base=point,propuesta=proposed,extra=proposed and not point,
                         lectura='t' in r,mae=mae,error=err))
    out={}
    for freq in ('50','60'):
        group=[r for r in rows if r['fps']==freq]
        out[freq]=dict(clases=Counter(r['registro'] for r in group),
                       lecturas=Counter(r['registro'] for r in group if r['lectura']),
                       **{k:metrics(group,k) for k in ['base','propuesta','extra']})
    return out

if __name__=='__main__':
    import sys
    print(json.dumps(analyze(sys.argv[1] if len(sys.argv)>1 else '.'),indent=2,allow_nan=False))
