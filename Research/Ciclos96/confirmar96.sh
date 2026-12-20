set -eu
base=../../build/ciclos96
"$P" -B ciclo96.py 101 final
git add -f r101/Cierre.json
git commit -qm 'test(CAP): bloquear elección para los dos exámenes independientes'
while ! test -f "$base/101/perfiles.npz" || ! test -f "$base/estres/perfiles.npz";do sleep 8;done
"$P" -B ciclo96.py 101 evaluate
"$P" -B reto96.py evaluate
python3 -B verificar.py
"$P" -B diagnosticoFinal.py
"$P" -B relectura96.py >"$base/101/relectura.log" 2>&1 &
job=$!
"$P" -B comun96.py
while ! test -f "$base/luz/101.npz" || ! test -f "$base/luz/estres.npz";do sleep 8;done
"$P" -B medirColor96.py 101
wait "$job"
tail -3 "$base/101/relectura.log"
