#!/usr/bin/env python3
"""Repetir el ensayo 286 en Python estándar, incluida la calibración independiente."""
import argparse
from bisect import bisect_left
import gzip
import hashlib
import json
from math import exp, isclose, log
from pathlib import Path
from statistics import median,mean
import subprocess

HERE=Path(__file__).resolve().parent
MODES=["escalera","rapido","lento","ganancia","deriva","testigo","detenido89","detenido895",
       "reanudado","minimo91","local","transferencia","obstruccion","tardio"]
LEVELS=[.48,.91,-.10,.87,.24,.98,.64,.08,1.07,.76,.32,.89,0,.80,.56,.94,.16,.84,.40,.70]
CHANNELS=("direct","witnesses","calibrated")


def require(ok,message):
    if not ok:
        raise ValueError(message)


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
    ix=MODES.index(mode)
    pulses=[13,44,76,116,157,207,245,298,348,401]
    if ix>0:
        for i in range(1,9):
            pulses[i]+=(1 if i%2==0 else -1)*(3+(ix*3+i*7)%5)
    slope=1.001 if ix==0 else .998+(ix%5)*.0007
    period={"rapido":1.65,"lento":7.35,"ganancia":6.2,"testigo":7.65,"tardio":9.6}.get(mode,6.8)
    shape=.82+(ix%4)*.22
    cap={"detenido89":.89,"local":.89,"deriva":.895,"detenido895":.895,"obstruccion":.895,
         "minimo91":.91}.get(mode,1)
    rows=[]
    for i in range(3601):
        sec=(4000*i-138500-ix*3000)/(1e6*slope)
        t=sec-(2.82+(ix%5)*.023)
        if t<0:
            q=1 if t< -1.1 else 0
        elif ix==0:
            q=LEVELS[min(19,int(2*t))]
        else:
            q=min(cap,1-10**(-((t/period)**shape)))
            if mode=="reanudado":
                q=min(q,.888+max(0,t-7.9)*.055)
        count=40+round(38000*exp(-.68*q))+(i*17+ix)%5-2
        pulse=any((m-.5)/30<=sec<(m+4.5)/30 for m in pulses)
        rows.append(dict(us=4000*i,counts=count,beacon=3050 if pulse else 360,trigger=t>=0))
    return dict(schema="capilar-photodiode-280",origin="synthetic",independent=True,dark=40,
                countError=3,timingUS=650,rows=rows)


def marks(samples):
    threshold=(max(v for _,v in samples)+min(v for _,v in samples))/2
    return [(t+u)/2 for (t,x),(u,y) in zip(samples,samples[1:]) if x<=threshold<y]


def clocks(mode,frames):
    require(len(frames)==420 and all(u==round(i*1e6/30) and len(g)==7 and
            all(0<x<=255 for x in g+[y]) and 2<=b<=253 and 2<=d<=253
            for i,(u,b,d,g,y) in enumerate(frames)),"Cuadros")
    external=sensor(mode)["rows"]
    start,=marks([(r["us"],r["trigger"]) for r in external])
    p=marks([(r["us"],r["beacon"]) for r in external])
    q=marks([(f[0],f[1]) for f in frames])
    require(len(p)==len(q)==10 and q==marks([(f[0],f[2]) for f in frames]),"Pulsos")
    factor=(p[-1]-p[0])/(q[-1]-q[0])
    def time(us):
        return p[0]+factor*(us-q[0])
    residual=max(abs(time(t)-y) for t,y in zip(q,p))
    require(residual<33334 and .98<factor<1.02,"Sincronía")
    points=[((time(u)-start)/1e6,g,y) for u,b,d,g,y in frames]
    light=[((r["us"]-start)/1e6,r["counts"]-40) for r in external]
    return points,light,p,.00465+.033334*factor


class WitnessError(Exception):
    pass


def correct(g,targets):
    x=g[1:]
    slopes=[(targets[j]-targets[i])/(x[j]-x[i]) for i in range(6) for j in range(i+1,6)
            if abs(targets[j]-targets[i])>=18 and abs(x[j]-x[i])>1]
    if not slopes:
        raise WitnessError()
    slope=median(slopes)
    bias=median(y-slope*v for y,v in zip(targets,x))
    pairs=[(v,y) for v,y in zip(x,targets) if abs(slope*v+bias-y)<=.8]
    if len(pairs)<5:
        raise WitnessError()
    u,v=map(mean,zip(*pairs))
    den=sum((a-u)**2 for a,b in pairs)
    if den<=1:
        raise WitnessError()
    gain=sum((a-u)*(b-v) for a,b in pairs)/den
    if not .9<=gain<=1.1:
        raise WitnessError()
    return v+gain*(g[0]-u)


def equivalent(g,knots):
    if g<knots[0][0] or g>knots[-1][0]:
        raise IndexError("Extrapolación")
    j=max(1,bisect_left([a for a,b in knots],g))
    (a,b),(c,d)=knots[j-1:j+1]
    return 135*exp((b+(g-a)*(d-b)/(c-a))/2.2)


def fit(frames):
    data,s,pulses,_=clocks("escalera",frames)
    targets=[median(g[j] for t,g,_ in data if 0<=t<=10) for j in range(1,7)]
    require(max(targets)-min(targets)>=70 and all(b-a>=10 for a,b in
            zip(sorted(targets),sorted(targets)[1:])),"Testigos")
    levels=[]
    for j in range(20):
        t=j*.5+.1
        x=[correct(g,targets) for z,g,_ in data if t<=z<=t+.3]
        y=[v for z,v in s if t<=z<=t+.3]
        require(len(x)>=6 and len(y)>=30 and max(x)-min(x)<.8 and max(y)-min(y)<=12,"Escalón")
        levels.append((median(x),log(median(y))))
    steps=[x[0]-y[0] for x,y in zip(levels,levels[1:])]
    require(sum(a*b<0 for a,b in zip(steps,steps[1:]))>=8,"Cambios de sentido")
    center=median(y for x,y in levels)
    knots=sorted((x,y-center) for x,y in levels)
    require(knots[-1][0]-knots[0][0]>=12 and all(x-a>.15 and y>b for (a,b),(x,y)
            in zip(knots,knots[1:])),"Tabla no monótona")
    errors=[abs(equivalent(x,knots[:i]+knots[i+1:])-135*exp(y/2.2))
            for i,(x,y) in enumerate(knots) if 0<i<19]
    return targets,knots,pulses,max(.05,max(errors))


# Cálculo independiente del cruce y las ventanas del banco 280.
def track(raw,gamma,radius,time_error,camera_floor=.05):
    def anchor(start):
        values=[x for t,x in raw if start<=t<=start+.5]
        m=median(values)
        return m,max(abs(x-m) for x in values)
    hi,h=anchor(-1.85)
    lo,l=anchor(-.8)
    bound=max(radius or camera_floor,h,l)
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


def evaluate(profile,name,frames):
    targets,knots,training,floor=profile
    data,light,pulses,radius=clocks(name,frames)
    delta=[a-b for a,b in zip(training,pulses)]
    require(sum(abs(a-b)>=70000 for a,b in zip(delta,delta[1:]))>=3,"Reutilización")
    _,truth,r=track(light,1,3,.00265)
    def stage(observed,f=.05):
        _,cross,values=track(observed,2.2,None,radius,f)
        e=edge(r,values,values)
        report=dict(crossing=cross,losses=e["lostDirect"],edgeMAE=e["directMAE"])
        if cross["state"]==truth["state"]=="sustained":
            report["delay"]=dict(nominalMS=cross["nominalMS"]-truth["nominalMS"],
                minimumMS=cross["earliestMS"]-truth["latestMS"],
                maximumMS=cross["latestMS"]-truth["earliestMS"])
        return report,e
    direct,e=stage([(t,g[0]) for t,g,_ in data])
    decoded,_=stage([(t,y) for t,g,y in data])
    answer=dict(schema="capilar-verify-286",origin="synthetic",state="compared",direct=direct,
                reference=truth,frames=e["frames"],windows=e["windows"],interpolationFloor=floor)
    try:
        fixed=[(t,correct(g,targets)) for t,g,_ in data if -1.9<=t<=10.06]
        lut=[(t,equivalent(x,knots)) for t,x in fixed]
    except WitnessError:
        answer["state"]="witness"
    except IndexError:
        answer["state"]="range"
    else:
        answer["witnesses"]=stage(fixed)[0]
        answer["calibrated"]=stage(lut,floor)[0]
    return answer,decoded


def generate(root,binary,old):
    bank={}
    cases={}
    decoded={}
    for mode in MODES:
        pair=root/(mode+".json")
        sensor_path=root/(mode+"-fuente.json")
        require(json.loads(sensor_path.read_bytes())==sensor(mode),"Referencia "+mode)
        raw=json.loads(pair.read_bytes())
        require(raw["version"]==256 and raw["width"]==1080 and raw["height"]==1920 and
                raw["bitrate"]==12000000,"Formato")
        require(all(raw[k]==0 for k in ("cameraDrops","unlocked","gaps","maximumOffsetUS")),"Continuidad")
        rows=[]
        for d,c in zip(raw["direct"],raw["decoded"]):
            require(all((a["greenHigh"]+a["greenLow"])*20<1521 for a in d["colors"]+[c["colors"][0]]),"Recorte")
            rows.append([d["us"],d["beaconGreen"],c["beaconGreen"],[a["g"] for a in d["colors"]],c["colors"][0]["g"]])
        bank[mode]=rows
        if mode!="escalera":
            cmd=[binary,"--comparar",root/"escalera.json",root/"escalera-fuente.json",pair,sensor_path]
            cases[mode]=json.loads(subprocess.check_output(cmd))
            before=json.loads(subprocess.check_output([old,"--comparar",pair,sensor_path]))
            decoded[mode]=dict(crossing=before["decoded"],edgeMAE=before["edge"]["decodedMAE"],
                              losses=before["edge"]["lostDecoded"])
            if "decodedDelay" in before:
                decoded[mode]["delay"]=before["decodedDelay"]
    blob=gzip.compress(json.dumps(bank,sort_keys=True,separators=(",",":")).encode(),mtime=0)
    return blob,dict(sha256=hashlib.sha256(blob).hexdigest(),cases=cases,decoded280=decoded)


def summary(report):
    cases=report["cases"]
    common=[n for n,x in cases.items() if all("delay" in x.get(k,{}) for k in CHANNELS)]
    print("Coinciden tiempos en",common)
    for k in (*CHANNELS,"decoded280"):
        steps=report[k] if k=="decoded280" else {n:x.get(k,{}) for n,x in cases.items()}
        def timing(names):
            lags=[abs(steps[n]["delay"]["nominalMS"]) for n in names if "delay" in steps[n]]
            return len(lags),round(mean(lags),3) if lags else None,sum(x<500 for x in lags)
        neg=[n for n,x in cases.items() if x["reference"]["state"]=="below"]
        fp=[n for n in neg if steps[n].get("crossing",{}).get("state")=="sustained"]
        abstain=[n for n in neg if not steps[n] or steps[n]["crossing"]["state"]=="uncertain"]
        error=mean(s["edgeMAE"] for n,s in steps.items() if cases[n]["state"]=="compared")
        print(k,"comparables, MAE ms, bajo 500 ms",timing(cases),"comunes",timing(common),
              "cruces sin respaldo",fp,"abstenciones negativas",abstain,"MAE pp",round(error,4))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("ensayo","swift","swift280"):
        p.add_argument("--"+name,type=Path)
    a=p.parse_args()
    require(len(set(map(bool,(a.ensayo,a.swift,a.swift280))))==1,"Se necesitan tres argumentos o ninguno")
    root=a.ensayo or HERE
    archive=root/"Banco286.json.gz"
    result=root/"Resultados.json"
    if a.ensayo:
        blob,out=generate(root,a.swift.resolve(),a.swift280.resolve())
    else:
        blob=archive.read_bytes()
        out=json.loads(result.read_bytes())
    require(hashlib.sha256(blob).hexdigest()==out["sha256"],"Huella")
    bank=json.loads(gzip.decompress(blob))
    require(set(bank)==set(MODES) and set(out["cases"])==set(out["decoded280"])==set(MODES[1:]),"Ensayos")
    profile=fit(bank["escalera"])
    for mode in MODES[1:]:
        answer,decoded=evaluate(profile,mode,bank[mode])
        verify(answer,out["cases"][mode],mode)
        verify(decoded,out["decoded280"][mode],mode+".decoded")
        print(mode,answer["state"],answer["reference"]["state"],
              *[answer.get(k,{}).get("crossing",{}).get("state","-") for k in CHANNELS])
    summary(out)
    if a.ensayo:
        archive.write_bytes(blob)
        result.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
