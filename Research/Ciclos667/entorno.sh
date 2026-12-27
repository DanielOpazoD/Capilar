# Cargar desde Research/Ciclos667.
export P="${CAPILAR_PYTHON:-python3}"
export B="$PWD/../../build/ciclos667"
export PYTHONPATH="$PWD:$PWD/../Ciclos666:$PWD/../Ciclos660:$PWD/../Ciclos653:$PWD/../Ciclos644:$PWD/../Ciclos637:$PWD/../Ciclos630:$PWD/../Ciclos623:$PWD/../Ciclos614:$PWD/../Ciclos608:$PWD/../Ciclos602:$PWD/../Ciclos601:$PWD/../Ciclos596:$PWD/../Ciclos590:$PWD/../Ciclos584:$PWD/../Ciclos576:$PWD/../Ciclos570:$PWD/../Ciclos564:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p "$B"
