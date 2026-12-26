#!/bin/bash
# Generación local, sin nube. En una copia limpia, desde Research/Ciclos602.
set -eo pipefail
cd "$(dirname "$0")"
source entorno.sh
set -u
export CAPILAR_PYTHON="$P"
export CAPILAR_597="${CAPILAR_597:-cpu}" CAPILAR_604="${CAPILAR_604:-cpu}"
mkdir -p "$B"
if [[ "${1:-}" == "--entrenar" ]]; then
  "$P" -Bu datos602.py aprende valida ajusta
  "$P" -Bu ampliar604.py
  "$P" -Bu extraer602.py signals aprende valida ajusta amplia
  "$P" -Bu trayectoria603.py aprende valida ajusta amplia
  "$P" -Bu extraer602.py frozen aprende valida ajusta amplia
  "$P" -Bu red604.py train 2 1 0
  "$P" -Bu red604.py train 3
  "$P" -Bu experto604.py train
  "$P" -Bu pares607.py train
  if [[ -f ../../build/ciclos596/piloto/plan600.json ]]; then
    "$P" -Bu extraer602.py signals piloto
    "$P" -Bu trayectoria603.py piloto
    "$P" -Bu extraer602.py frozen piloto
    "$P" -Bu red604.py cache valida ajusta piloto
    "$P" -Bu experto604.py valida ajusta piloto
    "$P" -Bu elegir605.py
  fi
  exit 0
fi
case "${1:-}" in
  --completo)
    if [[ ! -f ../../build/ciclos596/historico.npz ]]; then
      (cd ../Ciclos596 && bash reproducir600.sh)
    fi
    "$P" -Bu historico602.py
    "$P" -Bu cuadro602.py
    "$P" -Bu repetir607.py swift
    bash preparar602.sh historico swift swiftB
    "$P" -Bu pares607.py historico swift swiftB
    ;;
  "") ;;
  *) echo 'Uso: bash reproducir607.sh [--entrenar|--completo]' >&2;exit 2;;
esac
first=(principal dificil replica transferencia alterno)
second=(nueva otrasLuces copias)
"$P" -Bu datos602.py "${first[@]}"
"$P" -Bu repetir607.py bancos
bash preparar602.sh "${first[@]}" "${second[@]}"
"$P" -Bu pares607.py "${first[@]}" "${second[@]}"
"$P" -Bu evaluar606.py
"$P" -Bu evaluar607.py
"$P" -B -m unittest pruebas607 pruebas_huella602 pruebas_transferencia602 pruebas_selector607
