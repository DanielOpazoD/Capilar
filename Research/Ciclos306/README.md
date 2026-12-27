# Capilar 306–310 · Movimiento y recuperación del pulpejo

**Se mantiene 244 como referencia.** El candidato 310 acertó en 12 recuperaciones lentas más, pero empeoró la precisión entre las cifras emitidas. Frente a 244 aparecieron tres falsas alarmas distintas en dos manos simuladas. El código de la aplicación y la versión del iPhone permanecen sin cambios.

[Abrir el panel interactivo](Capilar310.html) · [Criterios previos](Protocolo.md) · [Regla congelada](Decision.md) · [Resultados completos](Resultado311.json) · [Guía para repetir el análisis](Reproducir.md)

## Qué medimos

El objetivo fue estimar el tiempo desde el inicio de la retirada del operador hasta el 90 % de recuperación del cambio de color programado en el pulpejo. El programa estima la retirada a partir de imágenes y toma la decisión retrospectiva tras observar hasta 9,9 s. A partir de 8 s, la salida para el usuario es ≥8 s. El laboratorio conserva la estimación interna para comprobar errores de tiempo y de categoría.

Una cifra válida exige que exista un cruce y que haya ocurrido antes de la decisión. Una cifra en una detención o antes de un cruce real es una falsa alarma. El acierto exige un error absoluto inferior a 0,5 s. La cobertura divide las cifras válidas por todas las recuperaciones, incluidas aquellas donde el lector se abstiene. La precisión de esta tabla divide los aciertos por las cifras válidas. El error medio absoluto se calcula sobre esas mismas cifras. Informamos las falsas alarmas por separado.

Son simulaciones. La coincidencia con el reloj del generador no establece exactitud en personas ni permite inferir gravedad clínica. El archivo histórico incluye campañas utilizadas durante la investigación. Se usa para detectar regresiones. La reserva 2.1.5 y los videos personales quedaron fuera.

## Prueba principal de 6 a menos de 8 segundos

Se generaron dos series de 96 manos distintas cada una. Cada mano aporta recuperación y detención en cuatro escenas emparejadas, con y sin movimiento y con y sin cambio de luz. Hubo 768 recuperaciones, 768 controles y 192 manos. En 384 controles el déficit mínimo programado quedó entre más del 10 % y el 12 %.

| Lector | Cifras válidas | Cobertura | Aciertos <0,5 s | Precisión | Error medio | Falsas alarmas |
|---|---:|---:|---:|---:|---:|---:|
| 244 | 180 | 23,44 % | 158 | 87,78 % | 0,253 s | 0/768 |
| 304 | 194 | 25,26 % | 169 | 87,11 % | 0,258 s | 0/768 |
| 310 | 197 | 25,65 % | 170 | 86,29 % | 0,263 s | 0/768 |

Se obtuvo al menos una cifra en 71 de las 192 manos con 310, frente a 64 con 244. Entre las 176 cifras comunes, todas mantuvieron el tiempo de 244. De las 21 nuevas en 17 manos, 15 acertaron y su error medio fue 0,372 s. Se retiraron cuatro cifras, tres acertadas. La ganancia se explica por la selección de casos. Sigue habiendo 571 recuperaciones sin cifra. En las dos series hubo dos errores de al menos 1 s por lector, en las mismas tomas.

| Grupo | Recuperaciones | Cifras 244 → 310 | Aciertos 244 → 310 | Error medio 244 → 310 |
|---|---:|---:|---:|---:|
| Examen | 384 | 92 → 98 | 78 → 82 | 0,258 → 0,267 s |
| Confirmación | 384 | 88 → 99 | 80 → 88 | 0,248 → 0,259 s |
| Movimiento con o sin cambio de luz | 384 | 85 → 94 | 75 → 82 | 0,257 → 0,265 s |
| Solo movimiento | 192 | 50 → 55 | 42 → 47 | 0,295 → 0,294 s |
| Contraste base | 384 | 32 → 47 | 31 → 42 | 0,192 → 0,251 s |
| 6 a <6,5 s | 192 | 38 → 44 | 29 → 31 | 0,303 → 0,346 s |
| 6,5 a <7 s | 192 | 66 → 69 | 60 → 64 | 0,248 → 0,238 s |
| 7 a <7,5 s | 192 | 43 → 47 | 41 → 44 | 0,216 → 0,223 s |
| 7,5 a <8 s | 192 | 33 → 37 | 28 → 31 | 0,255 → 0,264 s |

Las filas describen cortes que se superponen. Las bandas de duración solo se conocen en la evaluación y no pueden seleccionar el motor en tiempo de uso. El progreso más consistente está en 6,5 a <7 s. El grupo con contraste base explica 11 de los 12 aciertos netos y muestra un coste importante en error.

Los intervalos de 310 contuvieron 90 de 98 referencias en examen y 95 de 99 en confirmación. La anchura mediana conjunta fue 1,16 s. En 62 de las 71 manos medidas quedaron cubiertas todas sus cifras válidas. En 30.000 reponderaciones por mano, el rango central del 95 % del cambio de cobertura fue de +0,96 a +3,72 puntos porcentuales. Para la precisión fue de −3,99 a +0,69 puntos y para el error medio de −0,004 a +0,026 s. El sentido de la diferencia en error sigue siendo incierto. Ambos exámenes incumplen el criterio previo de mantener la precisión y el error observados.

## Tres nuevas falsas alarmas frente a 244

**Una mano con movimiento en la prueba de frontera.** En otras 96 manos entre 7,5 y menos de 8,5 s, los tres lectores dieron 51 cifras válidas y 46 aciertos en 384 recuperaciones. En 384 controles hubo cero falsas alarmas en 244 y una en cada candidato, en la misma toma. En 10 de 192 recuperaciones reales de al menos 8 s, cada lector emitió una cifra menor de 8 s. Fue un problema compartido que siguió sin resolverse.

| Mano 26306031 | 310 quieto | 310 en movimiento | Puntuación quieto → movimiento |
|---|---:|---:|---:|
| Recuperación de 8,17 s | Sin cifra | 6,60 s | 0,740 → 0,987 |
| Detención al 89,16 % como máximo | Sin cifra | 6,62 s | 0,280 → 0,971 |

En la detención, el inicio estimado coincidió con el del simulador. El límite de déficit calculado por las redes fue 3,83 % aunque debía quedar al menos 10,84 %. Las fechas de las dos reconstrucciones diferían solo 0,025 s en promedio por red. En el gemelo con cruce, el error de 1,57 s ya existía en 244. Es un ejemplo de un cambio de cámara que hace parecer equivalentes dos desenlaces incompatibles. [Intervenciones en la mano de frontera](Frontera311.json).

**Dos tomas de la misma mano en el archivo.** En 17100118, la recuperación alcanzaba como máximo el 88,81 %. El lector dio 6,85 s en la variante suave y 6,86 s con brillo. El brillo añadido por sí solo no explica el fallo. Los límites estimados del déficit fueron 6,18 % y 6,28 % frente al mínimo programado de 11,19 %. Ambas fechas de retirada eran correctas. La coincidencia entre redes que usan el mismo registro puede conservar un error compartido. [Metadatos del simulador](Detenciones311.json).

| Archivo de 57 series | Cifras | Aciertos | Error medio | Errores ≥1 s | Alarmas |
|---|---:|---:|---:|---:|---:|
| 244 | 4.263 | 3.939 | 0,206 s | 28 | 5 |
| 304 | 4.395 | 4.027 | 0,211 s | 27 | 7 |
| 310 | 4.364 | 4.020 | 0,208 s | 27 | 7 |

El archivo reúne 18.272 recuperaciones y 21.856 controles. Se evitaron las dos alarmas que había añadido 304 en 19300030 y 25100005. Las dos nuevas en 17100118 impiden aceptar el candidato. Se retiraron tres errores grandes pero surgieron dos diferentes, 6,08 → 7,20 s en 12300052 y 7,99 → 6,93 s en 13100131. En 24300021 se añadió una lectura de 7,25 s para 8,12 s. Se preservaron los aciertos rápidos de menos de 3 s.

## Los cinco ciclos y lo que aprendimos

1. **306 · Trayectoria.** El [seguimiento](trayectoria306.py) agrupa 127 puntos del pulpejo en 13 zonas y estima traslación, escala y rotación a partir de 15 referencias de la falange. El desplazamiento que queda en cada zona se analiza por separado. La trayectoria se registra en la lectura directa de MP4. La posición verdadera del simulador se reserva para la auditoría.
2. **307 · Desplazamiento y deformación.** Una [segunda vista](residuo307.py) estima el deslizamiento por textura en rojo y azul y corrige RGB con el gradiente espacial de reposo. Las [192 copias mecánicas](mecanica307.py) distinguen recodificación, movimiento entero, movimiento fraccionario y deformación. Se recalcula el registro.
3. **308 · Aprendizaje con el mismo movimiento.** Se entrenaron ocho [redes temporales](train306.py) con 5.709 perfiles sintéticos, incluidos 286 grupos completos de ocho combinaciones, y se eligieron los pasos con otros 1.915 perfiles. Los pares aportan la misma perturbación en una recuperación y en una detención. Solo los casos con cruce enseñan una fecha.
4. **309 · Confianza.** [La regla](regla309.py) comprueba el soporte espacial, la persistencia de la recuperación en las últimas cuatro ventanas y la estabilidad de la fecha entre redes y vistas. Se desarrolló con 149, 155 y 161. La calibración de intervalos se reservó a 167.
5. **310 · Lector congelado.** [El lector](lector310.py) analiza una sola toma. Se fijaron los pesos y la regla antes del examen 311. Al fallar los criterios se conservó 244. Reajustar límites tras descubrir estos casos impediría medir el resultado con independencia.

### Qué aporta cada familia antes de decidir

Quedaron 755 recuperaciones y 754 controles con perfil utilizable en las dos series principales. Las 27 ausencias se mantienen en el denominador de la evaluación completa. La última columna mide cuántos controles cambiaron más de 0,05 en puntuación al añadir movimiento, entre 374 pares disponibles.

| Familia | Relojes con error <0,5 s | Error medio | Controles con puntuación >0,95 | Sensibles al movimiento |
|---|---:|---:|---:|---:|
| Individual | 480 | 0,480 s | 4 | 172 |
| Pares y margen | 500 | 0,431 s | 10 | 194 |
| Más reconstrucción del color | 511 | 0,433 s | 11 | 159 |
| Más mezcla local y penalización del peor control | 523 | 0,430 s | 4 | 134 |
| Combinación de las dos vistas y ocho redes | 513 | 0,424 s | 4 | 169 |

La cuarta familia es la que más veces quedó dentro de medio segundo. La combinación logró el menor error medio y ordenó correctamente 745 de 754 pares recuperación–detención. Ordenar dos videos conocidos resulta más fácil que reconocer el desenlace de uno aislado. Estos relojes internos incluyen 51 errores grandes en la combinación. La aplicación no puede presentar todas sus predicciones como cifras fiables. [Auditoría por familias](Auditoria311.json).

### Dónde se pierde la referencia física

Al añadir movimiento en píxeles enteros, la diferencia mediana en la posición asignada al reposo pasó de 0,17 a 2,44 píxeles. Con movimiento fraccionario fue de 2,40. Tras restar el desplazamiento programado, el desacuerdo mediano del trayecto fue de 2,03 y 2,08 píxeles, respectivamente. La comparación posterior directa de posiciones dio 0,76 y 0,72. Son mediciones en el atlas de 144 × 256. Se pudieron comparar 44 de 48 pares enteros, 40 de 48 fraccionarios y 42 de 48 deformados. Los faltantes pueden sesgar las comparaciones. Los datos no señalan a la interpolación como única causa. [Rastreo](Rastreo311.json).

La función histórica `reposo69.points` usa una posición estimada alrededor de medio segundo después de la retirada para muestrear el reposo previo. Por eso un movimiento posterior puede cambiar el tejido asignado al inicio. En una prueba exploratoria, al sustituir solo el primer registro de la toma móvil por el de su gemela quieta, el error del reloj interno bajó de 0,420 a 0,396 s en 375 pares. El cambio fue de −0,029 s en examen y −0,018 en confirmación. El rango central de reponderación por mano fue de −0,045 a −0,002 s en conjunto. Las puntuaciones superiores a 0,95 en 374 controles pasaron de tres a cero. La puntuación se acercó a la de la toma quieta en 380 pares y se alejó en 369.

En el control de frontera, reemplazar el reposo hizo bajar la puntuación de 0,971 a 0,869. La toma quieta daba 0,280. En su gemelo positivo, el reloj interno pasó de 6,79 a 7,14 s, todavía a más de un segundo del objetivo. La referencia de reposo explica parte del error. La prueba usa dos tomas y no recalcula la decisión final. [Intercambio de referencias](Intercambio311.json).

**Siguiente prueba propuesta.** Localizar el centro en fotogramas de reposo sin ver el futuro, estimar de forma independiente el centro al descubrirse el pulpejo y unirlos mediante textura de la falange. Comprobar si al volver desde el final se recupera el mismo lugar. Variar el instante en que empieza a moverse la cámara antes, durante y después del primer medio segundo visible. Comparar el registro nuevo y el actual en una sola toma por lector. Separar el daño de un origen desplazado del daño en las ventanas posteriores. Repetir el examen en otras manos, incluidas detenciones del 88 al 90 %.

## Comprobaciones, consultas y recursos

Se auditaron 43.488 filas, incluidas 2.304 tomas nuevas de 288 manos, 40.128 históricas y 1.056 copias que no añaden manos independientes. En las 192 copias mecánicas, los tres lectores dieron 23 cifras, 17 aciertos y ninguna alarma. En las 864 copias ópticas anteriores las alarmas pasaron de 32 a dos y los aciertos de 17 a 14 frente a 244. La mejora en esas copias no compensa una alarma nueva en otra toma.

Los nueve ensayos automatizados pasaron. En [40 relecturas de MP4](Paridad311.json), incluidas todas las diferencias de admisión y la nueva alarma del banco de frontera, coincidieron las decisiones con la ejecución por lotes. La máxima diferencia temporal fue inferior a 0,000001 s.

La [consulta metodológica](Consulta.md) se hizo sin videos personales. Gemini Neon 4 con esfuerzo xhigh sugirió medir la peor perturbación y el margen entre pares. El cliente de Claude solicitó Opus 5.6 con esfuerzo máximo y devolvió ese identificador con un aviso de modelo no reconocido. No se pudo confirmar externamente la identidad del modelo servido. De esa respuesta se tomó la idea de evaluar por separado las cifras añadidas y penalizar la subestimación del déficit en controles.

Se usaron cuatro NVIDIA L4 de Google Cloud Run para entrenar las ocho redes, con 17.600 pasos y 2.252.800 presentaciones de perfiles. El procesamiento de MP4 y la auditoría se hicieron en el Mac. No se enviaron videos a la nube. El [registro de ejecución](nube/Nube.json) estima 0,15 USD por las ejecuciones y 0,16 USD incluyendo la espera del cliente, con 31,27 USD acumulados estimados sobre 100 USD autorizados. Se usaron las [tarifas de Cloud Run](https://cloud.google.com/run/pricing). La factura puede diferir. Se eliminaron los dos trabajos, el depósito y la cuenta temporal. Los recuentos finales de servicios y permisos coinciden con los iniciales.
