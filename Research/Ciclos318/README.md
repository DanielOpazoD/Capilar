# Capilar 318–322 · Qué evidencia queda al final del relleno

**Se mantiene Capilar 244 como referencia.** La nueva versión no superó las condiciones de seguridad. En las dos series principales midió cinco recuperaciones más, acertó una vez menos e informó una recuperación cuando el cambio de color se había detenido. El algoritmo experimental permanece separado de las aplicaciones de Mac y iPhone.

[Laboratorio interactivo](Capilar322.html) · [Protocolo previo](Protocolo.md) · [Regla congelada](Decision.md) · [Resultados](Resultado323.json) · [Reproducción](Reproducir.md)

## Resultado principal

Se generaron 192 manos con T90 de 6 a menos de 8 s. Cada una aporta cuatro recuperaciones y cuatro detenciones bajo distintas condiciones de iluminación y movimiento. El tiempo va desde el inicio de la retirada del operador hasta el 90 % de recuperación del color simulado en el pulpejo. El lector decide a los 9,9 s de la retirada estimada. Desde 8 segundos muestra **≥8 s** y conserva la estimación sin recortar para auditar los errores.

| Lector | Mediciones válidas / 768 | Cobertura | Error <0,5 s | Aciertos entre cifras válidas | Error absoluto medio | Falsos positivos / 768 controles |
|---|---:|---:|---:|---:|---:|---:|
| 244 | 206 | 26,8 % | 195 | 94,7 % | 0,200 s | 0 |
| 316 | 222 | 28,9 % | 203 | 91,4 % | 0,224 s | 1 |
| 322 | 211 | 27,5 % | 194 | 91,9 % | 0,211 s | 1 |

Una cifra válida requiere que el cruce ya se haya producido al decidir. Cualquier cifra sin un cruce previo es un falso positivo. Los aciertos exigen error absoluto estrictamente menor de 0,5 s. El error medio solo se calcula sobre las cifras válidas. El rendimiento útil de 322 fue de **194/768 recuperaciones, un 25,3 %**, incluyendo las abstenciones en el denominador.

| Comparación de 244 a 322 | Cifras válidas | Aciertos | Error absoluto medio | Falsas alarmas | Intervalos 322 que cubrieron el T90 |
|---|---:|---:|---:|---:|---:|
| Examen | 102 → 106 | 94 → 95 | 0,231 → 0,239 s | 0 → 0 | 98/106 |
| Confirmación | 104 → 105 | 101 → 99 | 0,170 → 0,183 s | 0 → 1 | 101/105 |
| Frontera de 7,5 a menos de 8,5 s | 79 → 79 | 64 → 62 | 0,295 → 0,299 s | 0 → 0 | 69/79 |

El requisito de cobertura de los intervalos se cumplió en ambas series principales. La amplitud mediana fue de 1,03 s. En la frontera el 87,3 % quedó dentro. Los intervalos solo evalúan el tiempo de las recuperaciones medidas. No certifican la existencia de una recuperación.

En las series principales, 322 ganó un acierto con contraste base y perdió dos con contraste alto. Con movimiento se mantuvo en 100 aciertos. En el tramo de 7,5 a menos de 8 s se mantuvo en 53. Al comparar aciertos por mano una mejoró, dos empeoraron y 189 quedaron iguales. En 30.000 reponderaciones por mano, el intervalo central del 95 % para la diferencia de cobertura fue de +0,06 a +1,41 puntos porcentuales. Para la proporción de aciertos entre cifras válidas fue de −5,38 a −1,00 puntos. Estos intervalos describen la variabilidad entre manos del simulador.

## Dónde se perdieron los aciertos

1. **205 mediciones compartidas.** El error absoluto medio disminuyó de 0,201 a 0,197 s. Una medición pasó del lado incorrecto del límite de medio segundo. El veto por iluminación retiró otra medición anterior que había acertado.
2. **Siete cifras adicionales.** Seis fueron válidas y solo una acertó. Su error medio fue 0,691 s. La séptima fue una falsa alarma. Las cuatro adiciones de desarrollo habían acertado, una muestra insuficiente para anticipar esta caída.
3. **562 recuperaciones sin cifra de 244.** Solo 20 llegaron al filtro de ampliación a través de 310 o 316. En diez de ellas al menos un reloj previo había acertado. Ocho quedaron fuera por ambigüedad, una por cercanía a 8 s y una entró. El único control propuesto en las series principales también entró.
4. **542 recuperaciones sin propuesta.** En 534 había un perfil geométrico utilizable. El reloj interno acertó en 334. Entre los 140 perfiles de recuperación que recibieron una puntuación superior a 0,95 acertó en 109. Dos de 759 controles sin propuesta con perfil utilizable también superaron esa puntuación. Esta exploración usa las etiquetas después del examen. No se pueden contar esos aciertos como mediciones disponibles.

[Balance por etapa y por mano](Balance323.json) · [Auditoría de errores](Auditoria323.json)

## Qué ocurrió en la falsa alarma

En la mano 26800059 con movimiento, el control se detuvo en 89,344 % y el lector indicó 7,435 s. En su par, el cruce programado ocurrió a los 7,766 s y el lector indicó 7,456 s. Los dos resultados distan solo 21 milisegundos. La misma falsa alarma aparecía con 316. El lector 244 se abstuvo en ese control.

- **Posición.** Sobre una cuadrícula de 144 × 256, la distancia mediana de los centros de las 13 zonas a la referencia aproximada del simulador fue de 0,88 píxeles en el cruce y 0,86 en la detención. La referencia usa el movimiento programado para auditar el registro.
- **Información temporal.** La primera diferencia entre los MP4 decodificados apareció a 7,733 s. Los dos perfiles de entrada eran iguales en las primeras 29 ventanas de 38. Diferían en las últimas nueve. El lector había observado hasta el final antes de estimar el tiempo.
- **Puntuación.** Las redes asignaron 0,978 al cruce y 0,956 a la detención. Al intercambiar tres bloques de datos, las zonas aportaron +4,12 puntos de separación, los testigos −1,69 y los momentos espaciales −0,26. La separación neta fue de 2,17 puntos. Este análisis describe la sensibilidad del modelo en este par. No identifica una causa fisiológica ni convierte la puntuación en una probabilidad clínica.
- **Compresión.** En una repetición posterior con el mismo RGB previo al codificador y sin pérdida, el lector se abstuvo en la detención y estimó 7,488 s en el cruce. Como el caso se eligió por su error, se preparó un piloto separado.

En las tres series nuevas, de 1.152 pares hubo un par idéntico incluso byte por byte. El cruce de 7,733 s y la detención en 87,36 % de la mano 26700002 recibieron abstención. Antes de comprimir diferían en 104 fotogramas, con máximo de un nivel sobre 255. Entre los otros 1.151 pares, la primera diferencia visible se produjo después del primer fotograma posible del T90 en 54 y más de medio segundo después en nueve. En 1.134 pares con dos perfiles aptos, la separación absoluta de las puntuaciones fue inferior a cinco puntos en 38.

## Qué pasó al repetirlo en 96 manos nuevas

Después de estudiar la falsa alarma, se fijó un [piloto adicional](PilotoRGB.md) con otras 96 manos, cuatro combinaciones de luz y movimiento y 24 manos por combinación. Cada mano aportó una recuperación de 6 a menos de 8 s y una detención. Cada una de esas 192 escenas se leyó en dos formatos, 384 archivos en total, separados de las 48.096 filas de la auditoría. Se comprobó que el RGB decodificado sin pérdida coincidiera byte por byte con el original. Los dos formatos usan contenedor MP4. La comparación incluye el efecto del códec y del muestreo de color.

| Lector y entrada | Cifras válidas / 96 | Aciertos | Error absoluto medio | Falsos positivos / 96 |
|---|---:|---:|---:|---:|
| 244 · H.264 con pérdida | 19 | 19 | 0,191 s | 0 |
| 244 · RGB sin pérdida | 33 | 32 | 0,201 s | 0 |
| 316 · H.264 con pérdida | 21 | 21 | 0,214 s | 0 |
| 316 · RGB sin pérdida | 34 | 33 | 0,193 s | 0 |
| 322 · H.264 con pérdida | 20 | 20 | 0,196 s | 0 |
| 322 · RGB sin pérdida | 34 | 32 | 0,215 s | 0 |

**En 322 la cobertura pasó de 20,8 % a 35,4 %.** Con RGB ganó 13 aciertos y perdió uno. Entre las 19 recuperaciones que midió en ambos formatos el error medio bajó de 0,189 a 0,181 s. Al incluir las nuevas mediciones, el error medio aumentó y la proporción de aciertos pasó del 100 % al 94,1 %. Se incumplió la hipótesis conjunta del piloto. No se observaron errores ≥1 s. La ausencia de falsas alarmas en 96 controles ofrece evidencia limitada para eventos raros.

**La señal más favorable la dio 316 con RGB.** En comparación con su propia lectura comprimida mejoró la cobertura, el número de aciertos y el error medio. La proporción de aciertos entre cifras válidas pasó del 100 % al 97,1 %. Este resultado secundario merece replicación. No justifica cambiar de lector ni equivale a una prueba de la cámara del iPhone.

[Resultados del piloto](PilotoRGB.json) · [Datos por toma y formato](PilotoRGB.csv)

## Qué se construyó en cada ciclo

| Ciclo | Prueba y resultado |
|---|---|
| 318 | Un selector aprendió a comparar la posición histórica con la huella de presión sin recibir la etiqueta temporal. En 143, el error espacial medio bajó de 2,565 a 2,541 píxeles en 190 comparaciones. En 182 casos con estimación temporal, los aciertos bajaron de 131 a 128 y los errores ≥1 s subieron de seis a nueve. Se conservó el registro anterior y se usó el desacuerdo anatómico solo para vetar adiciones. |
| 319 | Se generaron 96 manos con dos velocidades, sus dos detenciones y una segunda codificación H.264. Se reconstruyeron y verificaron los 384 flujos RGB. Entre 192 pares, los casos visualmente idénticos fueron cero en RGB, uno en MP4 y dos tras recomprimir. Los pares distinguibles cuya primera diferencia llegó después del primer fotograma posible del T90 fueron cero, 15 y 21. |
| 320 | Se entrenaron relojes para reproducir el cambio de duración al modificar solo la velocidad. En las 24 manos de selección, la respuesta mediana pasó de 66,4 % a 70,9 % en MP4 y de 50,7 % a 65,8 % al recomprimir. El error absoluto medio subió de 0,516 a 0,543 s y de 0,532 a 0,581 s, respectivamente. Se incumplieron tanto la respuesta buscada del 90 % como el sesgo absoluto máximo de 0,15 s en el tramo tardío. |
| 321 | Se entrenó una variante que penaliza la confianza excesiva en desenlaces parecidos. El filtro valora dispersión, déficit residual, estabilidad y respuesta a una deformación de ±0,5 s. La confianza alta de la falsa alarma muestra una limitación de ese criterio. |
| 322 | Se compararon cuatro políticas, se seleccionó una mezcla limitada y se calibraron intervalos por mano. La corrección de tiempos previos alcanza como máximo 75 ms. La regla se congeló antes de evaluar 323. No superó la prueba. |

En los **760 perfiles de recuperación aptos de las series principales**, antes de decidir si dar una cifra, el reloj interno mejoró de 533 a 541 aciertos y redujo el error medio de 0,419 a 0,411 s. En los 191 perfiles de 7,5 a menos de 8 s el sesgo pasó de −0,449 a −0,271 s. La variante entrenada con recompresión consiguió 548 aciertos y 0,388 s de error medio. También cambió la forma de penalizar el déficit residual. No se puede atribuir el efecto a una única intervención. En la frontera, el reloj interno combinado consiguió 207 de 376 aciertos frente a 168 de 316. La selección final impidió trasladar esa mejora al lector.

## Seguridad y procedencia

| Banco | Tomas | Aciertos 244 → 316 → 322 | Alarmas 244 → 316 → 322 |
|---|---:|---:|---:|
| Tres series nuevas | 2.304 | 259 → 266 → 256 | 0 → 1 → 1 |
| Archivo de 63 series | 44.736 | 4.420 → 4.517 → 4.505 | 6 → 6 → 6 |
| Copias ópticas y mecánicas | 1.056 | 34 → 31 → 30 | 32 → 2 → 2 |

Las 48.096 filas incluyen varias observaciones de la misma mano y copias deliberadas. Se mantuvieron en el denominador las 12 tomas nuevas que no produjeron perfil. En el archivo se conservaron los aciertos de menos de 3 s. Aparecieron dos errores nuevos de un segundo o más frente a 244. En un caso se informó 7,168 s para 6,081 s. En el otro, la corrección hizo pasar el error de 0,9996 a 1,050 s. El total de errores grandes del archivo pasó de 32 a 33 al desaparecer uno anterior.

**Límite de 8 s.** De las 192 recuperaciones de al menos ocho segundos, 322 se abstuvo en 175, clasificó seis como ≥8 s y dio 11 cifras inferiores al límite. Una de ellas era nueva frente a 244, que se abstuvo cuando el T90 programado era 8,120 s y 322 indicó 7,341 s. Es un error de clasificación del tiempo, distinto de dar una cifra sin cruce.

Se entrenaron ocho redes con 5.709 perfiles y 71 cuartetos completos. Una mano de entrenamiento perdió el registro tras recomprimir. Se seleccionó el paso con 1.915 perfiles y 24 cuartetos. Las series 149, 155 y 161 se usaron para desarrollo y la 167 para calibración. No se usó la reserva 2.1.5. Se verificaron 24 pruebas y [53 relecturas](Paridad323.json) desde MP4, incluidas las 12 diferencias de admisión. La discrepancia temporal máxima entre lecturas por lotes y directas fue inferior a 0,002 ms.

Se solicitó revisión metodológica sobre el [resumen del problema](Consulta.md) a Gemini Neon con esfuerzo xhigh y a Claude Code con Opus 5.6 y esfuerzo máximo. El cliente de Claude registró una respuesta y también una advertencia de modelo no reconocido. La identidad efectiva de Opus no pudo verificarse. Se adoptaron las pruebas de respuesta al cambio de velocidad y de colisión de desenlaces. Se evaluó la recomendación de conservar las cifras anteriores junto con otras tres políticas.

El [registro de Google Cloud](nube/Nube.json) recoge cuatro NVIDIA L4 simultáneas, 22.400 pasos y 2.867.200 presentaciones de perfiles principales, además de 134.400 cuartetos. El material de video se procesó localmente. Se estima un coste de 0,28 USD por ejecución computacional agregada y 0,29 USD al incluir esperas. El acumulado estimado asciende a 31,75 de los 100 USD autorizados, según las [tarifas de Cloud Run](https://cloud.google.com/run/pricing). La estimación no sustituye la factura ni acredita el saldo de créditos. Se retiraron los dos trabajos, el depósito y la cuenta temporal. Los servicios y permisos controlados volvieron al estado anterior.

## Cinco pruebas que priorizaría ahora

1. Comparar por separado 244, 316 y 322 en nuevas manos con color antes de codificar, H.264 y HEVC. Separar la cuantización de la pérdida de resolución de color con controles RGB, 4:4:4 y 4:2:0.
2. Entrenar una propuesta independiente sobre todo perfil geométricamente apto, incluidos los controles que hoy no reciben propuesta. Estimar por separado la existencia del cruce y la probabilidad de acertar el tiempo con error menor de medio segundo.
3. Hacer que las últimas ventanas permitan revocar una predicción anterior. Entrenar con pares que solo difieren al final. Medir si la puntuación cae ante una detención sin que se pierdan recuperaciones reales del simulador.
4. Tratar por separado las decisiones de dar un tiempo menor de 8 s, informar ≥8 s o abstenerse. Comparar el límite superior calibrado con el cuantil interno actual y vigilar las nuevas clasificaciones erróneas.
5. Capturar desde iPhone el mismo episodio por dos rutas, imágenes entregadas por la cámara y archivo guardado. Registrar marcas temporales y exposición, usar consentimiento y referencias independientes y reservar personas completas para la evaluación.

Todas las mediciones son experimentales en simulación. Quedan pendientes las pruebas con videos reales y referencias independientes. Esta ronda no demuestra validez clínica ni superioridad frente al conteo humano.
