# Capilar 2.1.10 · Seguimiento del pulpejo y cobertura puntual

Son pruebas de ingeniería con tiempos y trayectorias programados. No acreditan fiabilidad clínica, generalización a grabaciones de personas ni superioridad frente al conteo humano. El motor actual comprueba contornos, movimiento y señales de color. Se mantuvieron los pesos de las redes y se excluyó la reserva de 2.1.5.

## Resultado final · compilación 26

La prueba de confirmación comparó la versión 2.1.9 (`19c0f55`) y la compilación 26 de 2.1.10 (`6e839e1`) en los mismos [1.000 vídeos simulados nuevos](resultados/confirmacion.json). Se congeló la decisión antes de abrir el lote. Se mantuvo el inicio del reloj en el primer movimiento de retirada y el T90 en el cruce observado. Entre 480 maniobras con varios dedos, las cifras pasaron de 53 a 65. **Las doce cifras añadidas estaban dentro del margen, seis con guante y seis sin guante.**

| Resultado de la confirmación | 2.1.9 | 2.1.10 |
|---|---:|---:|
| Lecturas en 600 recuperaciones | 352 | 352 |
| Cifra con intervalo | 62 (10,33 %) | 74 (12,33 %) |
| Solo intervalo | 290 | 278 |
| Rechazos | 248 | 248 |
| Error absoluto medio de cifras visibles | 0,11573 s | 0,10542 s |
| Error absoluto medio sin redondear | 0,11611 s | 0,10575 s |
| Cifras fuera del margen | 7 | 7 |
| Intervalos que contienen la referencia, contando también las cifras | 339/352 | 339/352 |
| Desviaciones de más de un radio del pulpejo | 0 | 0 |
| Falsos positivos, incluidos intervalos | 1/320 | 1/320 |
| Cifras en vídeos recortados | 0/80 | 0/80 |

El margen de laboratorio es el mayor entre 0,15 s y el 5 % del T90 de referencia. El [protocolo](Plan.md) exige controlar el número absoluto de errores. Las 62 cifras previas conservaron su valor. Las doce añadidas tuvieron un error absoluto medio visible de 0,052 s y explican la bajada del promedio. En las 352 lecturas compartidas coinciden los centros cuadro a cuadro, la retirada, el cruce, los intervalos y los ajustes. De los 80 recortes, 28 recibieron intervalo y solo 15 de esos intervalos incluyeron la referencia.

| Grupo | Completas | Lecturas en ambas | Cifras antes | Cifras después | Error visible antes | Error visible después |
|---|---:|---:|---:|---:|---:|---:|
| Variación general | 300 | 139 | 17 | 18 | 0,085 s | 0,082 s |
| Contraste lateral inducido | 300 | 213 | 45 | 56 | 0,127 s | 0,113 s |
| Varios dedos | 480 | 294 | 53 | 65 | 0,120 s | 0,107 s |
| Un dedo examinado | 120 | 58 | 9 | 9 | 0,091 s | 0,091 s |
| Operador con guante | 300 | 168 | 27 | 33 | 0,120 s | 0,106 s |
| Operador sin guante | 300 | 184 | 35 | 41 | 0,113 s | 0,105 s |
| Menos de 2 s | 127 | 65 | 17 | 25 | 0,062 s | 0,061 s |
| De 2 a menos de 5 s | 212 | 130 | 25 | 29 | 0,112 s | 0,102 s |
| A partir de 5 s | 261 | 157 | 20 | 20 | 0,166 s | 0,166 s |

Los grupos se solapan. **Once de las doce incorporaciones proceden del estrato con contraste lateral inducido**, construido con varios dedos, luz fija y mínima compresión del archivo. En el estrato general solo se añadió una cifra. Las doce venían de grabaciones con mínima compresión de archivo y de recuperaciones inferiores a 5 s. Esta selección limita la generalización del 12,33 %. Con doce incorporaciones hay poca información sobre errores poco frecuentes. No se utilizó el nuevo lote para ajustar el filtro.

### Qué hizo el seguimiento

En las 294 lecturas con varios dedos se identificó y comprobó al menos un vecino. En 285 se enlazó la punta con el reposo. La distancia máxima entre centro observado y programado fue de 0,245 radios en este grupo. Con varios dedos quedaron 186 rechazos. Los motivos más frecuentes fueron la discrepancia entre las mitades del pulpejo (43), posible destello local (41) y cambio conjunto de los tres canales (21). Entre los 229 intervalos sin cifra se repitieron el contraste desigual (132), la discrepancia entre cruce y ajuste (97) y el color repetido (67). Estos motivos pueden coincidir.

En el control histórico 0312 de 2.1.9, dos presiones simultáneas producían un intervalo sobre el dedo derecho. La nueva compilación rechaza la toma por las retiradas opuestas. Este caso conocido se comprobó con la [prueba de regresión](regresion.py) y queda fuera de la confirmación.

**Falso positivo de la confirmación.** En el control 0015 de doble destello con guante gris ambas versiones emitieron el mismo intervalo con meseta sin confirmar. La posición estaba a 0,181 radios del centro, la identidad se mantuvo y el vecino no mostraba una recuperación competidora. El fallo óptico persiste aunque se siga el dedo correcto. Se contabiliza como falso positivo incluso sin cifra. Hubo cero casos nuevos entre los 320 controles, de ellos 160 con varios dedos. El límite binomial superior unilateral al 95 % para la proporción de casos nuevos es 0,93 % bajo el supuesto de ensayos independientes de esta distribución simulada.

Los resultados anteriores corresponden a la compilación entregada. A continuación se detallan el método, las pruebas fallidas y las correcciones. No se agrupan resultados de versiones ni de conjuntos distintos.

## Cómo se mantiene el pulpejo elegido

1. Se detectan los contornos de las puntas al final. Cada centro se sigue hacia atrás hasta el primer cuadro en que la punta queda libre. Un recorrido hacia adelante tiene que recuperar la misma pista sin bifurcaciones. Se verifica que no cambie el orden lateral de las puntas que están visibles al mismo tiempo.
2. Cuando se observa reposo, se comprueba que la posición, el diámetro y el eje de la falange sean compatibles con los del pulpejo ya despejado. Para respaldar una cifra nueva se exigen al menos cuatro cuadros previos, una coincidencia única en tres de cada cuatro, desplazamiento menor a un cuarto del diámetro y oclusión previa. Sin esa evidencia se conserva como máximo la presentación que permitía 2.1.9.
3. Se compara la visibilidad de cada punta antes de la retirada. Si una permanecía visible y otra estaba cubierta, se comprueba si la oclusión tardía corresponde a un barrido. Cuando las dos desaparecen se buscan dos cambios de silueta en lados exteriores opuestos. La comparación usa el último cuadro libre para evitar que el propio operador siga en un borde.
4. Cada vecino se compara con su propia falange. Se contrasta el comienzo de su exposición con la cola y, cuando permaneció visible, con su reposo. El color del vecino solo puede vetar una lectura. Se mantiene la abstención cuando hay dos recuperaciones compatibles. Si el algoritmo no identifica un contorno vecino, esta comprobación no puede proteger frente a ese dedo.

Una pista continua no demuestra contacto mecánico. El vídeo no mide presión y no aporta color del tejido que está tapado. Se conserva el primer movimiento de retirada como origen y el primer cruce sostenido del 90 % como resultado.

## Por qué algunas tomas pasan de intervalo a cifra

Una zona puede tener más contraste que las demás y seguir el mismo ritmo de recuperación. En 2.1.9, la señal marcada como desigual impedía por sí sola dar una cifra. La nueva prueba solo se considera cuando queda **ese único impedimento**, se cumplen la estabilidad y la tolerancia originales y la comprobación anatómica respalda el sitio.

- Con la ventana final de 0,76 s se vuelven a normalizar los cuatro sectores. Se examinan las seis parejas posibles a 50, 63, 80 y 90 % y se exige concordancia con los cruces originales. Se mantiene la ventana de 0,38 s para el resultado mostrado.
- Se recalcula el cruce tomando cuadros alternos en ambas fases con sus tiempos reales. Ninguno puede diferir más de la mitad del margen del laboratorio. También se comprueban oclusión, reposo, dispersión, variación óptica y sensibilidad al recorte.
- Se mantienen el veto por asimetría extrema, las limitaciones por color repetido y la abstención por discordancia del ajuste. Estas comprobaciones usan el mismo vídeo y pueden compartir sesgos. No se cuentan como ensayos independientes.

El contexto `ritmo_concordante` identifica las cifras nuevas. El CSV técnico conserva los primeros 91 campos y añade `dedos_vecinos`, `enlace_reposo`, `oclusion_previa`, `vecinos_comprobados`, `desplazamiento_diametros`, `contraste_vecino` y `apoyo_geometrico`. El desplazamiento expresa la distancia entre centros en diámetros. El contraste es la mayor diferencia del índice 100 × ln(verde/rojo) en un vecino tras descontar su falange. Un campo vacío indica que la comprobación no fue aplicable o que faltaron datos. El CSV de la app añade también los dos campos habituales de modo y simulación.

La segunda iteración exige que la pendiente de la cola no supere el 1 % de la amplitud por segundo en valor absoluto. El T90 al ampliar la referencia final no puede variar más de un cuarto del margen calculado con el cruce. Con la forma y el T90 del ajuste libre se estima qué fracción pudo haber transcurrido hasta el pico de palidez visible. Se impide una nueva cifra si falta el ajuste o si la fracción estimada supera el 10 %. Es una extrapolación del modelo. La imagen no contiene el color del tejido bajo el operador.

En la compilación 26 también se suma la duración de todos los pasos sin cambio de color en los cuatro sectores entre el pico y el cuadro del cruce, el tiempo entre los cuadros que encierran el T90, la mediana de la desviación absoluta de los cruces sectoriales respecto del conjunto y la diferencia absoluta entre el ajuste libre y el cruce. Si la suma supera el mayor entre 0,15 s y el 5 % del cruce, se conserva el intervalo y se indica `resolucion_temporal`. La fracción de color repetido del CSV sigue refiriéndose al segundo tramo de la señal, como en 2.1.9. El nuevo cálculo aplica el veto en todo el trayecto al 90 %. Los cuatro términos no son independientes. La suma sirve como filtro técnico y no garantiza una cota del error.

## Qué falló en la primera iteración

En [desarrollo](resultados/desarrollo.json), con 150 recuperaciones, se conservaron 82 lecturas, 14 de ellas con cifra. No hubo lecturas en 180 controles ni cifras en 20 recortes. La primera versión congelada (`0a1597c`) comprobaba la anatomía, las parejas y el submuestreo. En la [primera prueba](resultados/prueba.json), con otras semillas, conservó las 271 lecturas de 600 maniobras completas, pasó de 32 a 33 cifras y mantuvo cero lecturas en 720 controles y cero cifras en 80 recortes. **Se descartó** porque aumentó el error medio visible de 0,13637 a 0,13711 s y las cifras fuera del margen de cuatro a cinco.

En la simulación 0874 la palidez máxima visible se observó 0,30 s después de la retirada. Las zonas coincidían entre sí, pero podían compartir el mismo sesgo por oclusión y por el nivel final elegido. La nueva cifra se adelantó 0,165 s frente a un margen de 0,15 s. El límite del 10 % se eligió después de observar ese error. La réplica independiente se reservó para contrastar la modificación.

La [repetición selectiva](resultados/regresion.json) de 765 vídeos con el segundo motor confirmó que el 0874 vuelve a ser intervalo, las 32 cifras originales permanecen idénticas y los 720 controles no generan lecturas. Es una comprobación de regresión. No se usa para estimar de nuevo la cobertura.

## Segundo candidato descartado · réplica con semillas nuevas

Se comparó 2.1.9 (`19c0f55`) con el segundo candidato (`593f4a0`, compilación 25) en los mismos archivos. El [plan](Plan.md) define el origen, el margen, las condiciones de mejora y la separación entre pruebas. La referencia resta al T90 simulado el lapso entre la liberación continua y su primer cuadro registrable. Se incluyen todas las maniobras completas en el denominador, también las rechazadas.

| Resultado | 2.1.9 | Candidato 2 |
|---|---:|---:|
| Cifra e intervalo en 1.200 completas | 81 (6,75 %) | 84 (7,00 %) |
| Solo intervalo | 455 | 452 |
| Rechazos | 664 | 664 |
| Error absoluto medio de cifras visibles | 0,14865 s | 0,14530 s |
| Error absoluto medio antes del redondeo | 0,14850 s | 0,14513 s |
| Cifras fuera del mayor entre 0,15 s y 5 % de la referencia | 9 | 9 |
| Bandas que contienen la referencia entre las 536 lecturas | 488 | 488 |
| Lecturas que se alejan del sitio más de un radio | 0 | 0 |
| Falsos positivos, incluidos intervalos | 0/720 | 0/720 |
| Falsos positivos en controles con varios dedos | 0/360 | 0/360 |
| Cifras en 80 recortes | 0 | 0 |

El error de las 81 cifras comunes permaneció idéntico. La reducción del promedio procede de las tres incorporaciones. En las [predicciones comparadas](resultados/replica.json) se verifican los tiempos, posiciones de cada cuadro, ajustes y límites de las bandas de todas las lecturas compartidas. Los 80 recortes produjeron 26 intervalos. Solo 14 de estos contenían la referencia. Las bandas expresan sensibilidad técnica y pueden excluir el valor programado.

Los controles incluyen dedos vecinos, dos presiones simultáneas, brillos, cambios de luz, uñas y cambios de color sin palidez local. Con cero nuevos falsos positivos, el límite binomial unilateral del 95 % es 0,42 % en 720 controles y 0,83 % en los 360 con varios dedos. Estos cálculos suponen ensayos independientes de la distribución simulada y no acotan el riesgo en un vídeo real.

| Grupo de recuperaciones | Vídeos | Lecturas en ambas | Cifras antes | Cifras después | Error medio visible después | Fuera del margen |
|---|---:|---:|---:|---:|---:|---:|
| Varios dedos | 720 | 319 | 36 | 37 | 0,111 s | 4 |
| Un dedo | 480 | 217 | 45 | 47 | 0,172 s | 5 |
| Con guante | 600 | 258 | 42 | 43 | 0,095 s | 2 |
| Sin guante | 600 | 278 | 39 | 41 | 0,198 s | 7 |
| Menos de 2 s | 303 | 99 | 23 | 23 | 0,073 s | 2 |
| Desde 2 hasta menos de 5 s | 448 | 193 | 31 | 31 | 0,153 s | 5 |
| Desde 5 s | 449 | 244 | 27 | 30 | 0,193 s | 2 |
| Mínima compresión de archivo | 300 | 142 | 37 | 40 | 0,114 s | 2 |
| Calidad alta | 600 | 313 | 39 | 39 | 0,123 s | 4 |
| Calidad habitual del simulador | 300 | 81 | 5 | 5 | 0,575 s | 3 |

Las categorías de anatomía, guante, duración y codificación se solapan. Los vídeos se generan por separado y no permiten atribuir diferencias al guante por sí solo. En la compresión habitual, tres de las cinco cifras fueron imprecisas. La mejora del ensayo principal quedó concentrada en el material con menor compresión de archivo.

| Caso simulado añadido | Escena | Referencia | Cifra | Error visible |
|---|---|---:|---:|---:|
| 0821 | Varios dedos, sin guante | 5,440 s | 5,50 s | +0,060 s |
| 1264 | Textura, sin guante | 5,406 s | 5,45 s | +0,044 s |
| 1410 | Textura, guante azul | 6,480 s | 6,42 s | −0,060 s |

El error absoluto medio visible de estas tres cifras fue 0,055 s. Los límites de 5 %, 10 % y 15 % de recuperación oculta habrían admitido las mismas tres cifras. Esta réplica no discrimina entre esos umbrales. El límite de 10 % se fijó antes de abrir el lote. No se puede concluir que tres aciertos impliquen una tasa de error baja.

## Seguimiento con varios dedos en la réplica

En las 319 lecturas con varios dedos se detectó y comprobó al menos un vecino en las 319. La coincidencia con el reposo pudo comprobarse en 295 y hubo respaldo geométrico completo en 294. En las 217 lecturas de un solo dedo no se detectaron vecinos. Se compara el centro de la región en cada cuadro con el programado por el simulador, descontando la traslación de la mano. La separación máxima fue 0,258 radios en las lecturas de varios dedos y 0,275 en las 536. Estos datos se refieren a los vídeos aceptados. No demuestran que se segmenten todos los dedos en una mano real ni que se reconozca el tejido bajo la oclusión.

En 401 de 720 maniobras con varios dedos no se emitió una lectura. Las primeras causas fueron desacuerdo temporal entre mitades (71), falta de un inicio de retirada distinguible (51), desacuerdo entre cuadrantes (45) y cambio conjunto de los tres canales de color (42). De los 282 intervalos sin cifra, 196 tenían desacuerdo entre cruce y ajuste, 167 repetición del color y 68 meseta sin confirmar. Esos motivos pueden coincidir en el mismo vídeo.

## Errores que permanecen en la réplica

En las nueve cifras fuera del margen de la réplica, el primer movimiento coincide con el cuadro programado. La mayor desviación del centro de la región fue 0,202 radios. En cada una, el cruce observado y el ajuste libre se apartaron de la referencia en la misma dirección. El caso 1871 tenía una recuperación simulada de 10,414 s y codificación habitual. El cruce se adelantó 1,589 s y el ajuste 1,609 s. El desacuerdo entre métodos por sí solo no detecta este sesgo. Hay un desglose por caso en `errores_puntuales` del [resultado de la réplica](resultados/replica.json).

Con el segundo candidato, en la [repetición de los 1.280 vídeos de 2.1.9](resultados/historico.json), el control 0312 tenía dos compresiones simultáneas. El motor anterior dio un intervalo sobre la punta derecha, a 3,21 radios del centro izquierdo nominal. La salida correcta del control es abstenerse. Las dos últimas compilaciones detectan retiradas por ambos lados. Los falsos positivos pasaron de 1 a 0 en 720 controles, se mantuvieron las 221 lecturas de 480 completas y las cifras subieron de 18 a 20. Las dos nuevas quedaron en margen. El error medio visible pasó de 0,1193 a 0,1086 s. No se dio cifra en los 80 recortes. Este banco ya se conocía durante el desarrollo.

**Sigue abierto un doble destello.** Se reprodujo también el control 0402 de una serie diferente, la de 2.1.8. La versión 2.1.9 y las dos últimas compilaciones reconocen el mismo sitio y entregan un intervalo falso. El diagnóstico detecta repetición del color, variación de la referencia y ajuste incierto. La continuidad geométrica no distingue por sí sola una reflexión local de una recuperación. La [prueba de regresión](regresion.py) recrea el vídeo, informa del fallo y comprueba que no se promueva a cifra.

## Segundo candidato · prueba de contraste por pares

Se generaron [48 parejas de vídeos](resultados/contraste.json). Dentro de cada par se conservan semilla, anatomía, retirada, velocidad, duración, operador y codificación. Se añade una variación lateral de la amplitud de color de hasta el 40 % antes de codificar. El T90 programado en cada zona se mantiene. Es una prueba del mecanismo en condiciones favorables, con iluminación fija, alta calidad y una sola familia de curvas.

| Contraste | Lecturas antes y después | Cifras antes | Cifras después | Error medio visible antes | Error medio visible después |
|---|---:|---:|---:|---:|---:|
| Uniforme | 35/48 | 22 | 22 | 0,0808 s | 0,0808 s |
| Desigual | 37/48 | 5 | 17 | 0,0936 s | 0,0753 s |

Las doce cifras nuevas quedaron dentro del margen. Nueve correspondían a escenas con dedos vecinos y seis a operadores con guante. Una cifra previa del grupo uniforme quedó fuera de margen. Para el grupo desigual, limitar la fracción oculta al 5 %, 10 % o 15 % habría admitido 6, 12 o 15 cifras adicionales, respectivamente. Se conservó el límite prefijado.

## Por qué se descartó el segundo candidato

La [prueba dirigida](resultados/dirigida.json) se diseñó después de observar únicamente tres cifras nuevas en la réplica. Se enriqueció con varios dedos, contraste desigual, luz fija, alta calidad de archivo y suficientes segundos de seguimiento. Se incluyeron 720 recuperaciones lentas, 240 más rápidas, 240 dobles destellos y 80 dobles compresiones. La mitad de cada grupo llevaba guante.

| En 960 recuperaciones | 2.1.9 | Candidato 2 |
|---|---:|---:|
| Lecturas | 685 | 685 |
| Cifras | 109 | 369 |
| Error medio visible | 0,12366 s | 0,11508 s |
| Cifras fuera del margen antes de redondear | 4 | 17 |
| Cifras fuera del margen tras redondear | 4 | 16 |
| Positivos en 320 controles | 0 | 0 |

Se mantuvo el sitio, bajó el promedio y aumentó el número absoluto de errores. Las trece cifras nuevas que superaron el margen antes del redondeo eran tardías. En todas hubo repetición del color. Con el límite de recuperación oculta más estricto del 5 % también habrían aparecido los trece errores. La tercera iteración se diseñó a partir de esta observación. El conjunto dirigido pasó a ser de desarrollo. Las correcciones aquí observadas no sustituyen la prueba de confirmación.

## Regresión de la compilación 26 sobre las incorporaciones anteriores

Se reprocesaron todos los vídeos que habían pasado de intervalo a cifra en los ensayos anteriores. Los identificadores de las cifras conservadas y el error se publican en la [repetición selectiva](resultados/repeticion26.json). Se compararon las posiciones, el reloj, el valor interno y las bandas de cada vídeo con 2.1.9.

| Procedencia | Incorporaciones anteriores | Conservadas como cifra | Nuevas fuera de margen |
|---|---:|---:|---:|
| Primera prueba | 1 | 0 | 0 |
| Réplica del segundo candidato | 3 | 1 | 0 |
| Parejas con contraste desigual | 12 | 4 | 0 |
| Prueba de 2.1.9 | 2 | 1 | 0 |
| Ensayo dirigido de varios dedos | 260 | 29 | 0 |

La restricción tiene un coste. En el ensayo dirigido se devolvieron a intervalo las 13 cifras imprecisas y otras 218 que sí cabían en el margen interno. Las 29 conservadas tuvieron un error medio visible de 0,041 s. Doce correspondían a guantes y 17 a operadores sin guante. Este recuento procede de los casos ya estudiados. La confirmación independiente se analiza por separado. Las pruebas unitarias de [resolución temporal](../../Tests/ContextTest.swift) inyectan pausas tanto en el primer tramo como en el segundo y prueban un cruce dentro de un salto de muestreo.

## Reproducción

Se necesita el historial de Git para reconstruir la referencia y los tres candidatos. Se usaron macOS en Apple Silicon, Swift 6.3.3, FFmpeg 9.1 con libx264, Python 3.12.16, NumPy 2.5.5 y OpenCV 5.1.0. El códec y su versión pueden cambiar pequeñas diferencias de color y por tanto las decisiones.

```bash
./signal-test.sh
./pulpejo-test.sh
./safety.sh
./motion-test.sh
./reverse-test.sh
./panel-test.sh
THREADS=5 ./Research/Identidad/ensayar.sh ./build/identidad-nueva --historico --dirigida
```

El directorio de salida debe ser nuevo. El script compila desde los identificadores congelados, genera los vídeos con [semillas distintas](generar.py) y entrega únicamente rutas de vídeo al programa. Los campos de auditoría se consultan tras la decisión. El [evaluador](evaluar.py) une por identificador las predicciones y las referencias y comprueba que cada grupo esté completo. Los informes incluyen huellas SHA-256 de las etiquetas, la salida de referencia y la del candidato, en ese orden. No se introducen rutas personales ni vídeos privados en el banco.

Sin las opciones adicionales se reproducen el desarrollo, la primera prueba, la réplica, las parejas, los casos históricos concretos, la regresión selectiva y la confirmación final. La opción `--historico` añade toda la prueba de 2.1.9. La opción `--dirigida` añade el [ensayo de varios dedos](dirigida.py). La evaluación de la compilación 26 se decide en la confirmación. El segundo candidato falló en la prueba dirigida y se conserva como antecedente. La [repetición de las cifras añadidas](repetir.py) permite verificar los fallos previos sin usarlos como una nueva validación.
