# Capilar 240–244 · ¿Cuándo confiar en la recuperación del color?

[Panel interactivo](Panel.html) · [1.920 lecturas](Tomas.csv) · [Protocolo previo](Protocolo.md) · [Cómo reproducir la prueba](Reproducir.md)

**Adopto el 244 como referencia para el próximo ensayo de investigación.** Satisface los criterios fijados frente al 232. El 238 seguirá como competidor por su mejor error medio en el examen nuevo. Se conservan las aplicaciones instaladas. Estos resultados se refieren a videos simulados. La precisión en pacientes sigue sin determinarse.

## Qué se midió

El T90 cuenta desde el inicio estimado de la retirada del operador hasta recuperar el 90 % del cambio de color del pulpejo. El análisis es retrospectivo y decide a los 9,9 s de esa retirada. El programa muestra «≥8 s» solo si estima al menos ese tiempo y acepta el cruce. Un video sin evidencia suficiente queda sin cifra. El archivo de investigación conserva el valor numérico para evaluar el error.

Una cifra válida requiere que la simulación tenga cruce y que la decisión se emita después de alcanzarlo o en ese mismo instante. Una emisión anterior o en un control es un falso positivo (FP). Un acierto exige además un error absoluto estrictamente menor de 0,50 s. La cobertura incluye en el denominador todas las recuperaciones, también aquellas sin registro utilizable. El error absoluto medio se calcula entre las válidas.

## Examen 245

El [banco nuevo](banco/README.md) contiene 240 manos simuladas, 864 recuperaciones y 1.056 controles. Se obtuvieron 1.902 perfiles. Las 18 pérdidas de seguimiento se conservaron en el análisis. Las semillas, claves y huellas de archivo están separadas de los bancos anteriores. Los videos pertenecen a la misma familia de simulación. Las variantes de una mano están correlacionadas.

| Motor | Válidas / 864 | Cobertura | Aciertos | Aciertos entre válidas | Error medio | FP |
|---|---:|---:|---:|---:|---:|---:|
| 232, referencia previa | 207 | 23,96 % | 190 | 91,79 % | 0,2126 s | 0 |
| 238 | 210 | 24,31 % | 196 | 93,33 % | 0,2071 s | 0 |
| Acuerdo entre plazos | 212 | 24,54 % | 195 | 91,98 % | 0,2111 s | 0 |
| **244** | **213** | **24,65 %** | **196** | **92,02 %** | **0,2102 s** | **0** |

El 244 acertó en el **22,69 % de todas las recuperaciones**. Obtuvo una cifra válida en 85 de 240 manos. De 17 errores de al menos 0,50 s, nueve se adelantaron y ocho se retrasaron. Ninguno alcanzó un segundo. Los seis tiempos añadidos frente al 232 corresponden a cinco manos y su error medio fue de 0,1282 s. Las 207 cifras compartidas se conservaron exactamente. La ganancia en error medio procede de la composición de las admisiones.

Cinco de los seis aciertos adicionales provienen del acuerdo anterior. La nueva regla añadió un acierto en una recuperación simulada de 1,46 s. En 210 tiempos comunes con el 238, el 244 acertó 194 y el 238 acertó 196. Entre los tres tiempos que solo aceptó el 244 frente al 238, acertó dos. Esta comparación explica el empate final.

| T90 simulado | Recuperaciones | Aciertos 232 | Aciertos 238 | Aciertos 244 | Válidas 244 |
|---|---:|---:|---:|---:|---:|
| Menos de 3 s | 136 | 59 | 61 | 62 | 68 |
| De 3 a menos de 6 s | 152 | 34 | 34 | 34 | 36 |
| De 6 a menos de 8 s | 480 | 94 | 98 | 97 | 106 |
| 8 s o más | 96 | 3 | 3 | 3 | 3 |

En las 651 recuperaciones sin cifra, el primer obstáculo fue el cruce en 512, la meseta en 91, el tiempo en 29, la geometría en 10, el seguimiento en ocho y el desacuerdo entre indicadores en una. Estas son las primeras condiciones incumplidas según el orden de la regla. Pueden coexistir otras causas.

En el reto específico de rellenos lentos, con contraste base se admitieron 9/192 y al aumentar el contraste se admitieron 79/192. La diferencia orienta a estudiar cómo se conserva el contraste en la captura. Es una intervención del simulador. Aumentar la saturación de un archivo real podría alterar también el ruido y los reflejos.

## Incertidumbre y controles

Con 30.000 remuestreos bayesianos por mano dentro de cada grupo, frente al 232 el intervalo central del 95 % del cambio de cobertura fue de +0,22 a +1,46 puntos porcentuales. Para el error medio fue de −0,0076 a +0,0011 s. La evidencia de un menor error medio es débil. La ventaja de cobertura descansa en cinco manos y el remuestreo solo vuelve a ponderar las ya observadas. Cero falsos positivos observados deja incertidumbre sobre su frecuencia futura.

| Histórico separado | Válidas / 6.944 | Aciertos | Error medio | Errores ≥1 s | FP |
|---|---:|---:|---:|---:|---:|
| 232 | 1.648 | 1.545 | 0,1999 s | 9 | 4 |
| 238 | 1.657 | 1.554 | 0,1985 s | 8 | 4 |
| Acuerdo | 1.660 | 1.556 | 0,1996 s | 9 | 3 |
| 244 | 1.666 | 1.562 | 0,1995 s | 9 | 3 |

Se comprobaron los FP individualmente en 15.936 lecturas históricas por motor, con 15.168 claves diferentes por las variantes de compresión. Los tres FP del 244 ya aparecían en los otros tres comparadores. En 17.856 lecturas por motor, contando el examen, ninguna identidad de FP es nueva. [Relectura de 40 MP4](Relectura.json) con admisiones idénticas y diferencias por debajo de una milésima de segundo.

## Cinco ciclos

1. **240 · Verde y reposo.** Se contrastó el cambio de logaritmo del verde directo con el halo y tres referencias de falange. Como [análisis secundario](Optica245.json), exigiendo tres de cinco señales y la misma calidad, usar el último segundo como referencia produjo 767 FP y 209 aciertos. El reposo previo produjo 188 FP y 167 aciertos. El verde sirve como información complementaria. Las columnas «verde» y «cola» del CSV corresponden a los comparadores originales, el segundo con una sola referencia de falange. La prueba secundaria iguala los cinco canales en ambos brazos.
2. **241 · Ubicación.** Se agregaron 127 puntos registrados en 25 zonas, con desplazamientos de la región, variación de amplitud y dos ventanas de persistencia. En una [prueba de seguimiento independiente](tejido/README.md) con fotografías de 40 personas y movimiento generado, el error de posición con reflejos pasó de 0,285 a 0,252 píxeles. La cuadrícula aceptó dos oclusiones parciales de 40 frente a una con los anillos. En 18 videos dorsales, el cambio medio del verde ante una transformación aumentó de 0,00162 a 0,00300. El rastreador nativo de 25 zonas queda experimental. El lector emplea la retícula derivada del registro anterior.
3. **242 · Sensibilidad.** Ocho redes de cuatro familias entrenadas en cuatro GPU L4 con 6.285 ejemplos de desarrollo y 1.915 de selección, en 25.600 pasos. El especialista en verde mejoró de 303 a 438 aciertos de 862 con una rampa negativa de verde, frente al control de la misma generación. También produjo un control nuevo con probabilidad alta en esa intervención. Esas salidas preceden a la decisión final. [Diseño y pruebas de perturbación](nube/README.md).
4. **243 · Cruce y estabilización.** Se estimaron por separado el cruce, el cruce frente a detenciones, la recuperación terminal y la probabilidad de acertar el tiempo. La meseta experimental requiere cruce, un déficit final absoluto ≤5 % y un rango ≤2 % en cinco ventanas. Puede haber T90 sin meseta. Calibración por exclusión de campañas de desarrollo. [Aportes de Opus y Gemini](Colaboracion.md).
5. **244 · Admisión.** Se mantuvo el acuerdo a tres plazos. Se exigió un margen de seguridad en desarrollo para añadir mediciones sin reabrir vetos del acuerdo al 232. La corrección de reloj bajó el error medio, pero perdió un acierto de desarrollo y se desactivó. El [resultado de desarrollo](Desarrollo244.json) y los pesos se [sellaron](Sello.json) antes de puntuar el examen. El algoritmo obtuvo los once criterios predefinidos. La reserva 2.1.5 quedó aparte.

## Qué probar después

* **Coherencia de las probabilidades.** La cabeza neuronal limita la probabilidad de meseta por la de cruce. La calibración logística posterior las estima por separado. En 214 de 1.902 perfiles, incluida una de las 213 cifras, invirtió ese orden. En una [prueba posterior](Revision245.json) promediar ambas probabilidades solo cuando estaban invertidas mejoró el Brier de meseta de 0,11547 a 0,11498 y empeoró el de cruce de 0,11407 a 0,11435. Conviene aprender la probabilidad condicional de estabilizarse dado el cruce. Las salidas originales se mantienen intactas.
* **Proteger contra falsos finales.** Las tres falsas admisiones históricas tenían probabilidad de cruce estimada superior al 97 % y margen óptico final negativo. Exigir tres apoyos espaciales retiraría dos de esos errores y perdería 47 aciertos del examen nuevo. Probar un modelo de fiabilidad de la referencia con oclusiones parciales y ganancia de cámara conocida en un banco independiente.
* **Reconocer lo indistinguible.** Una recuperación de 6,898 s y una detención produjeron archivos idénticos. El lector se abstuvo en ambas por geometría. Es una limitación de la información disponible. Hace falta una prueba externa con videos reales de pulpejo, referencia independiente, varios operadores, cámaras y guantes, con énfasis en el bajo contraste y en 6–8 s.

La [ejecución de Google Cloud](nube/Nube.json) se estima en USD 0,4347 con espera y USD 26,7188 acumulados desde el ciclo 77, sujetos al cierre de facturación. [Cierre de recursos y permisos](nube/Cierre.json). El paquete contiene las lecturas sintéticas y los pesos. El visor y los videos personales se mantienen fuera del paquete.
