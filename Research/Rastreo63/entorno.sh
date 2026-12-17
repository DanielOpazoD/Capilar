rastreo63="$PWD"
cd ../Separacion62 || return 1
. ./entorno.sh || return 1
cd "$rastreo63" || return 1
export PYTHONPATH="$rastreo63:$PYTHONPATH"
work="$base/r63"
