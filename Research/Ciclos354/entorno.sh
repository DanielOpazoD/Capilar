# Desde Research/Ciclos354
cap354="$PWD"
cd ../Ciclos348 || return 1
. ./entorno.sh || return 1
cd "$cap354" || return 1
export PYTHONPATH="$cap354:$PYTHONPATH"
export B="$cap354/../../build/ciclos354"
export V="$cap354/../../build/ciclos348"
export cap354
