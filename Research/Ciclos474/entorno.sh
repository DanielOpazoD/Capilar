cap474="$PWD"
cd ../Ciclos468 || return 1
. ./entorno.sh || return 1
cd "$cap474" || return 1
export PYTHONPATH="$cap474:$PYTHONPATH"
export Z13="$cap474/../../build/ciclos474"
