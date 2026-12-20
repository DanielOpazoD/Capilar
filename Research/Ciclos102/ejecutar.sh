set -eu
k=$1
b=../../build/ciclos102/$k
bash cerrar102.sh "$k" >"$b/lector.log" 2>&1 || { tail -14 "$b/lector.log";exit 1; }
"$P" -B conocido.py "$k" >"$b/centinela.log" 2>&1
tail -11 "$b/lector.log"|cut -c1-163
tail -1 "$b/centinela.log"
