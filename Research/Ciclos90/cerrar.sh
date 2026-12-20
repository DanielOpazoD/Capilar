set -eu
k=$1
py=${P:?}
while ! test -f "../../build/ciclos90/$k/gpu/color11.npz";do sleep 4;done
"$py" -B ciclo90.py "$k" develop seal
git add -f "r$k"
git commit -qm "test(CAP): congelar política y pesos de $k antes de su examen"
while ! test -f "../../build/ciclos90/$k/perfiles.npz";do sleep 4;done
"$py" -B ciclo90.py "$k" evaluate
"$py" -B errores90.py "$k"
