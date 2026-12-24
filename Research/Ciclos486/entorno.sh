cap486="$PWD"
cd ../Ciclos480 || return 1
. ./entorno.sh || return 1
cd "$cap486" || return 1
export PYTHONPATH="$cap486:$PYTHONPATH"
export Z15="$cap486/../../build/ciclos486"
