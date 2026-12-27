# Utilizar desde Research/Estabilidad31.
here="$PWD"
root="$(cd ../.. && pwd)"
base="$root/build"
p="${PYTHON:-python3}"
export PYTHONPATH="$here:$here/../Ritmo30:$here/../Temporal29:$here/../Adaptacion28:$here/../Densidad27:$base/r26/py:$here/../Temporal26:$here/../Temporal25:$here/../Optica24:$here/../Optica23:$here/../Curva22:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
