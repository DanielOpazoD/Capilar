# Capilar 408–412 · ¿Cuánto cambia la medición cuando cambia la velocidad?

[Laboratorio interactivo](Capilar412.html) · [Plan previo](Plan.md) · [Decisión congelada](Decision412.md) · [Reproducción](Reproducir.md)

**La mejora se concentra en tres manos de 7 a menos de 8 s. Se conserva 376 como base experimental.** Frente a 406, el candidato midió tres recuperaciones adicionales en esa banda y acertó en las tres. Mantuvo las cifras de las 40 recuperaciones de 6 a menos de 8 s que 406 ya medía. Eliminó dos falsas alarmas sin introducir otras frente a 406. Frente a 376, una falsa alarma fue nueva. Además, dos casos prolongados que 406 había rechazado recibieron cifras demasiado cortas. El criterio de seguridad impide reemplazar la base.

## Qué se midió

Se observa el pulpejo desde la primera retirada del operador y se analiza retrospectivamente una ventana de 9,90 s. El T90 de referencia es el primer cruce del 90 % del color programado por el simulador. Por debajo de 8 s se exige lado correcto y error absoluto menor de 0,5 s. Desde 8 s se pide confirmar la recuperación y reconocerla como prolongada. Un control respondido o una confirmación anterior al cruce cuentan como falsa alarma. Un cruce real colocado al lado equivocado de 8 s es otro tipo de error y se contabiliza aparte.

El examen incluye 960 intentos, agrupados en dos series de 24 manos nuevas. Hay 384 recuperaciones, 384 detenciones y 192 controles sin evento. Cada mano aporta 20 variantes relacionadas. Las dos series usan el mismo generador. Se conservaron los duplicados. Las diferencias en la proporción de guantes impiden interpretar de forma aislada las comparaciones por guante. El ejercicio no establece rendimiento clínico ni superioridad sobre observadores humanos.

## Resultado principal en manos nuevas

| Medida | Base 376 | 400 | 406 | 412 |
|---|---:|---:|---:|---:|
| Cifras de 6 a menos de 8 s, de 192 | 36 | 36 | 40 | 43 |
| Cobertura de cifras en esa banda | 18,8 % | 18,8 % | 20,8 % | 22,4 % |
| Aciertos estrictos de 192 | 20 | 23 | 29 | 32 |
| Aciertos entre las cifras emitidas | 55,6 % | 63,9 % | 72,5 % | 74,4 % |
| Error absoluto medio entre las cifras emitidas | 0,806 s | 0,564 s | 0,550 s | 0,526 s |
| Prolongados reconocidos, de 96 | 0 | 0 | 0 | 1 |
| Prolongados clasificados como cortos | 13 | 8 | 10 | 10 |
| Cortos clasificados como prolongados | 1 | 1 | 1 | 1 |
| Respuestas útiles entre 384 recuperaciones | 60 | 62 | 67 | 69 |
| Falsas alarmas en 576 controles | 28 | 13 | 12 | 10 |

El error medio de las 40 cifras comunes con 406 se mantuvo en 0,550 s. La reducción agregada procede de incorporar tres lecturas con errores de 0,382, 0,072 y 0,169 s. La diferencia de aciertos entre 6 y menos de 8 s fue +1 en examen y +2 en réplica. Con 10.000 remuestreos por mano dentro de cada serie y banda, el intervalo del 95 % frente a 406 fue de 0 a +6 aciertos, de −0,062 a 0,000 s en error medio y de −2 a +6 respuestas útiles en el total. Los datos admiten una mejora pequeña o nula.

| Tiempo simulado | Aciertos 406 | Aciertos 412 | Lecturas de 412 | Error medio de 412 |
|---|---:|---:|---:|---:|
| 2 a menos de 6 s | 38/96 | 36/96 | 51 cifras | 0,435 s |
| 6 a menos de 7 s | 20/96 | 20/96 | 29 cifras | 0,641 s |
| 7 a menos de 8 s | 9/96 | 12/96 | 14 cifras | 0,289 s |
| 8 a 8,5 s | 0/96 | 1/96 | 1 prolongado y 10 cifras de lado incorrecto | No aplica |

En los 384 casos de recuperación se emitieron 106 respuestas, de las cuales 69 fueron útiles según la definición del estudio. En total son 18,0 % de recuperaciones con respuesta útil. Una cobertura limitada sigue siendo el principal obstáculo para el uso real.

## Dónde falló

- Las diez falsas alarmas se produjeron en detenciones. Cinco al 88 %, cuatro al 89 % y una al 89,5 %. Siete corresponden a la compresión más fuerte. Ninguna en las 192 tomas sin evento. No hubo confirmaciones anticipadas.
- En la mano 30801014, una detención al 88 % con luz estable produjo una cifra de 6,18 s. La red de cruce y el contraste con detención puntuaron 0,966 y 0,924. La confianza simultánea puede ser errónea. Esa alarma ya existía en 406 pero es nueva frente a 376.
- De las cinco cifras recuperadas por 412, tres acertaron y dos tuvieron una interpretación de lado incorrecta. Los cruces de 8,000 y 8,367 s recibieron 7,175 y 7,247 s. Ambas curvas tenían dos velocidades. El lector se abstuvo en las cinco detenciones emparejadas con las nuevas cifras. La distinción del evento funcionó en estos cinco pares, pero el cálculo de su duración falló en dos. En otra toma de esta última mano, con la misma duración y curva Hill, se recuperó correctamente la categoría prolongada.
- Se corrigieron dos confusiones de lado de 406 y se añadieron esas dos. Antes de 6 s se descartaron dos cifras que eran correctas. El resultado agregado oculta esos intercambios.
- En las dos parejas con píxeles idénticos el lector se abstuvo en ambas películas de cada pareja. La detección del problema requirió revisar también el contenido decodificado. Una pareja tenía contenedores distintos.

[Tabla por archivo](Evaluacion412.csv) · [Alertas](Alertas412.csv) · [Resultados por serie y subgrupo](Resultados412.json) · [Auditoría de la señal](Auditoria412.json) · [Diseño y píxeles](Diseno412b.md)

## Qué aprendió la red al cambiar la velocidad

**408 y 409.** A los perfiles históricos se sumaron 766 tomas de 24 manos, con 191 tríos completos y 179 pares utilizables para la comparación de recuperación y detención. La red recibe cada video de forma individual. Durante el entrenamiento se penalizó el orden incorrecto, el error en la diferencia temporal, ambos o ninguno. Cuatro semillas por variante. [Generación](Trios408.md) y [diseño factorial](nube/README.md).

**410.** Comprobación independiente con 288 videos de otras doce manos, 96 escenas a tres velocidades. La tabla muestra medias de las medianas internas de la distribución temporal, incluidas las abstenciones. El cambio ideal es de 2 s. El error en el cambio mide la desviación absoluta de esa diferencia, promediada por escena. El error en tiempo mide la desviación absoluta respecto de cada T90 programado.

| Variante | 6,5 s | 7,5 s | 8,5 s | Cambio | Error en el cambio | Error en tiempo | Orden correcto |
|---|---:|---:|---:|---:|---:|---:|---:|
| 406 | 7,02 | 7,50 | 7,95 | 0,925 | 1,076 | 0,722 | 85/96 |
| Tríos sin penalización adicional | 7,02 | 7,54 | 7,89 | 0,871 | 1,130 | 0,645 | 81/96 |
| Solo orden | 7,00 | 7,54 | 7,93 | 0,931 | 1,075 | 0,682 | 84/96 |
| Solo diferencia | 6,75 | 7,37 | 7,83 | 1,077 | 0,948 | 0,736 | 82/96 |
| Orden y diferencia | 6,71 | 7,35 | 7,86 | 1,153 | 0,880 | 0,763 | 82/96 |
| 412 integrado | 6,86 | 7,45 | 7,87 | 1,007 | 1,002 | 0,698 | 85/96 |

La penalización combinada siguió mejor los cambios, pero empeoró el error absoluto de tiempo. La red puede distinguir velocidades sin ubicar bien el final. Con el conjunto, el cambio medio entre ambos extremos fue de 1,007 s y varió de 0,288 a 1,617 s según la mano. En el error del cambio frente a 406 el intervalo del 95 % por mano abarcó de −0,164 a +0,024 s. Estas diferencias son inciertas. Se vuelve a evaluar 406 en las mismas manos para poder comparar. [Resultados por escena](Velocidad412.json).

**411.** El [modelo óptico auxiliar](Rival411.md) ordenó correctamente llegada y detención en el 91,7 % de las 384 parejas, contando medio acierto en empates. La red temporal lo hizo en el 94,5 %. El material emparejado facilita la comparación. Identificar el desenlace en una película aislada es otra tarea. Retirar el filtro adicional de 411 mantuvo las mismas decisiones finales en este examen. Aunque figura como primer motivo de rechazo en 112 de las 148 abstenciones de 6 a menos de 8 s, otras comprobaciones también bloqueaban esos casos.

**412.** Se midió la cobertura en una población más amplia tras fijar código, modelos y política. Las variantes de las cuatro semillas sin penalización de diferencias y con solo orden dieron 34 aciertos de 192, frente a 32 del conjunto. También produjeron una confusión de lado adicional cada una. Se conservaron como análisis de sensibilidad y se mantuvo el conjunto prefijado.

## Trazabilidad y próxima prueba

Las cuatro NVIDIA L4 de Google Cloud completaron 40.000 pasos y 6.400.000 presentaciones de perfiles. El [registro de ejecución](nube/Nube.json) recoge 0,41 USD estimados para la ronda y 34,82 USD acumulados, sin conciliación con la factura. Se eliminaron los dos trabajos, la cuenta y el depósito temporales. Los servicios y permisos comprobados del proyecto volvieron al estado inicial. Seis redes pequeñas adicionales de 411 se entrenaron localmente. Solo se enviaron a la nube matrices simuladas y programas de entrenamiento.

La siguiente hipótesis es estimar por separado el desfase del tiempo y el cambio entre velocidades. Como prueba decisiva conviene variar ambas cinéticas en el mismo tejido con T90 idéntico y estudiar qué señal hace que solo una de ellas parezca terminar antes de 8 s. Hay que distinguir la falta de evidencia de la evidencia de una detención. El resultado sigue siendo experimental. La aplicación y la reserva 2.1.5 permanecieron intactas. Falta contrastar estos hallazgos con tomas directas de iPhone y una referencia externa.

## Verificación

Pasaron 41 pruebas automatizadas. Se reprodujeron [180 decisiones desde los MP4](Paridad412.json), con el mismo lado y diferencias temporales inferiores a 0,000001 s frente al cálculo por lotes. El panel se probó sin conexión a 320, 390, 768 y 1.200 píxeles de ancho. El [sello](Sello412.json) registra las huellas previas a la evaluación. El paquete incluye código, pesos de esta ronda y resultados. Para procesar un video nuevo hacen falta también las dependencias y los modelos históricos del repositorio.
