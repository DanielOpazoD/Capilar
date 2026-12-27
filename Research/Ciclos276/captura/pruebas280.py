#!/usr/bin/env python3
"""Pruebas de entrada física y de privacidad. Los datos son siempre sintéticos."""
import argparse
import csv
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from auditar280 import require, sensor, verify
from importar280 import convert, save


def trial(work,binary=None,folder=None):
    path=work/"muestras.csv"
    target=work/"sensor.json"
    source=sensor("lento")
    header=["us","counts","beacon","trigger"]
    data=[[x[k] for k in header[:3]]+[int(x["trigger"])] for x in source["rows"]]

    def write(rows,fields=header):
        with path.open("w",newline="") as f:
            output=csv.writer(f)
            output.writerow(fields)
            output.writerows(rows)

    def reject(rows,fields=header):
        write(rows,fields)
        try:
            convert(path,20,2,500,"synthetic")
        except ValueError:
            return
        raise ValueError("Se aceptó una tabla alterada")

    write(data)
    encoded=convert(path,20,2,500,"synthetic")
    require(json.loads(encoded)==source,"Datos alterados")
    save(encoded,target)
    try:
        save(b"XXX",target)
    except FileExistsError:
        pass
    require(target.read_bytes()==encoded,"Sobrescritura")
    require(target.stat().st_mode & 0o077 == 0,"Permisos")
    reject(data,header+["id"])
    reject(data[1:5]+data[10:])
    reject(data[:500]+data[499:])
    reject(data[:1200]+[[4800000,300,250,0]]+data[1201:])
    reject(data[:200]+[[800000,"nan",220,0]]+data[201:])
    reject([data[0]+["PRIVATE_TEST"]]+data[1:])
    reject(data[:500])
    print("CSV verificado. Siete tablas incorrectas rechazadas y archivo original preservado.")
    if not binary:
        return
    output=json.loads((folder/"Resultados.json").read_bytes())["cases"]["lento-12"]
    raw=json.loads((folder/"lento-12.json").read_bytes())
    raw["deviceSerial"]="PRIVATE_TEST"
    raw["direct"][1]["owner"]="PRIVATE_TEST"
    source["participantID"]="PRIVATE_TEST"
    source["rows"][1]["name"]="PRIVATE_TEST"
    pair=work/"par.json"
    pair.write_text(json.dumps(raw))
    extra=work/"extra.json"

    def compare(p,s,expected=True):
        test=subprocess.run([binary,"--comparar",p,s],text=True,capture_output=True)
        require("PRIVATE_TEST" not in test.stdout+test.stderr,"Campo ajeno exportado")
        require(test.returncode==(0 if expected else 1),"Estado de salida")
        if expected:
            verify(json.loads(test.stdout),output,"Resumen 280")

    compare(pair,target)
    extra.write_text(json.dumps(source))
    compare(pair,extra)
    # Un cambio de origen temporal, ganancia lineal y corriente oscura
    # no debe desplazar el evento normalizado.
    shifted=[dict(row,us=row["us"]+300000,counts=3*row["counts"]+12) for row in source["rows"]]
    extra.write_text(json.dumps(dict(source,rows=shifted,dark=72,countError=6)))
    compare(pair,extra)
    # Retrasamos solo la luz observada por el fotodiodo. El reloj no
    # debe absorber el cambio ajustando con la propia curva de interés.
    for lag in (10,20,30):
        shifted=[dict(row,counts=source["rows"][max(0,i-lag)]["counts"])
                 for i,row in enumerate(source["rows"])]
        extra.write_text(json.dumps(dict(source,rows=shifted)))
        experiment=json.loads(subprocess.check_output([binary,"--comparar",pair,extra]))
        for key in ("direct","decoded"):
            verify(experiment[key],output[key],key)
            difference=output[key+"Delay"]["nominalMS"]-experiment[key+"Delay"]["nominalMS"]
            require(abs(difference-4*lag)<1e-4,"El reloj absorbió el cambio de la curva")
    print("Origen y escala invariantes. Recuperados 40, 80 y 120 ms del canal óptico.")
    for key,value in (("schema","capilar-clock-268"),("origin","display"),("independent",False),
                      ("timingUS",250001),("countError",0)):
        extra.write_text(json.dumps(dict(source,**{key:value})))
        compare(pair,extra,False)
    for bad in (dict(raw,cameraDrops=1),dict(raw,decoded=raw["decoded"][1:])):
        pair.write_text(json.dumps(bad))
        compare(pair,target,False)
    print("CSV → referencia → Swift verificado. Siete archivos alterados rechazados, sin filtrar campos extra.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--swift",type=Path)
    p.add_argument("--ensayo",type=Path)
    args=p.parse_args()
    require(bool(args.swift)==bool(args.ensayo),"Se necesitan ambos argumentos o ninguno")
    with TemporaryDirectory(dir=args.ensayo) as temp:
        trial(Path(temp),args.swift.resolve() if args.swift else None,args.ensayo)
