# Capilar 306–310 · Reproducción

## Regenerar el informe sin GPU

Desde esta carpeta o desde el ZIP descomprimido, con Python 3.12 y NumPy, ejecutar con las aserciones activas. El paquete incluye `metricas287.py`, importado en el repositorio desde `../Ciclos282`.

```sh
python3 -B informe311.py
python3 -B auditar311.py
python3 -B trayectorias311.py
python3 -B ancla311.py
python3 -B panel311.py
```

Se regeneran cuatro JSON de resultados y [el panel](Capilar310.html). Los CSV registran abstenciones y datos ausentes. No deben reemplazarse con ceros.

- En `Tomas311.csv`, una T vacía identifica un control. Para cada lector, `onset` es la retirada estimada, `at` es el instante de decisión en el video y `t90` es el tiempo de recuperación desde la retirada. Los extremos `lo` y `hi` corresponden a 310. El campo `original` compara las copias mecánicas con la salida de 310 en la toma de origen. Para distinguir copias, usar serie, clave y escena. El archivo registra la clave, semilla y posición, con metadatos limitados para los bancos anteriores.
- `p0` a `p3` y `t0` a `t3` representan dos réplicas por familia en la vista original. `prob` promedia las dos vistas de las ocho redes y `clock` toma la mediana. Las puntuaciones se calculan incluso en controles para poder auditar los fallos. La regla puede abstenerse. `bound` es el percentil 80 entre los máximos de déficit de las últimas cuatro ventanas de cada red y vista.
- `Rastreo311.csv` compara zonas del atlas entre tomas. La copia neutra se contrasta con el original. La traslación entera, la fraccionaria y la deformación se contrastan con la neutra. La cámara nativa compara la escena limpia con la de movimiento del generador. La perturbación conocida se calcula con el reloj programado y se promedia en las ventanas del lector. `offset` mide la diferencia entre posiciones de reposo. `p50` y `p90` miden el desacuerdo de los desplazamientos tras descontar la perturbación conocida. `same` compara directamente las posiciones posteriores descontando el campo impuesto. `drift` centra ese residuo por zona en el tiempo. `local` mide el desacuerdo tras quitar la similitud estimada por la falange. Son píxeles de la imagen de trabajo de 144 × 256. Se resume por toma y luego por mediana entre tomas. La deformación se invierte por punto fijo en los centros medidos. Es una aproximación, pues los puntos dentro de una zona sufren transformaciones diferentes. Solo se comparan tomas con registro y el mismo inicio.
- `Intercambio311.csv` contiene pares del mismo escenario, desenlace y mano. `quieto` y `movil` son las dos secuencias íntegras. `reposoFijo` combina el primer registro quieto con 38 ventanas móviles. `soloReposoMovil` hace el cruce inverso. Se intercambian las 150 muestras iniciales, con color y calidad. Se vuelven a construir los perfiles de 92 variables y las dos vistas, sin volver a decidir admisiones. Las salidas íntegras se comprueban contra las del examen antes de interpretar las combinaciones. `Detenciones311.json` guarda un extracto del generador de los dos nuevos fallos históricos.
- La comparación principal usa 30.000 reponderaciones de Dirichlet por mano y la de reposo 15.000. Los rangos centrales del 95 % describen variación dentro de las manos simuladas. Varias tomas de la misma mano comparten peso. La prueba sobre el reposo fue exploratoria y se ideó después de examinar las trayectorias.

## Repetir la lectura en el repositorio

El ZIP permite auditar los resultados y examinar los pesos. La lectura de video depende del repositorio completo, los modelos anteriores y el entorno local de investigación. El lector experimental necesita reposo, oclusión y duración suficiente. No modifica la aplicación.

```sh
source ./entorno.sh
"$P" -B sello310.py
"$P" -B pruebas310.py -v
"$P" -B lector310.py /ruta/a/video.mp4
```

## Repetir las simulaciones

Se requieren las dependencias del simulador histórico, FFmpeg y las cachés de las campañas anteriores, incluidas las copias de 299 y 305 y los metadatos de 252. Trabajar en una copia separada con `build/ciclos306` limpio. El proceso original solapó generación y preparación. La secuencia siguiente también permite ejecutarlas en orden.

```sh
source ./entorno.sh
bash generar.sh --workers 10
bash preparar.sh
"$P" -B mecanica307.py
"$P" -B archivo311.py
"$P" -B evaluar311.py archivo
"$P" -B evaluar311.py examen confirmacion frontera
"$P" -B evaluar311.py copias299 copias305 copias
"$P" -B releer311.py
"$P" -B informe311.py --exportar
"$P" -B trayectorias311.py --exportar
"$P" -B ancla311.py --exportar
"$P" -B auditar311.py --exportar
"$P" -B panel311.py
```

El programa de auditoría comprueba las 40 relecturas de MP4 de `Paridad311.json` y el intercambio de la mano de frontera en `Frontera311.json`. Este último se puede calcular por separado con `ancla311.py --fallo`. Ambos JSON están incluidos en el ZIP.

## Entrenamiento y trazabilidad

Para reproducir el entrenamiento en una copia independiente, preparar el directorio `build/ciclos306/nube`. Ejecutar `nube/preparar307.py` con el banco 300, las retículas de 186 y los manifiestos sintéticos. Verificar el hash del banco resultante frente a `nube/matrices.json`. El programa se detiene si cambian los datos originales o si ya existe el destino.

Cada tarea de Cloud Run tenía `entrenar306.py`, `train306.py` y `banco306.npz` en la misma carpeta. Se utilizó la imagen PyTorch fijada por digest en [Nube.json](nube/Nube.json). Dos grupos y dos tareas por grupo, con `GRUPO` y `CLOUD_RUN_TASK_INDEX` en 0 o 1, ejecutaron las réplicas i e i+4. El proyecto y el almacenamiento temporal se indicaron mediante `PILOTO_PROYECTO` y `PILOTO_SALIDA`. Los pesos y fichas de cada tarea se verificaron con `pesos306.py` tras descargarlos en `build/ciclos306/nube/gpu`. El límite fue 2.200 pasos o 285 s por red. Un reentrenamiento puede producir variaciones numéricas.

La regla se desarrolló con los datos locales de 282 y 300 y las redes previas. En una copia de entrenamiento, `senales308.py` genera los perfiles de desarrollo y `regla309.py` calcula la calibración. Esos pasos reescriben artefactos. La comparación del informe usa los pesos y la calibración sellados en 310. No se requiere una cuenta de nube para volver a calcular los resultados.
