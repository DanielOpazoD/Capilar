# Capilar 210–214 · Fechar el T90 y confirmar que ocurrió

[Panel interactivo](Panel.html) · [Tabla por toma](Tomas.csv) · [Confirmaciones](Cierres.csv) · [Protocolo previo](Protocolo.md) · [Cómo reproducir](Reproducir.md)

**Decisión del examen 215 · Mantener el 214 en investigación.** El lector acertó en siete recuperaciones más que el 202 y evitó los falsos positivos del 208 en los videos nuevos. Reprodujo un falso positivo del 202 en un control histórico, quedó a seis aciertos del 208 entre 6 y 8 s y superó en 0,0006 s el error medio del 202. Incumple tres de los ocho criterios conjuntos. Tampoco alcanzó la meta adicional de cobertura del 30 %. Se conserva el motor distribuido para Mac y iPhone.

## De cada 100 recuperaciones, ¿cuántas consigue medir?

En los 1.920 videos del examen principal, 864 recuperaciones simuladas alcanzaron el 90 % y 1.056 controles no lo hicieron. El 214 midió **20 de cada 100 recuperaciones**. En 163 de 864, un 18,9 % del total, acertó con menos de medio segundo de error. En 691 se abstuvo. Hubo al menos una medida válida en 74 de 240 manos.

| Lector | Cifras válidas / 864 | Cobertura | Aciertos <0,50 s | Precisión entre cifras válidas | Error absoluto medio | Errores ≥1 s | Falsos positivos |
|---|---:|---:|---:|---:|---:|---:|---:|
| 202 | 167 | 19,3 % | 156 | 93,4 % | 0,1789 s | 0 | 0 |
| 208 | 150 | 17,4 % | 136 | 90,7 % | 0,2227 s | 1 | 1 |
| **214** | **173** | **20,0 %** | **163** | **94,2 %** | **0,1795 s** | **0** | **0** |

El T90 se cuenta desde el inicio de la retirada del operador hasta el 90 % de recuperación del color del pulpejo. Se evalúa la fecha continua, aunque el lector agrupa la salida desde los 8 s. Un falso positivo es una cifra en un control o una confirmación antes del cruce real. Los errores de fecha se cuentan aparte. Cero falsos observados en este examen deja incertidumbre sobre el riesgo en nuevas manos.

| T90 verdadero | Recuperaciones | Aciertos 202 | Aciertos 208 | Aciertos 214 | Medidas 214 | Cobertura 214 |
|---|---:|---:|---:|---:|---:|---:|
| <3 s | 116 | 46 | 28 | 46 | 47 | 40,5 % |
| 3 a <6 s | 172 | 37 | 20 | 33 | 38 | 22,1 % |
| 6 a <8 s | 480 | 71 | 88 | 82 | 86 | 17,9 % |
| Desde 8 s | 96 | 2 | 0 | 2 | 2 | 2,1 % |

**Qué cambió frente al 202.** En las 162 tomas admitidas por ambos, los aciertos subieron de 151 a 153 y el error medio bajó de 0,1791 a 0,1733 s. El 214 incorporó 11 medidas, diez correctas, y perdió cinco correctas. En 30.000 remuestreos bayesianos por mano y grupo, el intervalo central del 95 % del cambio de cobertura fue de −0,25 a +1,85 puntos porcentuales. Para la precisión fue de −1,10 a +3,05 puntos y para el error medio de −0,0101 a +0,0134 s. La evidencia de mejora frente al 202 sigue siendo incierta. Frente al 208, los intervalos de cobertura y precisión quedaron por encima de cero y el del error medio por debajo. [Resultados y remuestreos](Resultado.json).

**Dónde se atasca.** De las 691 recuperaciones omitidas, cuatro carecían de perfil. Entre las otras 687, la propuesta interna habría acertado en 342, pero 176 tenían un error de al menos un segundo. En el grupo de 6 a menos de 8 s esas cifras fueron 222 y 63 de 392. Un buen candidato de tiempo puede existir aunque falte evidencia para anunciarlo. En el reto lento con contraste normal se acertó en 11/192 y al elevarlo en 58/192. De las diez fechas emitidas con error de al menos medio segundo, ocho llegaron tarde y dos se adelantaron. Las diez siguieron fuera de tolerancia al evaluar el instante final absoluto. El error medio de la retirada fue 0,017 s en las medidas válidas. [Diagnóstico](Analisis.json).

## El falso positivo que impide avanzar

En el [par del examen 203](Pareja203.json) hay giro, guante y tres dedos. Una recuperación completa cruzó a los 1,771 s y el 214 estimó 1,766 s. Su control se detuvo al 89,65 % y el 214 indicó 1,633 s. El 202 también aceptó ambas. El 208 se abstuvo en las dos. La puntuación de cruce del control fue 3,373 frente al umbral 3,350. La transformación logística asignó 96,7 % al control y 99,5 % al cruce real. Son valores del modelo. Los cuatro relojes propusieron fechas entre 1,60 y 1,78 s para el control. Comparten señales y su concordancia puede coexistir con un error de identificación del evento. Ajustar el umbral a este caso invalidaría la comparación.

| Serie independiente del principal | Recuperaciones / controles | Medidas 214 | Aciertos 214 | Errores ≥1 s | Falsos 214 |
|---|---:|---:|---:|---:|---:|
| Frontera con compresión baja | 64 / 192 | 28 | 28 | 0 | 0 |
| Mismas escenas con compresión original | 64 / 192 | 25 | 24 | 0 | 0 |
| Mismas escenas con compresión alta | 64 / 192 | 11 | 8 | 2 | 0 |
| Repetición 185 | 96 / 96 | 19 | 19 | 0 | 0 |
| Repetición 203 | 864 / 1.056 | 167 | 156 | 2 | 1 |
| Repetición 209 | 864 / 1.056 | 200 | 178 | 0 | 0 |

De 24 recuperaciones medidas con compresión baja y original, ninguna cambió de fecha en medio segundo o más. Entre baja y alta quedaron diez medidas compartidas y tres cambiaron al menos medio segundo, hasta 1,93 s. En los ocho pares indistinguibles al decodificar en cuatro manos con compresión alta, el 214 se abstuvo siempre. Las repeticiones históricas se usan solo para detectar regresiones.

## Cinco preguntas de investigación

**210. ¿Cuánta información conserva la cámara?** Se generaron 64 manos con un T90 entre 1 y 8 s y tres controles por mano que se detienen al 85 %, 88,5 % y 89,8 %. Cada flujo RGB se codificó tres veces. Se compararon todos los píxeles disponibles hasta cada plazo. Una diferencia es condición necesaria para que un lector determinista distinga las dos historias a partir del video. Puede resultar insuficiente si esa diferencia es ruido.

| Codificación de las mismas escenas | Manos indistinguibles de algún control en el T90 | A +0,50 s | Al final | Perfiles utilizables |
|---|---:|---:|---:|---:|
| Baja, CRF 17 | 22 / 64 | 0 / 64 | 0 / 64 | 252 / 256 |
| Original del simulador | 38 / 64 | 3 / 64 | 0 / 64 | 248 / 256 |
| Alta, CRF 35 | 60 / 64 | 11 / 64 | 4 / 64 | 228 / 256 |

Los cuatro pares indistinguibles al final con compresión alta tenían perfiles. Tres coincidían incluso en los bytes del archivo y el cuarto al decodificar. La pérdida de siete manos completas por registro y la igualdad de píxeles en otras cuatro limitan a 53 de 64 las recuperaciones que un lector de estas imágenes podría identificar sin confundirlas con controles en este banco. Es una cota superior. Las tres codificaciones repiten los mismos fenómenos. El CRF 35 representa una degradación extrema en estas escenas sintéticas pequeñas. No se midió la compresión real de un iPhone. [Auditoría de codificación](frontera/README.md) · [Datos por pareja](frontera/Escenas.json).

**211. ¿Cuándo hay evidencia para fechar el cruce?** Una red recurrente consulta únicamente estados anteriores y actuales y puede corregir una fecha anterior al ver una nueva ventana. Se combina su señal con la masa de cruce acumulada del motor 200. La vía adaptativa exige persistencia y al menos 0,50 s desde la fecha estimada. Se calibraron por separado los máximos de los controles y de las ventanas prematuras con margen, teniendo en cuenta que la vía adaptativa tiene más oportunidades de equivocarse. Los umbrales son empíricos. No se asumieron ventanas independientes ni una prueba estadística secuencial con riesgo garantizado. [Propuestas de Gemini Neon](Neon.md) · [Reglas](Confirmacion.json).

**212. ¿Ayuda reconstruir el color del tejido?** Se estima cuánto cambia la luz por canal usando dos referencias, con menor peso al aumentar la dispersión. Se atenúan cambios aislados respecto al vecindario temporal conservando el desplazamiento compartido entre zonas. La red también recibe el perfil original. El procesamiento requiere imágenes posteriores y solo está en la rama retrospectiva. En la prueba de perturbación de desarrollo, la entrada reconstruida conservó el 63,86 % de un impulso verde aislado y el 100 % de uno simultáneo en las trece zonas. El segundo afectó más a las fechas finales. Las variaciones comunes del tejido y la luz siguen siendo difíciles de distinguir cuando las referencias externas no captan el cambio. [Experimento de impulsos](nube/Impulsos.json).

**213. ¿Conviene especializar los relojes?** Cuatro familias con dos réplicas por familia compararon el bloque de reconstrucción y ponderación espacial y la especialización temporal. Todos los brazos tienen una red recurrente bidireccional y contrastes a ambos lados de cada ventana, a 0,50 y 1,50 s. En los modelos especializados hay dos distribuciones de fecha con solapamiento, separadas suavemente alrededor de 4,5 s. Solo el entrenamiento conoce la fecha verdadera. La red estima los pesos en cada toma. El factor óptico cambia varios componentes juntos y no identifica el aporte individual de cada uno. [Arquitectura, entrenamiento y evaluación interna](nube/README.md).

**214. ¿En qué estimación confiar?** El selector combina cuatro propuestas, las de 202 y 208 y las medianas condicionales de las dos familias de relojes de 213. Se estima por separado la evidencia de que hubo cruce y la probabilidad de acertar con cada fecha a 0,25, 0,50 y 1 s. El control común de cruce se aplica también a las fechas heredadas. Los nuevos rescates siguen sujetos a requisitos de concordancia y confianza. El [ajuste](Desarrollo.json) comparó 960 configuraciones en desarrollo. La corrección adicional de fecha se descartó. Las versiones previas ya conocían parte del desarrollo. La comparación decisiva se realizó tras cerrar los pesos y la política. La [reserva de evaluación](Protocolo.md) permaneció separada de la selección.

## ¿Qué aportó cada cambio?

Antes de filtrar, se evaluó la fecha en las 860 recuperaciones con perfil y la probabilidad de cruce en los 1.910 perfiles. En ambas columnas de error una cifra menor es mejor. Los brazos comparten el mismo conjunto de evaluación.

| Diseño del 213 | Aciertos antes del filtro | Error medio de fecha | Error cuadrático de probabilidad de cruce (Brier) |
|---|---:|---:|---:|
| Un reloj | 479 | 0,672 s | 0,1320 |
| Un reloj y reconstrucción óptica | 475 | 0,655 s | 0,1351 |
| Dos especialistas | 470 | 0,687 s | 0,1356 |
| Dos especialistas y reconstrucción | 483 | 0,667 s | 0,1321 |
| Promedio de las cuatro familias | 488 | 0,641 s | 0,1300 |

El promedio de las cuatro distribuciones produjo la mejor fecha global antes del filtro. La reconstrucción con un reloj bajó el error en rápidos de 0,515 a 0,411 s y lo elevó de 0,527 a 0,560 s entre 6 y 8 s. Los dos especialistas, por sí solos, empeoraron la fecha global. El selector 214, en las mismas 173 medidas admitidas, consiguió 163 aciertos con error medio de 0,1795 s frente a 161 con 0,1863 s al promediar las cuatro fechas. El reloj interno del 208 obtuvo 162 y 0,1793 s en esa selección. El beneficio de aprender la combinación es pequeño. Las puntuaciones de cruce del 214 alcanzaron Brier 0,1185 en los perfiles, a pesar de la confianza excesiva en un control histórico.

**Confirmación temprana.** Con 352 recuperaciones y 544 controles, el motor 211 adaptativo acertó en sus 15 medidas, frente a 17 de 17 con el plazo fijo. Ninguno generó falsos positivos. En las 15 comunes la espera se redujo en promedio 4,12 s. La cobertura adaptativa fue apenas 4,3 %. Sus puntuaciones coincidieron en los 192 pares comparables mientras los cuadros de ambas historias eran idénticos. El resultado solo describe esos cierres. El filtro final de trayectoria todavía requiere el archivo completo. En la rama retrospectiva se detectaron diferencias tempranas en los descriptores en 148 de 294 pares comparables al variar la iluminación posterior. Ese procesamiento requiere una revisión específica antes de considerar el uso en vivo.

**Comprobación desde MP4.** Se [releyeron individualmente](Relectura.json) 44 archivos, incluyendo todos los cambios de admisión respecto al 202. Las decisiones coincidieron con las de lote y la diferencia máxima de fecha fue inferior a 0,00004 s. El [análisis posterior de la pareja histórica](contraste215.py) reprodujo las dos decisiones guardadas.

## Siguiente experimento propuesto

1. Entrenar con pares de desarrollo de una misma escena que divergen cerca del final. Pedir al modelo que localice el primer cambio verificable en las zonas comprimidas respecto a referencias externas. Si ambas explicaciones siguen siendo compatibles, mantener la abstención. Probarlo con manos y codificaciones nuevas.
2. Separar las causas de una abstención entre tres opciones verificables. Falta el seguimiento, falta evidencia de cruce o hay demasiada dispersión en la fecha. Medir por separado cuántos de los 222 candidatos lentos acertados se podrían recuperar en un banco nuevo, conservando controles de luz y movimiento. Evitar usar las etiquetas del examen 215 para seleccionar el modelo.
3. Repetir sobre prefijos de duración variable, calculando reposo y trayectoria con los cuadros ya disponibles. Comparar la misma captura original y sus versiones comprimidas. En videos reales autorizados, separar participantes y dispositivos, con referencias independientes de retirada y color. Hasta entonces, mantener la evaluación sintética separada de cualquier conclusión clínica.

## Integridad de la evaluación

* El [banco principal](banco/README.md) incluye 240 manos simuladas con 864 recuperaciones y 1.056 controles. De los 1.920 archivos, 1.910 tuvieron perfil y diez quedaron en el denominador como abstenciones. En la preparación se descartaron bloques con semillas incorrectas antes de evaluar. Se comprobaron los archivos finales contra las series anteriores. La reserva 2.1.5 quedó fuera del proceso.
* Sumando las repeticiones históricas y las tres codificaciones se obtienen 6.720 lecturas de 6.208 escenarios de 832 manos simuladas. Las 896 pruebas de confirmación reutilizan una parte de ellos. Se informa cada conjunto por separado. La precisión en una mezcla de simulaciones depende de las proporciones elegidas.
* El [sello inicial](SelloInicial.json) se guardó en Git antes de evaluar. La primera ejecución se interrumpió con un error de lectura de la política antes de producir resultados. El [sello de ejecución](Sello.json) cambia exclusivamente la huella de fusion214.py. Se corrigió el acceso a las dos cabezas guardadas dentro de la clave model, sin modificar coeficientes, umbrales, datos, evaluación ni criterios. Se añadió una prueba de lectura de la política guardada. Las nueve pruebas mecánicas pasaron.
* La [consulta a Gemini Neon](Consulta.md) orientó la separación entre evidencia de cruce y estimación del tiempo. Se empleó calibración empírica y se evaluó una rama secuencial específica. Las cifras que aparecen en la [respuesta](Neon.md) describen la serie anterior. Las de este informe provienen del examen 215.
* Ocho redes, cuatro GPU L4, 25.600 pasos y 2.457.600 presentaciones de perfiles con repeticiones. El [registro de Google Cloud](nube/Nube.json) estima 0,353 USD incluyendo espera y 24,66 USD acumulados del límite de 100 USD. Son estimaciones de ejecución, pendientes de conciliación con la factura. Se verificó el cierre de los recursos temporales y la restauración de servicios y permisos.

El [paquete de reproducción](Reproducir.md) permite recalcular las estadísticas sin GPU. El lector completo requiere dependencias de las series anteriores. Investigación en simulaciones. La comparación con un T90 conocido por construcción no acredita exactitud en personas ni utilidad clínica.
