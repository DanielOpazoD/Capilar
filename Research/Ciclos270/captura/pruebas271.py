#!/usr/bin/env python3
"""Comprueba los dos resúmenes frente a datos adicionales, pares rotos y referencias incompletas."""
import argparse
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from auditar271 import check, require


def run(binary, folder):
    with TemporaryDirectory(dir=folder) as temp:
        capture = Path(temp)/"par.json"
        external = Path(temp)/"fuente.json"
        sentinel = "PRIVATE_TEST_VALUE"

        def analyze(pair, reference=None, reject=False):
            capture.write_text(json.dumps(pair))
            cmd = [binary, "--par", capture]
            if reference is not None:
                external.write_text(json.dumps(reference))
                cmd = [binary, "--comparar", capture, external]
            p = subprocess.run(cmd, capture_output=True, text=True)
            require(sentinel not in p.stdout+p.stderr, "Se filtró un identificador")
            if reject:
                require(p.returncode==1, "Se esperaba un rechazo explícito")
                return
            require(p.returncode==0, "Error en la relectura del registro")
            return json.loads(p.stdout)

        def read(stem):
            return json.loads((folder/(stem+".json")).read_bytes())

        cases = read("Resultados")["cases"]
        require(len(cases)==9,"Faltan escenarios")
        for name, expected in cases.items():
            pair, source = read(name),read(name+"-fuente")
            baseline = analyze(pair)
            require(set(baseline)=={"schema","frames","dropped","gaps","unlocked","redWarnings",
                                    "centerRing","nearFar"},"Campos imprevistos")
            require(baseline["schema"]=="capilar-pair-271" and baseline["frames"]==252,"Esquema")
            for field in ("centerRing","nearFar"):
                require(set(baseline[field])=={"contrastMAE","informative","losses","reversals",
                                               "usable","windows"},"Campo regional imprevisto")
            for node in (pair,source,pair["direct"][2],source["frames"][4]):
                node["name"] = sentinel
                node["deviceSerial"] = sentinel
            check(analyze(pair),baseline)
            check(analyze(pair,source),expected)
        for invalid in ({"timingUS":-1,"greenCodes":[.5]*7},
                        {"timingUS":500,"greenCodes":[.5]*6},
                        {"timingUS":300,"greenCodes":[-.5]*7}):
            analyze(pair,dict(source,uncertainty=invalid),reject=True)
        analyze(pair,dict(source,calibrated=False),reject=True)
        analyze(dict(pair,decoded=pair["decoded"][1:]),reject=True)
        analyze(dict(schema="capilar-direct-only-271",direct=pair["direct"]),reject=True)
        print("9 pares y 9 comparaciones sin filtrar campos ajenos. Seis alteraciones rechazadas.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary",type=Path)
    parser.add_argument("folder",type=Path)
    args=parser.parse_args()
    run(args.binary.resolve(),args.folder)
