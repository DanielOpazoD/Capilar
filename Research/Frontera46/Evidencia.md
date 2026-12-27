# ¿Qué significa que volvió el color?

**16 de diciembre de 2026 · Revisión dirigida y preguntas abiertas**

## El cronómetro humano

En los artículos revisados no encontré un porcentaje universal al que los seres humanos detengan el cronómetro. Les piden identificar el retorno del color. Elegir un porcentaje para un algoritmo es otra decisión. Tampoco se puede deducir ese porcentaje comparando solo dos tiempos promedio. Para estimarlo hacen falta la curva de cada toma y el fotograma que marcó cada observador, con la misma definición de color y una estimación del retraso al pulsar.

- El estudio directamente aplicable al sitio anatómico incluyó ocho voluntarios adultos sanos y 16 médicos de UCI. Hubo 2.401 valoraciones, incluidas repeticiones, de videos del **pulpejo**. Los médicos cronometraron hasta percibir el retorno completo del color. El programa usó el 95 % de un ajuste exponencial. El ICC entre observadores fue 0,52. El artículo no establece un porcentaje individual de parada. [Intensive Care Medicine Experimental, 2026](https://link.springer.com/article/10.1186/s40635-026-01001-4).
- En un trabajo de 2019, nueve clínicos y dos observadores sin formación clínica marcaron el momento en que percibían el regreso del color de la **uña**. El programa usaba el 90 % de una curva de escala de grises. Cambian tanto el tejido observado como la señal. [Shinozaki y colaboradores, Critical Care](https://link.springer.com/article/10.1186/s13054-019-2444-3).
- La estandarización de la observación y el cronómetro pueden ayudar a la repetibilidad. Una correlación de tiempos no establece igualdad, exactitud individual ni un porcentaje visual. [Shinozaki y colaboradores, American Journal of Emergency Medicine](https://pubmed.ncbi.nlm.nih.gov/32507474/).
- La variabilidad al repetir una valoración y las diferencias con la cuantificación óptica justifican incluir repeticiones enmascaradas. Hay que separar la recuperación del color basal de un aumento de enrojecimiento posterior. [Toll John y colaboradores, 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6678056/). La variabilidad también se ha estudiado en población pediátrica con otro protocolo. [Meyer y colaboradores, 2025](https://link.springer.com/article/10.1186/s12873-025-01204-0).

La búsqueda dirigida en SciSpace y fuentes primarias cubrió el momento de parada visual, la medición con cronómetro en videos, la comparación con algoritmos de color y la variabilidad entre observadores. No fue una revisión sistemática. No encontrar un porcentaje aplicable al pulpejo no excluye que algún protocolo concreto lo haya estimado.

## Tres cantidades diferentes

1. En la simulación conocemos la **fracción de recuperación del modelo de tejido**. El generador transforma el déficit local en color mediante una respuesta no lineal, iluminación, movimiento, cámara y compresión. El 90 % interno no tiene por qué coincidir con el 90 % de un canal RGB.
2. El lector intenta estimar el **T90 óptico** del mismo pulpejo desde el primer movimiento de retirada del dedo que presiona. La zona puede seguir tapada en ese instante. Los segundos extra para confirmar el cruce no se suman al tiempo estimado. El reposo previo solo comprueba la compatibilidad de una propuesta. Su veto puede cambiar qué visita se acepta. Nunca debe sustituir la referencia terminal por sí solo.
3. El **final visual** es la decisión de una persona. Puede depender del contraste, la velocidad del cambio, los dedos vecinos, lo que recuerda del color inicial y el cronómetro. La pulsación añade latencia. Ninguno de los tres valores mide directamente el caudal sanguíneo.

### ¿Cuánto importa un punto?

Con recuperación exponencial ideal, R(t) = 1 − 10^(−t/T90). Entonces T90 − T89 = log10(1,1) × T90, aproximadamente el 4,14 % de T90.

| T90 | Diferencia entre el 89 y el 90 % |
|---:|---:|
| 3 s | 0,124 s |
| 6 s | 0,248 s |
| 10 s | 0,414 s |
| 12 s | 0,497 s |
| 20 s | 0,828 s |
| 24 s | 0,993 s |

En las 96 simulaciones continuas heterogéneas de 46, la distancia temporal mediana fue de 0,487 s y en 47 superó 0,50 s. En las 192 trayectorias lentas que frenaron al 90 %, la mediana fue 1,081 s y en 157 superó 0,50 s. Esas duraciones dependen del diseño de cada banco.

Si se detiene indefinidamente al 89 %, no hay T90 bajo nuestra definición. Si el video solo termina al 89 %, el futuro es desconocido. En ambos casos se evita confirmar una cifra, distinguiendo «sin evidencia de cruce en la grabación» de «nunca se recuperará». La relevancia clínica de un punto no está establecida por estos ensayos.

### ¿Es posible predecirlo?

Sí, bajo hipótesis comprobables. Para una exponencial simple y tres niveles de color igualmente espaciados C₁, C₂, C₃ con intervalo h, calcular q = (C₃ − C₂)/(C₂ − C₁). Si 0 < q < 1, el T90 previsto es −h × ln(10)/ln(q). El nivel asintótico previsto es C₁ + (C₂ − C₁)/(1 − q). El origen temporal sigue en la retirada. Estos cálculos presuponen que la trayectoria conserva su forma desde ese momento. El cociente cancela una escala fija y un desplazamiento fijo del color.

En una curva ideal de 12 s, las lecturas en 1, 2 y 3 s permiten inferir el T90 nueve segundos antes. Al añadir ruido gaussiano de desviación típica del 0,2 % de la amplitud por lectura, solo 1.689 de 10.000 simulaciones tuvieron un error menor de 0,50 s. Con 1 % fueron 335. Son tres lecturas aisladas. Usar la serie completa, ponderar el ruido y comparar varias familias de curvas es esencial. Aun con señal perfecta, dos historias idénticas hasta hoy pueden divergir mañana.

También importa la amplitud oculta. Si en el último cuadro quedan 11 unidades de déficit de color, una amplitud inicial de 100 implica 89 % de recuperación y una de 110 implica 90 %. El dedo que presiona puede ocultar la diferencia inicial. Una observación tardía aislada no resuelve esa ambigüedad.

## Qué hemos preguntado y qué falta

| Pregunta | Evidencia actual | Prueba que falta |
|---|---|---|
| ¿Presionaron el pulpejo y seguimos ese dedo? | Seguimiento de contacto y falange, guantes y dedos vecinos. Se comprobó el propietario del contacto en la simulación. | Delimitar pulpejo, uña y operador en videos reales cuadro a cuadro. Incluir cambios de dedo a mitad de toma, reoclusión y doble presión. |
| ¿Cuándo comenzó? | El reloj parte del primer movimiento de retirada. Puede quedar tejido oculto. | Comparar movimiento, liberación mecánica de presión y primer cambio óptico con registros sincronizados e independientes. |
| ¿El contraste es recuperación del tejido? | Se comparan regiones, pendientes, movimiento y falange. Las referencias auxiliares mejoraron poco el indicador. | Variar exposición, HDR, enfoque, reflejos, pigmentación, temperatura y movimiento de forma independiente. Probar referencias externas de color y luz polarizada. |
| ¿Qué representa 100 %? | El generador conoce la trayectoria completa. El lector ve solo fotogramas. | Estudiar deriva basal, hiperemia posterior y mesetas múltiples. Validar cuándo puede identificarse la amplitud desde lo observado. |
| ¿El cambio acaba o está en pausa? | Se ensayaron detenciones, reanudaciones y negativos. La misma historia inicial puede producir dos desenlaces. | Medir de forma prospectiva la probabilidad de reanudación y el valor de pedir 1, 3 o 5 s más de grabación. |
| ¿En qué se apoya una persona? | La nueva prueba registra la pulsación y la evolución simulada. Las antiguas respuestas de conteo guardaban solo segundos. | Cruzar nivel y pendiente, comparar observadores y repetir con cronómetro visible u oculto, en orden equilibrado. Medir por separado la diferencia mínima perceptible con dos videos y elección forzada. |
| ¿Qué error importa? | El objetivo técnico fijado es error absoluto <0,50 s con cobertura y falsos por separado. | Acordar una tolerancia relevante para el uso previsto. Comparar T80, T90, T95, tiempo de estabilización e incertidumbre sin cambiar silenciosamente el resultado principal. |
| ¿Generaliza? | Bancos de manos nuevas del mismo simulador, abstenciones y pruebas causales sobre MP4. | Evaluación externa por persona y dispositivo, con referencia óptica independiente, repeticiones y observadores enmascarados. Separar el ajuste de la evaluación. |

## Prueba individual preparada

Abrir **Prueba-humana.html** junto a la carpeta **estimulos**. Los 30 videos nuevos se presentan en un orden pseudoaleatorio fijo que incluye seis repeticiones separadas. No se indica una meta porcentual mientras se responde. La primera pulsación marca la retirada y la segunda, el regreso percibido. El cronómetro se ve. Si el color no vuelve se puede indicar al terminar. También se admite una toma ininterpretable. La prueba registra el cuadro presentado por el navegador y señala si tuvo que usar solamente el cursor de reproducción.

La medida primaria es la mediana y el intervalo intercuartílico del nivel del simulador al segundo toque en primeras presentaciones continuas con retorno observado, fotograma disponible y sin pausas. Se informan exclusiones, repeticiones, detenciones y controles. Los cinco estímulos de reacción permiten un análisis de sensibilidad. Restar esa latencia no reconstruye el instante de una decisión gradual. La clave local queda fuera de la vista hasta finalizar, sin protección frente a quien examine el código. Un solo participante permite describir su comportamiento, sin representar a la población.

Las respuestas se conservan localmente cuando el navegador lo permite. Descargar el CSV al terminar. La prueba anterior de conteo mental sigue disponible sin cambios. No hay respuestas humanas nuevas en estos resultados.
