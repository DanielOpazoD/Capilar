set -eu
k=$1
base="../../build/ciclos102/$k"
while ! test "$(find "$base/gpu" -name 'color*.npz' 2>/dev/null|wc -l)" -eq 12 || ! test "$(find "$base/gpu" -name 'color*.json' 2>/dev/null|wc -l)" -eq 12;do sleep 4;done
"$P" -B ciclo102.py "$k" develop seal
git add -f r$k/{regla.py,Hipotesis.md,Entrenamiento.json,Sello.json,Politica.json,Desarrollo.json,pesos}
git commit -qm "test(CAP): congelar lector $k antes de contrastar tiempos"
while ! test -f "$base/perfiles.npz";do sleep 4;done
"$P" -B ciclo102.py "$k" evaluate
while ! test -f "../../build/ciclos102/luz/$k.npz";do sleep 4;done
"$P" -B auditar102.py "$k"
