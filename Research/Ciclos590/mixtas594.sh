#!/bin/bash
# Estrés de 32 parejas con LED del teléfono continuo y movimiento pequeño.
set -euo pipefail
cd "$(dirname "$0")"
root="$PWD"
base="${1:-../../build/ciclos590/mixtas}"
mkdir -p "$base"
base="$(cd "$base" && pwd)"
P="${CAPILAR_PYTHON:-python3}"
export PYTHONPATH="$root:$root/../Ciclos576:$root/../Ciclos570:$root/../Ciclos564:${PYTHONPATH:-}"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
"$P" -B - "$tmp/Banco594.swift" <<'PY'
import sys
from pathlib import Path
s = Path("Banco594.swift").read_text()
for old,new in [
    ("59_410_000","59_450_000"), ("59_420_000","59_460_000"),
    ("594000 + id * 16","595200 + id * 16"),
    ("let releaseUS: Int","let releaseUS: Int\n    let ceiling: Double?\n    let gain: [Double]?"),
    ("let ceiling = 0.881 + 0.0189 * draw(11)", "let ceiling = trial.ceiling ?? 1"),
    ('let halted = kind == "detenida" || kind == "deriva"', 'let halted = kind == "mixta"'),
    ('          case "deriva":','''          case "mixta":
            // El tejido se detiene por debajo del 90 % en promedio.
            // Solo cambia la luz sobre el pulpejo, con ganancias RGB independientes.
            let target = full + trial.lag * axis * full * (1 - full)
            let gain = V(trial.gain!)
            light += tint * (depth * (1 - local))
            light -= tint * gain * (depth * (target - local))
          case "deriva":'''),
    ("      let combo = (id + block) % 4",'''      func uniform(_ index: Int) -> Double {
        let bits = permute(UInt64(59_470_000 + id * 8 + index))
        return Double(bits >> 11) / 9_007_199_254_740_992
      }
      let ceiling = 0.87 + 0.029 * uniform(0)
      let gains = (1...3).map { 0.75 + 0.50 * uniform($0) }'''),
    ('        let time = kind == "pendiente" ? 8.03 + 0.054 * Double((id * 11) % 32) : d',
     '        let time = d'),
    ('lamp: combo >= 2, rest: combo % 2 == 0,', 'lamp: true, rest: true,'),
    ('releaseUS: 4_000_000))','''releaseUS: 4_000_000,
            ceiling: kind == "mixta" ? ceiling : nil, gain: kind == "mixta" ? gains : nil))'''),
    ('precondition(plan.count == 360)', 'precondition(plan.count == 64)'),
    ('j % 4 == worker', 'j % 6 == worker'),
]:
    if s.count(old)!=1:
        raise ValueError(old)
    s=s.replace(old,new)
s = s[:s.index("      var labels = [")] + '      let labels = ["llega", "mixta"]\n' + s[s.index("      for (j, kind) in labels.enumerated()"):]
Path(sys.argv[1]).write_text(s)
PY
cd ../../iPhone
sed '/^  @main struct DirectCaptureTest/,$d' Tests/DirectCaptureTest.swift > "$tmp/Escena.swift"
echo '#endif' >> "$tmp/Escena.swift"
swiftc -O -target arm64-apple-macos14 App/{CaptureLab,DirectCapture,DirectSignal564}.swift \
    "$tmp/Escena.swift" "$tmp/Banco594.swift" -o "$tmp/ensayo"
mkdir "$base/camara594"
printf "%s\n" 0 1 2 3 4 5 | xargs -n 1 -P 6 "$tmp/ensayo" "$base/camara594"
cd "$root"
"$P" -B - "$base/camara594" <<'PY'
import json
from pathlib import Path
import sys

import numpy as np
from nativo594 import read
from serie564 import require

path = Path(sys.argv[1])
trials = json.loads((path/"pruebas.json").read_bytes())
require(len(trials) == len({r["file"] for r in trials}) == 64, "Recuento de parejas")
usable = 0
for profile in range(59400,59432):
    pair = {r["kind"]: r for r in trials if r["profile"]==profile}
    require(set(pair)=={"llega","mixta"}, "Pareja incompleta")
    a,b=pair["llega"],pair["mixta"]
    require(a["d"] == b["d"] and a["lag"] == b["lag"], "Cronología o gradiente")
    require(0.87 <= b["ceiling"] < 0.899, "Límite de recuperación")
    require(len(set(b["gain"]))==3 and all(.75<=g<1.25 for g in b["gain"]), "Ganancias RGB")
    docs=[]
    for trial in (a,b):
        doc=json.loads((path/trial["file"]).read_bytes())
        docs.append(doc)
        aux=doc["auxiliary570"]
        require(trial["lamp"] and trial["rest"] and len(aux["ambientRatio"])==21, "Luz continua")
        require(all(s["torch"]==.08 for s in aux["samples"]), "Luz no fija")
        *_,error=read(doc,trial["releaseUS"])
        usable += int(error is None)
    require(docs[0]["frames"][:121]==docs[1]["frames"][:121], "Diferencia al inicio")
    require(docs[0]["frames"]!=docs[1]["frames"], "Pareja indistinguible")
    require(all(x["ring"]==y["ring"] for x,y in zip(docs[0]["frames"],docs[1]["frames"],strict=True)), "Contaminación de referencias")
print(f"32 pares LED. Lecturas completas {usable}/64")
PY
