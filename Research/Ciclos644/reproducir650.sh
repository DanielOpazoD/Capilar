#!/bin/bash
# Repetir con los pesos incluidos sin acceso a Google Cloud.
set -eo pipefail
cd "$(dirname "$0")"
source entorno.sh
set -u
export CAPILAR_PYTHON="$P"
export CAPILAR_645="${CAPILAR_645:-cpu}"

pruebas_650() {
    "$P" -B -m unittest discover -p 'pruebas*.py'
    "$P" -B ablacion650.py --autoprueba
    bash ../Ciclos637/reproducir642.sh --pruebas
}

preparar_650() {
    local b
    local -a series=()
    for b in "$@"; do
        series+=("$b"base "$b"tono "$b"deriva)
    done
    "$P" -Bu banco644.py "$@"
    "$P" -Bu huella647.py "${series[@]}"
    "$P" -Bu inferir645.py "${series[@]}"
}

case "${1:-}" in
    --pruebas)
        pruebas_650
        exit ;;
    --panel)
        "$P" -B visor649.py --directorio "$PWD" --salida "$B/Capilar650.html"
        exit ;;
    --desarrollo)
        preparar_650 e642 f642 g643 h643
        "$P" -Bu entrenar647.py
        "$P" -Bu desarrollo648.py
        exit ;;
    '') ;;
    *) echo 'Usar bash reproducir650.sh [--panel|--pruebas|--desarrollo]' >&2; exit 2 ;;
esac

preparar_650 e649 f649
"$P" -Bu swift649.py
"$P" -Bu ensayo649.py
"$P" -Bu comprobar650.py 649
"$P" -Bu resumen649.py
preparar_650 g650 h650
"$P" -Bu confirmar650.py
"$P" -Bu comprobar650.py 650
"$P" -Bu resumen649.py --ciclo 650
"$P" -Bu balance650.py
"$P" -Bu casos650.py
"$P" -Bu ablacion650.py
"$P" -B visor649.py
pruebas_650
