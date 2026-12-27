# Cargar desde Research/Temporal29 con el entorno de investigación.
here="$PWD"
root="$(cd ../.. && pwd)"
z="$root/build/r27"
h="$root/build/r28"
p="${PYTHON:-python3}"
export PYTHONPATH="$here:$here/../Adaptacion28:$here/../Densidad27:$root/build/r26/py:$here/../Temporal26:$here/../Temporal25:$here/../Optica24:$here/../Optica23:$here/../Curva22:${PYTHONPATH:-}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
