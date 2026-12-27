#!/bin/bash
# Reproducir las dos rondas en sus bancos. Sin acceso a Google Cloud.
set -eo pipefail
cd "$(dirname "$0")"
source entorno.sh
set -u
export CAPILAR_PYTHON="$P"

case "${1:-}" in
    --pruebas)
        bash reproducir650.sh --pruebas
        exit ;;
    --panel)
        "$P" -B visor649.py --directorio "$PWD" --inicio 651 --salida "$B/Capilar652.html"
        exit ;;
    --segunda)
        test -s "$B/Resultados650.json" ;;
    '') bash reproducir650.sh ;;
    *) echo 'Usar bash reproducir652.sh [--pruebas|--panel|--segunda]' >&2; exit 2 ;;
esac

"$P" -Bu validar651.py
"$P" -Bu banco651.py e651 f651 g652 h652
"$P" -Bu entradas651.py
"$P" -Bu -c 'from ensayo649 import run; run(651)'
"$P" -Bu comprobar650.py 651
"$P" -Bu -c 'from confirmar650 import run; run(651)'
"$P" -Bu comprobar650.py 652
"$P" -Bu -c 'from balance650 import write; write(stage=651)'
"$P" -Bu visor649.py --inicio 651
"$P" -Bu familias652.py
bash reproducir650.sh --pruebas
