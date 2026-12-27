#!/bin/bash
# Solo local. Reconstrucción con los pesos incluidos, sin nube ni conexión.
set -eo pipefail
cd "$(dirname "$0")"
source entorno.sh
set -u
export CAPILAR_PYTHON="$P"
if [ -e "$B" ];then
  echo "Usa una copia limpia para conservar los bancos existentes." >&2
  exit 1
fi
mkdir -p "$B"
bash cuadros594.sh
bash replica594.sh
bash mixtas594.sh
sets=(desarrollo calibra nuevo adverso externo cuadros replica)
"$P" -B banco590.py "${sets[@]}"
"$P" -B parcial594.py
"$P" -B -c 'from parcial594 import stress; stress()'
if [ "${CAPILAR_591:-cpu}" = mps ]; then
  "$P" -B verificar582.py "${sets[@]}"
else
  "$P" -B comparar590.py "${sets[@]}"
fi
sets+=(parcial menos1 menos3)
"$P" -B espectro592.py "${sets[@]}"
"$P" -B inferir591.py "${sets[@]}"
"$P" -B decision593.py "${sets[@]}"
"$P" -B evaluar594.py
"$P" -B -c 'from evaluar594 import evaluate;evaluate(["replica"],"Replica594")'
"$P" -B transferencia594.py cuadros segunda mixtas
"$P" -B visor594.py
"$P" -B -m unittest pruebas590f pruebas591 pruebas592 pruebas594d pruebas594n pruebas594b pruebas594
