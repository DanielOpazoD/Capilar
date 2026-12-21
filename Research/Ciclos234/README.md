# Capilar 234–238 | ¿Cuándo hay evidencia suficiente para dar un tiempo?

[Panel interactivo](Panel.html) · [Resultados por video](Tomas.csv) · [Protocolo previo](Protocolo.md) · [Reproducción](Reproducir.md)

**Decisión de investigación. Se conserva el comparador 232 y la aplicación instalada queda intacta.** En el examen principal, el 238 perdió dos aciertos y mantuvo el mismo falso positivo que el 232. Una segunda hipótesis, exigir acuerdo entre plazos y conservar los tiempos del 232, consiguió un acierto adicional en un lote independiente pequeño. Queda disponible como [lector experimental](lectorAcuerdo.py). Ningún resultado de esta serie valida el T90 en pacientes.

## Examen 239 de los cinco ciclos

Se procesaron 1.920 MP4 de 240 manos simuladas, con 864 recuperaciones y 1.056 controles. Se cuenta desde el inicio de retirada del operador hasta que el pulpejo recupera el 90 % del cambio de color programado. El registro es retrospectivo, con 9,9 s tras la retirada estimada. A partir de 8 s el visor solo mostraría «≥8 s» si se confirma el cruce. La ausencia de cifra nunca significa por sí sola «≥8 s».

| Lector | Cifras válidas / 864 | Cobertura | Aciertos <0,50 s | Aciertos entre cifras válidas | Error absoluto medio | FP |
|---|---:|---:|---:|---:|---:|---:|
| 220 | 194 | 22,45 % | 180 | 92,78 % | 0,1947 s | 1 |
| 232 | 195 | 22,57 % | 185 | 94,87 % | 0,1926 s | 1 |
| 238 | 194 | 22,45 % | 183 | 94,33 % | 0,1949 s | 1 |

Una cifra en un control o emitida antes del cruce verdadero es un falso positivo (FP). Las cifras válidas incluyen las que se equivocan en el tiempo. El error medio considera solo las válidas. Los aciertos del 238 son el **21,18 % de todas las recuperaciones**. En 83 de las 240 manos obtuvo alguna cifra válida. En ninguna cifra válida del examen se equivocó por un segundo o más.

| T90 simulado | Recuperaciones | Aciertos 232 | Aciertos 238 | Cifras válidas 238 |
|---|---:|---:|---:|---:|
| Menos de 3 s | 128 | 53 | 54 | 57 |
| 3 a menos de 6 s | 160 | 36 | 35 | 38 |
| 6 a menos de 8 s | 480 | 96 | 94 | 99 |
| Desde 8 s | 96 | 0 | 0 | 0 |

Con guante hubo 96 aciertos de 440 recuperaciones y sin él 87 de 424. Con tres dedos hubo 39 de 254 frente a 144 de 610 con dos. Son subgrupos descriptivos. En el reto lento, la diferencia más grande apareció al variar el contraste del tejido. Con contraste basal se acertaron 7 de 192 frente a 75 de 192 con contraste alto.

### Qué costó los dos aciertos

* Al cambiar solo el cálculo del tiempo, el 238 ganó un acierto y perdió dos en las cifras comunes. Al cambiar solo la admisión perdió otra medición correcta. Las dos modificaciones juntas llevaron los aciertos de 185 a 183. En 30.000 remuestreos bayesianos por mano y grupo, el intervalo central del 95 % del cambio de error medio fue de −1,90 a +6,50 ms. Los datos son compatibles con diferencias pequeñas en ambas direcciones.
* De 670 recuperaciones sin cifra válida, 325 quedaron con cruce incierto, 208 sin confirmación, 98 con tiempo incierto, 20 con geometría insuficiente, 13 sin seguimiento y 6 sin ventana. El motivo registrado es el punto de rechazo del programa. Un error óptico anterior puede terminar clasificado como duda temporal.
* El falso positivo fue una pausa con giro y detención al 89,60 %. El 238 informó 6,36 s. La ventana de 0,50 s lo aceptó y las de 0,25 y 1 s lo descartaron. Los tres plazos fijos dieron los mismos 183 aciertos y las mismas 194 cifras válidas. La adaptación de plazos no demostró ventaja.
* Se releyeron [31 originales](Relectura.json) por la ruta individual, incluidos cambios de admisión y errores. Se reprodujeron las decisiones con diferencia máxima inferior a 0,012 ms.

En las 15.360 lecturas por motor, incluido el examen nuevo, hay 14.592 claves distintas y varias recodificaciones del mismo material. El 232 obtuvo 1.580 cifras válidas y 1.483 aciertos, con error medio de 0,20025 s. El 238 obtuvo 1.588 y 1.490, con 0,19858 s. Los cuatro FP son los mismos para 220, 232 y 238. Todos incluyen giro y detención. El giro también es frecuente en los controles, por lo que esta coincidencia no identifica la causa. La serie histórica mezcla generaciones ya conocidas y datos nuevos.

[Resultados completos](Resultado.json) · [Desglose de errores](Desglose.json) · [Construcción del banco y cortes](banco/README.md)

## Qué aportó cada ciclo

| Ciclo | Prueba y decisión |
|---|---|
| 234 | Comparación del centro con la periferia, bordes opuestos, halo y falange en tres plazos. De los 194 tiempos válidos, 51 usaron 0,25 s, 105 usaron 0,50 s y 38 usaron 1 s. El plazo de revisión no se suma al T90. |
| 235 | Textura real de pulpejo fotografiado con deformación, movimiento, exposición y perfusión simuladas. Se separaron 30 personas para piloto y 40 para transferencia. Se usaron además 18 videos reales dorsales para probar perturbaciones ópticas. |
| 236 | Ocho redes combinaron seguimiento espacial y referencias de iluminación. En desarrollo la mejor dirección del cambio de pesos subió de 57,19 % a 94,17 % al acortar la memoria tras intercambiar el testigo contaminado. En el intercambio de halo a falange, los aciertos bajaron de 373 a 369 y los controles con alta probabilidad de cruce subieron de 32 a 38. Esas probabilidades son anteriores a la admisión final. |
| 237 | Se estimaron por separado riesgo de detención y error temporal dejando fuera campañas completas. Se descartó un piloto que usaba predicciones de un bosque ajustado sobre las mismas filas. La reserva 2.1.5 quedó fuera del ajuste. |
| 238 | Combinación de las redes, persistencia y estimación temporal con ajustes limitados. Se mantuvo aparte la óptica de alta resolución porque el rescate de posiciones añadió 253 errores geométricos. |

**Por qué importa conservar el video original.** Se recortaron físicamente 24 pares de recuperación y detención en cuatro instantes, 192 recortes en total. En 7 de 24 pares había una diferencia sostenida de color superior a 0,1 al T90 programado. Tras 0,25, 0,50 y 1 s se observó en 11, 16 y 21 pares, respectivamente. La comparación conoce ambas trayectorias. No equivale a medir una trayectoria aislada en tiempo real. Al analizar 381 pares comparables, aumentar la densidad de 13 a 127 zonas no resolvió por sí solo la falta de señal.

**Cuándo una corrección borra el propio fenómeno.** En 2.205 instantes comparables con reflejo y sin recodificación, el error medio de log verde/rojo bajó de 0,05734 a 0,00972. Con compresión fuerte y reflejo solo quedaron 95 instantes legibles de 3.040. Al extender un estímulo artificial de 0,040 hasta la referencia proximal, la corrección conservó apenas 0,0011. Con referencia lejana conservó 0,0376. Una variación uniforme del tejido y la deriva cromática de cámara llegaron a producir valores RGB idénticos en los 108 pares ensayados.

[Óptica y límites](tejido/README.md) · [Entrenamiento y controles](nube/README.md) · [Revisión con Gemini Neon](Neon.md)

## Prueba posterior de concordancia

Después de ver el falso positivo se fijó [otra regla](Concordancia.md). Se conserva el tiempo del 232 si existe y se exigen dos revisiones favorables entre tres, salvo en los rescates exclusivos del 232 frente al 220. Si el 232 se abstiene, puede entrar una propuesta del 238 con ese acuerdo. Los plazos comparten imágenes. Esta prueba no cambia la calificación del examen principal.

| Lector | Cifras válidas / 256 | Aciertos | Aciertos entre válidas | Error medio | FP en 320 controles |
|---|---:|---:|---:|---:|---:|
| 232 | 68 | 62 | 91,18 % | 0,19147 s | 0 |
| 238 | 69 | 64 | 92,75 % | 0,19774 s | 0 |
| Acuerdo | 69 | 63 | 91,30 % | 0,18962 s | 0 |

En 64 manos nuevas la cobertura pasó de 26,56 % a 26,95 %. El único rescate fue un T90 de 7,756 s medido en 7,820 s. La regla acertó 30 de los 148 rellenos entre 6 y 8 s frente a 29 del 232. El 238 acertó más en el conjunto de esta prueba y tuvo mayor error medio. Cero FP observados en un lote pequeño y emparejado deja incertidumbre sobre el riesgo futuro.

Las 576 pruebas incluyen 575 archivos distintos. En una misma mano se obtuvo un MP4 idéntico byte por byte para una recuperación de 7,323 s y una detención. Ambos permanecen en el denominador y ambos quedaron sin cifra. Se verificó que ninguna de las 576 entradas compartiera semilla, clave o archivo con los bancos anteriores.

Al aplicar la nueva regla retrospectivamente a las 15.360 lecturas se obtuvieron 1.591 cifras válidas, 1.493 aciertos y 3 FP frente a 4 del 232, sin añadir otros. La proporción de aciertos entre válidas bajó levemente de 93,86 % a 93,84 %. Uno de los casos retirados inspiró el cambio. Esa diferencia requiere réplica independiente.

[Resultados del acuerdo](Concordancia.json) · [Decisiones individuales](Extra.json)

## Siguiente prueba prioritaria

Comparar simultáneamente en grabaciones palmares autorizadas y con referencia temporal independiente la señal directa, una referencia alejada y el cambio de exposición y balance de blancos de la cámara. Registrar el inicio de retirada y la región comprimida por separado. Incluir controles con giro, reflejo y un vecino móvil. Mantener la regla de acuerdo congelada y separar por persona y dispositivo. La incógnita principal es si el color residual se puede distinguir de la iluminación en una toma real. Aún falta medir ese rendimiento.

Se usaron cuatro GPU NVIDIA L4 de Google Cloud, con 25.600 pasos y 2.457.600 presentaciones con repetición. Se retiraron los recursos temporales y se verificaron permisos y servicios. Coste estimado con espera de USD 0,42 en la ronda y USD 26,28 acumulados sobre USD 100. La facturación final puede diferir. El paquete excluye videos, fotografías originales y datos del visor privado.
