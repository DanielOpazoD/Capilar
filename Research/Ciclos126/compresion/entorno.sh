compresion126="$PWD"
cd ../reto || return 1
. ./entorno.sh || return 1
export PYTHONPATH="$PWD:$PYTHONPATH"
cd "$compresion126" || return 1
