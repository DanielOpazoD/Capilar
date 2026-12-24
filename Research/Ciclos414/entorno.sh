cap414="$PWD"
cd ../Ciclos408 || return 1
. ./entorno.sh || return 1
cd "$cap414" || return 1
export PYTHONPATH="$cap414:$PYTHONPATH"
export Y="$cap414/../../build/ciclos414"
