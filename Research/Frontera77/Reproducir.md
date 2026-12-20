# Reproducir 77

En el ZIP ejecutar `python3 verificar77.py` junto a Comparacion.csv. Requiere solo Python estándar sin -O. Comprueba cifras, aciertos, falsos por identidad y pesos. El ZIP no contiene clips, credenciales ni las dependencias históricas.

Para repetir el experimento completo, desde Research/Frontera77 usar el entorno y bancos de [76](../Luz76/Reproducir.md), incluido extra76. Añadir scikit-learn para el entrenamiento de los árboles. Se comprueba equivalencia de los árboles exportados contra el estimador nativo. No se carga pickle. La [réplica de pago](nube/Repetir.md) es opcional con los pesos entregados.

En una copia independiente de trabajo sin Sello.json, conservando pesos/ y Entrenamiento.json, ejecutar lo siguiente.

```sh
set -e
export P="$(command -v python)"
export OMP_NUM_THREADS=3
. ./entorno.sh
python -B archivo77.py
python -B prefijos77.py
python -B modelo77.py 0
python -B - <<'PY'
import subprocess,sys
from modelo77 import PAST
subprocess.run([sys.executable,'-B','inferir77.py',*PAST],check=True)
PY
python -B modelo77.py 1
python -B politica77.py
python -B censura77.py
python -B evaluar77.py sellar
```

Para una nueva corrida de GPU guardar las salidas en build/r77/gpu y ejecutar `python -B inferir77.py` sin argumentos en lugar del bloque Python multilínea. Los pesos pueden diferir entre plataformas. Para comprobar el sello original ejecutar `python -B -c 'from evaluar77 import verify; verify()'` en la versión entregada sin reentrenarla.

Si faltan los bancos de prueba, ejecutar `zsh banco.sh ciega77` y `zsh banco.sh replica77`. En la ejecución original se distribuyó el trabajo por estrato y se ajustó el número de procesos según la memoria. Las semillas están fijadas por banco.

```sh
python -B archivo77.py ciega77 replica77
python -B inferir77.py ciega77 replica77
python -B modelo77.py 0 ciega77 replica77
python -B modelo77.py 1 ciega77 replica77
python -B evaluar77.py examen
python -B verificar77.py
python -B releer77.py
```

La relectura usa los MP4 con la primera decisión histórica suministrada al lector anterior. Una discrepancia de un cuadro de 30 fps o más interrumpe la ejecución. La API de laboratorio es `Lector77().analizar(path)`. El servicio de la app continúa sin cambios.

La comparación secundaria se puede verificar con `python probar_conservador77.py` y `python incertidumbre77.py`. Las dos relecturas verificaron los mismos 24 archivos, incluidos los tres rescates. Ejecutar `python auditar77.py` para reconstruir Acceso.json y `python panel77.py` para el visor HTML. Para los lotes se empleó Metal en el Mac y para relectura se empleó CPU.
