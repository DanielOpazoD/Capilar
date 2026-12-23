# Reproducir Capilar 342–346

## Paquete portátil

Abre [Capilar346.html](Capilar346.html) sin conexión. Para recalcular las tablas y el panel desde los CSV, basta Python con NumPy en una copia del directorio. Las instrucciones asumen que las aserciones de Python están activadas.

```bash
python3 -B pruebas346.py
python3 -B contrastes346.py
python3 -B panel346.py
```

Los CSV contienen únicamente resultados sintéticos. No se distribuyen imágenes, datos de una persona, perfiles nuevos de teléfono ni los archivos de video intermedios. El paquete de esta serie incluye las ocho redes pequeñas y sus parámetros. El seguimiento, 334R y los demás pesos históricos necesitan la copia de investigación completa.

| Recurso | Qué se comprueba |
|---|---|
| [Plan](Plan.md) y [decisión](Decision.md) | Separaciones, criterios y umbrales antes de puntuar |
| [Auditoría](Auditoria344.json) | Identidades, prefijos decodificados, iluminación y códec |
| [Entrenamiento](Entrenamiento345.json) | Época elegida y evolución de pérdida y error en calibración para cada semilla |
| [Política](Politica346.json) y [sello](Sello346.json) | Umbrales incluidos en la huella del lector |
| [Examen](Examen346.csv) y [archivo](Archivo346.csv) | Tiempos y decisiones originales por identificador opaco y huella SHA-256 |
| [Alarmas](Alarmas346.csv) | Unión de los positivos falsos de las cinco políticas por identidad |
| [Curvas](Curvas346.json) | Contraste, corrección y reconstrucción en 38 ventanas por registro |
| [Resultados](Resultados346.json) | Comparaciones, remuestreo e intervención sobre testigos externos |
| [Contrastes](Contrastes346.json) | Orden por pareja, separación por techo, deriva y señales nulas |
| [Paridad](Paridad346.json) | Misma película por el lector individual y el procesamiento por lotes |

### Convenciones

- `T` indica el T90 físico simulado en segundos desde `start`, vacío en detenciones y nulos. `limit` es la fracción recuperada al detenerse en el nuevo examen. `band` va de 0 a 4 según el [plan](Plan.md). En los controles se hereda la banda de la recuperación pareada.
- `valid` indica que se pudo extraer el perfil. Cada sufijo `_t` vacío expresa abstención. `_side` vale −1 por debajo de 8 s, 1 desde 8 s y 0 si queda indeterminado. Para investigar el error se guardan tiempos completos, aunque el lector de salida limite la presentación a ≥8 s.
- `_at` representa la marca usada para penalizar emisiones prematuras. Se conserva la marca histórica de las lecturas heredadas de 334R, incluso tras corregirlas. Si hay una lectura adicional se usa inicio estimado más 9,9 s. Esta marca de auditoría no indica disponibilidad de la predicción. La red revisa el video completo de manera retrospectiva y no puede informar en vivo en ese instante histórico.
- `net_score` es una puntuación de evidencia sin calibración probabilística. `net_t` es el reloj condicionado a que haya recuperación. `net_disp` es la dispersión de cuatro réplicas y carece de cobertura garantizada. `oracle` y `permuted` son diagnósticos de luz que quedan fuera de las decisiones. `pair` y `pair0` se guardan una sola vez por pareja con y sin corrección, respectivamente. `directo` identifica la red sin corrección y no implica una captura de cámara directa.
- Las variantes de una mano están relacionadas. El intervalo del resultado principal usa 10.000 remuestreos por mano dentro de 10 estratos. No sumar el examen principal al archivo para estimar una frecuencia clínica. La reserva 2.1.5 permanece al margen.

## Reproducción completa en macOS

La ejecución se hizo en Apple Silicon, con Python 3.12.16, NumPy 2.5.5, SciPy 1.18.1, PyTorch 2.15.0, OpenCV 5.1.0 y FFmpeg 9.1. Se necesita el entorno de investigación de Capilar con la cadena de modelos y sellos previos. Los clips del archivo y sus predicciones se reconstruyen en `build/ciclos336` siguiendo [la campaña anterior](../Ciclos336/Reproducir.md) hasta `base339.py --banco`, con su perfil ya congelado. Las huellas de video exigen versiones de codificación compatibles.

Desde `Research/Ciclos342` y en una copia de trabajo limpia, con los modelos incluidos, se reconstruyen las observaciones en `build/ciclos342`. La serie de referencia se puede repartir en procesos independientes. Esta ejecución leyó los mismos archivos con el lector individual desde ambos extremos de la lista y publicó cada entrada de caché de forma atómica. La serie secuencial de lotes siguiente basta para reproducirla.

```bash
set -e
source ./entorno.sh
"$P" -B -c 'from lector346 import verify; verify()'
bash escena.sh examen ajuste cal
"$P" -Bu auditar344.py
"$P" -Bu serie342.py fotos 7 ajuste cal examen archivo
"$P" -Bu serie342.py base 6 examen
"$P" -Bu pruebasRed.py
"$P" -Bu paridad346.py leer
"$P" -Bu probar346.py
"$P" -Bu curvas346.py
"$P" -Bu paridad346.py
```

Para reentrenar, usa una segunda copia aislada con los perfiles de ajuste y calibración ya extraídos. Guarda aparte el sello y los parámetros originales para comparar. Los pasos siguientes escriben en la copia del experimento. No se deben mezclar cachés de diferentes generadores o versiones del registro.

```bash
source ./entorno.sh
"$P" -Bu conjunto344.py
"$P" -Bu entrenar345.py
"$P" -Bu politica346.py
"$P" -B -c 'from lector346 import verify; verify()'
```

Si la comparación falla, identifica la diferencia antes de interpretar resultados. Para un experimento distinto, `lector346.py --sellar` crea una huella nueva solo si no existe otra en ese directorio. Nunca reemplaza el sello existente. Una vez abierto este examen, cualquier variante posterior necesita nuevas manos para su confirmación.

La segunda prueba tiene su [plan propio](Control8.md). El archivo [Fijo8.txt](Fijo8.txt) identifica la regla, el plan y el generador. Para reconstruir los 160 videos de la prueba adicional, ejecutar estos pasos antes de las pruebas portátiles y de regenerar el panel.

```bash
source ./entorno.sh
bash replica346.sh crear
"$P" -Bu replica346.py leer
"$P" -Bu comparar8.py leer
"$P" -Bu pruebas346.py
"$P" -Bu panel346.py
```

Para la reproducción portátil, `pruebas346.py` ya llama a la comparación desde [Replica346.csv](Replica346.csv), sin archivos multimedia. [Control8.json](Control8.json) separa falsas alarmas de cruces incorrectos del límite de 8 s. [Cambios8.csv](Cambios8.csv) identifica cada cambio propuesto por la corrección de tiempo sin proteger. Las categorías de los casos sin T90 se estudian como falsos positivos de recuperación. Los errores de lado se puntúan solo en casos que sí tuvieron T90 y una lectura válida.

Para aplicar el prototipo estricto a un archivo autorizado se utiliza `"$P" -Bu lector346.py --video "$MOV"`. El comparador de investigación `"$P" -Bu lector8.py "$MOV"` muestra 334R, la corrección protegida y el lector estricto. Ambos necesitan reposo, seguimiento y cola completa. El motor Swift instalado se mantiene aparte.
