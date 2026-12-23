# Desde Research/Ciclos360
cap360="$PWD"
cd ../Ciclos354 || return 1
. ./entorno.sh || return 1
cd "$cap360" || return 1
export PYTHONPATH="$cap360:$PYTHONPATH"
export B="$cap360/../../build/ciclos360"
export V="$cap360/../../build/ciclos354"
export cap360
