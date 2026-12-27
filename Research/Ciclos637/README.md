# Capilar 637–643 · Reconocer la recuperación y fechar el cruce

[Explorar las dos etapas y el caso de luz engañosa](Capilar643.html) · [Balance en CSV](Balance643.csv) · [Selección](Resumen642.csv) · [Confirmación](Resumen643.csv)

**641S sustituye a 636 como lector experimental de los JSON de Directa 570 del iPhone sin accesorios.** El número 643 identifica la ronda de confirmación. 588B conserva su función para dos luces moduladas. No se modificó la aplicación instalada en el teléfono. Los resultados se limitan a simulaciones.

## Balance de las dos etapas

Cada fila reúne 8.192 recuperaciones, 49.152 controles sin cruce y 8.192 pendientes a los 8 s. Las tres filas comparten familias. No deben interpretarse como tres poblaciones diferentes.

| Exposición | Cobertura 636 → 641S | Aciertos a menos de 0,5 s | Error medio absoluto en tomas comunes | Falsos positivos | Anticipaciones |
|---|---:|---:|---:|---:|---:|
| Sin ajuste | 35,78 → 36,63 % | 2.920 → 2.988 | 0,0646 → 0,0655 s | 363 → 343 | 6 → 5 |
| Ajuste local de cámara | 38,23 → 38,90 % | 3.043 → 3.115 | 0,1441 → 0,1327 s | 467 → 447 | 87 → 73 |
| Deriva cromática | 10,19 → 10,38 % | 810 → 838 | 0,1146 → 0,0997 s | 145 → 140 | 3 → 3 |

**No aparecieron falsos positivos ni anticipaciones nuevos por identidad** en las doce comparaciones ni en el ensayo Swift. Persisten falsas mediciones. Las bajas y altas de los controles se pueden rastrear en [642](Cambios642.csv) y [643](Cambios643.csv).

- En selección se añadieron 95 mediciones de llegadas y se retiraron 10 correctas. En confirmación se añadieron 70 y se retiraron 15, de las cuales 14 eran correctas. Las 165 nuevas quedaron a menos de medio segundo. Estas cifras cuentan exposiciones correlacionadas.
- Las 165 nuevas pertenecen a familias de dos fuentes ambientales. En las 3.072 llegadas del grupo general por condición, la cobertura bajó de 55,79 a 55,57 % sin ajuste, de 59,86 a 59,51 % con ajuste y de 18,26 a 18,23 % con deriva. En ese grupo se evitaron respectivamente 13, 16 y 3 falsos positivos.
- En 6–8 s, con 5.120 llegadas por condición, los aciertos pasaron de 1.506 a 1.515, de 1.602 a 1.620 y de 415 a 424. En 7,5–8 s, con 2.048 llegadas por condición, pasaron de 389 a 384, de 487 a 488 y de 73 a 75. En este tramo se perdieron cinco aciertos netos sin ajuste. La cobertura sigue siendo particularmente baja cuando cambia el color de la luz.
- El cambio de U2 respecto de 636 fue +1,112 en [selección](Decision642.json), con intervalo descriptivo del 95 % de +0,844 a +1,383. En [confirmación](Decision643.json) fue +0,849, con intervalo de +0,608 a +1,110. [641S encabezó las dos comparaciones](Adopcion643.json).

## Qué cambia al volver a filmar la misma recuperación simulada

Las 165 altas corresponden a 122 familias. En 69 se obtuvo una primera cifra donde 636 se abstuvo en las tres exposiciones. En 11 familias se perdió la única cobertura disponible. Entre los tiempos emitidos por ambos lectores, la corrección temporal convirtió 33 errores en aciertos y 6 aciertos en errores.

En las 703 familias medidas por ambos lectores en las tres exposiciones, el rango medio entre la cifra más alta y la más baja pasó de 0,173 a 0,144 s. Las familias con un acierto en cada exposición pasaron de 677 a 707 sobre 8.192. Es una medida de estabilidad ante intervenciones del simulador, sin evidencia de repetibilidad en grabaciones físicas. [Seguimiento por familias](Estabilidad643.json).

## Dónde está el límite

Se comparó una llegada y una recuperación parcial enmascarada de la misma familia, solo cuando había soporte para analizar ambas. La siguiente tabla recoge con qué frecuencia la señal favorece a la llegada real en el grupo general de confirmación. Un empate suma medio acierto. El orden al comparar dos videos juntos no mide la exactitud ni la cobertura de un lector que recibe uno solo.

| Prueba posterior por parejas | Pares comparables de 1.536 | Menor diferencia entre relojes | Menor residuo 631 | Menor residuo 638 | Preferencia aprendida 639 |
|---|---:|---:|---:|---:|---:|
| Sin ajuste | 1.242 | 62,64 % | 88,57 % | 90,26 % | 92,51 % |
| Ajuste local | 1.294 | 60,66 % | 88,10 % | 90,42 % | 91,81 % |
| Deriva | 883 | 57,19 % | 83,81 % | 83,35 % | 86,18 % |

La evidencia dirigida a la causa distingue mejor los pares que el simple acuerdo temporal. La deriva debilita esa separación. El próximo experimento debería estimar qué parte de esa información se conserva en una toma aislada con una referencia espacial externa al área comprimida. El objetivo es recuperar cobertura en el grupo general sin aceptar nuevas recuperaciones parciales. [Todos los pares](Parejas643.csv).

## Qué se midió

Un T90 se cuenta desde el inicio anotado de la retirada hasta el primer cruce del 90 % de la recuperación del tejido que **programa el simulador**. El lector dispone de 20 observaciones de reposo y 101 entre 0 y 10 s, en 13 zonas y ocho testigos exteriores. Se permite informar cifras en (0, 8] s. Una abstención no prueba que el relleno dure más de 8 s. Se dan por correctos el sitio de presión y la retirada.

Cada una de las dos etapas contiene 4.096 familias distintas, con una llegada antes o a los 8 s, seis controles sin T90 y un caso pendiente a los 8 s por familia. Cada historia se observa tres veces variando la respuesta de cámara y la iluminación. Son 98.304 secuencias por etapa, correlacionadas dentro de cada familia. En 512 familias por etapa hay una llegada y un control con observaciones idénticas. Ningún lector que use solo estas entradas puede distinguirlos. Los tests exigen que reciban la misma decisión. [Diseño y semillas](Banco637.md).

La cobertura divide las cifras por todas las llegadas. Un acierto requiere error absoluto inferior a 0,50 s y la proporción de aciertos usa todas las llegadas. MAE común significa error absoluto medio calculado en los mismos casos admitidos por ambos. Una cifra emitida en un control es un falso positivo. Una cifra sobre una llegada pendiente a los 8 s es una anticipación. Se registran por identidad, aunque el total disminuya. El lector no emite una categoría de prolongación.

## De la hipótesis al experimento

- [637](Diagnostico637.md) encontró que muchas abstenciones del grupo general tenían un reloj interno preciso. A la vez, las recuperaciones parciales que engañaban al lector podían parecerse mucho a la recuperación completa de su misma familia.
- [638](red638.py) añade 52 variables espaciales a los 99 canales temporales anteriores. Calcula por zona cuánto se aleja la señal del campo de luz estimado con los ocho testigos. Usa la dirección cromática inicial del tejido para seguir el cambio transversal. Las tres redes de decisión estiman el instante de cruce, el déficit residual y la aparición de una posible compensación por iluminación. La cuarta red sirve como control.
- [639](fusion639.py) utiliza árboles para estimar por separado el tiempo, el apoyo al cruce y la evidencia de recuperación parcial. Un modelo adicional aprende a ordenar pares de recuperaciones completas y parciales. Durante la lectura se analiza una sola toma. El entrenamiento de la fusión usa j636. El ajuste de las reglas usó también k636 y d630. Ninguna de estas series se presenta como evidencia nueva.
- [640 y 641](Reglas641.md) separan la corrección temporal, la retirada de cifras contradictorias y la recuperación de abstenciones. El [criterio](Criterio642.md) descarta cualquier alternativa con una alarma o anticipación nueva, o un incremento del error absoluto medio común superior a 5 ms en una celda. Entre las demás, U2 puntúa los aciertos menos los errores por cien llegadas y descuenta dos veces las tasas porcentuales de alarmas y de anticipaciones. Son pesos de investigación.
- [642](Decision642.json) compara seis variantes con 636. [643](Confirmacion643.md) conserva el orden de preferencia de quienes pasan 642 y exige que la ventaja y los vetos se reproduzcan con otras semillas. Los intervalos de la diferencia de U2 usan 2.000 remuestreos de familias y mantienen juntas las exposiciones. No corrigen la selección entre alternativas ni la distancia con una cámara física.

### Qué aporta enseñar los cruces posteriores a 8 s

Dos redes comparten datos, inicialización y objetivo, salvo la supervisión del instante del cruce tardío cuando es observable. Se evalúan los relojes internos sin filtrar por admisión en la [selección 642](Relojes642.json).

| Error absoluto medio del reloj limitado → extendido | Sin ajuste | Ajuste local | Deriva |
|---|---:|---:|---:|
| T90 de 7,5 a 8 s, 1.024 familias | 0,121 → 0,166 s | 0,198 → 0,220 s | 0,259 → 0,364 s |
| T90 de más de 8 hasta 8,5 s, 747 familias | 0,383 → 0,176 s | 0,432 → 0,242 s | 0,538 → 0,336 s |

La supervisión adicional mejora la estimación del lado tardío y empeora la del lado anterior. Por ello la lectura combina relojes y exige más evidencia que una fecha proyectada. Un tiempo posterior a 8 s nunca se recorta a 8 s.

### Por qué se descartaron tres alternativas

En la familia simulada 10002011, el T90 de la llegada fue 6,009 s. En la toma mixta, la recuperación llegó solo al 87,76 % a los 10 s. Durante los dos últimos segundos, la separación media de color entre ambas tomas fue 0,0971 bajo luz fija simulada, 0,0069 en la cámara y 0,0058 en la reconstrucción de la red. Las unidades son 22 × Δlog(R/G) promediadas sobre 13 zonas. Se alteró la iluminación local en el control y se conservaron postura y ruido.

641M, 641A y 641G dieron 5,804 s en ese control. 641G también falló en la misma familia con ajuste de tono. 641S se abstuvo en el control sin ajuste y midió 5,946 s en la llegada. La red sigue confundiendo las causas en este ejemplo. El criterio más exigente evitó emitir una cifra. El caso se identificó después del examen. [Señales](Caso643.json) y [alarmas por identidad](Cambios642.csv).

### Prueba adicional con el extractor Swift

96 perfiles nuevos produjeron 1.176 secuencias sintéticas RGB de 1080p, incluidas 24 copias ópticas. Se preservó un fallo de seguimiento o bloqueo en los denominadores. En esta serie separada, 636 y 641S acertaron en 146 de 288 llegadas, con 49 aciertos de 6 a 8 s. Hubo 21 y 20 falsas alarmas, respectivamente, en 792 controles. Ambos registraron cero anticipaciones en 96 pendientes. El error absoluto medio pasó de 0,0657 a 0,0693 s. No se ha demostrado una ganancia de cobertura al pasar por el extractor. [Resultados por lector](Resultados642.json).

## Entrenamiento y reproducción

El [entrenamiento en Google Cloud](nube/Nube.json) usó cuatro NVIDIA L4. Se completaron 56.000 pasos con lotes de 128. Las 7.168.000 presentaciones incluyen repeticiones. Se usaron 23.040 familias distintas de entrenamiento. Tres tareas fallaron antes de entrenar por un problema de acceso al volumen y se repitieron solo esas tareas. La estimación con espera y reintentos es de 0,61 USD, sujeta a la facturación efectiva. Se verificaron los pesos y la [restauración de servicios y permisos](nube/Restauracion.json). El trabajo remoto recibió código de simulación y entrenamiento, sin grabaciones personales.

La ejecución usó Python 3.12, NumPy 2.5, SciPy 1.18 y PyTorch 2.15 en el Mac. El reajuste opcional de 639 emplea scikit-learn 1.10. La prueba de captura requiere las herramientas Swift de macOS. Usar un directorio de resultados limpio para reproducir desde cero. Se necesitan varios GB de espacio temporal.

```bash
cd Research/Ciclos637
export CAPILAR_PYTHON=python3
bash reproducir642.sh --panel
bash reproducir642.sh --pruebas
export CAPILAR_610=mps CAPILAR_616=mps CAPILAR_624=mps CAPILAR_631=mps CAPILAR_638=mps
bash reproducir642.sh
```

Sin las variables de dispositivo se usa CPU. El script usa los pesos incluidos y trabaja en `build/ciclos637`. No inicia instancias de nube. La opción `--desarrollo` requiere las cachés previas de 630 y 636. El nuevo lector emite las estimaciones del componente tisular, del entorno y de la cámara en el CSV de componentes. La exportación por zona conserva la procedencia del reconstruidor anterior. Estos componentes son aproximaciones aprendidas a partir del simulador.

## Verificación de la lectura individual

Se repitieron individualmente en CPU 6.512 tomas de selección y 6.359 de confirmación. Se incluyeron todas las tomas con una cifra de cualquier lector evaluado en cada etapa y una muestra de rechazos. Un muestreo fijo cada 64 visitas recaía solo en la primera de las ocho variantes de la familia. Se añadió una segunda posición rotativa para comprobar las ocho.

La [relectura de selección](Comprobacion642.json) y la [de confirmación](Comprobacion643.json) conservaron todas las admisiones, abstenciones y clasificaciones de acierto comprobadas. En la selección se detectó una diferencia superior a 0,2 ms en 641S. En una toma del banco de base de la segunda réplica, el cálculo por lote dio 3,419542 s y la lectura individual dio 3,420112 s. La divergencia ya existía en el reloj previo a la fusión 639. La diferencia máxima en la confirmación para 641S fue 0,129 ms. Se repitió la evaluación con los tiempos individuales y se reprodujeron los vetos y la selección en ambas etapas. [Auditoría de 642](Seguimiento642.json) y [auditoría de 643](Seguimiento643.json).

El selector de investigación se comprobó con los formatos JSON y NPZ. El ejemplo sintético de Directa 570 devuelve 7,55961 s con 641S, frente a 7,55295 s con 636. Ese ejemplo comprueba la integración y carece de una referencia clínica. La batería local pasó 255 pruebas.
