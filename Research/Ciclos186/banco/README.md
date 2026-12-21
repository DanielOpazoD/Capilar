# Examen 191 · 240 manos sintéticas nuevas

El diseño conserva las tres poblaciones del examen 185 para comparar métodos con la misma mezcla de casos. Cambian las manos, las películas y las claves. Dentro del directorio privado del 191 se conserva el alias técnico `173` para que las funciones históricas reconozcan la estructura de diez tomas. Los archivos nuevos se escriben en `build/ciclos186/banco`. Los manifiestos de 168, 174 y 180 se consultan para verificar la separación.

| Grupo | Semillas | Manos | Recuperaciones | Controles |
|---|---|---:|---:|---:|
| Principal | 9300001–9300048 y 9300101–9300148 | 96 | 384 | 576 |
| Deriva de color | 9400001–9400048 | 48 | 96 | 96 |
| Reto de 6 a menos de 8 s | 9500001–9500096 | 96 | 384 | 384 |
| Total | | 240 | 864 | 1.056 |

La unidad de comparación es la mano completa. Una misma mano aparece varias veces con iluminaciones, movimientos, recuperaciones y detenciones vinculadas. La distribución del reto lento cubre 24 subdivisiones por cámara y nivel de aumento del contraste. Los controles se mantienen aunque su video resulte idéntico al de la recuperación asociada. La ausencia de perfil se conserva en los denominadores.

## Entradas y evaluación

* `173/x.npy`, `deriva/x.npy` y `estres/x.npy` contienen los perfiles observados con las 38 ventanas y las 244 variables de campo168. Se guardan antes del enmascaramiento del lector. Para reproducir el enmascaramiento del 172 hay que poner a cero los canales 0 a 171 sobre una copia. El 178 conserva únicamente los 66 canales desde el índice 178. Los archivos `raw/{key}.npz` contienen además la matriz observada de 39 tiempos, 150 posiciones y 4 canales, o un vector vacío si no se obtuvo seguimiento.
* En cada `Lecturas.json` el campo `idx` da el índice en la matriz del grupo. Vale null si el seguimiento no produjo perfil. `onset` es la retirada estimada. `prior166` y `event` conservan las predicciones de los lectores sellados 166 y 172. La función de puntuación se omite durante la preparación.
* Los campos `T`, `start`, las semillas, las claves y los identificadores de escena son metadatos de auditoría. Se excluyen del modelo. El instante de cruce de referencia en el reloj de la película es `start + T` cuando existe. Los archivos `luz/*.npz` permiten verificar la trayectoria simulada y el color por zona con iluminación fija. Se reconstruyen independientemente de las predicciones y son exclusivos de evaluación.
* Se preservan los perfiles estimados por los lectores históricos. Restringir las ventanas de entrada no implica que el seguimiento anatómico previo sea causal desde el primer cuadro. Un análisis estrictamente en línea requiere volver a extraer el perfil sobre cada prefijo.

## Auditoría y reproducción

En una copia del repositorio con el entorno de simulación de 168, modelos, biblioteca de piel y manifiestos históricos, ejecutar `bash repetir.sh` desde esta carpeta. El guion usa el Python de investigación local o la ruta absoluta de la variable P. Las etapas se pueden solapar durante la primera generación. El código se detiene si las huellas de los resultados ya guardados no coinciden. Para una regeneración desde cero usar una copia sin el directorio temporal de este banco.

`auditar.py --diseno` comprueba las 240 semillas frente a 9.210 históricas del estudio, incluyendo las series 174 y 180, el contraste pareado de 48 manos y la réplica independiente 148R. Una vez generados los tres grupos, `auditar.py` contrasta claves y huellas SHA-256 de películas, valores CRF de las cabeceras x264, prefijos protegidos y alineación entre perfiles, sensores y referencias. El [informe de integridad](Integridad.json) no contiene puntuaciones de los métodos. Una mano nueva del simulador sigue compartiendo familia óptica y mecanismos de generación con el desarrollo. Sin material clínico ni consulta de la reserva 2.1.5.

## Momento de la primera diferencia

El [control de prefijos](Prefijos.json) usa las 384 parejas del reto lento y compara tres momentos. Primero cambia un píxel del video decodificado. Después se comprueba cuándo se distinguen las 13 medidas centrales y cuándo se distinguen los 66 canales ópticos de entrada. Para cada ventana se usa el momento en que ya terminó de observarse, desde 0,625 a 9,875 s tras la retirada estimada. El análisis de sensores exige perfiles presentes en ambos videos y coincidencia del origen temporal. Se cuenta cualquier diferencia numérica, sin suponer que sea informativa ni suficiente para identificar el T90. El campo `differentBeforePixels` sirve para detectar diferencias prematuras de procesamiento. Las primeras diferencias fotograma a fotograma de las cuatro intervenciones por mano están en `estres/intervencion.json`, dentro del campo `details`.

### Densidad y tiempo disponible

El [diagnóstico de densidad](Densidad.json) toma las parejas con seguimiento alineado y pregunta qué señales llegaron a distinguirse al T90, a los 250 ms y a los 500 ms posteriores. Cada comparación acumula toda la información anterior a ese tiempo. Para RGB se compara la diferencia absoluta máxima en canales y posiciones sobre las ventanas posteriores a la retirada, excluyendo el fotograma de reposo. `rgb13` y `rgb127` exigen cualquier diferencia numérica. Las variantes `tenth` y `one` exigen superar 0,1 y 1 unidad RGB, respectivamente. Estos dos umbrales solo describen magnitudes, sin afectar al lector.

La partición de casos distingue entre archivos indistinguibles hasta ese instante, un primer cambio sin otra ventana cerrada desde entonces y una ventana cerrada con o sin cambio en el tejido. La comparación con `features66` incluye calidad, densidad respecto al reposo y referencias externas. Los 66 canales pueden por ello cambiar pese a que las 127 medidas RGB del tejido sean idénticas. Una diferencia puede deberse a movimiento o al códec. Contarla no demuestra que permita recuperar la fecha.

### Comprobación de la extracción de 125 ms

La [auditoría de adelantos](adelantos.py) se ejecuta después de obtener `build/ciclos186/ventanas/191.npz`. Desde esta carpeta, ejecutar `"$P" -B pruebas_adelantos.py` y después `"$P" -B adelantos.py` con el entorno descrito arriba. El análisis compara la duración hasta la primera diferencia en descriptores de 66 canales con la primera diferencia de cualquier píxel de video decodificado. Se mantienen las mismas 38 observaciones históricas y se intercalan 37 mediciones nuevas. El paso se reduce a 125 ms y la duración de cada ventana se mantiene. Las ventanas se solapan y sus resultados están correlacionados.

Para cada una de 96 manos se cruzan los tres cambios programados, perfusión frente a detención, iluminación y movimiento. Cada eje tiene cuatro parejas por mano. Se excluyen del contraste temporal únicamente los pares que no comparten un inicio estimado o carecen de seguimiento. El extremo derecho de cada ventana está excluido. Si el primer fotograma distinto se sitúa justo en el cierre, esa ventana todavía no lo incluye. Un descriptor distinto en ese cierre o antes de él se señala como posible uso de información futura. Los resultados se presentan para cualquier diferencia numérica y también para diferencias absolutas superiores a 0,0001 y a 0,01 en el máximo de los canales. Los cortes solo evalúan sensibilidad a la magnitud y no se usan para aceptar cifras.

Contar una pareja como distinguible no implica haber identificado el relleno ni la hora del cruce. La verificación cubre estas intervenciones y los perfiles numéricos de color. No prueba causalidad de la cadena completa. La localización del pulpejo y las decisiones de seguimiento se obtienen retrospectivamente.

En el resumen temporal, `observed125` y `observed250` cuentan las parejas cuyos descriptores ya difieren con cada paso. `postPixel125` y `postPixel250` ignoran cualquier cierre que preceda o coincida con el primer píxel distinto y buscan la primera ventana restante con diferencia. Es una auditoría de disponibilidad. Una diferencia en geometría incorporada por el registro retrospectivo puede persistir también tras la primera diferencia de píxel. El reloj óptico por sí solo no permite atribuirle una causa.

### Resultados de disponibilidad temporal

En el [piloto de registro](../ventanas/README.md) se inspeccionaron tres manos del examen, 9500001 a 9500003, antes de puntuar a los lectores. Un anclaje posterior produjo una diferencia prematura en una de doce parejas de perfusión. El análisis definitivo usa el anclaje precedente para todas las ventanas intermedias y mantiene las tres manos en el banco. Ninguna de las 38 ventanas heredadas cambió.

De las 384 parejas de perfusión se pudieron alinear 382. Al T90, 24 continuaban con píxeles idénticos, en 39 aún faltaba cerrar una ventana de la serie de 250 ms tras la primera diferencia y en dos las medidas RGB del tejido seguían siendo iguales. Las otras 317 se distinguían con 13 zonas RGB tanto como con 127. Al considerar los 66 canales, incluido el color de las referencias, se distinguió una pareja adicional.

| Parejas ya distintas | Al T90 | 250 ms después | 500 ms después |
|---|---:|---:|---:|
| Píxeles del video completo | 358 | 375 | 377 |
| 66 canales cada 250 ms | 318 | 368 | 377 |
| 66 canales cada 125 ms | 324 | 372 | 377 |

La serie de 125 ms adelantó la primera diferencia exactamente un paso en 178 de las 382 parejas. En seis de ellas esto permitió observarla antes o al llegar al T90 cuando el paso de 250 ms no alcanzaba a hacerlo. Al exigir una diferencia superior a 0,01, se pasó de 314 a 322 parejas distinguibles en ese momento.

La [auditoría de adelantos](Adelantos.json) encontró cero diferencias prematuras de perfusión entre 382 parejas y cero de movimiento de cámara entre 380. **Con el cambio de iluminación hubo 186 adelantos en 382 parejas**, tanto con el paso original como con el paso más breve. De ellos, 162 superaban un fotograma. La posibilidad de incorporar información posterior ya existía en el registro original. Estos resultados obligan a interpretar la señal como retrospectiva.

## Integridad de la serie 191

Las 1.920 películas tuvieron huellas SHA-256 distintas entre sí y respecto de las 69.860 huellas históricas verificadas. También se comprobaron las 69.869 claves de tomas históricas. Hubo 1.904 perfiles disponibles y 16 pérdidas de seguimiento. Se mantuvieron todas las filas en el examen.

| Grupo | Videos | Con perfil | Pérdidas |
|---|---:|---:|---:|
| Principal | 960 | 950 | 10 |
| Deriva | 192 | 190 | 2 |
| Reto lento | 768 | 764 | 4 |
| Total | 1.920 | 1.904 | 16 |
