#!/bin/bash
# Evaluación independiente con pesos ya entrenados. Sin servicios de red.
set -eo pipefail
cd "$(dirname "$0")"
source entorno.sh
set -u
if [ -e "$B" ]; then
  echo "Utiliza una copia limpia para no sobrescribir las series." >&2
  exit 1
fi
mkdir -p "$B"
"$P" -B -m unittest pruebas588.Lectura.test_cierre
"$P" -B banco584.py desarrollo calibra nuevo adverso
"$P" -B reto588.py
"$P" -B solape588.py
"$P" -B replica588.py
bash cuadros588.sh "$B"
sets=(desarrollo calibra nuevo adverso cuadros reto solape retoB solapeB)
"$P" -B comparar584.py "${sets[@]}"
"$P" -B fotometria587.py "${sets[@]}"
"$P" -B inferir585.py "${sets[@]}"
"$P" -B decision588.py "${sets[@]}"
"$P" -B evaluar588.py
"$P" -B referencia588b.py nuevo adverso cuadros reto solape retoB solapeB
"$P" -B exportar588.py
"$P" -B visor588.py
"$P" -B -m unittest pruebas585 pruebas586 pruebas587 pruebas588
