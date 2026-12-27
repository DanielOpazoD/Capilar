base138="$PWD"
cd ../Ciclos132 || return 1
. ./entorno.sh || return 1
cd "$base138" || return 1
export PYTHONPATH="$base138:$PYTHONPATH"
