#!/usr/bin/env python3
"""Contraprueba secundaria. Una deriva exclusiva del centro y un cambio óptico pueden coincidir."""
import argparse
from copy import deepcopy
import gzip
import json
from math import exp, sqrt
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from auditar286 import HERE, MODES, fit, clocks, correct, equivalent, track, sensor, require, verify


def alternative():
    # Se cambia únicamente la historia física. No se altera ningún pixel.
    ix=MODES.index("local")
    src=sensor("local")
    worst=0
    for i,row in enumerate(src["rows"]):
        t=(4000*i-138500-ix*3000)/(1e6*(.998+(ix%5)*.0007))-(2.82+(ix%5)*.023)
        if t<=0:
            continue
        q=min(.89,1-10**(-((t/6.8)**(.82+(ix%4)*.22))))
        local=3.2*min(1,max(0,(t-3)/3.2))
        a=q+.32*q*(1-q)+local/50
        second=(1.32-sqrt(1.32**2-1.28*a))/.64
        require(-1e-12<=second<=1,"Luz fuera de soporte")
        first_image=163-50*(q+.32*q*(1-q))-local
        second_image=163-50*(second+.32*second*(1-second))
        worst=max(worst,abs(first_image-second_image))
        row["counts"]=40+round(38000*exp(-.68*second))+(i*17+ix)%5-2
    require(worst<1e-9,"Las señales no son iguales")
    return src


def portable():
    before=sensor("local")
    after=alternative()
    require(all(a["us"]==b["us"] and a["beacon"]==b["beacon"] and a["trigger"]==b["trigger"]
                for a,b in zip(before["rows"],after["rows"])),"Marcas alteradas")
    bank=json.loads(gzip.decompress((HERE/"Banco286.json.gz").read_bytes()))
    levels,knots,_,floor=fit(bank["escalera"])
    frames,reference,_,radius=clocks("local",bank["local"])
    trigger=round(-reference[0][0]*1e6)
    second=[((row["us"]-trigger)/1e6,row["counts"]-40) for row in after["rows"]]
    camera=[(s,equivalent(correct(g,levels),knots)) for s,g,_ in frames if -1.9<=s<=10.06]
    _,x,_=track(reference,1,3,.00265)
    _,y,_=track(second,1,3,.00265)
    _,z,_=track(camera,2.2,None,radius,floor)
    require(x["state"]=="below" and y["state"]==z["state"]=="sustained","Contraprueba")
    expected=json.loads((HERE/"Resultados.json").read_bytes())["cases"]["local"]
    verify(z,expected["calibrated"]["crossing"],"Cámara fija")
    print("Misma cámara, cruce aparente",z["nominalMS"],"ms. Dos explicaciones externas válidas.")
    print("Con deriva local no hay cruce. Sin deriva local el sensor alternativo cruza a",y["nominalMS"],"ms.")
    return y


def integration(binary,folder):
    def read(name):
        return json.loads((folder/(name+".json")).read_bytes())
    training=read("escalera")
    ladder=read("escalera-fuente")
    pair=read("local")
    src=read("local-fuente")
    with TemporaryDirectory(dir=folder) as tmp:
        def run(items,accept=True):
            files=[Path(tmp)/(str(j)+".json") for j in range(4)]
            for p,d in zip(files,items):
                p.write_text(json.dumps(d))
            r=subprocess.run([binary,"--comparar",*files],capture_output=True,text=True)
            require("EXTRA_PRIVATE" not in r.stdout+r.stderr,"Salida sensible")
            require(r.returncode==(0 if accept else 1),"Estado de salida incorrecto")
            if accept:
                return json.loads(r.stdout)
        for item in (training,ladder,pair,src):
            item["externalName"]="EXTRA_PRIVATE"
        actual=run([training,ladder,pair,src])
        verify(actual,read("Resultados")["cases"]["local"],"Lista permitida")
        alt=run([training,ladder,pair,alternative()])
        for stage in ("direct","witnesses","calibrated"):
            verify(actual[stage]["crossing"],alt[stage]["crossing"],"No filtrar fotodiodo a cámara")
            require("delay" not in actual[stage] and "delay" in alt[stage],"Apoyo externo")
        verify(alt["reference"],portable(),"Referencia alternativa")
        run([training,ladder,training,ladder],False)
        run([pair,src,training,ladder],False)
        run([training,ladder,pair,dict(src,independent=False)],False)
        run([training,ladder,pair,dict(src,origin="display")],False)
        run([training,ladder,pair,dict(src,origin="instrument")],False)
        run([training,ladder,pair,ladder],False)
        run([training,ladder,dict(pair,cameraDrops=1),src],False)
        run([dict(training,decoded=training["decoded"][1:]),ladder,pair,src],False)
        flat=deepcopy(training)
        for row in flat["direct"]:
            for c in row["colors"][1:]:
                c["g"]=120
        run([flat,ladder,pair,src],False)
        extrapolate=deepcopy(pair)
        extrapolate["direct"][222]["colors"][0]["g"]=90
        rejected=run([training,ladder,extrapolate,src])
        require(rejected["state"]=="range" and "calibrated" not in rejected,"Extrapolación")
        print("Nueve rechazos, una abstención fuera de rango y ausencia de campos ajenos verificados.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ensayo",type=Path)
    p.add_argument("--swift",type=Path)
    args=p.parse_args()
    require(bool(args.ensayo)==bool(args.swift),"Se necesitan ambos argumentos o ninguno")
    if args.ensayo:
        integration(args.swift.resolve(),args.ensayo)
    else:
        portable()
