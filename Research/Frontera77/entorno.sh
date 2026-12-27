frontera77="$PWD"
cd ../Luz76 || return 1
. ./entorno.sh || return 1
cd "$frontera77" || return 1
export PYTHONPATH="$frontera77:$PYTHONPATH"
