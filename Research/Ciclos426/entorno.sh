cap426="$PWD"
cd ../Ciclos420 || return 1
. ./entorno.sh || return 1
cd "$cap426" || return 1
export PYTHONPATH="$cap426:$PYTHONPATH"
export ZZ="$cap426/../../build/ciclos426"
