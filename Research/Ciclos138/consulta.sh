set -eu
K=$1
C="$(cd ../../build/ciclos138 && pwd)"
work="$C/opiniones/$K"
mkdir -p "$work"
cat >"$work/pregunta.txt"
cd "$work"
agy --model gemini-4-neon-xhigh --effort xhigh --print-timeout 320s -p "$(cat pregunta.txt)" > neon.txt 2>diagnostico.log
test -s neon.txt
