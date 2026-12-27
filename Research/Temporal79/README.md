# Capilar 79 · Relojes para el relleno lento

**Decisión.** Mantener 77C como referencia de investigación. Capilar 79 añadió un acierto lento en el examen principal y ninguno en la réplica. Ninguno de los dos bancos presentó falsos nuevos. El error medio entre los lentos medidos subió de 0,452 a 0,454 s al agruparlos. El criterio completo de éxito quedó incumplido. La aplicación instalada y la reserva 2.1.5 permanecen intactas.

[Abrir el panel y los dos videos sincronizados](Panel.html) · [Diseño previo](Plan.md) · [Métodos](Metodo.md) · [Réplica](Replica.md) · [Reproducción](Reproducir.md)

## ¿Qué medimos?

El tiempo desde que comienza a retirarse el dedo del operador hasta recuperar el 90 % de la señal de color del pulpejo. Los tiempos de referencia proceden del simulador. La nueva vía puede observar hasta 9,90 s tras la retirada y luego fechar el cruce retrospectivamente. No se supone que la predicción estuviera disponible en el instante estimado.

Un acierto exige un error absoluto menor de 0,50 s. Una cifra solo es válida si el cruce ya ocurrió al emitirla. Un falso es una emisión sin cruce o antes del cruce. La cobertura se calcula sobre todos los cruces, incluso los que quedaron sin perfil. El porcentaje de aciertos usa las cifras válidas. El error absoluto medio usa ese mismo denominador.

## Dos exámenes independientes entre sí, dentro del mismo simulador

Se probaron 1.800 películas nuevas de 300 manos y 1.560 variantes ópticas relacionadas con esas manos. Hay 600 cruces, 300 de ellos de al menos seis segundos, y 2.760 controles. Las manos de la prueba principal y de la réplica tienen semillas disjuntas. Los modelos, el umbral y el código se fijaron en Git en `1876187` antes de abrir los resultados. La réplica se añadió durante el entrenamiento y se usó sin recalibrar el lector.

| Rellenos de 6 s o más | Lector | Válidas / cruces | Aciertos / válidas | Error medio | Falsos en el banco completo |
|---|---|---:|---:|---:|---:|
| Principal | 77C y 78 | 9/200 | 8/9 | 0,292 s | 5/1.840 |
| Principal | 79 | 10/200 | 9/10 | 0,311 s | 5/1.840 |
| Réplica | 77C, 78 y 79 | 9/100 | 6/9 | 0,612 s | 4/920 |
| Conjunto | 77C y 78 | 18/300 | 14/18 · 77,8 % | 0,452 s | 9/2.760 |
| Conjunto | 79 | 19/300 | 15/19 · 78,9 % | 0,454 s | 9/2.760 |

El resultado útil en lentos fue 15 aciertos de 300 intentos, un **5 %**. La cobertura aumentó 0,33 puntos porcentuales, con un intervalo del 95 % de 0 a 1 punto. El cambio en error medio fue +0,00154 s con intervalo de −0,0160 a +0,0209 s. Se emplearon 10.000 remuestreos por mano. No se demuestra superioridad.

| Todas las duraciones | Válidas / 600 | Cobertura | Aciertos | Aciertos / válidas | Error medio | Falsos |
|---|---:|---:|---:|---:|---:|---:|
| 77C | 65 | 10,83 % | 49 | 75,4 % | 0,420 s | 9 |
| 78 | 67 | 11,17 % | 51 | 76,1 % | 0,409 s | 9 |
| 79 | 66 | 11,00 % | 50 | 75,8 % | 0,421 s | 9 |
| 79B, exploratorio | 68 | 11,33 % | 52 | 76,5 % | 0,410 s | 9 |

El lector 79 emitió 75 cifras en total. De ellas 50 fueron aciertos, 16 fueron errores de al menos medio segundo y 9 se emitieron en controles. Por tanto acertó en el 66,7 % de **todas las cifras emitidas**. Los nueve falsos heredados se distribuyeron en cuatro detenciones bruscas, dos cambios cromáticos, dos derivas de iluminación y un pulso local. No hubo emisiones anticipadas. Con cero falsos nuevos por identidad en 300 manos, el límite superior unilateral del 95 % es 0,99 % por mano bajo independencia entre manos de este generador. No es una garantía clínica.

| T90 verdadero | Cruces | Válidas en 79 | Aciertos | Error medio |
|---|---:|---:|---:|---:|
| Menos de 3 s | 117 | 20 | 18 | 0,224 s |
| 3 a menos de 6 s | 183 | 27 | 17 | 0,543 s |
| 6 a menos de 8 s | 179 | 16 | 14 | 0,313 s |
| 8 s o más | 121 | 3 | 1 | 1,207 s |

Con guantes se midieron 38 de 298 cruces y sin guantes 28 de 302. La diferencia no aísla el efecto del guante. La mayor incertidumbre sigue en los casos más prolongados.

## Qué sucede con un MP4 nuevo

**El lector local sin una decisión previa no reproduce la cobertura del banco histórico.** La evaluación principal hereda una primera lectura archivada de la cadena de investigación. Para estimar su efecto, se revisaron los 1.800 MP4 originales por separado de las variantes de luz. Se volvieron a decodificar los 64 con decisión archivada y los otros seis que recibieron una cifra sin ese antecedente. Para las demás filas ya era nulo el dato que se retiró y se conservó su resultado por lotes. Es un análisis de sensibilidad con 70 relecturas, no 1.800 relecturas independientes.

| Lector sin antecedente | Válidas en 600 | Aciertos | Error medio | Válidas en 300 lentos | Aciertos lentos | Error medio lento |
|---|---:|---:|---:|---:|---:|---:|
| 77C | 23 | 19 | 0,282 s | 6 | 5 | 0,297 s |
| 79 | 25 | 21 | 0,289 s | 8 | 7 | 0,313 s |

Sin la decisión archivada, en los originales la cobertura de 79 fue 4,17 % global y 2,67 % en lentos. El análisis arrojó cero falsos entre los 1.200 controles originales frente a cuatro con el antecedente. Las variantes ópticas están excluidas de esta comparación. No corresponde generalizar ese cero al banco completo. El error medio usa una selección mucho menor de casos. Esta dependencia tiene que resolverse antes de extrapolar cifras del banco al uso cotidiano.

## Un acierto al límite

En una escena con guante el inicio verdadero y el estimado coincidieron en el segundo 5 del archivo. El simulador alcanzó el 90 % a los 8,958 s tras la retirada. Capilar 79 estimó 8,476 s, cuando el color aún estaba alrededor del 88,2 %. El error fue 0,481 s. La decisión definitiva llegó a los 9,90 s. El error quedó a menos de un fotograma de 30 fps del límite de aceptación. La curva superó el reposo tras el cruce, por lo que no se puede descartar que la red aprovechara ese rebote. En el gemelo, con la misma mano e iluminación y una detención suave que llegó al 84,0 %, se abstuvo. El panel permite recorrer los dos videos originales y las curvas impuestas por el simulador. El ejemplo fue elegido después del examen.

## Qué aportó cada cambio

1. **Reloj lento y tiempo restante.** El reloj con pérdida censurada distingue que aún no ocurrió el cruce de la fecha estimada. Al observar 5 s, en los 166 lentos que cruzarían en los cuatro segundos siguientes, el error al pronosticar cuánto faltaba fue de 1,012 s frente a 0,848 s si se respondía siempre 2 s. A los 7 s fueron 0,928 frente a 0,795 s. A los 3 s sí bajó de 1,459 a 1,320 s. Mantener el pronóstico separado de la medición.
2. **Separar evidencia y fecha.** En los 300 lentos, se conservaron 18 cifras y se añadió una. En los otros 281 faltó perfil en 3, calidad en 9, 23 quedaron fuera del rango del especialista, 62 tenían evidencia débil y 4 relojes discordantes. Otros 180 no superaron la puntuación exigida para separarlos de los controles. En esa última etapa quedaron también 594 controles sin cruce. Los motivos se contabilizan en orden y no son causas fisiológicas.
3. **Cámara.** Simular por píxel exposición dinámica, balance de blancos, compresión de altas luces y códec hizo visible una pérdida de información. La mera recodificación cambió el reloj interno de la mezcla al menos 0,50 s en 9/30 cruces. Con ganancia cálida fueron 21/30 y con compresión gradual 20/30. En la cabeza de cámara bajaron las activaciones internas erróneas con confianza ≥90 % de 21 a 8 respecto del grupo espacial, pero las correctas bajaron de 61 a 38. Una red más cauta puede parecer mejor en los controles. [Ensayo de cámara](camara79.md) · [Comparación en 79](ContrasteCamara.json).
4. **Vecindad temporal y espacial.** Se compararon 296 perfiles lentos en los que es posible interrogar a las redes. Conocer la verdad permite evaluar su reloj interno aunque el lector se abstenga. El grupo temporal acertó en 88 y el mismo diseño con vecindad y retardos en 100. Se ganaron 21 y se perdieron 9. La diferencia emparejada de +4,05 puntos porcentuales tuvo un intervalo descriptivo del 95 % de +0,68 a +7,77 puntos. El error bajó de 0,837 a 0,825 s y el intervalo del cambio incluyó cero. No hubo corrección por comparaciones múltiples. Esta es la mejora que conservaría para la siguiente prueba.

| Estimaciones internas | Aciertos entre 296 lentos | Error medio lento | Brier en 3.293 perfiles | Activaciones falsas ≥90 % |
|---|---:|---:|---:|---:|
| Referencia 78 | 91 | 0,851 s | 0,193 | 24 |
| Temporal 79 | 88 | 0,837 s | 0,199 | 25 |
| Con vecindad | 100 | 0,825 s | 0,191 | 21 |
| Vecindad y cámara | 100 | 0,843 s | 0,192 | 8 |
| Mezcla 79 | 98 | 0,829 s | 0,193 | 17 |

El Brier mide el error cuadrático de la probabilidad de que ya haya cruce. El umbral de confianza interno del 90 % es distinto del T90 del tejido. En la prueba principal, terminar según el color aparente aumentó el Brier de 0,155 a 0,167 frente a permutar los mismos plazos. La sustitución del futuro en los perfiles no cambió las predicciones en los cuatro cortes. El seguimiento previo sigue siendo retrospectivo.

## Decisiones secundarias

- **79B** conserva 78 y consulta 79 solo cuando falta la lectura. Se implementó después de ver los resultados. Reprodujo los tres aciertos adicionales en los MP4 originales. Su ventaja conjunta depende de dos casos rápidos y uno lento y requiere un banco nuevo. No participa en la conclusión principal.
- Revisar las fechas antiguas con una media al 50 % empeoró el error de 0,565 a 0,617 s en las 12 lecturas válidas seleccionadas de la prueba principal. Se descarta.
- El aviso experimental de recorte rojo usa 13 zonas y parches de 3 × 3 píxeles. En las siete manos con seguimiento de las ocho apartadas para comprobarlo, redujo las falsas alertas por parche de 4.577 a 1.824 y aumentó los recortes omitidos de 1.001 a 3.899. Los 41.496 parches están correlacionados. El aviso no cambia la emisión del T90.
- El ejemplo humano previo se mantuvo local. La pista de movimiento fue de 1,702 s dentro de una toma de 3,602 s. El lector se abstuvo por falta de perfil suficiente. No hay referencia humana sincronizada. La reserva 2.1.5 no se utilizó.

## ¿Qué ocurre si cambia únicamente el final?

Se regeneraron los seis rellenos lentos con rebote que recibieron una cifra en el ensayo. La recuperación latente hasta el T90 fue idéntica en las tres variantes de cada caso. Se verificó que cada original regenerado coincidiera byte por byte con su MP4 inicial. Al modificar los fotogramas finales es posible que también cambie la codificación de otros fotogramas. El resultado describe el sistema completo, sin atribuir la causa a una sola capa.

En la lectura aislada sin aportar la decisión histórica hubo cuatro cifras con el rebote original, dos con la mitad y dos sin rebote. **El único acierto lento adicional desapareció en ambas intervenciones.** En el panel se puede cambiar el rebote de ese video. Su T90 permanece en 8,958 s. El lector depende de evidencia posterior al cruce para admitir este ejemplo. Esta prueba fue seleccionada después de ver el resultado y no estima la tasa de dependencia en todos los videos.

[Intervención de rebote](Rebote.json) · [Efecto de la primera decisión](Directa.json)

## Siguiente prioridad

Entrenar con versiones que compartan la recuperación hasta el mismo instante y difieran únicamente en el rebote posterior. Medir por separado si cambian la admisión y la fecha. Para interpretar el efecto del códec, incluir también la intervención antes de comprimir la imagen. Dar prioridad a una referencia óptica y de retirada sincronizada en videos reales antes de relajar la regla que hoy separa 180 lentos de 594 controles.

## Ejecución

Gemini Neon en xhigh revisó el protocolo. Fable 5.2 en máximo alcanzó su cuota y no aportó una revisión nueva. Las 27 redes completaron 86.400 pasos y 7.257.600 presentaciones de 7.104 secuencias de entrenamiento, con 1.248 de verificación. Hubo nueve tareas con GPU, tres RTX PRO 6000 Blackwell y seis L4, con un máximo simultáneo de ocho. Se verificaron los pesos, se eliminaron los recursos temporales y se comprobó que servicios y permisos coincidían con el estado previo. Estimación de cómputo y compilación de USD 0,97–1,51 según [Cloud Run](https://cloud.google.com/run/pricing) y [Cloud Build](https://cloud.google.com/build/pricing), sin tráfico, almacenamiento ni impuestos. La factura y el descuento de créditos no están confirmados.

Se verificaron los conteos de los dos bancos y 42 relecturas individuales de MP4 con la misma decisión inicial heredada. La relectura directa del caso lento adicional también reprodujo la fecha sin suministrar esa decisión. Se probaron 116 vistas y el control de las películas sincronizadas en Chrome.

[Resultados principales](Resultados.json) · [Réplica](Replica.json) · [Conjunto](Conjunto.json) · [Pareado](Pareado.json) · [Ventanas](Ventanas.json) · [79B](Exploratorio.json) · [GPU](Nube.json)
