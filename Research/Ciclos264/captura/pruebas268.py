#!/usr/bin/env python3
"""Releer el banco numérico con el ejecutable Swift, sin cámara ni red."""
import argparse
import gzip
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from auditar268 import HERE, check, require


def run(binary, folder, capture, source, valid=True):
    pair = folder/"cuadros.json"
    instrument = folder/"referencia.json"
    pair.write_text(json.dumps(capture))
    instrument.write_text(json.dumps(source))
    result = subprocess.run([str(binary),"--comparar",str(pair),str(instrument)],
                            capture_output=True, text=True, timeout=30)
    # Un final por señal del sistema no cuenta como rechazo.
    require(result.returncode == (0 if valid else 1), "Estado inesperado de la herramienta")
    if valid:
        return json.loads(result.stdout)


def screen(binary, folder, fixture, source):
    require(source["schema"]=="capilar-clock-268" and source["origin"]=="display" and
            source["calibrated"] is False and not source["frames"],"Pantalla con datos de color")
    # Cámara simulada de PTS irregulares con origen distinto. Estas señales de
    # baliza se deducen del archivo y no provienen de una pantalla fotografiada.
    stamps = source["pulseUS"]
    n = round((max(stamps)+1_000_000)*30/1e6)
    pair = dict(fixture)
    for mode in ("direct","decoded"):
        rows = []
        for i in range(n):
            t = round(i*1e6/30) + i%4
            external = 1.001*t-198000
            high = any(p <= external < p+170000 for p in stamps)
            rows.append(dict(fixture[mode][0],us=t,beaconGreen=205 if high else 45))
        pair[mode] = rows
    result = run(binary,folder,pair,source)
    require(result["origin"]=="display" and not result["metrics"] and result["windows"]==0,
            "Una pantalla no puede producir errores de color calibrados")
    require(len(result["clock"]["externalUS"])==len(stamps)==7,"Pulsos")
    wrong = list(stamps)
    wrong[3]+=100000
    run(binary,folder,pair,dict(source,pulseUS=wrong),False)
    print("Se reconocieron los siete pulsos simulados del navegador y se rechazó el archivo alterado.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("ejecutable",type=Path)
    cli.add_argument("--pantalla",type=Path)
    args = cli.parse_args()
    exe = args.ejecutable.resolve()
    bank = json.loads(gzip.decompress((HERE/"Banco268.json.gz").read_bytes()))
    expected = json.loads((HERE/"Resultados.json").read_bytes())["escenarios"]
    with TemporaryDirectory(dir=exe.parent) as temp:
        folder = Path(temp)
        for case in ("fijo","movil"):
            out = run(exe,folder,bank[case],bank["fuente"])
            check(expected[case],out)
        # Un marcador mal emparejado, otro reloj o una marca no válida
        # deben producir un rechazo aunque la señal de tejido sea idéntica.
        bad = dict(bank["fijo"])
        bad["direct"] = list(bad["direct"])
        bad["direct"][101] = dict(bad["direct"][101],us=9)
        run(exe,folder,bad,bank["fuente"],False)
        for k,val in [("origin",""),("calibrated",False),("schema","external-green-v1"),
                      ("pulseUS",[1,2,3]),("frames",[])]:
            run(exe,folder,bank["fijo"],dict(bank["fuente"],**{k:val}),False)
        print("Se releyeron dos tomas sintéticas completas y se rechazaron seis alteraciones.")
        if args.pantalla:
            screen(exe,folder,bank["fijo"],json.loads(args.pantalla.read_bytes()))


if __name__=="__main__":
    main()
