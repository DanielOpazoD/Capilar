#!/usr/bin/env python3
"""Recalcula el reloj, la fotometría y la pérdida de contraste de un banco sintético."""
import argparse
from bisect import bisect_left
import gzip
import hashlib
import json
from math import isclose, log
from pathlib import Path
from statistics import median
import subprocess

HERE = Path(__file__).resolve().parent
MODES = ("rapido","lento","debil","detenido89","detenido895","minimo91","destello","deriva","tardio")
MARKS = [13,44,73,116,151,211,249,294,348,401]
RATES = (12,2)


def require(ok, label):
    if not ok:
        raise ValueError(label)


def verify(a,b,where):
    if isinstance(a,dict):
        require(a.keys()==b.keys(),f"{where}, campos {a.keys() ^ b.keys()}")
        for key in a:
            verify(a[key],b[key],where+"."+key)
    elif isinstance(a,float):
        require(isclose(a,b,rel_tol=1e-10,abs_tol=1.01e-5),f"{where}, {a} vs {b}")
    else:
        require(a==b,f"{where}, {a} vs {b}")


def sensor(mode):
    # Reconstrucción independiente del estímulo. Nunca usa una muestra BGRA.
    final=152 if mode=="debil" else 118
    period={"rapido":1.5,"tardio":9.7}.get(mode,7)
    limit={"detenido89":.89,"detenido895":.895,"destello":.895,"deriva":.89,"minimo91":.91}.get(mode,1)
    rows=[]
    for i in range(3601):
        s=(4000*i-171000)/1003000
        t=s-2.9
        q=1 if t < -1.1 else 0 if t<0 else min(limit,1-10**(-t/period))
        level=round(20000*(final/160)**(2.2*q))
        pulse=any(m-.5<=30*s<m+4.5 for m in MARKS)
        rows.append(dict(us=i*4000,counts=20+level+i%3-1,beacon=3010 if pulse else 210,trigger=t>=0))
    return dict(rows=rows,dark=20,countError=2,timingUS=500,schema="capilar-photodiode-280",
                independent=True,origin="synthetic")


def marks(profile):
    t=(max(v for _,v in profile)+min(v for _,v in profile))/2
    return [(u+v)/2 for (u,a),(v,b) in zip(profile,profile[1:]) if a<=t<b]


def track(raw,gamma,radius,time_error):
    def anchor(start):
        values=[x for t,x in raw if start<=t<=start+.5]
        m=median(values)
        return m,max(abs(x-m) for x in values)
    hi,h=anchor(-1.85)
    lo,l=anchor(-.8)
    bound=radius or max(.05,h,l)
    require(lo-hi>2*bound,"Polaridad o contraste")
    amp=gamma*log(lo/hi)
    optimistic=(lo+bound)**.1*(hi+bound)**.9
    pessimistic=(lo-bound)**.1*(hi-bound)**.9
    seq=[(t,x) for t,x in raw if 0<=t<=10]
    progress=[(t,log(lo/x)/log(lo/hi)) for t,x in seq]

    def first(test):
        run=None
        for i,(t,x) in enumerate(seq):
            if test(t,x):
                if run is None:
                    run=i
                if t-seq[run][0]>=.2-1e-9:
                    return run
            else:
                run=None
        return None

    i=first(lambda t,x:x<=lo**.1*hi**.9)
    a=first(lambda t,x:x-bound<=optimistic)
    b=first(lambda t,x:x+bound<=pessimistic)
    back=None if i is None else first(lambda t,x:t>seq[i][0] and x-bound>optimistic)
    status=("recross" if back is not None else "sustained" if i is not None and b is not None
            else "below" if a is None else "uncertain")
    event=dict(state=status)
    if i is not None:
        event["nominalMS"]=round(1000*seq[i][0],5)
    if a is not None:
        event["earliestMS"]=round(1000*max(0,seq[max(0,a-1)][0]-time_error),5)
    if b is not None:
        event["latestMS"]=round(1000*(seq[b][0]+time_error),5)
    return amp,event,progress


def edge(r,d,c):
    times=[t for t,_ in r]
    expected=[]
    errors=[]
    lost=[0,0,0]
    n=0
    for i,(t,x) in enumerate(d):
        m=bisect_left(times,t)
        expected.append(None)
        if not 0<m<len(times):
            continue
        left,y=r[m-1]
        right,z=r[m]
        p=y+(t-left)/(right-left)*(z-y)
        expected[i]=p
        if not .85<=p<=.95:
            continue
        v=c[i][1]
        errors.append((abs(x-p),abs(v-p),abs(x-v)))
        k=min(range(i),key=lambda k:abs(t-d[k][0]-.25))
        if abs(t-d[k][0]-.25)>.025 or expected[k] is None or p-expected[k]<.005:
            continue
        n+=1
        fail_d=x-d[k][1]<.75*(p-expected[k])
        fail_c=v-c[k][1]<.75*(p-expected[k])
        lost[0]+=fail_d
        lost[1]+=fail_c
        lost[2]+=fail_c and not fail_d
    out=dict(frames=len(errors),windows=n,lostDirect=lost[0],lostDecoded=lost[1],lostAfterEncoding=lost[2])
    for key,col in zip(("directMAE","decodedMAE","codecMAE"),zip(*errors)):
        out[key]=100*sum(col)/len(col)
    return out


def evaluate(mode,bank,rate):
    s=sensor(mode)
    p=marks([(row["us"],row["beacon"]) for row in s["rows"]])
    start=marks([(row["us"],row["trigger"]) for row in s["rows"]])[0]
    signals=[bank["direct"],bank[str(rate)]]
    for path in signals:
        require(len(path)==420 and all(u==round(i*1e6/30) and 0<g<255 and 2<=b<=253
                                      for i,(u,g,b) in enumerate(path)),"Muestras")
        q=marks([(t,b) for t,_,b in path])
        require(len(p)==len(q)==10 and q==[(path[i-1][0]+path[i][0])/2 for i in MARKS],"Baliza")
    factor=(p[-1]-p[0])/(q[-1]-q[0])
    def external(u):
        return p[0]+factor*(u-q[0])
    residual=max(abs(external(x)-y) for x,y in zip(q,p))
    require(residual<33334 and .98<factor<1.02,"Reloj")
    light=[((row["us"]-start)/1e6,row["counts"]-s["dark"]) for row in s["rows"]]
    reference,truth,r=track(light,1,2,.0025)
    result=dict(schema="capilar-delay-280",origin="synthetic",pulses=len(q),
                maxResidualMS=residual/1000,reference=truth)
    curves=[]
    for name,path in zip(("direct","decoded"),signals):
        data=[((external(t)-start)/1e6,g) for t,g,_ in path]
        amp,event,values=track(data,2.2,None,.0045+.033334*factor)
        curves.append(values)
        result[name]=event
        result[name+"Contrast"]=amp/reference
        if event["state"]==truth["state"]=="sustained":
            result[name+"Delay"]=dict(nominalMS=event["nominalMS"]-truth["nominalMS"],
                minimumMS=event["earliestMS"]-truth["latestMS"],
                maximumMS=event["latestMS"]-truth["earliestMS"])
    result["edge"]=edge(r,*curves)
    return result


def load_pair(path):
    d=json.loads(path.read_bytes())
    require(d["version"]==256 and d["width"]==1080 and d["height"]==1920 and
            d["bitrate"]==int(path.stem.split("-")[1])*1000000,"Captura")
    require(all(d[k]==0 for k in ("cameraDrops","unlocked","gaps","maximumOffsetUS")),"Continuidad")
    def compact(rows):
        output=[]
        for f in rows:
            c=f["colors"][0]
            require((c["greenHigh"]+c["greenLow"])*20<1521,"Recorte")
            output.append([f["us"],c["g"],f["beaconGreen"]])
        return output
    return compact(d["direct"]),compact(d["decoded"])


def generate(folder,binary):
    bank,answers={},{}
    for mode in MODES:
        source=folder/(mode+"-fuente.json")
        require(sensor(mode)==json.loads(source.read_bytes()),"Referencia sintética "+mode)
        data=bank[mode]={}
        for rate in RATES:
            name=f"{mode}-{rate}"
            path=folder/(name+".json")
            direct,data[str(rate)]=load_pair(path)
            require(direct==data.setdefault("direct",direct),"Cambió la entrada directa")
            output=subprocess.check_output([binary,"--comparar",path,source])
            answers[name]=json.loads(output)
    blob=gzip.compress(json.dumps(bank,sort_keys=True,separators=(",",":")).encode(),mtime=0)
    return blob,dict(sha256=hashlib.sha256(blob).hexdigest(),cases=answers)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ensayo",type=Path)
    parser.add_argument("--swift",type=Path)
    args=parser.parse_args()
    require(bool(args.ensayo)==bool(args.swift),"Se necesitan ambos argumentos")
    root=args.ensayo or HERE
    bankfile=root/"Banco280.json.gz"
    resultfile=root/"Resultados.json"
    if args.ensayo:
        blob,out=generate(root,args.swift.resolve())
    else:
        blob=bankfile.read_bytes()
        out=json.loads(resultfile.read_bytes())
    require(out["sha256"]==hashlib.sha256(blob).hexdigest(),"Integridad")
    bank=json.loads(gzip.decompress(blob))
    require(set(bank)==set(MODES) and len(out["cases"])==2*len(MODES),"Escenarios")
    for mode in MODES:
        for rate in RATES:
            key=f"{mode}-{rate}"
            a=evaluate(mode,bank[mode],rate)
            verify(a,out["cases"][key],key)
            print(key,*[a[k]["state"] for k in ("reference","direct","decoded")],
                  "pérdidas nuevas",a["edge"]["lostAfterEncoding"],"/",a["edge"]["windows"])
    for rate in RATES:
        trials=[out["cases"][f"{mode}-{rate}"] for mode in MODES]
        positive=[t for t in trials if t["reference"]["state"]=="sustained"]
        negative=[t for t in trials if t["reference"]["state"]=="below"]
        for channel in ("direct","decoded"):
            delays=[abs(t[channel+"Delay"]["nominalMS"]) for t in positive if channel+"Delay" in t]
            false=sum(t[channel]["state"]=="sustained" for t in negative)
            frames=sum(t["edge"]["frames"] for t in trials)
            colour=sum(t["edge"][channel+"MAE"]*t["edge"]["frames"] for t in trials)/frames
            print(f"{rate} Mb/s · {channel} · {len(delays)}/{len(positive)} comparables, "
                  f"error medio absoluto {sum(delays)/len(delays):.2f} ms, "
                  f"cruces sin respaldo {false}/{len(negative)}, error de color {colour:.3f} pp")
        print("Ventanas", {k:sum(t["edge"][k] for t in trials)
                            for k in ("windows","lostDirect","lostDecoded","lostAfterEncoding")})
    if args.ensayo:
        bankfile.write_bytes(blob)
        resultfile.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")


if __name__=="__main__":
    main()
