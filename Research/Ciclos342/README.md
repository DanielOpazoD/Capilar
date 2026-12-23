# Capilar 342–346 · Separar iluminación y recuperación

[Informe interactivo](Capilar346.html) · [Plan previo](Plan.md) · [Lectores y umbrales](Decision.md) · [Control adicional de 8 s](Control8.md) · [Reproducción](Reproducir.md)

**La corrección de la luz mejora el reloj. Sigue siendo difícil decidir, con un solo video, si el pulpejo terminó de recuperarse.** El error absoluto medio del T90 bajó de 1,33 a 0,61 s en exactamente las mismas 29 lecturas de recuperaciones con luz variable. Siete casos pasaron a ser aciertos útiles y ninguno dejó de serlo. Las 27 falsas alarmas de 334R siguieron presentes. El filtro estricto quitó 17 de ellas a costa de 11 lecturas válidas. No obtuvimos más cobertura temporal sin nuevas falsas alarmas.

## Examen principal con luz variable

100 manos sintéticas nuevas aportan una recuperación, una detención y un control sin señal. Un acierto útil requiere haber alcanzado el T90 al emitir, error absoluto menor de 0,5 s y lado correcto de 8 s. La cobertura cuenta los tiempos emitidos después del cruce entre todas las recuperaciones, incluso cuando son imprecisos. El error medio se calcula únicamente en esas lecturas. Una falsa alarma corresponde a una emisión sin cruce o antes de él. Las 27 de 334R ocurrieron en las 100 detenciones. No hubo alarmas de 334R en las 100 escenas sin señal.

| Lector | Aciertos útiles de 100 | Cobertura | Error absoluto medio | Errores ≥1 s | FP de 200 | FP nuevos |
|---|---:|---:|---:|---:|---:|---:|
| 334R | 8 | 29 % | 1,33 s | 15 | 27 | — |
| Solo tiempo | **15** | **29 %** | **0,61 s** | 7 | 27 | 0 |
| Estricto | 10 | 18 % | 0,59 s | 3 | **10** | 0 |
| Amplio | 13 | 23 % | 0,61 s | 4 | 11 | 1 |
| Libre | 25 | 48 % | 0,70 s | 12 | 24 | 14 |

El criterio de cero alarmas nuevas se controla por identidad. Por ejemplo, la red libre bajó el total de 27 a 24, pero retiró 17 e introdujo 14 distintas. Los modos de solo tiempo y estricto heredan las admisiones o un subconjunto de ellas. Su ausencia de novedades es una propiedad de diseño. No prueba que puedan reconocer por sí solos una recuperación.

El cambio de tiempo fue el único que cumplió la regla inicial de selección. La familia histórica pasó de 4 a 7 aciertos útiles en 50 recuperaciones y Hill de 4 a 8 en 50. El 95 % central de 10.000 remuestreos pareados por mano fue de +3 a +12 aciertos por 100, frente a −3 a +7 del modo estricto. Es incertidumbre dentro del simulador compartido. La comprobación adicional del lado de 8 s limita la interpretación de ese resultado.

| Condición | 334R | Solo tiempo | Estricto |
|---|---:|---:|---:|
| Gradiente horizontal | 4/50 | 9/50 | 6/50 |
| Luz con rebote | 4/50 | 6/50 | 4/50 |
| Con guante | 3/53 | 8/53 | 5/53 |
| Sin guante | 5/47 | 7/47 | 5/47 |
| T90 desde 6 s | 0/60 | 2/60 | 1/60 |
| T90 entre 7,5 y menos de 8 s | 0/20 | 0/20 | 0/20 |
| T90 desde 8 s | 0/20 | 1/20 | 1/20 |

Cada fila cuenta aciertos útiles en su subgrupo. Se solapan. En los 200 gemelos sin rampa adicional, solo tiempo mantuvo 13 aciertos de 100 y cero alarmas, pero el error medio empeoró de 0,349 a 0,369 s. En el examen completo de 500 videos, los aciertos pasaron de 21 a 28 sobre 200 recuperaciones, con 45 tiempos válidos en ambos, y el error de 0,979 a 0,526 s. El modo amplio añadió dos alarmas nuevas en el examen y otras dos en el archivo. Se descarta su apertura automática.

## Qué aprendimos sobre el color

- En 200 pares idénticos antes de añadir la perturbación, la distancia media entre las curvas de contraste pasó de **4,07 a 0,84** unidades de 100 × log(G/R), una reducción del **79 %**. En 100 nulos, la magnitud media del contraste espurio bajó de 3,04 a 1,86. El cambio de luz entre variantes desplazaba el tiempo estimado por la red en 0,66 s de media y con corrección en 0,50 s.
- Frente a la ganancia añadida, el error del cociente cromático fue 4,18 sin corrección, 1,61 con testigos exteriores, 1,02 con la falange y 0,71 combinando ambas referencias. Las cifras están en escala logarítmica. En el control inverso, intervenir solo la referencia exterior hizo caer de 11 a 0 los aciertos estrictos sin rampa, con cero lecturas. Se abstiene ante esa contradicción.
- Al aislar el reloj y asumir que se sabe que hubo recuperación, acertó con error menor de 0,5 s en 37/100 con color observado, 48/100 con corrección, 50/100 con la ganancia programada y 29/100 usando la corrección de otra mano. Los errores fueron 0,97, 0,81, 0,74 y 1,30 s respectivamente. Esta comparación entre redes aísla mejor el efecto de la corrección. El contraste con 334R cambia también arquitectura y entrenamiento.
- En los 60 lentos el reloj corregido aislado acertó 25 tiempos dentro de medio segundo. La cadena de solo tiempo entregó seis lecturas y dos aciertos útiles. El primer número supone conocer el desenlace. Los otros reflejan lo que el sistema realmente autorizó.
- La red ordenó correctamente **94/100** pares con luz variable, con 18/20 en detenciones al 89,9 %. Al comparar recuperaciones y detenciones de todas las manos el área bajo la curva ROC fue 0,743. El orden cambia con la mano. Hubo seguimiento en las 100 recuperaciones, referencias suficientes en 75 y 48 superaron el veto entre estas. Solo 18 coincidieron con la admisión de 334R y sus demás condiciones.

## Regresión histórica y límite de 8 s

En los 250 videos previos de referencia, el modo estricto retiró 14 de las 19 alarmas originales sin crear otras. Los aciertos pasaron de 7 a 8 y la cobertura de 24 a 17 por 100. Sobre las 850 películas completas, retiró 73 de 84 alarmas y perdió 12 aciertos netos. La ampliación introdujo dos alarmas en escenas con movimiento, sin ganancia añadida, al detenerse en el 89 % y el 89,5 %.

En ese archivo completo, solo tiempo pasó de 52 a 54 aciertos útiles conservando 136 lecturas entre 400 recuperaciones. Ganó 27 aciertos y perdió 25. El error bajó de 1,11 a 0,87 s. A la vez, clasificó equivocadamente como ≥8 s **20 casos nuevos** entre las recuperaciones con un T90 real simulado inferior a 8 s. Catorce ocurrieron con señal amplificada a 3,25×. Los errores en la dirección inversa pasaron de 9 a 1. Esta regresión impide aceptar sin reservas el criterio inicial.

**Control posterior al examen.** Se conservó la lectura completa de 334R ante desacuerdo sobre la categoría de 8 s. En los datos ya vistos se obtuvieron 14 aciertos útiles de 100 con luz variable, frente a 8 de 334R. Se conservaron también los dos errores de 334R que subestimaban recuperaciones desde 8 s. Es una comprobación exploratoria. Se definió la [prueba adicional](Control8.md) antes de examinar otras 40 manos.

### Prueba adicional con 160 videos

La comparación incluye las mismas 40 manos a las dos intensidades, cada una con una recuperación y una detención por intensidad. Esta réplica es independiente por identidad pero comparte simulador. La regla protegida y su criterio se fijaron en [Control8.md](Control8.md) después de abrir el primer examen. Las demás variantes son comparaciones secundarias.

| Intensidad | Lector | Aciertos de 40 | Lecturas de 40 | Error medio | FP de 40 detenciones | Clasifica ≥8 s erróneamente |
|---|---|---:|---:|---:|---:|---:|
| 1× | 334R | 4 | 9 | 1,36 s | 9 | 0 |
| 1× | Solo tiempo | 3 | 9 | 0,65 s | 9 | 1 |
| 1× | Protegido | 3 | 9 | 0,77 s | 9 | 0 |
| 3,25× | 334R | 9 | 23 | 1,13 s | 14 | 0 |
| 3,25× | Solo tiempo | 4 | 23 | 1,12 s | 14 | 3 |
| 3,25× | Protegido | 3 | 23 | 1,31 s | 14 | 0 |

**No se replicó la mejora.** La protección evitó reclasificaciones pero mantuvo dos errores de 334R en la dirección contraria a intensidad amplificada. El filtro estricto retiró 14 de las 23 falsas alarmas sin añadir otras, a costa de pasar de 32 a 23 lecturas y de 13 a 7 aciertos sobre 80 recuperaciones. No se promovió un nuevo lector.

### La misma recuperación parece más lenta cuando hay más contraste

En el análisis exploratorio posterior se aislaron las dos estimaciones de la red de tiempo de cada mano, incluso si no se autorizaba una lectura. Hubo 38 pares de recuperaciones con seguimiento en ambas condiciones. Los otros dos carecían de inicio concordante en al menos una variante. En los 38 pares el estimador situó la retirada en el mismo instante para ambas amplitudes. El T90 programado tampoco cambió.

- Con la corrección de luz, la red **retrasó su estimación en 35 de 38 pares** al aumentar el contraste. La diferencia media con signo fue +1,39 s y la absoluta 1,45 s. El sesgo frente al T90 programado pasó de −0,56 s a +0,83 s.
- Sin corrección, el retraso se observó en 34 de 38 pares. El desplazamiento medio con signo fue +1,15 s. Hay sensibilidad a la amplitud en ambos relojes. No se puede atribuir todo el deterioro al estimador de iluminación.
- El reloj corregido aislado tuvo menos error absoluto a 3,25× que a 1× sobre los pares completos. La pérdida de aciertos entre las lecturas autorizadas también depende de qué casos admite 334R y de la dirección del error, especialmente en 8 s.

**Decisión para la siguiente ronda.** Mantener 334R como comparador y guardar la referencia de iluminación aprendida como componente experimental. Entrenaría con parejas de la misma mano, el mismo T90 y contraste variable, midiendo por separado amplitud inicial, forma normalizada, incertidumbre y tiempos de las zonas. Exigiría estabilidad del reloj al cambiar solo la amplitud, sensibilidad al cambiar solo el tiempo y cero falsas alarmas nuevas en manos por abrir. La primera prueba debe conservar también los aciertos cerca de 8 s. Los bancos abiertos de esta serie quedan para diagnóstico y regresión.

## Cómo se hicieron los cinco ciclos

1. **342 · Reconstruir la luz.** Se usa la geometría de 334R. Una malla de 209 posibles testigos fuera del centro se sigue con textura roja y flujo óptico. Se descartan puntos próximos al objetivo, con color compatible con piel según una regla simple o cercanos al límite digital. Se combinan cuatro sectores y 15 puntos de la falange con una regresión robusta de ganancia por canal. Son referencias candidatas. El filtro de color no asegura que todas sean independientes del dedo ni del operador.
2. **343 · Contrafactual.** Para cada uno de los 127 puntos del disco se calcula el color esperado si conservara el color de reposo con la ganancia estimada. Se resta en escala logarítmica y se resumen tres anillos en 38 ventanas de 250 ms. El reposo sirve para reconstruir el aporte de la luz. El T90 de referencia sigue anclado al proceso simulado. Se intervienen aparte los testigos exteriores, dejando el pulpejo intacto.
3. **344 · Separar los objetivos.** El T90 se programa sobre el déficit ponderado de 13 zonas desde el comienzo de la retirada. La señal óptica ideal se aproxima con 320 muestras antes de deformación y cámara. El lector solo recibe características del video. Las 400 identidades sintéticas tienen prefijos decodificados distintos. En cada una coinciden, hasta el cuadro de retirada incluido, las cuatro versiones comparables. La quinta es un control sin cambio del tejido. La toma individual de iPhone que inspiró el perfil original no aporta verdad temporal.
4. **345 · Aprender con pares.** Se entrenaron cuatro redes con corrección y cuatro de control, con las mismas semillas, 33 variables y una coordenada temporal. Cinco bloques de convolución residual dilatada comparten la representación entre cuatro tareas. La red estima déficit, señal óptica ideal, evidencia de haber cruzado y tiempo condicionado al cruce. Se penaliza que la iluminación cambie el tiempo estimado y se compara la evidencia entre recuperación y detención. La selección de época y los umbrales comparten la calibración. La salida de evidencia no es una probabilidad calibrada.
5. **346 · Intentar refutar.** Se usaron 240 manos de ajuste, 60 de calibración y 100 de examen. Los 500 videos del examen contienen 100 recuperaciones, 100 detenciones y 100 nulos con luz variable, más las mismas 100 recuperaciones y 100 detenciones sin la rampa añadida. El rebote y el gradiente espacial, así como los tres niveles H.264, se reservaron en esta campaña. Se añadieron 850 videos previos como regresión. El examen retiene el generador común y la cinética de dos familias. No demuestra transferencia entre cámaras reales.

## Controles de integridad y límites

El [sello del candidato](Sello346.json) fija el código de inferencia, los pesos y la política antes de puntuar. El verificador del archivo detectó que la primera lectura del adaptador apuntaba a 334 en vez de 334R. Se corrigió la importación y se comprobó la coincidencia del tiempo, inicio, emisión, intervalo y lado con el CSV histórico de las 850 películas. No se modificaron los pesos ni la política.

Las 12 películas releídas individualmente coincidieron en sus decisiones con el procesamiento por lotes. La diferencia temporal máxima fue inferior a una millonésima de segundo. Se volvió a probar el MOV corto disponible. El lector estricto se abstuvo porque no detectó una retirada válida. La grabación empieza con el contacto en curso y carece de la cola de casi diez segundos que requiere este análisis. No cuenta como acierto ni como error con una referencia humana. No se añadieron capturas directas del iPhone. El motor Swift queda intacto. No hay validación clínica.

**Revisión independiente.** Gemini Neon con esfuerzo xhigh propuso perturbar las referencias y comprobar qué ocurre si divergen la falange y el exterior. La consulta a Claude con identificador Opus 5.6 y esfuerzo máximo recomendó el veto, los controles detenidos, la luz de otra mano y una intervención sobre el fondo. El cliente de Claude avisó que no reconocía el identificador aunque la respuesta de uso lo registró. No pude verificar la versión efectiva. Las consultas se limitaron a un resumen técnico sin imágenes ni datos personales. El cómputo de esta serie se hizo en el Mac sin lanzar recursos de Google Cloud y sin usar la reserva 2.1.5.
