obs78="$PWD"
cd ../Frontera77 || return 1
. ./entorno.sh || return 1
cd "$obs78" || return 1
export PYTHONPATH="$obs78:$PYTHONPATH"
