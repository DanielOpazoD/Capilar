set -eu
k=$1
base="../../build/ciclos96/$k"
while ! test -f "$base/gpu/color11.npz";do sleep 5;done
"$P" -B ciclo96.py "$k" develop seal
git add -f "r$k"
git commit -qm "test(CAP): congelar $k antes del examen"
while ! test -f "$base/perfiles.npz";do sleep 4;done
"$P" -B ciclo96.py "$k" evaluate
while ! test -f "../../build/ciclos96/luz/$k.npz";do sleep 4;done
"$P" -B medirColor96.py "$k"
