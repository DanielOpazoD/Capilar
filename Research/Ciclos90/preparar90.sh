set -eu
k=$1
"$P" -B fabricar90.py "$k"
uvx --offline ruff format r$k/{entrenar,red}$k.py
"$P" -B ensayar90.py "$k"
git add -f r$k/{entrenar,red}$k.py r$k/Banco.json
git commit -qm "feat(CAP): implementar y probar cuatro familias para el ciclo $k"
git rev-parse --short HEAD
