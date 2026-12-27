c564="$PWD"
cd ../Ciclos558 || return 1
. ./entorno.sh || return 1
cd "$c564" || return 1
export PYTHONPATH="$c564:$PYTHONPATH"
export B558="$B" B="$PWD/../../build/ciclos564"
export N="$B/nube"
