#!/usr/bin/env python3
"""Repetir solo la evaluación de los estímulos sintéticos, sin Xcode ni hardware."""
import argparse
from bisect import bisect_right
import gzip
import hashlib
import json
import math
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
# Solo son admisibles los dos estímulos sintéticos de RegionalReferenceTest.swift.
SIGNALS = {
    "fijo": "343fd1ee4470b9fe0a547589bc4694ed26925e469b570f9aad327f0193c4c67d",
    "movil": "8fba57611f98e7084e05fbef21b4c4faefff86d476a7cf9b3be2a8624893dae1",
}
TESTS = ["fijo", "movil", "intercambio"]
CHANNELS = ["center", "ring", "centerRing", "nearFar"]


def require(ok, label):
    if not ok:
        raise ValueError(label)


def check(a, b, path="resultado"):
    if isinstance(a, dict):
        require(set(a) == set(b), path)
        for k, val in a.items():
            check(val, b[k], path + "." + k)
    elif isinstance(a, list):
        require(len(a) == len(b), path)
        for i, (x, y) in enumerate(zip(a, b)):
            check(x, y, f"{path}[{i}]")
    elif isinstance(a, float):
        require(math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-10), path)
    else:
        require(a == b, path)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify_source(source):
    require(source["schema"] == "capilar-green-268" and source["origin"] == "synthetic"
            and source["calibrated"] is True, "Solo banco sintético")
    require(source["pulseUS"] == [652333,1384283,2768464,3859109,5473341,6715021,8115400],
            "Pulsos del simulador")
    require(len(source["frames"]) == 2201, "Muestras de referencia")
    for i,row in enumerate(source["frames"]):
        t = (4000*i-234000)/1004000
        light = 5*math.sin(1.2*t)
        ring = 124+light+5.8*math.sin(2.9*t)
        check({"us":4000*i, "green":[143+light+9*math.sin(4.1*t), ring-1, ring+1,
                                     ring-2, ring+2, 120+light+2.8*math.cos(3.7*t), 118+light]}, row)


def edges(seq):
    g = [f["beaconGreen"] for f in seq]
    require(2 <= min(g) < max(g) <= 253 and max(g)-min(g) >= 60, "Contraste de baliza")
    active = [x > (max(g)+min(g))/2 for x in g]
    require(not active[0] and not active[-1], "Pulsos parciales")
    indices = [i for i in range(1,len(seq)) if active[i] != active[i-1]]
    bounds = [0, *indices, len(seq)]
    require(len(indices)==14 and all(b-a>=3 for a,b in zip(bounds,bounds[1:])), "Cantidad de marcas")
    rises = []
    for a, b in zip(indices[::2], indices[1::2]):
        require(80000 <= seq[b]["us"]-seq[a]["us"] <= 400000, "Ancho de pulso")
        rises.append((seq[a-1]["us"]+seq[a]["us"])/2)
    return rises


def sync(report, source):
    a = edges(report["direct"])
    b = edges(report["decoded"])
    e = source["pulseUS"]
    require(len(e)==len(a)==len(b) and max(abs(x-y) for x,y in zip(a,b)) <= 4000, "Marcas")
    slope = (e[-1]-e[0])/(a[-1]-a[0])
    residual = max(abs(y-e[0]-slope*(x-a[0])) for x,y in zip(a,e))
    times = [f["us"] for f in report["direct"]]
    gap = max(y-x for x,y in zip(times,times[1:]))
    require(.98 <= slope <= 1.02 and residual <= 1.02*gap, "Reloj")
    return dict(slope=slope, directUS=a, decodedUS=b, externalUS=e, residualUS=residual,
                sensitivityUS=max(33334.,float(gap)))


def contrasts(g):
    ring = median(g[1:5])
    return [2.2*math.log(x) for x in (g[0],ring,g[0]/ring,g[5]/g[6])]


def replay(capture, source, swap):
    clock = sync(capture, source)
    marks = clock["directUS"]
    spread = clock["sensitivityUS"]
    reference = source["frames"]
    stamps = [f["us"] for f in reference]

    def ref(t):
        target = (t-marks[0])*clock["slope"] + clock["externalUS"][0]
        k = bisect_right(stamps,target)
        require(0<k<len(stamps), "Referencia truncada")
        hold = (stamps[k]-target)/(stamps[k]-stamps[k-1])
        g = [x*hold+y*(1-hold) for x,y in zip(reference[k-1]["green"],reference[k]["green"])]
        if swap:
            g[0],g[5] = g[5],g[0]
        return contrasts(g)

    errors = {name: [] for name in CHANNELS}
    history = {}
    require(len(capture["direct"]) == len(capture["decoded"]) == 252, "Número de pares")
    require(capture["version"]==256 and capture["pixelsPerRegion"]==1521 and
            all(capture[k]==0 for k in ("gaps","unlocked","cameraDrops","maximumOffsetUS")),
            "Continuidad")
    for i,(a,b) in enumerate(zip(capture["direct"],capture["decoded"])):
        t = a["us"]
        require(t == b["us"] == round(i*1e6/30), "Parejas de tiempo")
        for frame in (a,b):
            require(len(frame["colors"])==7 and
                    all(0<c["g"]<=255 and 20*(c["greenHigh"]+c["greenLow"])<1521
                        for c in frame["colors"]), "Zonas")
        if not marks[0]+spread <= t <= marks[-1]-spread:
            continue
        values = [contrasts([c["g"] for c in frame["colors"]]) for frame in (a,b)]
        values.extend([ref(t),ref(t-spread),ref(t+spread)])
        history[t] = values
        starts = [p for p in history if 225000 <= t-p <= 275000]
        if not starts:
            continue
        start = min(starts,key=lambda p:abs(t-p-250000))
        for j,name in enumerate(CHANNELS):
            direct,codec,true,early,late = [x[j]-y[j] for x,y in zip(values,history[start])]
            errors[name].append((abs(direct-true),abs(codec-true),abs(direct-codec),
                                 max(abs(early-true),abs(late-true))))
    metrics = []
    for name,rows in errors.items():
        x,y,z,w = map(mean,zip(*rows))
        metrics.append(dict(region=name,directError=x,decodedError=y,codecError=z,clockSensitivity=w))
    return dict(origin="synthetic",clock=clock,windows=len(errors["centerRing"]),metrics=metrics)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--ensayo",type=Path,help="Revisar una ejecución sintética nueva")
    cli.add_argument("--guardar",action="store_true",help="Guardar junto a la ejecución nueva")
    args = cli.parse_args()
    target = args.ensayo or HERE
    archive = target/"Banco268.json.gz"
    path = target/"Resultados.json"
    if args.ensayo:
        load = lambda key:json.loads((target/(key+".json")).read_bytes())
        signals = {k:load(k) for k in [*SIGNALS,"fuente"]}
        output = dict(escenarios={k:load(k+"-resultado") for k in TESTS},rechazos=load("rechazos"))
        data = gzip.compress(json.dumps(signals,sort_keys=True,separators=(",",":")).encode(),mtime=0)
        output["sha256"] = digest(data)
    else:
        require(not args.guardar,"Indica --ensayo antes de guardar")
        output = json.loads(path.read_bytes())
        data = archive.read_bytes()
        signals = json.loads(gzip.decompress(data))
    require(digest(data)==output["sha256"], "Integridad")
    verify_source(signals["fuente"])
    for name,sha in SIGNALS.items():
        require(digest(json.dumps(signals[name]["direct"],sort_keys=True).encode())==sha, name)
    require(len(set(output["rechazos"]))==len(output["rechazos"])==17, "Lista de controles de Swift")
    for name in TESTS:
        result = replay(signals["movil" if name=="movil" else "fijo"],signals["fuente"],name=="intercambio")
        check(result,output["escenarios"][name])
        print(name, result["windows"], "ventanas", result["metrics"][2])
    if args.guardar:
        archive.write_bytes(data)
        path.write_text(json.dumps(output,sort_keys=True,indent=2,ensure_ascii=False)+"\n")


if __name__ == "__main__":
    main()
