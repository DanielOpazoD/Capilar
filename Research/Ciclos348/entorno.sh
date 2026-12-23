# Desde Research/Ciclos348
cap348="$PWD"
cd ../Ciclos342 || return 1
. ./entorno.sh || return 1
cd "$cap348" || return 1
export PYTHONPATH="$cap348:$PYTHONPATH"
export B="$cap348/../../build/ciclos348"
export V="$cap348/../../build/ciclos342"
export cap348
