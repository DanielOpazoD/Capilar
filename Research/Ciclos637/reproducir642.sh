#!/bin/bash
# Trabaja con los pesos incluidos. No accede a la nube.
set -eo pipefail
cd "$(dirname "$0")"
source entorno.sh
set -u
export CAPILAR_PYTHON="$P"

pruebas_642() {
    "$P" -B -m unittest discover -p 'pruebas*.py'
    bash ../Ciclos630/reproducir636.sh --pruebas
}

case "${1:-}" in
    --pruebas)
        pruebas_642
        exit ;;
    --panel)
        "$P" -B visor642.py --directorio "$PWD" --salida "$B/Capilar643.html"
        exit ;;
    --desarrollo)
        "$P" -Bu banco637.py j636 k636 d630
        "$P" -Bu inferir638.py j636base j636tono j636deriva k636base k636tono k636deriva d630base d630tono d630deriva
        "$P" -Bu estudio639.py
        "$P" -Bu desarrollo641.py
        exit ;;
    '') ;;
    *) echo 'Uso: bash reproducir642.sh [--panel|--pruebas|--desarrollo]' >&2; exit 2 ;;
esac

"$P" -Bu banco637.py e642 f642
"$P" -Bu swift642.py
"$P" -Bu inferir638.py e642base e642tono e642deriva f642base f642tono f642deriva
"$P" -Bu estudio639.py --examen
"$P" -Bu ensayo642.py
"$P" -Bu comprobar643.py 642
"$P" -Bu resumen642.py
"$P" -Bu caso643.py
"$P" -Bu banco637.py g643 h643
"$P" -Bu inferir638.py g643base g643tono g643deriva h643base h643tono h643deriva
"$P" -Bu confirmar643.py
"$P" -Bu comprobar643.py 643
"$P" -Bu resumen642.py --ciclo 643
"$P" -Bu balance643.py
"$P" -Bu parejas643.py
"$P" -B visor642.py
pruebas_642
