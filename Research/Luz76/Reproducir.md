# Cómo comprobar la ronda 76

## Verificar el informe con Python

La carpeta de resultados incluye el CSV de los casos, las métricas agregadas, los pesos y el código de esta ronda. Se puede abrir el visor sin servidor en un navegador con MP4. En la entrega, ejecutar `python3 codigo/verificar76.py`. Dentro de Research/Luz76 se usa `python3 verificar76.py`. Basta la biblioteca estándar. Ejecutar sin la opción de optimización que desactiva las aserciones.

El verificador comprueba la identidad de cada observación por grupo, estrato y película. Reconstruye el error, el acierto estricto, la cobertura y los falsos a partir de los tiempos, incluyendo la hora de emisión. Contrasta los resultados con el informe y la decisión de aprobación. Las celdas vacías son ausencias de lectura o de referencia y nunca se convierten a cero.

## Repetir el lector en el repositorio

Se necesitan las dependencias de la [ronda 75](../Especialistas75/Reproducir.md), SciPy y los resultados intermedios del banco de 74 y 75 para las investigaciones históricas. El paquete de resultados conserva los aportes de 76. Los laboratorios previos se importan desde el repositorio. Los videos completos, el entorno de Python, los archivos de ejecución y las credenciales no se distribuyen con el código.

Desde Research/Luz76 con Python del entorno del proyecto se puede ejecutar lo siguiente.

```sh
set -e
. ./entorno.sh
python - <<'PY'
from politica76 import verify
from entrenar76 import assign
from inferir76 import load
verify()
assert sorted(i for group in range(3) for task in range(3) for i in assign(group,task))==list(range(33))
assert len(load())==33
PY
```

Para investigar una toma aislada, usar `Lector76().analizar(ruta)` desde el módulo lector76. El campo event contiene la decisión. Las propuestas de profile76 y route76 presuponen un cruce y por sí solas no son mediciones. Para repetir exactamente la primera decisión de la cadena se puede pasar el argumento previo. La interfaz medir conserva la decisión de servicio sin aplicar la rama experimental.

## Regenerar los experimentos

Usar una copia de trabajo dedicada. Las comprobaciones ligan los artefactos al código y preservan las versiones aprobadas de cada experimento. Partir del banco de entrenamiento banco74.npz y de entrada.json en build/r76. Se comparan sus huellas y se validan forma, tipo y finitud. La comparación anterior requiere los archivos intermedios de build/r75. Las nuevas películas se producen localmente. Los siguientes comandos presuponen que se conservan los pesos originales y que el directorio de esta ronda se encuentra en el lugar del repositorio indicado antes.

```sh
set -e
. ./entorno.sh
export S="$PWD" R="$(cd ../.. && pwd)" P="$(command -v python)"
export B="$R/build/r76"
mkdir -p "$B"
zsh serie.sh prueba76 8 5 9 3
zsh serie.sh replica76 5 3 5 2
python archivo76.py
python archivo76.py prueba76 replica76
python predecir76.py
python auditoria76.py
python - <<'PY'
from archivo76 import PAST, NEW
from predecir76 import main
main([*NEW,*PAST])
PY
python evaluar76.py
python verificar76.py
python sensibilidad76.py
python estabilidad76.py
python releer76.py
```

La evaluación de estabilidad reutiliza las intervenciones del laboratorio 74 leídas por pares75. Las películas con rebote o menor contraste tienen la misma referencia temporal. Solo se compara el desplazamiento donde ambas se pudieron leer. También se cuentan las pérdidas de lectura.

## Volver a entrenar

En una copia distinta, utilizar los módulos red73, red74, red75, red76 y entrenar76 con el banco de aprendizaje y verificación. La función train permite ejecutar una red por índice. La función assign distribuye cinco redes por RTX y tres por L4. En la prueba se usaron tres tareas por grupo y una GPU por tarea. Cada una admite como máximo 900 s, sin reintentos. El programa de nube deposita los pesos en un directorio temporal de resultados con nombres color0 a color32, en formato NPZ más una ficha JSON. La función assemble de validar76 comprueba las huellas, el mínimo de pasos, el punto de menor pérdida en verificación y la coherencia del lector. Los tiempos y GPU indicados en las fichas corresponden a la ejecución original.

La red espacial auxiliar se entrena con mapa76.py. Para el segundo nivel se generan predicciones en control y ajuste, se ejecuta selector76.py y se revisan las particiones de mano. Se fija un manifiesto nuevo en una copia de investigación con politica76.py antes de evaluar nuevas manos. La reproducción de un entrenamiento en otro acelerador puede producir pesos diferentes. Una repetición nunca convierte las manos ya conocidas en un examen nuevo.

## Verificar 76B y el balance completo

En el paquete de entrega ejecutar `python3 codigo/balance76.py`. En Research/Luz76 utilizar `python3 balance76.py`. Además del primer verificador, combina Comparacion.csv con ComparacionB.csv por la clave group, name, key. El segundo archivo solo contiene los registros adicionales o modificados. Una fila omitida en él conserva la salida de 76. Balance.json contiene el recuento resultante. El visor de la entrega ya incluye esta revisión.

Para reproducir 76B desde el repositorio, una vez procesados los bancos iniciales, ejecutar los siguientes comandos. El visor conjunto debe generarse tras estos pasos.

```sh
zsh extra.sh extra76 9 6 8 3
python evaluar_b76.py --predict
python limites76.py
python balance76.py
python visor76.py
```

El lector opcional se encuentra en lector_b76.py. Los resultados de las 120 manos adicionales se conservan en ResultadosB.json bajo extra76. El grupo examen76 reúne las dos primeras pruebas, conocidas durante el desarrollo de 76B. El archivo de auditoría distingue las primeras causas de rechazo de los incumplimientos simultáneos.
