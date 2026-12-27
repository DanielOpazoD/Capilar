r84="$PWD"
cd ../Optica83 || return 1
. ./entorno.sh || return 1
cd "$r84" || return 1
export PYTHONPATH="$r84:$PYTHONPATH"
