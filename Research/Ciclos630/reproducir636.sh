#!/bin/bash
# Reproduce con los pesos publicados. No activa ni consulta servicios remotos.
set -eo pipefail
cd "$(dirname "$0")"
source entorno.sh
set -u
export CAPILAR_PYTHON="$P"

pruebas() {
    "$P" -B -m unittest discover -p 'pruebas*.py'
    bash ../Ciclos623/reproducir629.sh --pruebas
}

case "${1:-}" in
    --pruebas)
        pruebas
        exit ;;
    --paneles)
        "$P" -B visor635.py --directorio "$PWD" --ciclo 635 --salida "$B/Capilar635.html"
        "$P" -B visor635.py --directorio "$PWD" --ciclo 636 --salida "$B/Capilar636.html"
        exit ;;
    --635)
        "$P" -Bu banco630.py e630 f630
        "$P" -Bu inferir631.py e630base e630tono e630deriva f630base f630tono f630deriva
        "$P" -Bu ensayo634.py --examen
        "$P" -B contraste631.py --examen
        "$P" -Bu confirmar635.py
        "$P" -B seguimiento635.py
        "$P" -Bu individual635.py
        "$P" -B visor635.py --ciclo 635
        exit ;;
    "") ;;
    *) echo "Usar bash reproducir636.sh [--pruebas|--paneles|--635]" >&2; exit 2 ;;
esac

"$P" -Bu banco636.py
"$P" -Bu ensayo636.py
"$P" -Bu auditoria636.py
"$P" -B visor635.py --ciclo 636
pruebas
