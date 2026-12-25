#!/bin/bash
# Paquete offline con pesos y tablas reproducibles. El simulador completo queda en el repositorio.
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
base="$PWD"
out="$(cd ../../../outputs && pwd)"
name=Capilar-546-550
git -C ../.. archive --prefix="$name/" --format=zip --output="$out/$name.zip" HEAD \
  Research/Ciclos546 Research/Huella545/'*.py' \
  Research/Ciclos540/'*.py' Research/Ciclos540/{Contacto541.npz,Desarrollo544.json,Plan544.md,Criterios544.md,Sello544.json,Rojo542.npy,nube} \
  Research/Ciclos534/{Arboles538.npz,decision538.py,diagnostico538.py,identidad538.py,inferir537.py,lector538.py,malla535.py,metricas538.py,optica538.py,rutas538.py,sensor534.py,train537.py} \
  Research/Ciclos528/{optica528.py,tejido529.py}
unzip -tq "$out/$name.zip"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
unzip -q "$out/$name.zip" -d "$tmp"
cd "$tmp/$name/Research/Ciclos546"
export PYTHONPATH="../Huella545:../Ciclos540:../Ciclos528:../Ciclos534"
"$P" -Bu - <<'PY'
from verificacion550 import validate,example
from evaluar550 import run
import runpy
validate()
example()
run(True)
runpy.run_module('sensibilidad550',run_name='__main__')
runpy.run_module('panel550',run_name='__main__')
PY
for f in Resultados550.json Sensibilidad550.json Tomas550.csv Capilar550.html;do cmp "$base/$f" "$f";done
unzip -oq "$out/$name.zip" -d "$out"
ls -lh "$out/$name.zip"
