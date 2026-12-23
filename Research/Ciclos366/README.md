# Capilar 366–370 · Dónde se atenúa el contraste del pulpejo

[Abrir el laboratorio](Capilar370.html) · [Reproducir las pruebas](Reproducir.md) · [Protocolo inicial](Plan.md) · [Decisión previa](Decision.md) · [Revisión independiente](Revision370.md)

**La mayor reducción mediana se observó entre la señal normalizada y el déficit que predijo la red anterior.** Entrenar con dos desenlaces de la misma mano recuperó parte de esa separación. El error absoluto de color de cada video también importa. Una curva puede separarse de su pareja y situar ambas al lado equivocado del 90 %.

## Resultados del lector

Se mantuvo el T90 desde el comienzo de la retirada del operador. En investigación se cuenta una cifra como acertada si el evento ya ocurrió, el error es menor de 0,5 s y se clasifica correctamente si duró menos de 8 s o al menos 8 s. Para ≥8 s interesa una respuesta de categoría. El análisis es retrospectivo y los perfiles terminan en 9,75 s. Todas las comprobaciones de duración aquí se refieren al **T90 simulado**.

### Primera prueba de 370

Cuarenta manos nuevas, 640 intentos, 320 recuperaciones y 320 controles. Las 256 recuperaciones lentas incluyen 164 de 6 a menos de 8 s y 92 de 8 s o más. El error absoluto medio se calcula donde existe tiempo interno tras el cruce. El denominador de cobertura incluye también las abstenciones.

| Lector | Cifras lentas | Aciertos lentos | Error medio en lentos | Error de 6 a <8 s | Reconoce ≥8 s | FP en controles |
|---|---:|---:|---:|---:|---:|---:|
| 334R | 29/256 | 2 | 2,53 s | 1,99 s | 0/92 | 12/320 |
| 352 | 29/256 | 8 | 1,46 s | 0,94 s | 0/92 | 12/320 |
| 364 | 37/256 | 17 | 0,91 s | 0,55 s | 1/92 | 8/320 |
| 364 estricta | 33/256 | 13 | 0,99 s | 0,60 s | 1/92 | 8/320 |
| **370** | **36/256** | **16** | **0,70 s** | **0,45 s** | **3/92** | **7/320** |

- En las 34 cifras lentas comunes a 364 y 370, el error bajó de 0,97 a 0,72 s. En las 36 cifras lentas de 370, nueve tuvieron errores de al menos un segundo. Los 16 aciertos procedieron de diez manos.
- Frente a 364, 370 ganó cinco aciertos puntuales y perdió seis. La cobertura puntual bajó del 14,5 % al 14,1 %. Al incluir las categorías, las respuestas lentas pasaron de 38 a 39 y los aciertos útiles de 18 a 19. Los nueve prolongados clasificados como más cortos ya se confundían con 334R. Todas las falsas alarmas de 370 fueron detenciones bajo luz descendente.
- El intervalo central del 95 % de las diferencias frente a 364, remuestreando manos 10.000 veces, abarca −6 a +4 aciertos, −4 a +2 cifras y −0,68 a +0,09 s de error medio. El cambio observado favorece la precisión, con incertidumbre considerable. Frente a 334R los intervalos son de +5 a +23 aciertos, +2 a +14 cifras y −2,53 a −1,19 s de error.
- Con cinéticas históricas y Hill se pasó de 14 a 12 aciertos lentos. Con dos exponentes, movimiento y luz más difíciles se pasó de 3 a 4 y el error bajó de 1,66 a 0,90 s. Los grupos son pequeños y cambian varias condiciones.
- En **100 recuperaciones y 100 detenciones bajo luz descendente**, el error de 364 a 370 bajó de 1,12 a 0,78 s. Las alarmas pasaron de 17 a 6, las cifras de 24 a 17 y los aciertos de 7 a 5. Se reconoció 1 de 50 prolongados y se añadió un error de clasificación. En la mano 28604006 la recuperación de 7,37 s se informó como «≥8 s». La retirada se detectó un cuadro antes y ambos modelos coincidieron alrededor de 8,29 s. Este caso incumple el criterio de seguridad de 370 aunque no se hayan añadido falsas alarmas en controles ni anticipaciones. Se puede abrir desde «Comparar curvas».

La comprobación por identidad contabiliza las aceptaciones en controles y las anticipaciones como falsos positivos. Una clasificación ≥8 s errónea es además un falso positivo para esa categoría. Se informa separada de los otros dos errores para evitar que se pierda en el total. [Datos por archivo](Evaluacion370.csv) · [Alertas](Alarmas370.csv) · [Resultados](Resultados370.json)

### Confirmación independiente de 370R

Tras observar el error de 7,37 s se fijó una revisión adicional. 370R exige mayor respaldo para las nuevas lecturas ≥8 s, reduce las correcciones al alza de cifras de 364 desde 5,5 s y conserva ciertas lecturas de 364 con apoyo de las redes. Conserva los pesos. Los resultados anteriores se consideran de desarrollo para esta revisión. La comparación siguiente usa otras 120 manos, 20 en la prueba principal y 100 en estrés.

**Prueba principal de 320 intentos** con 160 controles y 160 recuperaciones. Las 128 lentas incluyen 72 de 6 a menos de 8 s y 56 de al menos 8 s.

| Lector | Cifras lentas | Aciertos lentos | Error medio en lentos | Error de 6 a <8 s | Reconoce ≥8 s | FP en controles |
|---|---:|---:|---:|---:|---:|---:|
| 334R | 16/128 | 1 | 2,43 s | 1,95 s | 0/56 | 8/160 |
| 352 | 16/128 | 2 | 1,54 s | 1,34 s | 0/56 | 8/160 |
| 364 | 17/128 | 3 | 1,26 s | 1,12 s | 0/56 | 6/160 |
| 370 | 16/128 | 7 | 0,72 s | 0,42 s | 0/56 | 4/160 |
| **370R** | **16/128** | **7** | **0,73 s** | **0,40 s** | **0/56** | **4/160** |

- En 6 a menos de 8 s, 364 y 370R informaron 12/72 cifras cada uno. En los prolongados, 370R informó cuatro cifras demasiado cortas y se abstuvo en 52. El resultado global en lentos fue una cifra menos que con 364, del 13,3 % al 12,5 %. La proporción con acierto puntual pasó de 3/128 a 7/128. En las 14 cifras comunes a ambos el error medio bajó de 1,26 a 0,76 s.
- Los siete aciertos de 370R se concentraron en cuatro manos. En la primera serie se pasó de dos a seis aciertos frente a 364 y en la segunda hubo uno con cada lector. El intervalo central del 95 % por remuestreo de manos frente a 364 fue de 0 a +8 aciertos, de −5 a +3 cifras y de −1,10 a −0,02 s de error medio. El banco es pequeño y las cuatro iluminaciones de cada trayectoria están correlacionadas.
- **Estrés independiente bajo luz descendente.** En 100 recuperaciones lentas, 364 y 370R entregaron 19 cifras y ocho aciertos cada uno. El error pasó de 0,87 a 0,73 s y las alarmas de 9 a 5 por cada 100 detenciones. 370 obtuvo cinco aciertos y 0,72 s de error. Con los tres lectores se clasificaron ocho de 50 prolongados como cortos y los otros 42 quedaron sin confirmar.
- En estos 520 intentos, 370R no añadió falsas alarmas, anticipaciones ni confusiones respecto a los 8 s frente a 334R, 364 o 370, archivo por archivo. Persistieron nueve falsos positivos en 260 controles, todos detenciones con luz descendente. La primera prueba de 370 y esta confirmación responden a reglas y muestras distintas. No se combinan sus tasas.

[Datos por archivo](Confirmacion370R.csv) · [Alertas](Alarmas370R.csv) · [Resultados](Resultados370R.json)

### Qué impide reconocer los prolongados

Análisis exploratorio posterior al cierre. El lector pide que quede al menos un 10,5 % pendiente a los 8 s y como máximo un 9,5 % pendiente en la media de 9,50 y 9,75 s. El T90 sigue en 10 % pendiente. Esta comprobación solo interviene en las nuevas confirmaciones prolongadas. Los recuentos se limitan a perfiles disponibles. Se usan los tiempos verdaderos en la curva programada y los detectados para la red.

| Curva que satisface ambos márgenes | Prolongados en primera prueba | Prolongados en confirmación | 6 a <8 s en confirmación | Detenciones en confirmación |
|---|---:|---:|---:|---:|
| Color programado | 52/88 | 36/56 | 0/72 | 0/80 |
| Red 355 | 37/88 | 17/56 | 3/72 | 6/80 |
| Individual | 46/88 | 12/56 | 4/72 | 11/80 |
| Pares | 31/88 | 17/56 | 8/72 | 4/80 |
| Acuerdo de ambas con la luz estimada | 27/88 | 10/56 | 2/72 | 3/80 |
| Acuerdo de ambas en los tres escenarios de luz | 6/88 | 0/56 | 0/72 | 0/80 |

De los 56 prolongados, el reloj estimó al menos ocho segundos en 36. Bajo todas las correcciones de luz, 25 parecían todavía pendientes a los 8 s y 20 parecían completados al final. Ninguno cumplió las dos condiciones simultáneamente. Incluso con la curva programada, 20 de 56 quedarían fuera por los márgenes. Usar solo la iluminación central admitiría a esta etapa diez prolongados, dos recuperaciones más cortas y tres detenciones. Aún faltarían los demás controles de seguridad para emitir una lectura. Se puede explorar el desglose en «Rendimiento».

En los 72 casos de 6 a menos de 8 s, el primer motivo de abstención registrado fue cruce sin confirmar en 23, seguimiento o señal en 15, avance incierto en siete, duración incierta en siete, pérdida de detalle en seis y posible detención en dos. Estos 60 motivos dependen del orden de comprobación y pueden coexistir. **Reducir la incertidumbre de color y preservar la dependencia temporal de la luz son las dos prioridades.**

## Cómo localizamos la pérdida

**366.** Se regeneraron 342 parejas de desarrollo con huellas coincidentes antes del codificador. En una trayectoria la recuperación llega al T90 y en la otra se interrumpe. Se compararon las mismas posiciones y las mismas ventanas antes y después del MP4. Después se introdujeron la retirada detectada, el seguimiento independiente y las distintas transformaciones del color. [Mediciones por pareja](Etapas367.csv).

| Etapa | 192 pares factoriales | 150 pares con descenso de luz |
|---|---:|---:|
| Déficit programado | 4,03 | 4,37 |
| RGB antes del codificador | 4,17 | 4,64 |
| MP4 con posiciones fijas | 3,61 | 4,26 |
| Tiempo detectado | 3,62 | 4,20 |
| Seguimiento independiente | 3,59 | 4,11 |
| Corrección de luz | 3,64 | 4,04 |
| Normalización | 3,68 | 3,77 |
| Red anterior 355 | 0,82 | 0,90 |

Son medianas de la diferencia de déficit final en puntos porcentuales. La escala óptica intermedia es aproximada. Fijar las posiciones permite controlar el efecto de seguir dos trayectorias distintas, pero no aporta las coordenadas anatómicas perfectas. Los cambios entre filas tampoco identifican por sí solos la causa física de cada error. Por ejemplo, en estrés se conservó el orden en 128/150 pares normalizados y 129/150 al terminar la red, pese a disminuir la magnitud. Con CRF 18 el MP4 conservó el orden en 96/96, con CRF 28 en 89/96.

**367.** Se entrenaron tres grupos de tres redes con idéntica arquitectura temporal e inicializaciones comparables. La señal comprende 13 zonas, dos referencias de iluminación, la variación de color en el tiempo, la predicción de 355 y medidas de fiabilidad. Cada red corrige el déficit, estima la evidencia de recuperación y una distribución de tiempo condicionada a que ocurra. Se conservaron 2.160 intentos de entrenamiento de 202 manos tras excluir cuatro archivos duplicados. El entrenamiento usó 680 parejas. Aparte se usaron 1.080 intentos para ajustar reglas y 660 para regresión. El lector analiza cada película por separado.

**368.** Se compararon tres objetivos de aprendizaje, la ocultación del color desde los 7 s y un ajuste físico con 13 amplitudes y escenarios de deriva. El control barajado rompe la correspondencia de las parejas dentro del lote. Cada modelo recibe únicamente las entradas disponibles en un video. La curva de 355 es una salida auxiliar compartida por los lectores anteriores.

### ¿Se recuperó información o solo se amplió la señal?

En la primera prueba principal hubo 128 parejas lentas, 124 con seguimiento en ambas películas, correspondientes a 31 manos. La diferencia programada mediana era de 5,14 puntos. La tabla distingue la diferencia entre curvas, el error medio por video, el orden dentro de la pareja y la capacidad de separar videos individuales entre todas las parejas. El área bajo la curva ROC vale 0,5 si la clasificación por orden es azarosa y 1 si la separación es perfecta en la muestra.

| Método | Diferencia mediana | Error medio por video | Orden correcto | Área ROC |
|---|---:|---:|---:|---:|
| Red 355 | 0,78 | 3,19 | 103/124 | 0,672 |
| Red con pares sin color tardío | 0,02 | 8,50 | 74/124 | 0,542 |
| Pares barajados | 1,86 | 2,70 | 109/124 | 0,761 |
| Entrenamiento individual | 1,06 | 2,53 | 100/124 | 0,739 |
| Pares de la misma mano | 3,19 | 3,79 | 113/124 | 0,712 |
| Mezcla de los dos últimos | 1,75 | 2,68 | 108/124 | 0,728 |

El modelo con pares redujo el error de la diferencia de 3,93 a 2,07 puntos, mientras el error compartido de cada pareja subió de 2,58 a 3,68 puntos. El control barajado tuvo la mejor separación individual en este conjunto. La mezcla redujo el error por video, pero la ventaja de emparejar correctamente las manos no quedó demostrada para la decisión individual. En estrés, la mezcla redujo el error por video de 3,38 a 2,41 puntos. Congelar el color tardío solo conserva parte de las referencias y resúmenes globales. Es una intervención artificial.

**369.** Se combinaron los relojes de los dos entrenamientos principales y se exigieron señales independientes de avance, concordancia espacial y margen de color bajo tres correcciones antes de abrir nuevas lecturas. El modelo individual aporta el 60 % del nivel final usado en el veto y el emparejado el 40 %. La comprobación de ≥8 s usa límites conservadores de ambas redes. El ajuste físico obtuvo respaldo robusto de cruce en 43/248 recuperaciones lentas y en 3/156 detenciones con seguimiento de la prueba principal. Se mantuvo como comparación. Las trayectorias de un par nunca se usan conjuntamente para emitir un resultado.

**370.** Hubo tres pares de videos con archivos idénticos y desenlaces distintos entre los primeros 840 intentos. El lector se abstuvo en los seis. Por ejemplo, en la mano 28601007 la recuperación a los 8,3 s y la detención al 89,5 % produjeron el mismo MP4. Cuando coinciden todos los bytes, ningún lector que reciba solo ese archivo puede distinguir los dos desenlaces.

En la confirmación hubo otros dos pares de archivos idénticos con desenlaces distintos y abstención en los cuatro. Entre las dos rondas se generaron 1.360 intentos nuevos de 260 manos simuladas, con 1.355 huellas distintas. Al sumar los 3.904 intentos históricos se puntuaron 5.264. El primer conjunto de prueba y la confirmación comparten el simulador y los modelos de cámara. La independencia de manos no elimina el sesgo del simulador.

En las 64 parejas de la segunda prueba principal, la separación de la red 355 fue de 0,95 puntos y la de pares de 2,21 frente a los 4,04 programados. El error absoluto por video pasó de 4,15 a 4,96 puntos. La mezcla lo redujo a 3,59 puntos y el modelo individual obtuvo 3,06. El área ROC de pares fue 0,690 y la de pares barajados 0,682. Esta repetición vuelve a mostrar la diferencia entre separar trayectorias y estimar el nivel absoluto.

## Decisión y próxima prueba

**Se mantiene 334R como referencia experimental y 364 como comparador activo.** 370 incumplió la condición de seguridad en estrés. 370R cumplió las condiciones de seguridad de su prueba independiente y redujo el error frente a 364, pero no aumentó las cifras lentas. Tampoco demostró superioridad general sobre 370. Se conservan los nueve modelos y los dos lectores experimentales. La aplicación para iPhone sigue sin cambios.

La próxima comparación debería estimar el cambio entre los 8 s y el final **bajo una misma evolución plausible de la luz**. El método actual puede tomar el peor inicio de una hipótesis y el peor final de otra. Se puede modelar conjuntamente la incertidumbre del nivel y del cambio, usando referencias externas al pulpejo comprimido y aprendiendo qué deriva es compatible con el resto de la imagen. Se debería contrastar con el filtro actual en nuevas manos y con detenciones, sin aceptar la conclusión a partir de este análisis retrospectivo. También conviene separar el problema de adquisición en alta resolución del de interpretación de los últimos puntos.

## Alcance y trazabilidad

- [Sello inicial](Sello370.json) y [sello de la revisión](Sello370R.json). Antes de puntuar se corrigió una colisión de carpetas de caché en macOS cuyos nombres solo se distinguían por mayúsculas. Se regeneraron por separado, se cotejaron claves y huellas y se verificaron las predicciones históricas. Las colisiones de contenido de MP4 descritas arriba son un fenómeno distinto.
- [57 relecturas directas](Paridad370.json) y [24 de confirmación](Paridad370R.json) desde el MP4 coincidieron con la evaluación por lotes en las decisiones, con diferencia numérica máxima inferior a 0,000001 s. Se incluyen siete pruebas del motor y doce de auditoría portátil. El laboratorio se comprobó en Chrome a 390 y 1.250 píxeles de ancho, sin conexiones externas.
- En el MOV real disponible los lectores se abstuvieron. El extractor no localizó la retirada. Además, el filtro heredado para abrir mediciones nuevas requiere de 96 a 384 píxeles por eje y al menos 10 fotogramas por segundo. La mejora en grabaciones HD y en captura directa de iPhone sigue sin demostrarse. No se usó la reserva 2.1.5. Investigación sin validación clínica.
- Se usó la CPU local Apple M5 Max, sin gasto de Google Cloud en esta ronda. Se consultó a Gemini Neon con esfuerzo xhigh y a Claude solicitando Opus 5.6 con esfuerzo máximo. Las revisiones motivaron separar el sesgo compartido, comparar con pares barajados y contrastar con un ajuste físico. Claude devolvió el identificador solicitado y una advertencia de modelo no reconocido. Su versión efectiva queda sin verificar. Las consultas solo compartieron un resumen técnico sin imágenes ni datos personales.
