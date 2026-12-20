set -eu
base=../../build/ciclos102
"$P" -B ciclo102.py 107 final
git add -f r107/Cierre.json
git commit -qm 'test(CAP): congelar la elección para los tres exámenes externos al desarrollo'
for k in 107 deriva estres; do
  while ! test -s "$base/$k/perfiles.npz";do sleep 5;done
done
"$P" -B ciclo102.py 107 evaluate
"$P" -B reto102.py
"$P" -B dictamen.py
python3 -B verificar.py
"$P" -B relectura102.py >"$base/107/relectura.log" 2>&1 &
job=$!
while ! test -s "$base/luz/107.npz";do sleep 5;done
"$P" -B auditar102.py 107
"$P" -B comparadores.py
wait "$job"
tail -3 "$base/107/relectura.log"
