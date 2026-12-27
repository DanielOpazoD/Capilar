cap456="$PWD"
cd ../Ciclos450 || return 1
. ./entorno.sh || return 1
cd "$cap456" || return 1
export PYTHONPATH="$cap456:$PYTHONPATH"
export Z10="$cap456/../../build/ciclos456"
