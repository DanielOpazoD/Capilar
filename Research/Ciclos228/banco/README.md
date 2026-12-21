# Examen 233 · 240 manos simuladas

La prueba repite el diseño del examen 227 con nuevas semillas. Cada mano aporta varias versiones emparejadas con la misma anatomía, cámara y compresión. La unidad independiente es la mano. Este directorio prepara y audita las entradas sin puntuar el lector candidato.

| Grupo | Semillas | Manos | Recuperaciones | Controles |
|---|---|---:|---:|---:|
| Principal | 13100001–13100048 y 13100101–13100148 | 96 | 384 | 576 |
| Deriva de color | 13200001–13200048 | 48 | 96 | 96 |
| Reto de 6 a menos de 8 s | 13300001–13300096 | 96 | 384 | 384 |
| Total | | 240 | 864 | 1.056 |

El identificador técnico `173` corresponde al grupo principal. El reto lento cruza cuatro condiciones sobre la misma escena con una recuperación y una detención cada una. Utiliza 24 subdivisiones de duración para cada combinación de cámara y nivel de contraste. La cobertura debe incluir todas las recuperaciones, incluso las que carecen de perfil por pérdida de seguimiento.

## Separación

El comando `auditar.py --diseno` valida las semillas frente al historial y las huellas de los manifiestos anteriores. El historial incluye los tres grupos del examen 227 y los 288 archivos de su extensión temporal. Para estos últimos el programa coteja las semillas, las claves y las huellas del registro publicado con los manifiestos del simulador y los MP4 conservados. Los resultados del lector se excluyen de las comprobaciones. En el 233 se comprobaron 1.920 huellas SHA-256 distintas de MP4. No hubo colisiones de mano, clave ni archivo con las 11.346 semillas, 85.341 claves y 86.003 huellas del historial.

## Reproducir

Desde esta carpeta se requiere la copia local con los bancos anteriores, los comparadores congelados y el entorno de Python 3.12 de Capilar. Conservar activas las aserciones de Python. Usar `nice -n 10 bash repetir.sh` en una copia con espacio libre para los nuevos videos. Los MP4 y las matrices quedan en `build/ciclos228`, fuera del repositorio.

La matriz de cada grupo `previo*.npz` conserva las 24 entradas del lector anterior. El campo `idx` enlaza cada elemento de `Lecturas.json` con la posición correspondiente en las matrices. Si se perdió el seguimiento, `idx` es nulo y la fila sigue en el manifiesto. El instante de referencia `start + T`, las semillas, los parámetros del simulador y las etiquetas de recuperación se excluyen de la inferencia. Se reconstruyen por separado las curvas de color con iluminación fija para comprobar la referencia de las 13 zonas. Las métricas de candidatos se generan fuera de esta carpeta.

## Controles de entrada

El verificador de `previo*.npz` comprueba la integridad del contenedor y de cada matriz, la ausencia de valores no finitos y la normalización de cada distribución de 39 alternativas de los motores históricos. Después reconstruye los 192 descriptores del atlas a partir de los archivos crudos. Utiliza lotes de 17 en esta comprobación, frente a 48 en el generador. Exige igualdad exacta fila por fila y guarda la huella de las observaciones de 38 ventanas y 92 canales en orden de lectura. Las claves y las etiquetas quedan fuera de esa huella.

La prueba del verificador con las entradas del examen 227 reprodujo las tres matrices del atlas de forma exacta sobre 1.908 perfiles. Las pruebas de `pruebas233.py` incluyen controles de errores inyectados en canales auxiliares, probabilidades negativas y distribuciones sin normalizar. El proceso se detiene si alguno logra pasar inadvertido.

## Qué información contienen las tomas lentas

Se compararon las películas de recuperación y detención correspondientes a la misma mano y a la misma perturbación. De las 384 parejas, cuatro carecían de al menos un perfil. En las restantes 380 coincidía el origen temporal estimado. La tabla cuenta si ya existía alguna diferencia numérica entre ambas películas hasta cada corte. Una diferencia puede ser minúscula o deberse a la codificación. No demuestra que un lector pueda atribuirla a la perfusión ni fechar el T90.

| Corte | Píxeles idénticos | Cambio sin otra ventana cerrada | Ventana cerrada y tejido idéntico | Diferencia solo en 127 puntos | Diferencia ya en 13 puntos |
|---|---:|---:|---:|---:|---:|
| T90 | 25 | 40 | 1 | 0 | 314 |
| T90 + 0,25 s | 6 | 8 | 1 | 1 | 364 |
| T90 + 0,50 s | 3 | 2 | 0 | 2 | 373 |

Con 13 puntos, 59 de las 66 parejas aún indistinguibles al T90 ya diferían medio segundo después. La muestra densa de 127 puntos añadió dos parejas en ese último instante. La primera ventana termina 0,625 s tras la retirada estimada y la última a los 9,875 s. Cada paso ocupa 0,25 s. [Detalle de prefijos](Prefijos.json) · [Densidad de muestreo](Densidad.json)

En la [comparación de referencias](Referencias.json) se calculó la mediana de verde menos rojo entre puntos de cada región. Se contó una diferencia superior a una unidad sostenida durante dos ventanas consecutivas con el mismo signo. Las regiones se solapan en los recuentos.

| Corte acumulado | Pulpejo, 127 puntos | Halo, 8 puntos | Falange, 15 puntos |
|---|---:|---:|---:|
| T90 | 76 | 56 | 26 |
| T90 + 0,25 s | 98 | 76 | 29 |
| T90 + 0,50 s | 128 | 93 | 32 |
| Hasta el final | 303 | 244 | 114 |

El halo respondió con mayor frecuencia que la falange a la intervención sobre la perfusión simulada. Ambas referencias pueden cambiar aunque se mantenga la misma condición de luz. Estas mediciones describen la sensibilidad del registro y de la imagen. No atribuyen el cambio a un mecanismo físico único.

### Dependencia de fotogramas futuros

En el [control de procesamiento retrospectivo](Adelantos.json), las parejas que solo cambiaban de perfusión conservaron iguales el reposo y los descriptores hasta la primera diferencia de píxel. En el contraste de iluminación, las reconstrucciones del reposo diferían en 226 de 380 parejas alineadas. Entre las 310 con alguna ventana cerrada antes del cambio, los descriptores diferían en 158. Al variar la cámara, el reposo reconstruido difería en las 376 parejas alineadas. No hubo ventanas cerradas previas disponibles para esta última intervención. Para medir qué se sabía en un momento dado habría que volver a extraer los perfiles desde cada corte del video.

## Disponibilidad del perfil

| Banco | Tomas | Con perfil | Recuperaciones sin perfil | Controles sin perfil |
|---|---:|---:|---:|---:|
| Principal | 960 | 959 | 0 | 1 |
| Deriva de color | 192 | 192 | 0 | 0 |
| Reto lento | 768 | 760 | 4 | 4 |
| Total | 1.920 | 1.911 | 4 | 5 |

Los nueve casos sin perfil corresponden a tres manos. Una mano con guante en el grupo principal pierde un control. Dos manos en el reto lento, una con guante y otra sin él, pierden dos recuperaciones y dos controles cada una. Los 1.911 perfiles disponibles incluyen 860 recuperaciones y 1.051 controles. La existencia de perfil no indica que el lector emita una cifra.

Consultar [integridad](Integridad.json), [familias de escenas](Familias.json), [separación](Separacion.json) y [matrices de entrada](Previos.json) para revisar las comprobaciones y las huellas de cada grupo.
