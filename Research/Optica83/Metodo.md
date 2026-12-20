# Cómo se hace la medición

El T90 es un tiempo de recuperación de color. Su referencia en esta investigación es la trayectoria de déficit del simulador. Una fecha acertada en este banco no demuestra que en una persona se observaría el mismo fenómeno, ni que el 90 % equivalga a una valoración humana.

## De la imagen al perfil

El lector anterior identifica una zona del pulpejo, estima el primer movimiento de retirada y sigue parches. Se conservan 13 puntos interiores, una referencia alrededor y otra en la falange. Son RGB y una medida de calidad en reposo y en 38 ventanas separadas por 250 ms. La primera ventana solo incluye cuadros a partir de 0,46 s y la última cierra a 9,875 s. El horizonte se refiere a tiempo desde la retirada estimada, no desde el comienzo de la película.

El modelo hereda el seguimiento de imágenes. No conoce la posición verdadera del tejido. Pérdida de registro, balance de blancos local o una sombra sobre la referencia pueden alterar todas las estimaciones a la vez. [Futuro](Futuro.md) describe cómo comprobamos la dependencia del registro del final de la toma.

## Experimento factorial

Las doce redes comparten arquitectura con dos GRU unidireccionales. La primera lee el contexto común de los parches. La segunda recibe el contexto, la media ponderada de las zonas, la dispersión de color y el tiempo desde la retirada. Tres semillas por condición. Las salidas sin supervisión específica no se interpretan.

| Redes | Qué se predice | Supervisión óptica adicional |
|---|---|---|
| 0–2 | Cruce reciente frente a otra situación | Ninguna |
| 3–5 | Cruce reciente frente a otra situación | Reposo, artefacto y déficit |
| 6–8 | Cinco estados alternativos | Ninguna |
| 9–11 | Cinco estados alternativos | Reposo, artefacto y déficit |

En todos los casos se predicen además el paso por el umbral y un desfase de la fecha. Los cinco estados separan pendiente, reciente, cruce fuera del intervalo de fechado, detención y ausencia de señal. Antes de que dos películas se diferencien, su etiqueta final puede ser distinta y la red solo puede expresar una hipótesis. La probabilidad de haber cruzado se estima de nuevo en cada ventana. No se ha impuesto monotonicidad ni se ha ajustado una función de riesgo de supervivencia.

Las redes ópticas estiman un cambio RGB de fondo en relación con el reposo inicial y las dos referencias. El objetivo es la señal en el mismo escenario sin blanqueamiento. Se aprende una escala de error con pérdida de tipo Laplace. Una cabeza adicional estima el cambio transitorio inyectado. Se penaliza que los controles ópticos cambien la evidencia acumulada de cruce. Para el déficit se usa la curva interna solo en los datos de desarrollo de 82 donde está disponible. En el examen se utiliza exclusivamente para calcular el error después de cerrar el modelo.

El selector retrospectivo incorpora una aproximación física complementaria. Invierte una curva sRGB, estima ganancia por canal en las referencias, proyecta el cambio fuera de la dirección estimada del iluminante y mide la fracción que sigue la dirección cromática inicial. La estimación es sensible al procesamiento previo de la cámara. La escala óptica describe dispersión en unidades de color o de déficit, sin equivalencia directa con un intervalo en segundos.

## Dos decisiones

El reloj de prefijos nunca toma el máximo futuro para decidir si anuncia ahora. Evalúa cada cierre y conserva solo la primera fecha que supera el corte fijado en desarrollo. El máximo sobre todas las oportunidades de error se usa **para calibrar**. Con 38 oportunidades, informar los errores de una única ventana escondería las falsas alarmas del resto. El desfase limitado a 0,50 s es respecto de la fecha propuesta. El observador externo mide la demora frente a la fecha verdadera.

El híbrido usa toda la evolución junto al comparador 82B. Combina distribuciones temporales, evidencia de detención, estimaciones de déficit, dispersión de relojes, las variables físicas y los votos previos. Clasificadores estiman cruce y fiabilidad del tiempo. Regresores estiman fecha, sesgo y fecha lenta. La revisión puede cambiar una cifra hasta 0,25 s. Nuevas admisiones o revisiones se fechan al final de la observación. La decisión temprana se audita aparte y no basta para emitir una cifra en el híbrido.

## Revisión de Fable y Gemini

Las consultas se realizaron por las interfaces locales con los identificadores solicitados para Claude Fable 5.2 en modo max y Gemini Neon en xhigh. Recibieron la definición del problema, los resultados agregados de 82B y el diseño de intervención. Las respuestas fueron críticas metodológicas previas al examen. Ambos señalaron el peligro de reconocer la receta del simulador y la necesidad de alterar el futuro. De ahí el ensayo con otro modelo de luz y una prueba de intervención en el seguimiento. También propusieron separar la evidencia de un cruce aún pendiente de un control sin señal. Quedan pendientes una descomposición dicromática calibrada con cámaras reales y una comparación explícita con un modelo de riesgo por instante.
