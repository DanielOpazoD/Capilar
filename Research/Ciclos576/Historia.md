# Capilar 576 · Qué aprendimos al volver a mirar las mediciones

**Hubo progreso medible en localizar el pulpejo y recuperar señales débiles. El límite cambió.** Hoy podemos obtener un tiempo plausible de una imagen y todavía equivocarnos sobre la causa del cambio. Además, la comprobación de 574 hacía imposible aceptar parte de los rellenos lentos incluso con color perfecto.

Esta revisión usa los informes de las rondas anteriores y un recuento de las [decisiones publicadas de 574](../Ciclos570/Decisiones574.csv). Los ensayos son de ingeniería. La verdad en una simulación es la curva programada. En una persona la cámara observa luz reflejada y la recuperación es una inferencia. No se revisaron grabaciones personales ni la reserva 2.1.5.

## Dos hallazgos nuevos al revisar 574

### 1. El último medio segundo impone un límite oculto

La [regla de 573](../Ciclos570/criterio573.py), conservada en [574](../Ciclos570/criterio574.py), exige que la recuperación media de las últimas seis muestras supere el 90 % más un margen. Al decidir a los 8 s se usan las muestras de 7,5 a 8,0 s, incluidas ambas. El margen mínimo es 1,6 puntos porcentuales. En la versión con giro depende además del error relativo de predicción del color en reposo.

Una comprobación sencilla permite aislar el efecto. Sea *T* el T90 programado y supongamos una curva exponencial ideal **p(t) = 1 − 10^(−t/T)**. Con una recuperación de 7,5 s, todas las muestras finales ya alcanzaron el 90 %. Sin embargo, su promedio es **90,73 %** y la regla exige más de **91,60 %**. Por tanto la señal perfecta fracasa. Con *T* de 7,9 s la media es 89,54 %.

| Error relativo de reposo usado para el margen | Media exigida | T90 límite al decidir a 8 s | A 9 s | A 10 s |
|---|---:|---:|---:|---:|
| 0 % | >91,6 % | 7,20 s | 8,13 s | 9,06 s |
| 2 % | >93,0 % | 6,71 s | 7,57 s | 8,44 s |
| 3 % | >94,5 % | 6,15 s | 6,94 s | 7,74 s |
| 4 % | >96,0 % | 5,54 s | 6,26 s | 6,97 s |

Cálculo propio. Para cada instante de decisión *D* se resolvió por bisección la igualdad entre el promedio de *p(D − 0,1 j)* para *j* entre 0 y 5 y el umbral *0,90 + máximo(0,016, 1,5 × error)*. Solo se varió el margen sobre la curva ideal. Es un ensayo de una condición necesaria, sin activar los demás filtros. Los valores superiores a 8 s muestran la holgura de la prueba, sin ampliar el intervalo que se desea informar. Otra forma de curva, una amplitud inicial mal estimada o el ruido cambian el resultado.

La consecuencia práctica es separar la **fecha del cruce** del **momento en que el programa puede confirmarlo**. Si se continúa observando hasta 10 s, la pregunta puede seguir siendo si cruzó dentro de los primeros 8 s. Hay que conservar el instante de retirada, congelar las cifras ya emitidas y probar expresamente casos que cruzan entre 8 y 10 s. Esperar abre la posibilidad de confundirlos con cruces anteriores. La idea de distinguir los dos tiempos ya se había ensayado en [39](../Anclaje39/README.md), [47](../Innovacion47/README.md) y [496](../Ciclos492/README.md).

### 2. El costo de cada comprobación es muy desigual

Recuento por archivo de los bancos `replica` y `adversa` de 574, conservando solo las llegadas para la primera tabla. Cada celda de rendimiento muestra aciertos con error absoluto estrictamente menor de 0,5 s sobre **todos** los intentos de esa banda. La columna neuronal conserva las exigencias de confianza de `soloRed`. No es una estimación forzada en todos los casos.

| Duración verdadera | Intentos | 568 | Solo red | 573 | 574 |
|---|---:|---:|---:|---:|---:|
| Menos de 3 s | 128 | 4 | 91 | 37 | 12 |
| 3 a menos de 6 s | 256 | 9 | 144 | 76 | 28 |
| 6 a menos de 7 s | 256 | 5 | 103 | 38 | 14 |
| 7 a menos de 7,5 s | 128 | 2 | 18 | 2 | 0 |
| 7,5 a 8 s | 256 | 3 | 3 | 0 | 0 |
| **Total** | **1.024** | **23** | **359** | **153** | **54** |

El recuento de controles y pendientes explica por qué la cobertura aislada engaña. Solo red dio 26 falsos en 6.144 controles y cuatro anticipaciones en 1.024 pendientes. 573 dio un falso y cero anticipaciones. 574 dejó ambos recuentos en cero en estas series matemáticas, pero añadió cinco falsos frente a 568 en los dos [ensayos separados de transferencia a cuadros](../Ciclos570/README.md).

Entre las 256 recuperaciones de 7,5 a 8 s, el programa anotó primero falta de confianza neuronal en 115, error óptico en reposo en 91, movimiento insuficiente en 35 y ausencia de giro sincronizado en 13. Solo una quedó anotada por cruce no sostenido y otra por discrepancia del verde. **Contar el primer rechazo subestima los problemas que aparecen después.** El límite de la cola existe aunque esa regla rara vez figure como primera causa.

Al comparar 573 y 574 por archivo, se retiraron 102 respuestas. La tabla clasifica cada respuesta retirada por la primera prueba adicional que falló.

| Primera comprobación adicional fallida | Aciertos perdidos | Errores ≥0,5 s evitados | Falsos en controles evitados |
|---|---:|---:|---:|
| El giro no mejora suficiente la predicción del reposo | 13 | 0 | 1 |
| Las zonas discrepan | 8 | 0 | 0 |
| El canal verde no corrobora el cambio | 44 | 1 | 0 |
| Los relojes discrepan | 34 | 1 | 0 |
| **Total** | **99** | **2** | **1** |

Cálculo retrospectivo. Se seleccionan filas con `candidato573` y sin `candidato574` y se agrupan por `motivo`. Se compara la cifra de 573 contra `referencia` cuando existe y se distingue un control de un pendiente por `condicion`. El orden de evaluación importa. Si solo se hubiera añadido la primera comprobación a 573, quedarían **140 aciertos, dos errores temporales y cero falsos** en estas mismas series. Es una hipótesis para examen nuevo. Eliminar un único filtro puede dejar que otro bloquee la misma toma.

Hay una segunda pérdida. Los 23 aciertos de 568 desaparecieron en 574. En 19 de ellos figuraba primero una condición del giro. En 13 hubo movimiento insuficiente para calibrar, en tres faltó sincronización y en otros tres la corrección no mostró beneficio. Una cámara estable y un sensor ausente son dos situaciones distintas. Conviene comprobar la estabilidad por una vía propia y abstenerse de atribuirla a un giroscopio sin muestras.

## Qué avances merecen conservarse

Las filas siguientes comparan lectores en las mismas escenas de cada estudio. Entre rondas cambian la duración, los controles, el fabricante de escenas sintéticas, la codificación y el significado de una respuesta aceptable. Un porcentaje aislado de una fila y otro de una época distinta no permiten medir una tendencia histórica.

| Etapa | Comparación que aporta evidencia | Interpretación |
|---|---|---|
| [Meseta](../Estabilidad/README.md) y [2.1.16](../Cifras17/README.md) | De 960 recuperaciones, 332 recibieron alguna lectura, 24 una cifra principal y 18 una cifra acertada. | Separar intervalo, cifra y acierto impide inflar la cobertura. El inicio es la retirada del operador, aunque el área siga oculta. |
| [29](../Temporal29/README.md) y [32](../Anatomia32/README.md) | En 480 señales lentas, 29 pasó de 136 a 175 aciertos a igual número de lecturas. En otra prueba, el centro estaba bien situado en 539 cifras y la condición estricta de ambas mallas se cumplió en 434. | Acertar el centro no prueba que todas las regiones conserven su identidad. |
| [51](../Centro51/README.md), [52](../Espera52/README.md) y [55](../Propagacion55/README.md) | En 1.536 cruces, 52 subió de 213 a 246 aciertos frente a 51 y las respuestas falsas o prematuras bajaron de 21 a 3. En 55, al invertir el reflejo se invirtió la propagación aparente en 34 de 36 manos comparables. | Conservar el sitio óptico y permitir esperar aportó señal. Un gradiente móvil también puede ser iluminación. |
| [65](../Hibrido65/README.md), [82](../Invariancia82/README.md) y [84–88](../Ciclos84/README.md) | El simulador incorporó contorno y pliegues. Al variar solo la sombra de contacto cambiaba la interpretación. En la confirmación de 85, las cuatro lecturas adicionales fueron rápidas. | Una media global puede ocultar el estancamiento en los rellenos lentos. |
| [120–124](../Ciclos120/README.md) y [174–178](../Ciclos174/README.md) | En 128 lentos, 124 aumentó de 10 a 15 los aciertos pero también de 11 a 19 las cifras. En el examen posterior de 864 cruces, 178 pasó de 132 a 152 aciertos frente a 172, con cero falsos en ambos. | La distribución temporal con posibilidad de no cruce y el valor de esperar merecen conservarse. La comparación es del sistema completo. |
| [210–214](../Ciclos210/README.md) y [240–244](../Ciclos240/README.md) | 244 acertó 196 de las 213 cifras en 864 recuperaciones. El 92,02 % entre admitidas se convierte en 22,69 % entre todas. Cinco de los seis aciertos extra frente a 232 ya provenían de un acuerdo anterior. | Comparar cada componente contra un control sencillo evita atribuirle el beneficio de sus predecesores. |
| [246–250](../Ciclos246/README.md) a [318–322](../Ciclos318/README.md) | [274](../Ciclos270/README.md) añadió ocho cifras lentas y cuatro aciertos en 672 recuperaciones. [310](../Ciclos306/README.md) ganó doce aciertos y agregó tres alarmas en dos manos. [316](../Ciclos312/README.md) ganó siete aciertos sin alarmas nuevas y subió el error. | Varias propuestas se movieron a lo largo del intercambio entre cobertura y error. La repetición de una alarma en la misma mano no equivale a tres personas. |
| [324–328](../Ciclos324/README.md), [334R](../Ciclos330/README.md) y [recalibración](../Ciclos336/README.md) | Con el mismo lector 244 sobre 96 recuperaciones hubo 22 aciertos en H.264 y 32 en RGB conservado. En el simulador recalibrado, añadir la rampa de color aumentó las alarmas de 1 a 19 y dejó siete aciertos en ambos escenarios. | La conservación del color ayuda, pero conservar una deriva de iluminación también puede engañar. |
| [342–346](../Ciclos342/README.md), [376](../Ciclos372/README.md) y [394](../Ciclos390/README.md) | En las mismas 29 lecturas, corregir el tiempo bajó el error de 1,33 a 0,61 s. En otra comparación, 394 frente a 376 elevó los aciertos de 31 a 50 de 256 lentos y redujo las alarmas de 15 a 7 de 576. No clasificó correctamente ningún prolongado de 128. | La corrección del tiempo puede avanzar sin resolver qué lado del límite corresponde. |
| [414–418](../Ciclos414/README.md), [438–442](../Ciclos438/README.md) y [444–448](../Ciclos444/README.md) | 418 reconoció mejor cambios de velocidad manteniendo 21 aciertos lentos en 192 intentos frente a 412. En 448 hubo 22 aciertos bajo 8 s frente a 26 de la base 376 y dos prolongados correctos frente a cero. | Una persona puede marcar la desaparición visual del contraste. Para saber qué porcentaje representa se necesita otra referencia. |
| [489T](../Ciclos486/README.md), [496](../Ciclos492/README.md) y [526](../Ciclos522/README.md) | En 27 lecturas, acercar las cifras hacia 7,75 s igualó los tres aciertos adicionales de 489T. Frente a 489T, 496 ganó cinco respuestas útiles en 288 recuperaciones sin perder aciertos. 526 ganó dos avisos correctos frente a 496 en 216 recuperaciones. | Una banda estrecha puede premiar la tendencia al centro. En estas rondas un aviso ≥8 s podía ser útil y se contaba por separado. |
| [544](../Ciclos540/README.md), [550](../Ciclos546/README.md) y [556](../Ciclos552/README.md) | El criterio anatómico pasó de 442 a 838 de 864 archivos, mientras los aciertos cortos de 544 pasaron de 5 a 8 de 204. En 556 la estabilidad neuronal superó 0,8 en 305 cruces y 309 detenciones. | Seguir el pulpejo sí mejoró. Una meseta estable sigue siendo compatible con una detención parcial simulada. |
| [562](../Ciclos558/README.md), [568](../Ciclos564/README.md) y [574](../Ciclos570/README.md) | En 100 pares la ordenación correcta cayó de 98 en RGB a 67 en CRF 28. En 574 la red completa estimó internamente en 0,231 s de error medio frente a 0,777 s con giro ajeno. Hubo copias con todas las señales idénticas y causas distintas. | La disponibilidad de cada señal y lo que permite identificar deben medirse por separado. Si todas las entradas coinciden, ningún lector determinista puede dar dos respuestas diferentes. |

## Qué comprobaría antes de cambiar la base

1. **Medir cuánto se gana por observar dos segundos más.** Registrar cuál era la decisión a los 8 s y qué cambió a los 10 s. Conservar la fecha de las cifras ya emitidas. Informar cuántos cruces tardíos se atribuyeron por error a los primeros 8 s.
2. **Medir cuánto aporta la imagen individual.** Entre 7,5 y 8 s, responder siempre 7,75 s da error menor de 0,5 s por construcción si se sabe de antemano que hubo cruce en la banda. En los mismos admitidos, comparar error continuo, sesgo y orden de los tiempos frente al reloj constante y frente a referencias permutadas dentro de la banda. El control constante no es un lector ciego.
3. **Separar identificación y publicación.** Guardar todas las razones de abstención, incluidas las que habrían fallado después de la primera. Publicar ganancias y pérdidas por archivo y remuestrear por mano o familia completa. Mantener las copias imposibles en el recuento de controles.
4. **Medir el salto entre simulador y teléfono.** Probar primero qué predice cada fuente en reposo y después de mover solo la luz, conservando el mismo tejido. Evaluar por separado si el instante de retirada coincide con una anotación independiente. Aun si mejoran las curvas simuladas, una prueba de cuadros sintéticos con retirada programada no acredita el funcionamiento de extremo a extremo en personas.
