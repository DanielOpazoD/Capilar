# Capilar 516–520 · Del tejido al T90

**Se conserva 496 como referencia experimental.** El candidato 520 aumentó la cobertura, pero introdujo un falso positivo y una falsa prolongación. Todos los resultados se refieren a simulaciones. No se modifica la aplicación de iPhone. [Abrir el panel interactivo](Capilar520.html) · [Reproducción](Reproducir.md) · [Plan de examen](Plan520.md).

## Examen principal

Las 48 manos nuevas aportan cada una una recuperación, una detención en 89 o 89,5 % y una toma sin blanqueamiento, cada una en RGB sin pérdida, CRF18 y CRF28. Son 432 archivos, 431 contenidos distintos. Hay 144 recuperaciones y 288 controles. En el único par idéntico el lector se abstuvo en ambos. La mano es la unidad independiente de remuestreo.

| Indicador | 496 | 514R | 520 | Solo vía regional adicional |
|---|---:|---:|---:|---:|
| Respuestas en recuperaciones | 53/144 | 55/144 | 56/144 | 54/144 |
| Aciertos útiles | 34/144 | 35/144 | 36/144 | 35/144 |
| Aciertos entre respuestas a recuperaciones | 64,2 % | 63,6 % | 64,3 % | 64,8 % |
| Aciertos de 8 a 8,5 s | 12/54 | 12/54 | 13/54 | 13/54 |
| Falsos positivos en controles | 6/288 | 7/288 | 7/288 | 6/288 |
| Falsas prolongaciones | 3/72 | 4/72 | 4/72 | 3/72 |
| Cifras cortas en T90 ≥8 s | 6/72 | 6/72 | 6/72 | 6/72 |

Un acierto exige confirmar después del cruce físico y, para T90 menor de 8 s, una cifra con error absoluto inferior a 0,5 s. Desde 8 s se pide un aviso ≥8 s. Los lectores conservan las mismas 26 cifras del lado correcto, 16 dentro de tolerancia, con error medio absoluto de 0,460 s. El cambio en aciertos entre respuestas de 520 frente a 496 tiene un intervalo de remuestreo del 95 % de −3,17 a +3,22 puntos porcentuales. La precisión no mejoró de forma concluyente.

Las cuatro nuevas decisiones fueron avisos. La regla heredada de 514R acertó en 8,90 s y falló en una detención y un T90 de 7,83 s. La vía regional acertó en 8,07 s solo en RGB sin pérdidas. En desarrollo, los cuatro aciertos incrementales de la vía regional eran CRF18. Esa ganancia en comprimidos no se reprodujo en el examen principal. [Cambios por archivo](Revision520.csv) · [Comparación completa](Comparacion520.csv) · [Criterios e intervalos](Resultados520.json).

## Qué aprendimos

1. **516.** Incluso usando las curvas verdaderas, el voto de una mayoría ponderada habría dado por terminadas 16 de 48 detenciones. La curva agregada de la malla óptica redujo el error medio absoluto de 0,588 a 0,507 s frente a la mediana de tiempos en los mismos 118 archivos. Las 13 zonas del generador y los 25 parches de imagen son representaciones diferentes. [Análisis](Huella520.json).
2. **517.** En 383 tomas con soporte completo, la mediana del número efectivo de celdas fue 24,99 de 25, calculada como el inverso de la suma de los pesos normalizados al cuadrado. La atención promedio apenas discrimina regiones. [Redes](Red517.md).
3. **518.** La concordancia de los relojes puede reflejar el mismo error. El veto nuevo solo afecta a la ampliación regional. La regla heredada pudo saltarse esa corroboración. [Análisis de los relojes](Comun518.md).
4. **519.** En 282 de 288 pares comprimidos con soporte común, la reconstrucción redujo el error de contraste de 0,01423 a 0,01279, un 10,1 %. Mejoró en las 47 manos evaluables. El error es de contraste logarítmico, no está expresado en segundos. [Medición](Restauracion519.json).
5. **520.** En las 108 recuperaciones de 7 a 8,5 s el reloj interno de 517 redujo el error de 0,357 a 0,316 s frente al reloj 512. El intervalo del cambio por mano incluye cero, de −0,170 a +0,037 s. Separó correctamente el lado de los 8 s en 78/108 frente a 79/108 y ordenó correctamente 134/144 pares de recuperación y detención frente a 136/144. Son diagnósticos internos, distintos de las respuestas finales. [Pares](Pares520.json) · [Efectos por mano](Diagnostico520.json).

## Réplica y decisión

[520R](Plan520R.md) aplica la vía regional a todas las abstenciones de 496, sin la ampliación heredada. Se fijó tras conocer el fallo del candidato, sin cambiar los pesos ni umbrales. Sobre otras 24 manos, las 216 decisiones de 520R fueron idénticas a las de 496. Los dos lectores respondieron en 31/72 recuperaciones, acertaron en 16/72 y produjeron un falso positivo en 144 controles, cinco falsas prolongaciones y tres cifras cortas. La réplica evitó errores adicionales y tampoco ganó cobertura. [Resultados de réplica](Resultados520R.json) · [Registro](Comparacion520R.csv).

Como comprobación secundaria, en los 216 archivos de la serie histórica 514R el candidato completo obtuvo 15 aciertos frente a 13 de 496. Es una regresión en una serie previamente estudiada y se informa aparte. [Regresión histórica](Replica520.json).

La próxima prueba debería distinguir una observación fiable de una mera zona visible. Proponemos ocluir o degradar solo una zona, conservar idénticas las otras y exigir que su peso disminuya. Comparar con pesos uniformes y con el modelo de restauración sin atención. Incluir controles con iluminación local variable y una evaluación externa en iPhone con referencia independiente antes de cualquier transferencia al uso real.

## Verificación

Pasaron 46 pruebas locales, incluidas 19 del generador. La inferencia desde matrices reprodujo los valores comprobados y las decisiones. La relectura independiente de 38 MP4 coincidió en las respuestas y los lados, con discrepancia inferior a 0,000001 en los valores comprobados. [Paridad](Paridad520.json) · [Auditoría](Referencia520.json) · [Plan fijado para la réplica](Plan520R.md).
