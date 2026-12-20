set -e
K=$1
"$P" -B "mensajes90.py" "$K" "$2" | bash consulta.sh "$((K+1))"
