set -eu
k=$1
while ! test -s "r$k/Color.json";do sleep 4;done
"$P" -B proponer96.py "$k" "$2" | bash consulta.sh "$((k+1))"
