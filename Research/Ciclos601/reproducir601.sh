#!/bin/bash
# Simulaciones locales con las redes y las probabilidades publicadas.
set -eo pipefail
cd "$(dirname "$0")"
source entorno.sh
set -u
export CAPILAR_PYTHON="$P"
case "${1:-}" in
  --con-historicos)
    if [ ! -f ../../build/ciclos596/confirmacion_redes.npy ]; then
      (cd ../Ciclos596 && bash reproducir600.sh)
    fi
    ;;
  "") ;;
  *) echo "Uso: bash reproducir601.sh [--con-historicos]" >&2; exit 2 ;;
esac
series=(desarrollo calibracion examen dificil alterno)
"$P" -Bu datos601.py generar "${series[@]}"
"$P" -Bu datos601.py inferir "${series[@]}"
"$P" -Bu evaluar601.py "$@"
"$P" -B visor601.py
"$P" -B -m unittest pruebas601
echo "Informe de la repetición en $B/Capilar601.html"
