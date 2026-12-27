separacion62="$PWD"
cd ../Secuencias61 || return 1
. ./entorno.sh || return 1
cd "$separacion62" || return 1
export PYTHONPATH="$separacion62:$PYTHONPATH"
work="$base/r62"
