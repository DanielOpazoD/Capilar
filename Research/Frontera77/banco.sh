#!/bin/zsh
# zsh banco.sh ciega77
# zsh banco.sh replica77
# P puede apuntar a un entorno compatible. Los dos bancos pueden correr por separado.
grupo="${1:-ciega77}"
case "$grupo" in
  ciega77|replica77) ;;
  *) echo "Banco desconocido" >&2; exit 2 ;;
esac
set -e
cd "${0:A:h}"
frontera77="$PWD"
cd ../Luz76
. ./entorno.sh
cd "$frontera77"
export B="$frontera77/../../build/r77"
export P="${P:-$frontera77/../../build/r63/verificar/.venv/bin/python}"
export BANCO74="$grupo"
dir="$B/$grupo"
mkdir -p "$dir"

# Limitar por defecto el uso simultáneo a ocho trabajadores por cohorte.
(
  NCPU=4 "$P" -Bu banco77.py pintar >"$dir/pinta.log" 2>&1 || exit 1
  (WORKERS=1 "$P" -Bu banco77.py observar && "$P" -Bu banco77.py lectores) >"$dir/lect.log" 2>&1 & a=$!
  WORKERS=2 "$P" -Bu banco77.py luces >"$dir/luces.log" 2>&1 & b=$!
  WORKERS=1 "$P" -Bu banco77.py temprana >"$dir/temprana.log" 2>&1 & c=$!
  wait $a && wait $b && wait $c
) & r=$!
NCPU=4 "$P" -Bu banco77.py base >"$dir/base.log" 2>&1
wait $r
for tarea in tablas preparar inferir referencia previa predecir sellar; do
  hilos=2
  if [ "$tarea" = "inferir" ]; then hilos=1; fi
  TORCH_THREADS="$hilos" "$P" -Bu banco77.py "$tarea" >"$dir/$tarea.log" 2>&1
done
