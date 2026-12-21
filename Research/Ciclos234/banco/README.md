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
