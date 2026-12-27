# Capilar 300–304 · Cuando el movimiento parece recuperación

**Decisión tras el examen 305. Se mantiene 244 como referencia.** El candidato 304 acertó diez tiempos más en los dos bancos de 6 a menos de 8 s, pero produjo una falsa alarma nueva, perdió precisión y elevó el error de las cifras emitidas. Queda como lector de investigación, sin cambios en el motor de la aplicación ni en el iPhone.

[Panel interactivo](Capilar304.html) · [Criterios previos](Protocolo.md) · [Regla congelada](Decision.md) · [Resultados](Resultado305.json) · [Auditoría](Auditoria305.json) · [Reproducción](Reproducir.md)

## Qué se consiguió en los rellenos lentos

Examen y confirmación comprenden 192 manos simuladas. Cada mano aparece sin perturbación, con luz, con movimiento y con ambos. Cada escena tiene una recuperación que alcanza el 90 % y una detención que no llega. Se conservan en el denominador los fallos de seguimiento. Hay 768 recuperaciones y 768 controles. Los lectores se comparan sobre las mismas tomas.

| Lector | Tiempos válidos | Cobertura | Aciertos <0,5 s | Aciertos entre cifras válidas | Error absoluto medio | Falsas alarmas |
|---|---:|---:|---:|---:|---:|---:|
| 244 | 179 | 23,31 % | 163 | 91,06 % | 0,207 s | 0 |
| 298 experimental | 184 | 23,96 % | 168 | 91,30 % | 0,210 s | 0 |
| 304 experimental | 193 | 25,13 % | 173 | 89,64 % | 0,222 s | 1 |

304 acertó en el **22,53 % de las 768 recuperaciones**, se equivocó por al menos medio segundo en 20 y se abstuvo en 575. Ninguna cifra válida de estos dos bancos erró por un segundo o más. Una cifra en un control o una decisión anterior al cruce verdadero se cuenta por separado como falsa alarma. Todos los tiempos se miden desde la retirada estimada del operador. La decisión usa datos hasta 9,9 s. Desde 8 s solo se presenta ≥8 s, preservando internamente la fecha para auditoría.

La ganancia procede de 16 nuevas cifras válidas, 12 de ellas acertadas. La regla también retiró dos aciertos de 244. Las fechas comunes quedaron idénticas. En examen, 304 pasó de 76 a 84 aciertos frente a 244 y el error medio subió de 0,235 a 0,249 s. En confirmación pasó de 87 a 89 y de 0,182 a 0,195 s. La falsa alarma apareció en examen. Los intervalos incluyeron 91/96 y 94/97 referencias, con anchura mediana conjunta de 1,14 s. En 63 de las 70 manos con cifra todas las referencias medidas quedaron dentro de su intervalo.

| T90 simulado | Recuperaciones | Cifras 244 → 304 | Aciertos 244 → 304 | Error medio 244 → 304 |
|---|---:|---:|---:|---:|
| 6 a <6,5 s | 192 | 47 → 50 | 41 → 43 | 0,218 → 0,229 s |
| 6,5 a <7 s | 192 | 55 → 56 | 50 → 51 | 0,208 → 0,206 s |
| 7 a <7,5 s | 192 | 33 → 37 | 29 → 31 | 0,239 → 0,272 s |
| 7,5 a <8 s | 192 | 44 → 50 | 43 → 48 | 0,171 → 0,195 s |

Al reponderar 30.000 veces por mano con pesos de Dirichlet, el 95 % central del cambio de cobertura quedó entre +0,73 y +3,23 puntos porcentuales. Para la proporción de aciertos fue de −4,30 a +0,23 puntos y para el error medio de +0,003 a +0,033 s. Solo 56 reponderaciones favorecieron simultáneamente cobertura y proporción de aciertos sin elevar el error medio ni los errores grandes. Este cálculo describe la variación dentro del simulador y ni siquiera exige evitar alarmas nuevas.

## El control que engañó a las redes

En la mano 25100005 la recuperación verdadera tardaba 7,138 s. El control emparejado se detenía con un déficit mínimo programado del 10,77 %, sin cruzar el 90 %. No se añadió un foco de iluminación en la escena de movimiento. En reposo de cámara, la puntuación del control era 0,177. Al mover la cámara aumentó a 0,985. Los relojes neuronales propusieron 6,10 s para la recuperación y 6,08 s para la detención. La regla final dio al control una cifra falsa de **6,15 s** con intervalo de 5,35 a 6,95 s. La incertidumbre temporal condicionada a un evento no protege contra inferir un evento inexistente.

En 184 pares de controles quietos y movidos con registro comparable, seis pasaron a superar 0,95 en el detector. Solo uno atravesó la regla completa en los bancos principales. En 189 pares quietos y con luz, ninguno superó ese corte. En la alarma nueva, el intercambio de bloques atribuyó +0,361 de la variación a halo y falange, +0,425 a las zonas y su calidad y +0,022 a los gradientes. Las ocho combinaciones localizan la sensibilidad de la red. Algunas mezclas pueden ser físicamente incoherentes, por lo que no identifican por sí mismas la causa. [Descomposición](Atribucion305.json).

### Pruebas posteriores con el lector congelado

Se usaron las 24 primeras manos estratificadas por cámara y contraste definidas en [el piloto](movimiento305.py). La selección incluye el fallo conocido. Se invirtió el movimiento exacto del simulador fotograma a fotograma y se utilizó la geometría inicial de la toma quieta. El error del reloj neuronal aislado en 24 recuperaciones pasó de 0,713 s con movimiento a 0,537 s con la corrección. En la toma quieta fue de 0,585 s y tras aplicar un desplazamiento y su inversa a la quieta, 0,609 s. Las puntuaciones superiores a 0,95 en 24 controles pasaron de dos a cero. La puntuación del control que falló bajó a 0,905. Esta prueba usa información privilegiada y el doble remuestreo no replica la compresión de la cámara. [Resultados del piloto](Movimiento305.json).

Después se estimó el movimiento desde cada MP4 con flujo óptico en el canal rojo, verificación de ida y vuelta y una transformación robusta de rotación, escala y desplazamiento. Se mantuvo fijo el inicio estimado y se repitió el seguimiento. La estimación usa exclusivamente el video tratado.

| Piloto de estabilización | Recuperaciones comparables | Error medio del reloj antes → después | Aciertos | Controles con puntuación >0,95 |
|---|---:|---:|---:|---:|
| Examen | 21/24 | 0,630 → 0,536 s | 12 → 13 | 2 → 0 de 22 |
| Confirmación | 24/24 | 0,403 → 0,387 s | 17 → 16 | 0 → 2 de 24 |

En el fallo conocido la puntuación bajó a 0,561. En confirmación apareció un error ≥1 s y dos controles de alta puntuación. Faltaron cinco comparaciones de las 96 previstas. [Este diagnóstico](Estabilizacion305.json) mide el detector y el reloj por separado. No demuestra que cambien las alarmas de la aplicación. No se incorporó a la regla ni se seleccionó un umbral posterior.

## Señales débiles, iluminación y controles

En el contraste base del simulador, 244 acertó 25 de 27 tiempos, 298 acertó 30 de 32 y 304 acertó 30 de 34. La cobertura de 304 fue 34/384 (8,85 %) en contraste base y 159/384 (41,41 %) en contraste aumentado. La intensidad base se define en el generador, sin equivalencia establecida con piel o luz de un video real.

El detector ordenó correctamente 353 de 375 pares comparables de contraste base. Hubo dos empates y nueve pares sin comparación. Una sola toma no ofrece ese segundo video de referencia. Hubo 90 recuperaciones y ocho controles por encima de 0,95 en la puntuación media. La regla de soporte anterior a la nueva decisión de cruce bloqueó 247 recuperaciones. Entre las recuperaciones de puntuación >0,95 sin cifra final, el reloj condicional acertó 38 y erró por al menos un segundo en cinco. Relajar el filtro basándose en la puntuación aislada carece de respaldo.

| Copias con luz alterada | Controles | Alarmas 244 → 298 → 304 | Recuperaciones | Aciertos 244 → 298 → 304 |
|---|---:|---:|---:|---:|
| Rampa global, local y móvil de 299 | 144 | 22 → 1 → 1 | 144 | 5 → 0 → 1 |
| Mancha móvil nueva | 48 | 10 → 5 → 1 | 48 | 0 → 0 → 0 |
| Pulso cálido nuevo | 48 | 0 → 0 → 0 | 48 | 0 → 0 → 0 |
| Pulso frío nuevo | 48 | 0 → 0 → 0 | 48 | 0 → 0 → 0 |

Las copias nuevas reutilizan doce manos con contraste base del examen. En las tres alteraciones nuevas el lector 304 emitió 12 cifras válidas, ninguna con error menor de 0,5 s. En la recodificación neutra de esas manos acertó en cinco de siete. En las copias anteriores alteradas recuperó un acierto con error de 0,077 s. Es importante contar a la vez las alarmas y las recuperaciones perdidas. Las copias no aumentan el número de manos independientes.

## Frontera de 8 s y regresiones

En 96 manos nuevas con T90 entre 7,5 y menos de 8,5 s, 304 obtuvo 53 cifras y 42 aciertos, frente a 49 cifras y los mismos 42 aciertos de 244. Ambos evitaron alarmas en 384 controles. Entre las 192 recuperaciones que alcanzaban 8 s o más, 244 y 298 dieron diez cifras inferiores a 8. El lector 304 dio once. La adicional fue 7,115 s para una referencia de 8,113 s. Es un error de clasificación del límite aunque el error numérico quedara justo por debajo de 1 s.

| Archivo de 54 series | Cifras válidas | Aciertos | Error medio | Errores ≥1 s | Falsas alarmas |
|---|---:|---:|---:|---:|---:|
| 244 | 4.035 | 3.734 | 0,205 s | 27 | 5 |
| 298 | 4.083 | 3.767 | 0,207 s | 29 | 4 |
| 304 | 4.149 | 3.812 | 0,209 s | 26 | 6 |

Los 37.824 registros históricos incluyen 17.120 recuperaciones y 20.704 controles. En el control de la mano 19300030 apareció una alarma nueva respecto a 244. La puntuación de la detención subió de 0,048 a 0,997 con movimiento y la regla entregó 6,58 s. Aunque el total de errores grandes disminuyó en uno, dos se retiraron y apareció uno distinto. El veto de luz retiró además un acierto rápido de 1,89 s para un T90 de 1,74 s. Se exigía comprobar cada identidad, no solo los totales.

La auditoría incluye 2.304 videos nuevos, 384 copias nuevas, 480 copias de 299 y 37.824 registros históricos. Son 40.992 filas con dependencias entre tomas. En [37 relecturas de MP4](Paridad305.json), que incluyen todos los cambios de admisión de los tres bancos nuevos, las decisiones coincidieron con la ejecución por lotes. La discrepancia temporal máxima fue inferior a 0,000001 s. Los ocho ensayos automatizados verifican geometría, transformaciones inversas, tiempo, separación de las redes, independencia entre tomas, entradas inválidas y política de publicación.

## Las cinco mejoras probadas

1. **300 · Separar la detección y la fecha.** Cuatro redes convolucionales temporales estiman cruce y trayectoria del déficit. Otras cuatro aprenden cuantiles 10, 50 y 90 de la fecha condicionada a recuperación. La clasificación se entrena con 5.709 perfiles y el reloj con las 2.570 recuperaciones. Las detenciones no reciben una fecha ficticia. La selección del paso usa 143. [Entrenamiento](train300.py).
2. **301 · Reconstruir el color.** Dos redes de cada tipo estiman un campo RGB local y suavizado para 13 zonas, halo y falange. El contraste entre la vista original y una alterada con parámetros conocidos supervisa la corrección. Las demás redes aportan una comparación sin esa capa. [Señales por zona](senales301.py).
3. **302 · Buscar la señal antes de filtrar.** Las redes procesan todas las observaciones registradas antes de consultar la admisión de 244. En 416 pares de selección 143, el error cuadrático medio en raíz del cambio de color inyectado cayó de 0,0880 a 0,0425 en la escala logarítmica del perfil. La interpolación sobre el déficit verdadero dio error medio de 0,002 s. La media de las medianas neuronales dio 0,505 s sobre las recuperaciones, 0,539 s añadiendo luz y 0,697 s intercambiando las referencias con otra mano. Esta [prueba de mecanismo](Prueba302.json) usa selección, no examen. El lector usa la mediana de los relojes.
4. **303 · Detectar errores compartidos.** Dos conjuntos de árboles estiman existencia y riesgo temporal. Para el desarrollo, cada predicción se obtiene excluyendo la campaña correspondiente entre 149, 155 y 161. Se calculan el riesgo de errar ambos relojes en un mismo sentido, la dispersión y la autocorrelación del residuo. Las veinte [variantes](Variantes303.json) de modificación general de fechas previas añadieron errores grandes en desarrollo.
5. **304 · Cuantificar la incertidumbre.** En la serie 167 se calibró el máximo de error normalizado por mano para fechas menores de 5,5 s y para las demás. La regla de admisión exige evidencia de recuperación, precisión temporal y distancia al límite de 8 s. El [sello](Sello304.json) se cerró antes de evaluar 305.

## Colaboración y cómputo

Se consultó a Gemini Neon XHigh, el nivel más alto que ofreció el cliente. El cliente rechazó la combinación de Neon XHigh con el parámetro max. Claude respondió con identificador Opus 5.6 y esfuerzo max tras una advertencia inicial de modelo no reconocido. No hay comprobación independiente de la versión servida. Se compartieron resúmenes técnicos sin videos. [Consulta inicial](Consulta.md).

Ambos advirtieron que el reloj puede fechar un control. Se adoptaron la separación de tareas, la incertidumbre residual y las pruebas con referencias intercambiadas. Se prefirió estimar tiempos solo sobre recuperaciones y entrenar un detector explícito de detenciones. En una segunda revisión, Gemini destacó el riesgo de mezclar bloques incoherentes y propuso separar seguimiento, remuestreo y efectos del simulador.

Se entrenaron ocho redes con dos inicializaciones por familia en cuatro NVIDIA L4 de Google Cloud Run. Fueron 18.400 pasos en total. Las cuatro tareas coincidieron durante 10,39 s. La generación de MP4, el seguimiento y la evaluación se ejecutaron localmente. La estimación de cómputo de esta ronda es USD 0,16 por ejecución o USD 0,17 incluyendo la espera del cliente. El acumulado estimado es USD 31,10 sobre el límite de USD 100. No es una factura. Se eliminaron dos trabajos, un depósito y una cuenta temporal. Los recuentos de servicios y permisos volvieron al estado inicial. [Registro de ejecución](nube/Nube.json) y [tarifas de Cloud Run](https://cloud.google.com/run/pricing).

## Qué comprobar a continuación

La hipótesis prioritaria es que el movimiento hace que el pulpejo y las referencias cambien juntos de posición y alteren la amplitud aparente. En manos nuevas, comparar desplazamientos enteros y fraccionarios, con el mismo movimiento antes y después de comprimir el video. Variar el inicio del movimiento manteniendo fijo el T90 y medir si la fecha sigue al artefacto. Incluir recuperaciones, detenciones y luz local con movimiento independiente. Antes de aceptar nuevas cifras se debe comprobar que el reloj sea estable cuando el tejido se sigue con representaciones distintas.

Todos los resultados son de simulación técnica. La reserva 2.1.5 y los videos personales quedaron fuera. Estos datos no acreditan utilidad clínica, superioridad frente a observadores humanos ni rendimiento en pacientes.
