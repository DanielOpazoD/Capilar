#!/bin/zsh
set -eu
export BANCO74="$1" NCPU="$2" WORKERS="$3"
dir="$B/$1"
mkdir -p "$dir"
("$P" -Bu bancos76.py pintar >"$dir/pinta.log" 2>&1 || exit 1
 ("$P" -Bu bancos76.py observar && "$P" -Bu bancos76.py lectores) >"$dir/lect.log" 2>&1 & a=$!
 "$P" -Bu bancos76.py luces >"$dir/luces.log" 2>&1 & b=$!
 WORKERS="$5" "$P" -Bu temprana76.py "$1" >"$dir/temprana.log" 2>&1 & c=$!
 wait $a && wait $b && wait $c) & r=$!
NCPU="$4" "$P" -Bu bancos76.py base >"$dir/base.log" 2>&1
wait $r
"$P" -Bu bancos76.py tablas >"$dir/prep.log" 2>&1
"$P" -Bu bancos76.py preparar > "$dir/previo.log" 2>&1
TORCH_THREADS=1 "$P" -Bu bancos76.py inferir > "$dir/redes.log" 2>&1
"$P" -Bu referencia76.py "$1" > "$dir/ref.log" 2>&1
