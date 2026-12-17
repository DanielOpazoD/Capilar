#!/bin/bash
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
if [ ! -f "$here/analizarD45.py" ]; then
    here="$(cd "$here/../../Capilar/Research/Umbral45" && pwd)"
fi
file="${1:-}"
if [ -z "$file" ]; then
    file="$(osascript -e 'POSIX path of (choose file with prompt "Capilar 45 · Comparación de laboratorio" of type {"public.movie"})')" || exit 0
fi
if [ ! -f "$file" ]; then
    echo "No se encuentra el video." >&2
    exit 1
fi
file="$(cd "$(dirname "$file")" && pwd)/$(basename "$file")"
cd "$here"
if [ -z "${PYTHON:-}" ] && [ -x "$here/../../../work/env/bin/python" ]; then
    export PYTHON="$here/../../../work/env/bin/python"
fi
. ./entorno.sh
"$p" - "$file" <<'PY'
import sys
from pathlib import Path
import cv2
import torch
from analizarD45 import compare

torch.set_num_threads(1)
print('Capilar 45 · Comparación local · Sin validación clínica',flush=True)
print('45D y 45E solo se han evaluado en simulaciones lentas cerca del umbral.')
def num(x):
    return f"{x:.2f} s".replace('.',',')
try:
    results = compare(Path(sys.argv[1]))
except (ValueError,cv2.error,IndexError) as exc:
    raise SystemExit('No se pudo analizar el video o verificar el modelo. '+str(exc))
if not results:
    raise SystemExit('Duración insuficiente o marcas de tiempo no válidas.')
for key,e in results.items():
    if not e:
        print(key,'· Sin cruce confirmado y reproducible.')
        continue
    t,w = e['t90'],e['interval']
    print(f"{key} · T90 {num(t)} · Banda descriptiva de {num(max(0.,t-w))} a {num(t+w)}")
    print(f"  Retirada en {num(e['onset'])} · Confirmación en {num(e['at'])}")
print('No utilizar estas estimaciones para decisiones clínicas.')
PY
