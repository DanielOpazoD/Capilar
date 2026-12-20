reto132="$PWD"
cd ../../Ciclos90/reto || return 1
. ./entorno.sh || return 1
export PYTHONPATH="$PWD:$PYTHONPATH"
cd "$reto132" || return 1
