reto120="$PWD"
cd ../../Ciclos90/reto || return 1
. ./entorno.sh || return 1
export PYTHONPATH="$PWD:$PYTHONPATH"
cd "$reto120" || return 1
