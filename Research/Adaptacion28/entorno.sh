# Incluir desde los guiones en este directorio.
k="$PWD"
r="$(cd ../.. && pwd)"
j="$k/../Densidad27"
w="$r/build/r26"
z="$r/build/r27"
p="${PYTHON:-python3}"
export PYTHONPATH="$k:$j:$w/py:$k/../Temporal26:$k/../Temporal25:$k/../Optica24:$k/../Optica23:$k/../Curva22:${PYTHONPATH:-}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
