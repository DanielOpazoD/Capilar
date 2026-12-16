#!/bin/bash
# Reproducir con los pesos sellados. Requiere el entorno local previo de Capilar.
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
(cd "$work" && shasum -a 256 -c "$tejido44/congelado44.sha256")
(cd "$work/fija" && shasum -a 256 -c "$tejido44/congeladoC44.sha256")
shasum -a 256 -c codigo44.sha256 codigoC44.sha256 codigoS44.sha256 informe44.sha256
for task in banco44 registro44 estable44 comparar44 ventanas44 consistencia44; do
 "$p" "$task.py" desarrollo calibracion breves mixto
done
for task in examen44 comprobar44 espacial44 reto44 replica44 confirmar44 serie44 corteC44 serieS44 evaluarS44 revisarS44; do
 "$p" "$task.py"
done
./verificar.sh
