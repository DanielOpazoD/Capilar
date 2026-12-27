#!/usr/bin/env python3
"""Auditoría del banco óptico sintético de 271 con la biblioteca estándar."""
import argparse
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
ORDER = tuple(range(7))
PERMUTATIONS = list(itertools.permutations(ORDER))
PULSES = [652333, 1384283, 2768464, 3859109, 5473341, 6715021, 8115400]


def require(ok, label):
    if not ok:
        raise ValueError(label)


def check(a, b, name="observación"):
    if isinstance(a, dict):
        require(set(a)==set(b),name+" campos")
        for k in a:
            check(a[k],b[k],name+"."+k)
    elif isinstance(a, float):
        require(math.isclose(a,b,rel_tol=1e-10,abs_tol=1.001e-7),name)
    else:
        require(a==b,name)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def compress_capture(d, sha):
    require(d["version"]==256 and d["width"]==1080 and d["height"]==1920,"Dimensiones")
    require(all(d[k]==0 for k in ("cameraDrops","unlocked","gaps","maximumOffsetUS")),"Calidad")
    # La primera ejecución no leía el núcleo. Exigimos que las siete medias
    # originales, sus tiempos, saturaciones y ajustes permanezcan idénticos.
    original = [{k:v for k,v in f.items() if k!="coreGreen"} for f in d["direct"]]
    require(digest(json.dumps(original,sort_keys=True).encode())==sha,"No es el estímulo sintético")
    pair = {}
    for key in ("direct","decoded"):
        rows = []
        for f in d[key]:
            require(all(20*(c["greenLow"]+c["greenHigh"])<1521 for c in f["colors"]),"Recorte")
            rows.append([f["us"],f["beaconGreen"],[c["g"] for c in f["colors"]],f["coreGreen"]])
        pair[key]=rows
    return pair


def light_sequence(frames):
    require(len(frames)==252,"Parejas")
    y = []
    for i,(t,beacon,g,core) in enumerate(frames):
        require(t==round(i*1e6/30),"PTS")
        require(len(g)==len(core)==7 and all(0<x<=255 for x in g+core),"Zonas")
        require(2<=beacon<=253,"Recorte de baliza")
        y.append(beacon)
    require(max(y)-min(y)>=60,"Contraste de baliza")
    threshold=(max(y)+min(y))/2
    rising = [i for i in range(1,len(y)) if y[i]>threshold>=y[i-1]]
    require(rising==[13,35,76,109,157,194,236],"Pulsos")
    return [(frames[i][0]+frames[i-1][0])/2 for i in rising]


def source(mode):
    def code(i,k):
        if mode=="plano":
            return 136.
        t=(4000*i-234000)/1_004_000
        j=0 if mode=="iguales" else k
        amplitude=(16,16,10,10,8,8,7)[j]
        phase=2*math.pi*((j//2+1)/3.2)*t+(j%2)*math.pi/2
        return 136+amplitude*math.sin(phase)+3*math.sin(.6*t)
    return [[code(i,j) for j in ORDER] for i in range(2201)]


def feature(g, other=None):
    ref = g if other is None else other
    return [2.2*math.log(x) for x in [*g, g[0]/median(ref[1:5]),g[5]/ref[6]]]


def reference(rows, us, spread, bound):
    def interpolate(t):
        k=math.floor(t/4000)
        fraction=t/4000-k
        return [(1-fraction)*x+fraction*y for x,y in zip(rows[k],rows[k+1])]
    start,end=us-spread,us+spread
    candidates=[interpolate(start),interpolate(end),*rows[math.ceil(start/4000):math.floor(end/4000)+1]]
    lower=[min(g)-bound for g in zip(*candidates)]
    upper=[max(g)+bound for g in zip(*candidates)]
    return feature(interpolate(us)), feature(lower,upper), feature(upper,lower)


def calculate_errors(events):
    n=len(events)
    require(n>0,"Sin observaciones")
    summary=dict(observations=n,worsened=0,improved=0,uncertain=0,unchanged=0)
    terms=[]
    for d,c,x,l,h in events:
        a,b=abs(d-x),abs(c-x)
        gap=abs(c-d)
        overlap=(a+b-gap)/2
        # La distancia del intervalo de cámara al de referencia da el mínimo.
        upper=max(abs(d-l)+abs(c-l),abs(d-h)+abs(c-h))
        lower=max(0,min(d,c)-h,l-max(d,c))
        terms.append((a,b,gap,overlap,lower,(upper-gap)/2,b-overlap,a-overlap))
        variation=[abs(c-t)-abs(d-t) for t in (l,h)]
        if gap<=1e-12:
            summary["unchanged"]+=1
        elif min(variation)>1e-12:
            summary["worsened"]+=1
        elif max(variation)<-1e-12:
            summary["improved"]+=1
        else:
            summary["uncertain"]+=1
    keys="direct decoded codec shared sharedMin sharedMax created removed".split()
    summary.update({k:math.fsum(col)/n for k,col in zip(keys,zip(*terms))})
    return summary


def best(rows, branch):
    # Coste total sin reordenar la salida. Se planean todas las biyecciones.
    nominal=[[sum((r[branch][k]-r[2][j])**2 for r in rows) for k in ORDER] for j in ORDER]

    def cost(matrix,perm):
        return sum(matrix[j][k] for j,k in enumerate(perm))

    selected=min(PERMUTATIONS,key=lambda m:cost(nominal,m))
    # Cota conservadora de la ventaja sobre cada alternativa. Se calcula
    # la diferencia de cuadrados directamente en ambos extremos.
    def gap(j,k):
        total=0.
        for r in rows:
            a,b=r[branch][k],r[branch][selected[j]]
            lo,hi=r[3][j],r[4][j]
            total+=min((a-lo)**2-(b-lo)**2,(a-hi)**2-(b-hi)**2)
        return total
    robust=[[gap(j,k) for k in ORDER] for j in ORDER]
    margin=min(cost(robust,m) for m in PERMUTATIONS if m!=selected)/(len(rows)*7)
    return selected,margin


def identify(rows):
    (d,m),(c,n)=best(rows,0),best(rows,1)
    out=dict(windows=len(rows),state="uncertain",directMargin=m,decodedMargin=n)
    if d==c and min(m,n)>5e-8:
        out.update(assignment=list(d),state="aligned" if d==ORDER else "permuted")
    return out


def compare_support(data):
    a,b,whole,core,rim=map(sum,zip(*(r[:5] for r in data)))
    n=len(data)
    small=sum(r[5]>1e-12 for r in data)
    full=sum(r[6]<-1e-12 for r in data)
    return dict(observations=n,direct=a/n,decoded=b/n,directWholeError=whole/n,
                directCoreError=core/n,directBorderError=rim/n,coreCloser=small,
                wholeCloser=full,unresolved=n-small-full)


def evaluate(mode, pair, calibration=.15, extra=1000):
    da=light_sequence(pair["direct"])
    db=light_sequence(pair["decoded"])
    require(da==db,"Desfase del códec")
    ref=source(mode)
    slope=(PULSES[-1]-PULSES[0])/(da[-1]-da[0])
    midpoint=(da[-1]+da[0])/2
    spread=slope*33334+extra
    signals={}
    levels,changes,center_ring,witness=[],[],[],[]
    first,second,support=[],[],[]
    for a,b in zip(pair["direct"],pair["decoded"]):
        stamp=a[0]
        t=PULSES[0]+slope*(stamp-da[0])
        if t-spread<PULSES[0] or t+spread>PULSES[-1]:
            continue
        x,low,high=reference(ref,t,spread,calibration)
        sample=[feature(a[2]),feature(b[2]),x,low,high]
        levels.extend(list(zip(*sample))[:7])
        for j in ORDER:
            # El borde tiene ocho veces los píxeles del núcleo.
            def local(frame):
                u,v=frame[2][j],frame[3][j]
                return 2.2*math.log(v),2.2*math.log((9*u-v)/8)
            raw,rim=local(a)
            post,edge=local(b)
            original=sample[0][j]
            gains=[abs(original-q)-abs(raw-q) for q in (low[j],high[j])]
            support.append((abs(raw-rim),abs(post-edge),abs(original-x[j]),
                            abs(raw-x[j]),abs(rim-x[j]),min(gains),max(gains)))
        candidates=[p for p in signals if 225000<=stamp-p<=275000]
        signals[stamp]=sample
        if not candidates:
            continue
        start=min(candidates,key=lambda p:abs(stamp-p-250000))
        prev=signals[start]
        delta=[[v-u for v,u in zip(current,prev[k])] for current,k in zip(sample,[0,1,2,4,3])]
        columns=list(zip(*delta))
        changes.extend(columns[:7])
        center_ring.append(columns[7])
        witness.append(columns[8])
        if stamp<midpoint:
            first.append(delta)
        if start>=midpoint:
            second.append(delta)
    a,b=identify(first),identify(second)
    state="uncertain"
    if "assignment" in a and "assignment" in b:
        state=a["state"] if a["assignment"]==b["assignment"] else "changed"
    return dict(schema="capilar-study-271",origin="synthetic",uncertainty="declaredAndClock",
                frames=len(signals),windows=len(center_ring),levels=calculate_errors(levels),
                changes=calculate_errors(changes),centerRing=calculate_errors(center_ring),
                nearFar=calculate_errors(witness),first=a,second=b,consistency=state,
                support=compare_support(support))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ensayo",type=Path,help="Comparar con una generación de laboratorio")
    parser.add_argument("--guardar",action="store_true",help="Guardar solo en el directorio del ensayo")
    args=parser.parse_args()
    root=args.ensayo or HERE
    archive=root/"Banco271.json.gz"
    results=root/"Resultados.json"
    known=json.loads((HERE/"Directas.json").read_bytes())
    if args.ensayo:
        bank={}
        swift={}
        for k,sha in known.items():
            data=json.loads((root/(k+".json")).read_bytes())
            require(data["bitrate"]==(2000000 if k=="estable2" else 12000000),"Tasa de bits")
            bank[k]=compress_capture(data,sha)
            swift[k]=json.loads((root/(k+"-resultado.json")).read_bytes())
        payload=gzip.compress(json.dumps(bank,sort_keys=True,separators=(",",":")).encode(),mtime=0)
        report=dict(sha256=digest(payload),cases=swift)
    else:
        require(not args.guardar,"Indicar --ensayo para guardar")
        report=json.loads(results.read_bytes())
        payload=archive.read_bytes()
        bank=json.loads(gzip.decompress(payload))
    require(digest(payload)==report["sha256"] and set(bank)==set(known),"Integridad")
    require(bank["estable12"]["direct"]==bank["estable2"]["direct"],"Cambio en la entrada común")
    for name,signal in bank.items():
        result=evaluate(name,signal)
        check(result,report["cases"][name],name)
        delta=result["changes"]
        print(name,result["consistency"],"compartido %.6f [%.6f, %.6f], códec %.6f, núcleo–borde %.6f" %
              (delta["shared"],delta["sharedMin"],delta["sharedMax"],delta["codec"],result["support"]["direct"]))
    if args.guardar:
        archive.write_bytes(payload)
        results.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")


if __name__=="__main__":
    main()
