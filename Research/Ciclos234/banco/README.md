# Examen 239 · 240 manos simuladas

La prueba repite el diseño del examen 233 con nuevas semillas. Cada mano aporta varias versiones emparejadas con la misma anatomía, cámara y compresión. La unidad independiente es la mano. Este directorio prepara y audita las entradas sin puntuar el lector candidato.

| Grupo | Semillas | Manos | Recuperaciones | Controles |
|---|---|---:|---:|---:|
| Principal | 14100001–14100048 y 14100101–14100148 | 96 | 384 | 576 |
| Deriva de color | 14200001–14200048 | 48 | 96 | 96 |
| Reto de 6 a menos de 8 s | 14300001–14300096 | 96 | 384 | 384 |
| Total | | 240 | 864 | 1.056 |

El identificador técnico `173` corresponde al grupo principal. El reto lento cruza cuatro condiciones sobre la misma escena con una recuperación y una detención cada una. Utiliza 24 subdivisiones de duración para cada combinación de cámara y nivel de contraste. La cobertura debe incluir todas las recuperaciones, incluso las que carecen de perfil por pérdida de seguimiento.

## Separación

El comando `auditar.py --diseno` valida las semillas frente al historial y las huellas de los manifiestos anteriores. El historial incluye los tres grupos del examen 233 y los 576 archivos de su extensión temporal. Para estos últimos el programa coteja las semillas, las claves y las huellas del registro publicado con los manifiestos del simulador y los MP4 conservados. Los resultados del lector se excluyen de las comprobaciones. El registro histórico reúne 11.650 semillas, 87.837 claves y 88.499 huellas de archivo. Se exige que las tres colecciones sean disjuntas del examen nuevo.

## Reproducir

Desde esta carpeta se requiere la copia local con los bancos anteriores, los comparadores congelados y el entorno de Python 3.12 de Capilar. Conservar activas las aserciones de Python. Usar `nice -n 10 bash repetir.sh` en una copia con espacio libre para los nuevos videos. Los MP4 y las matrices quedan en `build/ciclos234`, fuera del repositorio.

La matriz de cada grupo `previo*.npz` conserva las 24 entradas del lector anterior. El campo `idx` enlaza cada elemento de `Lecturas.json` con la posición correspondiente en las matrices. Si se perdió el seguimiento, `idx` es nulo y la fila sigue en el manifiesto. El instante de referencia `start + T`, las semillas, los parámetros del simulador y las etiquetas de recuperación se excluyen de la inferencia. Se reconstruyen por separado las curvas de color con iluminación fija para comprobar la referencia de las 13 zonas. Las métricas de candidatos se generan fuera de esta carpeta.

## Controles de entrada

El verificador de `previo*.npz` comprueba la integridad del contenedor y de cada matriz, la ausencia de valores no finitos y la normalización de cada distribución de 39 alternativas de los motores históricos. Después reconstruye los 192 descriptores del atlas a partir de los archivos crudos. Utiliza lotes de 17 en esta comprobación, frente a 48 en el generador. Exige igualdad exacta fila por fila y guarda la huella de las observaciones de 38 ventanas y 92 canales en orden de lectura. Las claves y las etiquetas quedan fuera de esa huella.

## Qué cambia al terminar realmente el video

Esta prueba de registro queda separada de la selección del modelo. Usa MP4 simulados. FFmpeg conserva los fotogramas comprimidos, escribe de nuevo cada prefijo en un archivo temporal y el programa vuelve a abrirlo desde cero. Antes de procesarlo se exige igualdad exacta de los tiempos y de todos los píxeles en las dos resoluciones del lector, 144 × 256 y 48 × 80. El experimento reproduce el efecto de terminar el archivo. Una cámara que cierre la captura en directo puede codificar de otra forma los últimos fotogramas.

Se selecciona cada cuarta mano del reto lento y se rota la condición en el orden original. Son 24 manos, seis por condición y seis por combinación de cámara y contraste. Cada mano aporta un par con recuperación y detención. El cortador usa el instante de retirada más el T90 conocido de la recuperación para ambos miembros del par. Se conserva hasta el último fotograma disponible en ese instante o 0,25, 0,5 o 1 s después. A 30 fps el corte puede quedar menos de 33,4 ms antes del instante solicitado. Hay 192 recortes de 48 videos en total.

Se comprueba si la segmentación original de 80 acepta cada recorte. Requiere 9,9 s desde la retirada estimada. Se contrastan además dos formas de procesar un archivo corto.

* `acortado80` mantiene la detección y el seguimiento de 80, acorta el calendario a ventanas completas y vuelve a registrar desde cero. No rellena las ventanas futuras.
* `progresivo219` utiliza el detector y el registro progresivo 219 sin cambios. El rastreador repite la última muestra para mantener el tamaño de entrada y descarta las ventanas sin observar.

En los dos casos se recalculan el video completo y el recorte en CPU para evitar mezclar el efecto del truncamiento con las diferencias numéricas del acelerador. El campo `cpuFullVersusArchive80` compara por separado la lectura completa de 80 acortado con el archivo de la generación original. Se informa cualquier cambio sin atribuirlo automáticamente al truncamiento.

`cutVersusFull` contrasta el recorte con su video completo, con 48 comparaciones por plazo. `recoveryVersusStop` compara los dos miembros de cada par con el mismo corte, con 24 comparaciones por plazo. Solo los registros con idéntico origen temporal y datos disponibles en ambos lados entran en la comparación de color. `equalCommon` exige igualdad exacta de RGB y calidad en los 150 puntos durante el reposo y las ventanas compartidas. `skinChanged` compara solo RGB de los 127 puntos del pulpejo después de retirar el dedo. `restChanged` incluye los puntos de referencia en reposo. Las unidades RGB van de 0 a 255.

Para describir persistencia se toma en cada ventana la mediana espacial de verde menos rojo sobre los 127 puntos. Se comparan ambas medianas del par. `sustainedOverPointOne` y `sustainedOverOne` cuentan pares con diferencias del mismo signo que superan 0,1 y 1 unidades, respectivamente, durante dos ventanas consecutivas en cualquier momento previo al corte. Son contrastes exploratorios. El lector en uso solo recibiría un lado del par. Las diferencias entre pares no equivalen a aciertos de clasificación ni demuestran que se pueda inferir un T90.

Con FFmpeg en el PATH, ejecutar `nice -n 10 bash cortes.sh --piloto` para cotejar dos ejecuciones sobre el mismo par de desarrollo del banco 149. Ejecutar `nice -n 10 bash cortes.sh` después de generar el reto para repetir los recortes. Las comprobaciones unitarias se ejecutan en ambos comandos. El detalle local queda en `build/ciclos234/banco/cortes` y el resumen en `Cortes.json`.

## Resultado del 239

Los tres grupos conservaron sus 1.920 filas. El grupo principal produjo 936 perfiles de 960, la deriva 192 de 192 y el reto lento 762 de 768. Son 1.890 perfiles de entrada y 30 pérdidas de seguimiento. Tener perfil es un requisito previo para medir. Estos datos no describen la cobertura de una política de T90.

### Cuándo aparece información nueva

El reto lento completo reúne 384 pares de recuperación frente a detención en 96 manos. Se pudieron comparar las observaciones del tejido en 381 pares. En este análisis se toman las ventanas cerradas del registro retrospectivo y se distinguen tres causas que todavía impiden observar una diferencia.

| Plazo desde el T90 programado | Píxeles aún idénticos | Cambio de píxeles a la espera del cierre de ventana | Ventana cerrada sin cambio en los puntos de tejido | Pares ya distintos en RGB |
|---|---:|---:|---:|---:|
| 0 s | 35 | 55 | 1 | 290 |
| 0,25 s | 11 | 13 | 1 | 356 |
| 0,5 s | 5 | 2 | 0 | 374 |

En los tres plazos, los 13 puntos iniciales y la ampliación a 127 distinguieron el mismo número de pares. Esto se refiere al primer cambio detectable. La utilidad de puntos adicionales para estimar la magnitud y la dirección del cambio permanece abierta.

### Recortes físicos de los 24 pares

El registro progresivo 219 obtuvo datos en los 192 recortes. Las ventanas compartidas con el video completo fueron idénticas en los 192 casos en CPU. El registro 80 acortado coincidió con el completo en los 184 recortes comparables. Perdió el mismo par en todos los plazos. El calendario original de 80 consideró los 192 videos demasiado cortos. Las dos ejecuciones completas de los recortes reprodujeron las mismas comparaciones por mano.

| Tiempo adicional | Pares idénticos en 219 | Con cambio RGB en el pulpejo | Con diferencia sostenida superior a 0,1 | Superior a 1 |
|---|---:|---:|---:|---:|
| 0 s | 11 | 13 | 7 | 3 |
| 0,25 s | 1 | 23 | 11 | 3 |
| 0,5 s | 1 | 23 | 16 | 4 |
| 1 s | 0 | 24 | 21 | 9 |

A los 0,25 s ya había diferencias en 23 de 24 pares, pero solo 11 mostraban un contraste sostenido superior a 0,1. A 1 s había 21 con ese contraste. Este contraste se calcula con dos secuencias emparejadas que no existen juntas en la práctica. La prueba mide la información que se va haciendo visible en una muestra de simulación. Se desconoce cuántas decisiones correctas permitiría tomar sobre una secuencia aislada.

### Dos límites del resultado

* El registro de 80 calculado en CPU frente a las observaciones archivadas en el Mac mostró diferencias de RGB en los 46 videos completos comparables. El máximo local fue de 3 unidades y el instante de inicio coincidió en todos. La comparación usa dos rutas de ejecución, por lo que no permite atribuir toda la diferencia al procesador.
* Los recortes anteriores terminan entre 6 y 9 s después de la retirada. En la prueba separada de iluminación, el registro retrospectivo mostró diferencias entre los 127 puntos de tejido antes del primer fotograma distinto en 142 de 280 pares con al menos una ventana ya cerrada. No hubo anticipaciones equivalentes en los 381 pares de perfusión. Para afirmar que la observación progresa sin depender del futuro habría que repetir cortes durante el reposo, la retirada y los cambios tempranos de luz y movimiento.

Los datos proceden de `Previos.json`, `Prefijos.json`, `Densidad.json`, `Cortes.json` y `Adelantos.json`. Toda la prueba se limita a videos simulados y al registro de las observaciones. Se mantuvo separada del aprendizaje y de la selección del lector.
