#!/bin/bash
# Repetición con los pesos publicados. No usa servicios remotos.
set -eo pipefail
cd "$(dirname "$0")"
source entorno.sh
set -u
export CAPILAR_PYTHON="$P"
if [ -e "$B" ]; then
  echo "Usar una copia limpia para preservar los experimentos previos." >&2
  exit 1
fi
if [ ! -f "../../build/ciclos584/nuevo_y.json" ]; then
  (cd ../Ciclos584 && bash reproducir588.sh)
fi
mkdir -p "$B"
bash cuadros600.sh "$B"
pairs=(optico camara dificil replica)
passive=(ajuste piloto "${pairs[@]}" externo swift anillo testigo)
"$P" -B banco596.py verifica ajuste piloto "${pairs[@]}" externo swift
"$P" -B maestro597.py verifica ajuste "${pairs[@]}"
"$P" -B sensibilidad600.py
"$P" -B historico600.py
"$P" -B comparar599.py "${passive[@]}"
"$P" -B fisica598.py "${passive[@]}" historico
"$P" -B inferir597.py "${passive[@]}" historico
"$P" -B evaluar599.py
"$P" -B pares600.py
"$P" -B replica600.py
"$P" -B maestro597.py segunda
more=(segunda alterna confirmacion)
"$P" -B fisica598.py "${more[@]}"
"$P" -B comparar599.py "${more[@]}"
"$P" -B inferir597.py "${more[@]}"
"$P" -B confirmar600.py
"$P" -B visor600.py
"$P" -B -m unittest pruebas596p pruebas596d pruebas597 pruebas599 pruebas600h pruebas600n pruebas600
