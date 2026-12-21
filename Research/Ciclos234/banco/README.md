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
