# Capilar 551 · ¿Cuándo termina el cambio de color?

[Explorar el caso del 88 %](Meseta551.html) · [Diseño inicial](Plan.md) · [Resultados](Resultados551.json) · [Tabla por mano](Curvas551.csv) · [Pruebas](pruebas551.py)

**Decisión de investigación.** Vale la pena estimar la amplitud de cada recuperación y fechar el inicio de su estabilidad. Una meseta aislada acredita estabilidad dentro de lo observable. Para inferir retorno al color previo hace falta una comprobación independiente. Se mantienen el T90 principal, el inicio en la retirada, la base experimental 544 y las etiquetas de 550. Esta prueba local no modifica la app ni entrena redes.

## El problema del denominador

El 88 % solo tiene sentido si se especifica la referencia. Puede ser una fracción de la amplitud que supuso el modelo, del cambio entre blanqueamiento y reposo, o de una variable interna del simulador. Ninguna de esas cantidades equivale directamente al porcentaje de perfusión sanguínea.

Si el modelo esperaba 100 unidades y la señal de esta toma solo cambia 88, una interpretación es que sobreestimó la amplitud. Otra es que persiste una diferencia respecto de un reposo bien medido. El problema puede estar en la óptica, el tejido o la referencia. Con el pulpejo cubierto durante el reposo, dos explicaciones pueden producir el mismo video. Una ganancia de color constante multiplica tanto el numerador como el denominador y se cancela al normalizar. Un recorte de la señal al 88 % produce un efecto distinto.

| Magnitud desde que comienza la retirada | Qué se necesita | Ejemplo del gráfico |
|---|---|---|
| T90 de la amplitud local | Blanqueamiento inicial y nivel final fiable de la misma zona | 90 % de 88 son 79,2 unidades. Se cruza a 2,05 s |
| Inicio de estabilidad | Comprobar retrospectivamente que el cambio es pequeño y persiste | Empieza a 2,76 s. Tras 1 s se puede revisar a 3,76 s |
| Regreso al color previo | Reposo observado, misma zona y óptica comparable | Si el reposo era 100, la curva plana en 88 no lo alcanza |
| T90 programado en la escala original | Referencia de 100 conocida en la simulación | La curva A nunca llega. La B, idéntica hasta 3,76 s, cruza a 4,00 s |

El gráfico utiliza una curva exponencial ideal de T90 igual a 3 s, con detención o pausa al 88 %. La pausa sirve para estudiar la posibilidad de error. Se desconoce su frecuencia en el uso previsto. El instante de confirmación se guarda aparte del instante estimado del evento.

## Qué hizo la prueba

Se releyeron las curvas programadas de [550](../Ciclos546/Metodo550.md), una por mano y condición, sin triplicar la muestra por codificación. Los 160 pares ordinarios corresponden a 96 manos de examen y 64 de réplica. Otros 32 pares tienen finales deliberadamente próximos al 90 %. En cada par hubo también un control sin blanqueamiento, excluido del cálculo de tiempos por falta de amplitud. Son datos ya examinados. No constituyen una validación externa.

La prueba usa la señal interna del simulador a 30 Hz y sus 13 zonas con pesos conocidos. Cuenta con retirada y seguimiento perfectos, sin ruido de cámara. Las curvas son monótonas por construcción. **Incluso bajo la premisa de recuperación progresiva** una cola lenta puede parecer estable si el período de observación es corto.

Se emite un aviso cuando el cambio en la ventana es como máximo el 2 % del cambio acumulado hasta entonces. En la versión espacial se exige además la misma condición en zonas que sumen al menos el 90 % del peso del tejido. El aviso se puede emitir hasta 8 s. Después se comprueba, solo para auditoría, si la señal global cambió otro 2 % o más de la amplitud que se conocía al avisar, hasta los 10 s. Es un margen exploratorio, sin interpretación clínica. La regla usa los extremos de cada ventana porque las señales son monótonas. Aplicarla así a video con ruido, oscilaciones o reflejos sería inadecuado.

| Ventana y evidencia | Avisos en 160 recuperaciones | Cambio posterior entre los avisos | Avisos en 160 detenciones al 89–89,5 % |
|---|---:|---:|---:|
| 0,5 s · Promedio | 158 | 69 | 160 |
| 0,5 s · Promedio y zonas | 156 | 34 | 159 |
| 1 s · Promedio | 150 | 7 | 156 |
| 1 s · Promedio y zonas | 146 | 0 | 156 |
| 1,5 s · Promedio | 148 | 0 | 153 |
| 1,5 s · Promedio y zonas | 143 | 0 | 153 |

La decisión espacial de 1 s dio 87 avisos de 96 en examen y 59 de 64 en réplica. El aviso global de 1 s tuvo 4 y 3 cambios posteriores respectivamente. Con 1,5 s, el promedio solo dio dos avisos más que la regla espacial de 1 s y tampoco tuvo cambios posteriores. Esta prueba no basta para preferir una sola duración o arquitectura. En las recuperaciones progresivas con aviso espacial de 1 s, el inicio de la ventana llegó una mediana de 1,37 s después del T90. Fechar la estabilidad en lugar del T90 cambia la variable.

En el banco de límites, esa misma regla halló estabilidad en los **32/32** finales al 89–89,5 % y los **32/32** al 90,5–91 %. La estabilidad describe bien lo programado en ambos grupos. Si bastara para declarar el T90 original, daría cifras en controles negativos. Los topes artificiales son una prueba de discriminación, no una estimación de la frecuencia de ese fenómeno en personas.

### Qué pasa en los clips breves y los rellenos lentos

- En las ventanas originales de 1,7–2,2 s, la regla espacial de 1 s avisó en **0/160** recuperaciones ordinarias y **27/160** detenciones. Una detención artificial puede resultar más fácil de confirmar que una recuperación gradual. De los 160 casos ordinarios, 111 tenían T90 antes del corte.
- Si se usa automáticamente la mediana de los últimos 0,38 s como final, sin comprobar estabilidad, aparecen cifras en **49/49** casos cuyo T90 aún estaba por llegar. Entre los 111 ya visibles, 12 tiempos se adelantaron al menos 0,5 s. Esta es una regla deliberadamente incompleta. La aplicación tiene comprobaciones adicionales.
- Al imponer un tope del 88 % sobre las 160 curvas, el T90 renormalizado quedó una mediana de 0,33 s antes de la detención. Cada caso admite una continuación idéntica hasta un segundo después de la detención y luego ascendente. En 152 de esas continuaciones el T90 original ocurrió dentro de 8 s. Es una construcción matemática, sin implicar que esas pausas sean habituales.
- **Comprobación secundaria después de la primera tabla.** Multiplicamos toda la señal por 0,88 sin recortarla. Al calcular el T90 relativo sobre la mediana de los últimos 0,38 s disponibles al aviso espacial de 1 s, 145 de 146 estimaciones quedaron a menos de 0,5 s del T90 original. La ganancia uniforme se cancela exactamente. El resultado es muy selectivo. Ninguna de las nueve curvas con T90 desde 6 s dio aviso hasta 8 s. Esta cifra de exactitud no mide el rendimiento de la app.

## Qué incorporaría en la siguiente evaluación

1. **Tratar la progresión suave como una hipótesis con peso inicial alto.** Estimar a la vez la amplitud final y la forma de la curva en vez de fijar cuánto cambio falta. Comparar en las mismas zonas una cola lenta, una meseta, un cambio de luz, recorte del sensor y reanudación. La duda entre explicaciones debe quedar visible. Las detenciones programadas justo bajo el umbral se conservan como desafío separado y no fijan la prevalencia de entrenamiento.
2. **Comprobar la estabilidad.** Exigir que el intervalo de incertidumbre de la pendiente quede dentro de un margen de equivalencia especificado previamente. Una pendiente imprecisa compatible con cero y con cambios relevantes deja el final sin confirmar. Vigilar intensidad, contraste, exposición, movimiento, continuidad del pulpejo y referencias de la falange. Un canal congelado o sin blanqueamiento no aporta evidencia. Contrastar con el reposo previo solo si es comparable. Si falta, informar la meseta óptica local por separado.
3. **Ocultar y revelar el futuro.** En videos largos reales nuevos, con la retirada adjudicada y el mismo tejido visible antes y después, ocultar el reposo en una copia y truncar ambas versiones a 1,7, 2,2, 4, 6 y 8 s. Fijar los parámetros en desarrollo y reservar personas completas para el examen. Antes de abrir las colas, registrar señal prevista, intervalo, decisión, instante y demora. Comparar el color final con el reposo y la cola revelada, y la estimación perceptiva con varios observadores enmascarados. Medir por separado la compatibilidad con el basal, el cambio tardío, la cobertura, el error absoluto, las falsas recuperaciones y las falsas prolongaciones. Un cambio tardío sistemático, baja repetibilidad o ganancia de cobertura a costa de falsas confirmaciones refutarían el uso automático.
4. **Detener la cuantificación a los 8 s.** Si la trayectoria es fiable y se puede excluir un cruce previo, registrar «T90 mayor de 8 s». Si solo falta confirmación, registrar «final incierto». Si la señal se pierde, registrar «no evaluable». Sin evidencia independiente de desenlaces, el límite refleja la utilidad solicitada. Estudiar una eventual saturación pronóstica exigiría datos de pacientes, seguimiento más allá del corte y comparación de riesgos con incertidumbre adecuada.

## Evidencia y revisión

En el pulpejo, Goette, Gutiérrez y colaboradores ajustaron una curva exponencial y usaron el 95 % del cambio. Aporta un antecedente para estimar una amplitud propia de la toma. [Intensive Care Medicine Experimental, 2026](https://doi.org/10.1186/s40635-026-01001-4).

Toll John y colaboradores separaron en videos de pulpejo el primer regreso al basal del pico posterior de enrojecimiento. Una cola observada más tarde puede corresponder a otra fase. [Emergency Medicine Journal, 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6678056/). La temperatura influye en el pulpejo. En un estudio de 15 voluntarios sanos expuestos a 8 °C se documentaron tiempos superiores a 10 s. [Journal of Biophotonics, 2018](https://pubmed.ncbi.nlm.nih.gov/29384267/).

El tiempo de relleno se ha asociado a mortalidad en shock séptico. La cohorte y el metaanálisis revisados no demuestran pronóstico equivalente para 8, 12 y 16 segundos, ni validan el T90 de Capilar como predictor clínico. [Ait-Oufella y colaboradores](https://pubmed.ncbi.nlm.nih.gov/24811942/), [metaanálisis en adultos](https://pubmed.ncbi.nlm.nih.gov/38042855/).

La revisión independiente de Fable 5.2 Max recomendó separar los tres tiempos, comprobar equivalencia de pendientes y ocultar el futuro de grabaciones largas. Esta prueba exploratoria implementa la comparación ideal sin ruido. La comprobación de equivalencia con ruido de video y el estudio en pacientes quedan pendientes.

## Reproducción local

Con Python y NumPy, ejecutar desde esta carpeta. La primera orden usa los metadatos y zonas locales de los tres bancos de 550 en `build/ciclos546`. La segunda verifica los cálculos, incluida la tabla por mano, sin necesitar los bancos originales. La última usa Playwright con Chromium disponible.

```sh
python3 meseta551.py
python3 pruebas551.py
node probar551.cjs
```

[Curvas551.csv](Curvas551.csv) registra tiempos en fotogramas a 30 Hz desde la retirada. Las columnas de ventana llevan su longitud en cuadros. Un campo vacío indica falta de evento o condición inaplicable. Las columnas con sufijo `_cambia` son indicadores de auditoría posteriores al aviso. [Resultados551.json](Resultados551.json) expresa tiempos en segundos. El visor matemático funciona sin red y sin archivos adicionales.
