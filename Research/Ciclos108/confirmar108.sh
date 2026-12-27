set -eu
base=../../build/ciclos108
"$P" -B ciclo108.py 113 final
git add -f r113/Cierre.json
git commit -qm 'test(CAP): congelar la elección para los tres exámenes externos al desarrollo'
for k in 113 deriva estres; do
  while ! test -s "$base/$k/perfiles.npz";do sleep 5;done
done
"$P" -B ciclo108.py 113 evaluate
"$P" -B reto108.py
"$P" -B dictamen.py
python3 -B indistinguibles.py --copiar
python3 -B verificar.py
"$P" -B relectura108.py --completa >"$base/113/relectura.log" 2>&1 &
job=$!
while ! test -s "$base/luz/113.npz";do sleep 5;done
"$P" -B auditar108.py 113
"$P" -B sombras.py
"$P" -B acuerdo.py 113
"$P" -B contrastes.py 113
wait "$job"
tail -3 "$base/113/relectura.log"
