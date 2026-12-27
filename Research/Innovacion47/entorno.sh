innovacion47="$PWD"
cd ../Frontera46 || return 1
. ./entorno.sh
cd "$innovacion47" || return 1
export PYTHONPATH="$innovacion47:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1
work="$base/r47"
