s102="$PWD"
cd ../../Optica83/simulador || return 1
. ./entorno.sh || return 1
export PYTHONPATH="$PWD:$PYTHONPATH"
cd "$s102" || return 1
