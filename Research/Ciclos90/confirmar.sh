set -eu
"$P" -B ciclo90.py 95 final
git add -f r95/Cierre.json
git commit -qm 'test(CAP): fijar el lector antes de la confirmación y del reto de luz y movimiento'
"$P" -B ciclo90.py 95 evaluate
"$P" -B reto90.py evaluate
python3 -B verificar.py
"$P" -B relectura90.py >../../build/ciclos90/95/relectura.log 2>&1 &
job=$!
"$P" -B comun90.py
"$P" -B diagnostico90.py 95
"$P" -B ablacion93.py
"$P" -B incertidumbre94.py
wait "$job"
tail -4 ../../build/ciclos90/95/relectura.log
