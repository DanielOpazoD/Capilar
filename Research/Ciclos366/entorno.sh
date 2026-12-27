cap366="$PWD"
cd ../Ciclos360 || return 1
. ./entorno.sh || return 1
cd "$cap366" || return 1
export PYTHONPATH="$cap366:$PYTHONPATH"
export B7="$cap366/../../build/ciclos366"
export cap366
