set -eu
k=$1
b=../../build/ciclos108
mkdir -p "$b/$k"
if [ "$k" != 109 ];then
 cp "$b/109/banco109.npz" "$b/$k/banco$k.npz"
 cp r109/Banco.json "r$k/Banco.json"
fi
sed "s/97/$k/g" ../Ciclos96/r97/entrenar97.py > "r$k/entrenar$k.py"
uvx --offline ruff format r$k/{entrenar,red}$k.py
"$P" -B ensayar108.py "$k"
git add -f r$k/{entrenar,red}$k.py r$k/Banco.json
git commit -qm "feat(CAP): probar y fijar la red causal del ciclo $k"
touch "$b/$k/listo"
