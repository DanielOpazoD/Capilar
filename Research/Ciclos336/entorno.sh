# Desde Research/Ciclos336
cap336="$PWD"
cd ../Ciclos330 || return 1
. ./entorno.sh || return 1
cd "$cap336" || return 1
export PYTHONPATH="$cap336:$PYTHONPATH"
export B="$cap336/../../build/ciclos336"
export PYTHONDONTWRITEBYTECODE=1
export cap336
