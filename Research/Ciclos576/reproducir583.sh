#!/bin/bash
# Reproducción de las evaluaciones con pesos guardados. Sin solicitudes a Google Cloud.
set -eo pipefail
cd "$(dirname "$0")"
source entorno.sh
set -u
if [ -e "$B" ]; then
    echo 'Utiliza una copia limpia para conservar las evaluaciones ya existentes.' >&2
    exit 1
fi
mkdir -p "$B"
"$P" -B -c 'from inferir577 import load; from inferir573 import load as old; [load(i) for i in range(16)]; [old(i) for i in range(12,16)]'
"$P" -B -m unittest pruebas582.Cierre.test_integridad
"$P" -B series576.py desarrollo calibra examen adverso
"$P" -B movimiento580.py
"$P" -B replica582.py
"$P" -B desafios582.py
bash nativo580.sh "$B"
"$P" -B nativo580.py "$B"
bash nativo582.sh "$B"
sets=(calibra desarrollo examen adverso nativo movimiento replica dificil cuadros giros relieve)
"$P" -B inferir577.py 574 "${sets[@]}"
"$P" -B inferir577.py 577 "${sets[@]}"
"$P" -B predicciones579.py "${sets[@]}"
"$P" -B calcular579.py "${sets[@]}"
"$P" -B contraste581.py "${sets[@]}"
"$P" -B decision582.py "${sets[@]}"
"$P" -B evaluar582.py
"$P" -B pares582.py
"$P" -B piloto583.py
"$P" -B visor583.py
"$P" -B -m unittest pruebas577 pruebasNativo580 pruebas580 pruebas582
