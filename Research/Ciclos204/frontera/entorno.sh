# Cargar desde Research/Ciclos204/frontera
frontera204="$PWD"
cd ../../Ciclos192/continuo || return 1
. ./entorno.sh || return 1
cd "$frontera204" || return 1
export PYTHONPATH="$frontera204:$frontera204/../../Ciclos192:$PYTHONPATH"
