#!/bin/bash
# Lectura experimental local de un video. No se exportan fotogramas.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
if [ ! -f "$here/analizar44.py" ]; then
    here="$(cd "$here/../../Capilar/Research/Tejido44" && pwd)"
fi
file="${1:-}"
if [ -z "$file" ]; then
    file="$(osascript -e 'POSIX path of (choose file with prompt "Capilar 44 · Selecciona un video para investigación" of type {"public.movie"})')" || exit 0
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
import torch
from analizar44 import read
torch.set_num_threads(1)
print('Capilar 44 · Investigación local · Sin validación clínica',flush=True)
p=read(Path(sys.argv[1]))
if 't90_s' not in p:
    print('Sin cifra reproducible.')
    print('Observación final del lector',p.get('motivo','indeterminada'))
else:
    a,b=p['banda_descriptiva_s']
    def seconds(n):
        return f"{n:.2f} s".replace('.',',')
    print(f"T90 estimado de {seconds(p['t90_s'])}")
    print(f"Banda descriptiva de {seconds(a)} a {seconds(b)}")
    print(f"Retirada en {seconds(p['retirada_s'])} · Cruce en {seconds(p['cruce_en_archivo_s'])}")
    print(f"Confirmación en {seconds(p['confirmacion_en_archivo_s'])} · Motor {p['via']}")
    if 'manos_calibracion_rapida' in p:
        print('La banda rápida solo se calibró con seis manos simuladas.')
    print('La cifra y la banda pueden ser erróneas. No utilizar para decisiones clínicas.')
PY
