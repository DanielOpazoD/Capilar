#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
root="$PWD"
base="${1:-../../build/ciclos590/segunda}"
mkdir -p "$base"
base="$(cd "$base" && pwd)"
P="${CAPILAR_PYTHON:-python3}"
export PYTHONPATH="$root:$root/../Ciclos576:$root/../Ciclos570:$root/../Ciclos564:${PYTHONPATH:-}"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
"$P" -B - "$tmp/Banco594.swift" <<'PY'
import sys
from pathlib import Path
src = Path("Banco594.swift").read_text()
for old,new in [
    ("59_410_000", "59_430_000"),
    ("59_420_000", "59_440_000"),
    ("594000 + id * 16", "594600 + id * 16"),
    ("j % 4 == worker", "j % 6 == worker"),
]:
    if src.count(old) != 1:
        raise ValueError(old)
    src = src.replace(old,new)
Path(sys.argv[1]).write_text(src)
PY
cd ../../iPhone
sed '/^  @main struct DirectCaptureTest/,$d' Tests/DirectCaptureTest.swift > "$tmp/Escena.swift"
echo '#endif' >> "$tmp/Escena.swift"
swiftc -O -target arm64-apple-macos14 App/{CaptureLab,DirectCapture,DirectSignal564}.swift \
    "$tmp/Escena.swift" "$tmp/Banco594.swift" -o "$tmp/ensayo"
mkdir "$base/camara594"
printf "%s\n" 0 1 2 3 4 5 | xargs -n 1 -P 6 "$tmp/ensayo" "$base/camara594"
cd "$root"
"$P" -B nativo594.py "$base"
CAPILAR_CUADROS594="$base" "$P" -B pruebas594n.py
# Verificar también la disyunción de señales si se conservó el primer banco.
"$P" -B - "$base" <<'PY'
import json
import sys
from hashlib import sha256
from pathlib import Path
from nativo594 import ROOT, samples

def inspect(root):
    path = root / "camara594"
    plan = json.loads((path / "pruebas.json").read_bytes())
    names = {r["file"] for r in plan}
    digests = {sha256((path / f).read_bytes()).digest() for f in names}
    if len(names) != 360 or len(digests) != 352:
        raise ValueError("Se esperaban 360 tomas, incluidas ocho copias")
    fields = ("profile", "kind", "lag", "lamp", "rest", "releaseUS")
    schedule = {tuple(r[k] for k in fields): r["d"] for r in plan}
    return names, digests, schedule

second = Path(sys.argv[1])
if sum(1 for _ in samples(second)) != 360:
    raise ValueError("Banco secundario incompleto")
names, digests, schedule = inspect(second)
if (ROOT / "camara594" / "pruebas.json").exists():
    previous, first, plan = inspect(ROOT)
    if names & previous or digests & first:
        raise ValueError("Hay nombres o señales repetidos entre bancos")
    if plan.keys() != schedule.keys() or any(
        (plan[key] == schedule[key]) != (key[1] == "pendiente") for key in plan
    ):
        raise ValueError("El diseño o la asignación de tiempos no coincide")
    print("Sin señales compartidas entre bancos. Los tiempos tardíos se conservaron.")
PY
