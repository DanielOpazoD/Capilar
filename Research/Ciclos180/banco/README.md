# Examen 185 · 240 manos sintéticas nuevas

El diseño conserva las tres poblaciones del examen 179 para comparar métodos con la misma mezcla de casos. Cambian las manos, las películas y las claves. Dentro del directorio privado del 185 se conserva el alias técnico `173` para que las funciones históricas reconozcan la estructura de diez tomas. Los archivos nuevos se escriben en `build/ciclos180/banco`. Los manifiestos de 168 y 174 se consultan para verificar la separación.

| Grupo | Semillas | Manos | Recuperaciones | Controles |
|---|---|---:|---:|---:|
| Principal | 8700001–8700048 y 8700101–8700148 | 96 | 384 | 576 |
| Deriva de color | 8800001–8800048 | 48 | 96 | 96 |
| Reto de 6 a menos de 8 s | 8900001–8900096 | 96 | 384 | 384 |
| Total | | 240 | 864 | 1.056 |

La unidad de comparación es la mano completa. Una misma mano aparece varias veces con iluminaciones, movimientos, recuperaciones y detenciones vinculadas. La distribución del reto lento cubre 24 subdivisiones por cámara y nivel de aumento del contraste. Los controles se mantienen aunque su video resulte idéntico al de la recuperación asociada. La ausencia de perfil se conserva en los denominadores.

## Entradas y evaluación

* `173/x.npy`, `deriva/x.npy` y `estres/x.npy` contienen los perfiles observados con las 38 ventanas y las 244 variables de campo168. Se guardan antes del enmascaramiento del lector. Para reproducir el enmascaramiento del 172 hay que poner a cero los canales 0 a 171 sobre una copia. El 178 conserva únicamente los 66 canales desde el índice 178. Los archivos `raw/{key}.npz` contienen además la matriz observada de 39 tiempos, 150 posiciones y 4 canales, o un vector vacío si no se obtuvo seguimiento.
* En cada `Lecturas.json` el campo `idx` da el índice en la matriz del grupo. Vale null si el seguimiento no produjo perfil. `onset` es la retirada estimada. `prior166` y `event` conservan las predicciones de los lectores sellados 166 y 172. La función de puntuación se omite durante la preparación.
* Los campos `T`, `start`, las semillas, las claves y los identificadores de escena son metadatos de auditoría. Se excluyen del modelo. El instante de cruce de referencia en el reloj de la película es `start + T` cuando existe. Los archivos `luz/*.npz` permiten verificar la trayectoria simulada y el color por zona con iluminación fija. Se reconstruyen independientemente de las predicciones y son exclusivos de evaluación.
* Se preservan los perfiles estimados por los lectores históricos. Restringir las ventanas de entrada no implica que el seguimiento anatómico previo sea causal desde el primer cuadro. Un análisis estrictamente en línea requiere volver a extraer el perfil sobre cada prefijo.

## Auditoría y reproducción

En una copia del repositorio con el entorno de simulación de 168, modelos, biblioteca de piel y manifiestos históricos, ejecutar `bash repetir.sh` desde esta carpeta. El guion usa el Python de investigación local o la ruta absoluta de la variable P. Las etapas se pueden solapar durante la primera generación. El código se detiene si las huellas de los resultados ya guardados no coinciden. Para una regeneración desde cero usar una copia sin el directorio temporal de este banco.

`auditar.py --diseno` comprueba las 240 semillas frente a 8.922 históricas del estudio, incluyendo la serie 174 y la réplica independiente 148R. Una vez generados los tres grupos, `auditar.py` contrasta claves y huellas SHA-256 de películas, valores CRF de las cabeceras x264, prefijos protegidos y alineación entre perfiles, sensores y referencias. El [informe de integridad](Integridad.json) no contiene puntuaciones de los métodos. Una mano nueva del simulador sigue compartiendo familia óptica y mecanismos de generación con el desarrollo. Sin material clínico ni consulta de la reserva 2.1.5.

## Momento de la primera diferencia

El [control de prefijos](Prefijos.json) usa las 384 parejas del reto lento y compara tres momentos. Primero cambia un píxel del video decodificado. Después se comprueba cuándo se distinguen las 13 medidas centrales y cuándo se distinguen los 66 canales ópticos de entrada. Para cada ventana se usa el momento en que ya terminó de observarse, desde 0,625 a 9,875 s tras la retirada estimada. El análisis de sensores exige perfiles presentes en ambos videos y coincidencia del origen temporal. Se cuenta cualquier diferencia numérica, sin suponer que sea informativa ni suficiente para identificar el T90. El campo `differentBeforePixels` sirve para detectar diferencias prematuras de procesamiento. Las primeras diferencias fotograma a fotograma de las cuatro intervenciones por mano están en `estres/intervencion.json`, dentro del campo `details`.

### Densidad y tiempo disponible

El [diagnóstico de densidad](Densidad.json) toma las parejas con seguimiento alineado y pregunta qué señales llegaron a distinguirse al T90, a los 250 ms y a los 500 ms posteriores. Cada comparación acumula toda la información anterior a ese tiempo. Para RGB se compara la diferencia absoluta máxima en canales y posiciones sobre las ventanas posteriores a la retirada, excluyendo el fotograma de reposo. `rgb13` y `rgb127` exigen cualquier diferencia numérica. Las variantes `tenth` y `one` exigen superar 0,1 y 1 unidad RGB, respectivamente. Estos dos umbrales solo describen magnitudes, sin afectar al lector.

La partición de casos distingue entre archivos indistinguibles hasta ese instante, un primer cambio sin otra ventana cerrada desde entonces y una ventana cerrada con o sin cambio en el tejido. La comparación con `features66` incluye calidad, densidad respecto al reposo y referencias externas. Los 66 canales pueden por ello cambiar pese a que las 127 medidas RGB del tejido sean idénticas. Una diferencia puede deberse a movimiento o al códec. Contarla no demuestra que permita recuperar la fecha.

### Cuándo aparece la información en las parejas lentas

Se pudieron alinear las 384 parejas de las 96 manos. Al T90 simulado había 25 parejas con píxeles idénticos hasta ese momento. Otras 46 ya tenían algún píxel diferente, pero aún no se había cerrado una ventana desde esa primera diferencia. Entre las 313 restantes, 311 ya se distinguían al observar las primeras 13 posiciones RGB del pulpejo. En ese instante, ampliar de 13 a 127 posiciones no distinguió ninguna pareja adicional. Un cuarto de segundo después distinguió tres más y medio segundo después la diferencia entre las dos densidades volvió a cero.

| Parejas con alguna diferencia ya observable | Al T90 | 0,25 s después | 0,50 s después |
|---|---:|---:|---:|
| Píxeles del video completo | 359 | 376 | 380 |
| Píxel distinto seguido de al menos un cierre de ventana | 313 | 373 | 379 |
| RGB del pulpejo, 13 posiciones | 311 | 369 | 379 |
| RGB del pulpejo, 127 posiciones | 311 | 372 | 379 |
| Perfil de 66 canales con las referencias | 312 | 372 | 379 |

Como prueba de disponibilidad temporal, el programa interpola solo los **horarios de cierre** de la rejilla. Mantiene fija la primera y la última ventana y cuenta las parejas en que al menos un cierre ya habría sucedido después del primer píxel distinto y antes o al llegar al T90. Con el paso original de 250 ms son 313 parejas. Al intercalar cierres cada 125, 62,5 o 31,25 ms, las cantidades hipotéticas ascienden a 336, 347 y 352, respectivamente. Los campos `grid_2`, `grid_4` y `grid_8` guardan estas tres cantidades. El último paso es ligeramente inferior a la separación de cuadros de un video de 30 fps. El cálculo no crea fotogramas, no extrae características nuevas y no cuantifica cuántas fechas podrían acertarse. Permite orientar un experimento posterior con ventanas móviles y medición directa de los errores.

## Integridad de la serie 185

Las 1.920 películas tuvieron huellas SHA-256 distintas entre sí y respecto de las 67.749 huellas históricas verificadas. Se obtuvieron 1.904 perfiles ópticos. Hubo 16 pérdidas de seguimiento en el grupo principal. Se conservaron las 16 filas originales para que la puntuación tenga en cuenta todas las tomas.
