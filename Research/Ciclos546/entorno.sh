cap546="$PWD"
cd ../Huella545 || return 1
. ./entorno.sh || return 1
cd "$cap546" || return 1
export PYTHONPATH="$cap546:$PYTHONPATH"
export Z="$PWD/../../build/ciclos546"
