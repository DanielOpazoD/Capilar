# Capilar 336–340 · Qué llega del tejido al video

[Informe interactivo](Capilar340.html) · [Protocolo previo](Protocolo.md) · [Reproducir el análisis](Reproducir.md)

**Decisión.** Se adopta **334R como base de investigación** y se conserva 244 como comparador. El nuevo ensayo descarta una mejora general del rendimiento en estas condiciones. En el banco principal se obtuvo un tiempo adicional, los mismos siete aciertos y las mismas 19 falsas alarmas. El motor que informa el T90 en el iPhone se mantiene. La novedad en el teléfono es una herramienta de calibración opcional.

El resultado más importante aparece al cambiar solo la evolución del color de la escena. En 100 detenciones hubo **1 falsa alarma sin la rampa y 19 con ella**. El número de aciertos útiles entre 100 recuperaciones fue 7 en ambas condiciones. Esta comparación es reproducible en el simulador. Una sola toma de iPhone no establece cuánto del cambio de color de la zona vecina procede de iluminación, procesamiento de cámara o tejido.

## 336 · Qué aportó la grabación

Se decodificaron 109 cuadros de un MOV vertical de iPhone. La traza revisada identifica el pulpejo y una zona vecina en 52 cuadros con marcas temporales verificadas dentro de 2 ms, entre 1,90 y 3,60 s del archivo. El dedo ya estaba en contacto al comenzar. Faltan reposo inicial y una cola suficiente para establecer el T90 físico. La toma se considera desarrollo, sin referencia independiente, y queda fuera de las cifras de precisión.

En el tramo visible de 1,70 s, la posición común cambió aproximadamente −2,5 % del ancho de la imagen por segundo en horizontal y −0,8 % en vertical. La razón de color final a inicial en la zona vecina fue aproximadamente 0,98, 0,94 y 0,90 para rojo, verde y azul. En la pequeña región central, el 64,8 % de las muestras de rojo quedó en 252 o más sobre 255. Ese umbral señala cercanía al techo digital. No demuestra saturación del sensor.

## 337 · Reconstrucción y control óptico

El simulador reproduce un desplazamiento con fluctuación y una ganancia global por canal interpolada con constante de 0,5 s. Tras 1,70 s se mantiene la deriva acumulada y la ganancia alcanzada. Se estimaron las razones con cuadros pares. El error absoluto medio de los tres canales relativos en los cuadros impares pasó de 4,393 a 0,650 puntos porcentuales antes del redondeo. Las muestras próximas están correlacionadas. La duración, la dispersión del movimiento y el escenario de luces altas usan la secuencia completa.

Se comprobó también la rampa redondeada después de codificar y decodificar un patrón digital de textura fija con el color inicial de la zona testigo.

| H.264 | Error sin rampa | Error con rampa |
|---|---:|---:|
| CRF 18 | 4,35 pp | 1,09 pp |
| CRF 25 | 4,74 pp | 1,08 pp |
| CRF 32 | 4,46 pp | 1,56 pp |

El resultado mide la fidelidad del cambio relativo de la zona vecina en esta toma. Queda pendiente comprobarlo entre personas y dispositivos. Los videos sintéticos son reducidos, a 30 Hz, con conversión 4:2:0 del generador histórico. No se replican la resolución, la matriz de conversión de color exacta ni toda la cadena del iPhone. El perfil principal aisló deriva y ganancia. En ese perfil casi no se reproduce el rojo alto del centro. La rama de luces altas lo ensaya aparte y produce un promedio de 61,8 % después de decodificar sobre la región central aproximada. El área y el momento de muestreo difieren de los de la toma. [Perfil](Perfil336.json) · [Prueba de patrón](Patron336.json)

## 338 · Tres preguntas diferentes

Se generaron 850 videos de 50 manos sintéticas nuevas. En cada familia hay diez manos por tramo. Se utilizaron 26 manos con guante de operador simulado y 24 sin él. Las familias comparten anatomía, renderizado y codificador. Una emplea curvas históricas simples, dobles o con pausa. La otra usa curvas de Hill con latencia, escala y exponente propios para cada zona. Cada recuperación tiene un gemelo con la misma presión y retirada que se detiene al 82, 88, 89, 89,5 o 89,9 %. Se añadieron 50 controles con retirada, foco móvil y sin señal del tejido objetivo.

1. **Cuándo llegó al 90 % la recuperación programada.** Se verifica por cuadro con el déficit ponderado de 13 zonas. Es la etiqueta primaria. El origen es la retirada del operador. Se limita la presentación a ≥8 s y se observa hasta 9,9 s desde la retirada estimada.
2. **Cuándo cruzó el color ideal.** Se mide el promedio ponderado de 100 × log(G/R) sobre el tejido bajo luz fija, con reposo conocido y antes de introducir oclusión, ruido o códec. Se contrastó la aproximación de 320 puntos con todos los píxeles. Solo una de 400 clasificaciones de cruce cambió. Se informa el cálculo completo. En señal nominal, los 100 cruces tienen menos de 0,5 s de diferencia y el sesgo medio es −0,034 s. En **19 de 100 detenciones** el color ideal llega al corte a pesar del déficit programado. Al amplificar el contraste 3,25 veces, 59 de 100 recuperaciones difieren en al menos 0,5 s y otras cuatro quedan sin cruce óptico. La relación entre déficit y color es no lineal. No se debe asumir que aumentar contraste conserva la fecha visible.
3. **Cuándo se distinguen los archivos.** Se verificó la igualdad de los prefijos hasta la retirada en los 400 pares. En los 100 pares principales solo 15 ya presentan una diferencia persistente al T90, 84 la presentan hasta los 9,9 s y uno es idéntico hasta el final. Se exigen ocho cuadros consecutivos con una diferencia de R−G de al menos un nivel, en el mismo sentido en al menos tres puntos. Se proyectan los centros con la transformación global conocida. Los puntos fuera de cuadro se omiten. No se reconstruye la deformación local exacta. Con interpolación entera, los límites de medio y un nivel coinciden. La comparación usa ambos desenlaces y el códec puede propagar diferencias por bloques. Es un diagnóstico de imagen y no un límite demostrado de percepción.

## 339 · Referencia experimental

El comando de referencia es [base339.py](base339.py). Comprueba los sellos de 334R, usa el mismo modelo en el banco y en una sola toma y oculta las fechas internas superiores al límite en la presentación. La entrada del lector omite T, familia, cámara, contraste, operador e identidad. Se verificó la coincidencia de 22 lecturas individuales, seis con resultado, frente a los lotes. La mayor diferencia temporal fue 0,00000058 s. Las 850 filas se conservan, incluidas dos sin registro.

El criterio principal exige lectura tras el cruce, error absoluto **<0,5 s** y lado correcto de 8 s. Se cuentan todos los intentos. Los tiempos internos se puntúan aunque la pantalla de investigación se limite a ≥8 s. Se muestran errores entre las lecturas válidas para que la abstención no haga parecer mejor al modelo.

| Principal, dos familias a 1× | Tiempo en 100 recuperaciones | Aciertos conjuntos | Error medio absoluto | Error ≥1 s | Alarmas en 150 controles |
|---|---:|---:|---:|---:|---:|
| 244 | 23 | 7 | 1,30 s | 12 | 19 |
| 244 + corrección fija | 23 | 7 | 1,30 s | 12 | 19 |
| 310 | 23 | 7 | 1,30 s | 12 | 19 |
| 316 | 23 | 7 | 1,30 s | 12 | 19 |
| 334 | 24 | 7 | 1,28 s | 12 | 19 |
| **334R** | **24** | **7** | **1,28 s** | **12** | **19** |
| Siempre 8 s | 100 | 6 | 2,34 s | 62 | 150 |

| T90 programado | Intentos | Lecturas 334R | Aciertos conjuntos | Error medio entre leídos |
|---|---:|---:|---:|---:|
| <3 s | 20 | 10 | 6 | 0,53 s |
| 3 a <6 s | 20 | 6 | 1 | 1,36 s |
| 6 a <7,5 s | 20 | 6 | 0 | 2,20 s |
| 7,5 a <8 s | 20 | 2 | 0 | 2,06 s |
| ≥8 s | 20 | 0 | 0 | Sin lecturas |

La lectura adicional de 334R fue 6,57 s para un T90 programado de 7,47 s. De las 24 lecturas principales, solo ocho intervalos internos cubrieron el tiempo real simulado. El sesgo fue −1,26 s. El error medio absoluto del origen estimado fue 0,018 s en esas lecturas. La subestimación apunta al final de la recuperación. En las 100 recuperaciones se obtuvo registro en 100 y pasó la comprobación geométrica en 99. Las 76 abstenciones pasaron por el filtro de elegibilidad óptica en 70 casos y por el de cruce en seis. Una geometría admitida no garantiza identidad anatómica correcta.

## 340 · Decisión y diagnóstico

Se había fijado como señal de progreso ganar tres puntos porcentuales en **cada** familia nominal y perder como máximo dos en las versiones amplificadas, con balance positivo. Las diferencias 334R menos 244 fueron 0 y 0 puntos a 1×, −2 y 0 a 3,25×. No se cumple el objetivo. Con 10 000 remuestreos estratificados de manos completas, el 95 % central fue [0, 0] en ambos grupos nominales porque coincidieron todos los aciertos. En la familia histórica amplificada fue [−6, 0]. Cada familia tiene solo 50 manos. Con penalizaciones de 1, 5 o 20 por alarma, error de lado o error ≥1 s, 244 y 334R empataron en el grupo principal. Las categorías de daño pueden solaparse.

En las 850 películas hubo 52 aciertos conjuntos de 400 frente a 51 con 244 y 84 alarmas en 450 controles para ambos. No hubo alarmas nuevas ni retiradas. Los errores grandes subieron de 54 a 56 y los errores de clasificar un relleno ≥8 s como menor subieron de 7 a 9. Estas variantes repiten las mismas manos. El beneficio aislado con movimiento añadido fue de dos aciertos en 50 respecto de 244. No se justifica entrenar otra red sobre la misma etiqueta antes de resolver la confusión de luz y señal.

### Qué produjo las 19 alarmas principales

Son 19 de 100 detenciones, en 15 manos. Ninguno de los 50 controles sin cambio tisular produjo una alarma. Solo seis de esas 19 detenciones cruzan el 90 % del color ideal. En las 19 el T90 estimado se fechó antes del primer cuadro diferente de su gemelo. La emisión retrospectiva ocurrió después. Esta distinción evita confundir una fecha demasiado temprana con una decisión emitida en vivo.

Se compararon el mismo movimiento y tejido sin y con rampa de color. El análisis histórico estaba previsto. Tras ver los resultados, se añadieron 100 variantes de Hill y se comprobó que los originales regenerados coincidieran byte a byte. El ensayo adicional es exploratorio. En cada familia hay 50 recuperaciones y 50 detenciones.

| Familia | Lecturas sin → con | Aciertos sin → con | Alarmas sin → con | Errores ≥1 s sin → con |
|---|---:|---:|---:|---:|
| Histórica | 6 → 8 | 5 → 4 | 0 → 5 | 0 → 3 |
| Hill | 3 → 16 | 2 → 3 | 1 → 14 | 0 → 9 |
| **Ambas** | **9 → 24** | **7 → 7** | **1 → 19** | **0 → 12** |

La única alarma sin rampa desapareció y surgieron 19 distintas. La rampa reduce verde más que rojo y, por construcción, desplaza el contraste en la dirección que el lector puede confundir con recuperación. En Hill, el RGB sin pérdida produjo 27 alarmas y tres aciertos frente a 14 y tres en H.264. Se verificó la identidad del flujo RGB sin pérdida cuadro a cuadro. Eliminar la compresión resulta insuficiente para resolver el fallo.

### iPhone

El ejecutable Swift en macOS informó **cero cifras** en los 750 archivos H.264. Mostró un intervalo en las 100 recuperaciones principales y ninguno en sus 150 controles. En los 350 positivos de todas las condiciones mostró cuatro intervalos, todos con cobertura de la etiqueta y ancho medio de 3,33 s. En los 400 controles mostró cinco intervalos en las manos 7, 27 y 29. Eran variantes de cámara anterior, desplazamiento o luces altas. Se mantienen como regresiones de presentación. No se equiparan estos resultados con los de 334R.

El laboratorio Directa 334 del iPhone añade una exportación optativa 340 con cambios de RGB y pérdida media por canal, por zona y cada 250 ms. Se excluyen tramos con fallos de sincronía, oclusión, saturación y seguimiento inestable. El resumen normal excluye las series. Se comprobó la compilación iOS sin firma y se realizaron pruebas sintéticas en Mac de 58 y 1200 pares de cuadros a 1080p, incluyendo deformación y oclusión. El panel local acepta el formato 340 y descarta datos incompatibles. Esta ronda carece de una captura directa real y de pruebas en el teléfono físico.

## Qué haría ahora

1. Contrastar un patrón mate y otro de color programado en una misma toma antes y después de guardar el MOV. Medir si la variación es común a zonas sin contacto. Mantener una referencia óptica independiente del pulpejo.
2. Estimar el cambio común usando solo zonas independientes y exigir que el reloj mantenga la fecha bajo variaciones plausibles de esa corrección. Usar las 19 alarmas como pruebas de regresión. Probar otra familia de iluminación y manos nuevas antes de aceptar cambios.
3. Separar la probabilidad de que ocurriera el cruce de la precisión de su fecha. Mantener la salida incierta cuando las explicaciones de luz y recuperación sean compatibles. Mantener 334R disponible para comparar, sin habilitarlo en la app.

**Revisión y recursos.** Gemini Neon con esfuerzo xhigh sugirió separar las comparaciones de formato, amplitud y controles pasivos. La consulta a Claude con identificador Opus 5.6 y esfuerzo máximo recomendó extender el rango temporal, incorporar el reloj trivial y separar la fecha óptica. Claude devolvió una respuesta con ese identificador en el consumo, aunque su cliente avisó que no reconocía el nombre. No se pudo verificar la versión efectiva. Las consultas usaron contexto técnico sin material personal. Se ejecutó el trabajo localmente, sin trabajos nuevos de Google Cloud ni acceso a la reserva 2.1.5. Todo el rendimiento cuantificado es de investigación sintética, sin validación clínica.
