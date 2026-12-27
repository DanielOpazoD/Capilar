#!/bin/zsh
# zsh banco.sh ciega78
# zsh banco.sh replica78
# P puede apuntar a un entorno compatible. Los dos bancos pueden correr por separado.
grupo="${1:-ciega78}"
case "$grupo" in
  ciega78|replica78) ;;
  *) echo "Banco desconocido" >&2; exit 2 ;;
esac
set -e
cd "${0:A:h}"
obs78="$PWD"
cd ../Frontera77
. ./entorno.sh
cd "$obs78"
export B="$obs78/../../build/r78"
export P="${P:-$obs78/../../build/r63/verificar/.venv/bin/python}"
export BANCO74="$grupo"
dir="$B/$grupo"
mkdir -p "$dir"

# Limitar por defecto el uso simultáneo a ocho trabajadores por cohorte.
(
  NCPU=6 "$P" -Bu banco78.py pintar >"$dir/pinta.log" 2>&1 || exit 1
  (WORKERS=2 "$P" -Bu banco78.py observar && "$P" -Bu banco78.py lectores) >"$dir/lect.log" 2>&1 & a=$!
  WORKERS=2 "$P" -Bu banco78.py luces >"$dir/luces.log" 2>&1 & b=$!
  WORKERS=2 "$P" -Bu banco78.py temprana >"$dir/temprana.log" 2>&1 & c=$!
  wait $a && wait $b && wait $c
) & r=$!
NCPU=6 "$P" -Bu banco78.py base >"$dir/base.log" 2>&1
wait $r
for tarea in tablas preparar inferir referencia previa predecir sellar; do
  hilos=2
  if [ "$tarea" = "inferir" ]; then hilos=1; fi
  TORCH_THREADS="$hilos" "$P" -Bu banco78.py "$tarea" >"$dir/$tarea.log" 2>&1
done
