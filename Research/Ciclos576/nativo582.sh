#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
source entorno.sh
set -u
root="$PWD"
base="${1:-$B}"
mkdir -p "$base"
base="$(cd "$base" && pwd)"
test ! -e "$base/cuadros_x.npz" && test ! -e "$base/cuadros_y.json" || exit 2
mkdir "$base/replica"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
# Modificar únicamente la copia temporal del simulador, nunca el código de extracción de la app.
"$P" -B - "$tmp" <<'PY'
from pathlib import Path
import sys
s = Path("Banco580.swift").read_text()
s = s[:s.index("  static func main() throws")]+"}\n"
for old,new in [
    ("@main struct Banco580", "struct Banco580"),
    ("8 * ((id * 7 + 3) % 11 - 5)", "4 + 8 * (id % 8 - 4)"),
    ("8 * ((id * 3 + 4) % 9 - 4)", "8 * ((id / 8) % 6 - 3)"),
    ("0.72 + 1.03 * draw(7)", "0.67 + 1.22 * draw(7)"),
    ("2.15 - gamma * 0.45", "2.05 - gamma * 0.37"),
    ("0.63 + 0.21 * draw(2)", "0.61 + 0.24 * draw(2)"),
    ("0.7 + 2.1 * draw(12)", "0.65 + 2.45 * draw(12)"),
    ("0.0025 + 0.004 * draw(14)", "0.002 + 0.005 * draw(14)"),
    ("0.48 * cos(phase * t + b)", "0.53 * cos(phase * t + b)"),
    ("sin(0.84 * t + b) * 0.36", "sin(0.93 * t + b) * 0.42"),
]:
    if s.count(old)!=1:raise SystemExit(f"Plantilla incompatible con {old}")
    s=s.replace(old,new)
(Path(sys.argv[1])/"Escena580.swift").write_text(s)
PY
cd ../../iPhone
sed '/^  @main struct DirectCaptureTest/,$d' Tests/DirectCaptureTest.swift > "$tmp/Escena.swift"
echo '#endif' >> "$tmp/Escena.swift"
swiftc -O -target arm64-apple-macos14 App/{CaptureLab,DirectCapture,DirectSignal564}.swift \
 "$tmp/Escena.swift" "$tmp/Escena580.swift" "$root/Banco582.swift" -o "$tmp/ensayo"
printf "%s\n" 0 1 2 3 | xargs -n 1 -P 4 "$tmp/ensayo" "$base/replica"
cd "$root"
cat >"$tmp/exportar.py" <<'PY'
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys

import numpy as np
from nativo580 import _read


def export(base):
    bank = base / "replica"
    trials = json.loads((bank / "pruebas.json").read_text())
    assert len(trials)==492 and len({r["file"] for r in trials})==492
    assert set(bank.glob("*.json")) == {bank/r["file"] for r in trials} | {bank/"pruebas.json"}
    assert {r["profile"] for r in trials}==set(range(58200,58248))
    assert set(Counter((r["lamp"],r["rest"]) for r in trials).values())=={123}
    assert len({r["d"] for r in trials if r["kind"]=="llega"})==48
    with ProcessPoolExecutor(4) as pool:
        x,longer,rows=zip(*pool.map(_read, [(bank,r) for r in trials],chunksize=4),strict=True)
    x,longer=np.stack(x),np.stack(longer)
    valid=np.isfinite(x).all((1,2))
    complete=np.isfinite(longer).all((1,2))
    assert np.array_equal(x[complete],longer[complete,:81])
    assert np.isnan(x[~valid]).all() and np.isnan(longer[~complete]).all()
    assert not (complete & ~valid).any()
    copies=0
    for group in range(58200,58248):
        keys={r["caso"]:i for i,r in enumerate(rows) if r["grupo"]==group}
        assert len(keys) in (10,11)
        if "copia" in keys:
            i,j=keys["llega"],keys["copia"]
            assert (bank/rows[i]["id"]).read_bytes()==(bank/rows[j]["id"]).read_bytes()
            assert np.array_equal(x[i],x[j],equal_nan=True)
            assert np.array_equal(longer[i],longer[j],equal_nan=True)
            copies+=1
    assert copies==12
    np.savez(base/"cuadros_x.npz",x=x,largo=longer)
    (base/"cuadros_y.json").write_text(json.dumps(rows,allow_nan=False)+"\n")
    print(f"Escenas {len(rows)} · prefijos válidos {valid.sum()} · colas válidas {complete.sum()} · copias exactas {copies}")


if __name__=="__main__":
    export(Path(sys.argv[1]))
PY
"$P" -B "$tmp/exportar.py" "$base"
