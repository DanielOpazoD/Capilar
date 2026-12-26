# Capilar 608–612 · Reconstruir el color del pulpejo bajo luz constante

[Plan inicial](Plan.md) · [Regla de 611](Umbrales611.md) · [Visor del primer examen](Capilar612.html) · [Revisión tras la falsa alarma](Plan612R.md)

Este trabajo estudia el tiempo desde el primer movimiento de retirada hasta el 90 % de recuperación programada del tejido. Se mide hasta 8 s y se observan 10 s para buscar evidencia posterior. Se conserva la tolerancia estricta de error absoluto inferior a 0,50 s y se informa aparte el margen flexible de 601. Una cifra en una escena sin T90 tisular es una falsa alarma, por muy parecida que sea a la de otra escena. Tampoco se interpreta abstención como prolongación.

## Decisión final · 612R para Directa 570

[Visor de la confirmación](Capilar612R.html) · [Tabla por duración](Resumen612R.csv) · [Resultados e intervalos](Resultados612R.json) · [Selector](../ModeloActual/actual.py)

Tras identificar una nueva falsa alarma en la ampliación, congelamos 612R en el commit 4e59222a. Entre 9 y 10 s, las medias de las dos curvas de recuperación deben quedar a menos de dos puntos porcentuales del reposo para rescatar una abstención de 607. Es un control de consistencia posterior. El reloj sigue fechando el 90 %. El modelo puede abstenerse incluso si el tejido sí llegó. La condición se aplica solo a los rescates. Se conservan el veto y el reloj ajustado.

La confirmación empleó **32.528 secuencias simuladas inéditas** de 4.032 familias, con el doble de familias bajo dos luces que en el primer examen. Hay 4.160 recuperaciones, 24.336 controles y 4.032 cruces tardíos. La confirmación se informa por separado de los datos que motivaron la revisión.

| Comparación en la confirmación | 607 | 612R |
|---|---:|---:|
| Cifras emitidas en recuperaciones | 1.467 | 1.494 |
| Cobertura | 35,26 % | 35,91 % |
| Aciertos con error < 0,50 s | 1.446 | 1.482 |
| Error absoluto medio entre las recuperaciones con cifra | 0,1156 s | 0,0866 s |
| Error absoluto medio en las 1.453 recuperaciones comunes | 0,1151 s | 0,0873 s |
| Error con signo entre las recuperaciones con cifra | −0,0437 s | −0,0098 s |
| Falsas alarmas | 262 | 236 |
| Tasa en controles | 1,077 % | 0,970 % |
| Anticipaciones | 7 | 7 |

Frente a 607 hubo **cero falsas alarmas nuevas y cero anticipaciones nuevas** en esta confirmación. 612R evitó 24 falsas alarmas de luz que compensaba la recuperación parcial y dos sombras. Persistieron 174 compensaciones, 38 sombras, 16 copias y ocho giros. El modelo rescató 41 recuperaciones y perdió 14. La variación de cobertura fue de +0,65 puntos [0,29 a 0,99]. El cambio del error en casos comunes fue de −0,0278 s [−0,0318 a −0,0236]. [612 original](Resultados612confirm.json) volvió a producir una alarma nueva en esta prueba. [611S](Resultados611Sconfirm.json) consiguió la misma reducción de alarmas que 612R con 41 aciertos menos.

| Serie | Cifras 607 → 612R | Aciertos 607 → 612R | Error medio 607 → 612R | Falsas alarmas 607 → 612R |
|---|---:|---:|---:|---:|
| Principal | 895 → 885 | 881 → 873 | 0,101 → 0,092 s | 180 → 162 |
| Dos fuentes de luz | 445 → 485 | 438 → 485 | 0,152 → 0,081 s | 45 → 38 |
| Copias indistinguibles | 5 → 5 | 5 → 5 | 0,127 → 0,076 s | 10 → 10 |
| Extractor Swift | 122 → 119 | 122 → 119 | 0,088 → 0,071 s | 27 → 26 |

**El aumento de cobertura se concentra en la serie de dos luces.** En el extractor Swift se usaron 784 capturas sintéticas a 1080p, con 26 rechazos de entrada incluidos. El intervalo del cambio de error en casos comunes incluye cero. En el tramo de 6 a 8 s, los aciertos aumentaron de 782 a 787 entre 2.576 llegadas y el error bajó de 0,124 a 0,089 s, pero se emitieron tres cifras menos. Entre 7,5 y 8 s se pasó de 212 a 213 aciertos sobre 1.040. El escaso número de cifras de la serie de copias impide sacar conclusiones de su error medio.

Las [series ya consultadas](Retrospectiva612R.json) se volvieron a analizar sin alarmas nuevas en la revisión. No se agregan a la confirmación. La ausencia de eventos nuevos dentro de estas pruebas no garantiza que nunca aparezcan. El lector experimental pasivo asciende a 612R por el balance global. Se conserva la referencia 588B para datos con dos iluminadores modulados. La serie con dos fuentes de luz ambiental sigue usando una cámara pasiva.

## Qué aprendió la red

1. En [608](objetivo608.py) se obtiene del simulador el color que tendría el mismo tejido en la misma cámara bajo luz blanca constante, sin brillo, movimiento, ruido, redondeo ni compresión. Se conserva la respuesta tonal. Las entradas para inferencia son la toma ordinaria con 13 zonas, ocho testigos exteriores, textura y movimiento. Las etiquetas de color no son entradas. Se comprobó la igualdad de las señales con y sin instrumentación.
2. En [609](red609.py) cada red estima simultáneamente la trayectoria de recuperación, el contraste por zona, el reloj y la posible causa. Compara el campo de luz del anillo con el centro, calcula gradientes y desviaciones y usa convoluciones temporales con diferentes separaciones entre muestras. La primera toma visible actúa como referencia de dirección, contrastada con el reposo previo. Se utilizan 20 muestras previas y 101 desde la retirada.
3. En [610](reconstruir610.py) se combinan las tres redes supervisadas en color. La fase de la trayectoria y la proyección sobre la huella inicial dan dos estimaciones auxiliares de cruce sostenido durante tres muestras. Con un ancla débil la proyección se marca sin cruce. 10,1 es un código interno para ausencia de cruce. Estas estimaciones auxiliares no se muestran como T90.
4. En [611](decision611.py) una regresión robusta aprendida sobre los bancos previos combina esos dos relojes con el nuevo reloj neuronal y 607. Limita la corrección a 0,35 s. Un clasificador estima el apoyo conjunto a la cifra. El puntaje no es una probabilidad clínica. Las redes pueden coincidir en el mismo error. La [regla](Umbrales611.md) separa corrección de tiempo, veto y rescate.
5. En 612 se evalúa la regla en nuevas familias, preservando los fallos de entrada. La [prueba de resistencia](Resistencia612.json) adicional reveló el fallo que motivó [612R](Plan612R.md).

## Evaluación física

En las 23.552 escenas con objetivo físico del primer examen, el error absoluto medio se calcula sobre 101 instantes × 13 zonas × tres componentes por secuencia. Las componentes son cambios respecto del reposo en 22 veces el logaritmo natural de R/G, B/G y G. El visor ilustra una sola componente con signo invertido y mediana espacial. No se interpreta el error cromático como segundos ni como porcentaje de flujo sanguíneo.

| Escenas | Cantidad | Cámara | Plano de ocho testigos | Red |
|---|---:|---:|---:|---:|
| Todas con etiqueta cromática | 23.552 | 0,15378 | 0,08951 | 0,02079 |
| T90 hasta 8 s | 2.944 | 0,08875 | 0,04233 | 0,03838 |
| Recuperación parcial compensada por luz | 2.944 | 0,11403 | 0,07883 | 0,04240 |
| Solo óptica | 11.776 | 0,21232 | 0,12704 | 0,01215 |

Las muestras de Swift se evaluaron en tiempo y detección. Carecen de esa etiqueta cromática ideal. El promedio de color mejora sobre todo en controles. En las llegadas de la prueba de copias idénticas, el plano obtiene 0,0351 y la red empeora a 0,1209. Es imposible resolver esas copias a partir de esta entrada. Véanse los [datos por óptica](Color612.json).

**Efecto del aprendizaje de color sobre el reloj.** Las variantes 0 y 1 compartieron semilla, datos y 8.200 pasos. Solo la segunda recibió supervisión directa de color. Antes de filtrar las cifras, el error del reloj cambió de 0,1722 a 0,1717 s en el banco principal, de 0,0947 a 0,0974 s con otras luces y de 0,1356 a 0,1437 s en Swift. La supervisión directa de color por sí sola no explica la mejora temporal. Las variantes 2 y 3 cambiaron también los ejemplos, la inicialización y el peso de clasificación por pares. El color de la variante 0 proviene de una salida no entrenada para color.

## Primera comparación independiente de 612

Se fijaron las reglas antes de abrir la réplica. En 3.072 familias hubo 3.328 recuperaciones, 18.720 controles sin T90 y 3.072 cruces posteriores. Se incluyeron los 26 rechazos de las 1.568 capturas Swift de 1080p. Los errores de esta tabla se calculan sobre las cifras emitidas en recuperaciones reales del simulador. Los fallos de detección tienen su propia columna.

| Modelo | Cifras | Aciertos | Error medio | Falsas alarmas | Nuevas | Anticipaciones |
|---|---:|---:|---:|---:|---:|---:|
| 607 | 1.277 | 1.263 | 0,108 s | 240 | — | 5 |
| 611T · solo tiempo | 1.277 | 1.270 | 0,086 s | 240 | 0 | 5 |
| 611S · tiempo y veto | 1.266 | 1.260 | 0,084 s | 216 | 0 | 5 |
| 611B · rescate amplio | 1.522 | 1.513 | 0,087 s | 231 | 15 | 5 |
| 612 | 1.296 | 1.290 | 0,084 s | 216 | 0 | 5 |

Frente a 607, la cobertura aumentó 0,57 puntos porcentuales [0,21 a 0,96]. En las 1.266 mediciones comunes, el error bajó 0,0225 s [0,0183 a 0,0268]. Se evitaron 24 falsas alarmas de compensación luminosa. Se recuperaron 30 llegadas y se perdieron 11. Los aciertos en Swift pasaron de 208 a 207 sobre 384, con error de 0,089 a 0,068 s. En 6–8 s se ganaron ocho aciertos y dos cifras. La diferencia de cobertura en ese tramo incluye el cero. El aumento global se concentra en el generador de dos fuentes. [Resultados](Resultados612.json) · [Resumen](Resumen612.csv).

En las 16.384 escenas siguientes se evitaron 12 falsas alarmas y hubo una nueva. En la familia 6402955, el tejido del control llegó al 81,75 % a los 10 s y 612 informó 5,92 s. La revisión exige concordancia con el reposo en la cola para los rescates. Conserva la fecha del T90. Su evaluación en las familias anteriores pasa a ser retrospectiva.

## Alcance y recursos

Son simulaciones con nuevas familias, en parte de los mismos generadores que se usaron para entrenar. Los intervalos al 95 % remuestrean familias completas 2.000 veces dentro de cada serie. No expresan la incertidumbre de una persona concreta. Las estimaciones requieren que ya esté ubicado el tejido y anotada la retirada. No se ha medido la exactitud de ese paso, la generalización a pacientes ni la robustez a otras cámaras reales. No se modificó la aplicación instalada. No se utilizaron vídeos privados ni la reserva 2.1.5.

El entrenamiento utilizó cuatro NVIDIA L4 de Google Cloud en paralelo. Se procesaron 4.198.400 presentaciones, con repetición, sobre 12.288 familias únicas y 98.304 secuencias de entrenamiento. Los dos primeros brazos compartieron 4.096 familias. Se enviaron tres archivos de código y se generaron las simulaciones en cada tarea. Se verificaron las sumas de los pesos. [Registro de ejecución](nube/Nube.json) · [Restauración](nube/Restauracion.json). La estimación técnica del script fue 0,24 USD incluyendo la espera del cliente. No es un cargo confirmado. El entorno volvió a 37 servicios, las mismas asignaciones de cuentas de servicio y ningún depósito temporal. La inferencia por lotes se hizo en el Mac mediante Metal y el lector aislado funciona en CPU.


## Uso y reproducción

Desde la raíz del proyecto, con Python 3.12, PyTorch y NumPy, el selector acepta una exportación JSON de Directa 570 y la marca de retirada en microsegundos de la cámara. La marca del ejemplo es propia de esa exportación. Un MOV corriente carece de estas mediciones auxiliares. El ejemplo es una señal ambigua y sirve para probar la ejecución. El CSV opcional debe ser nuevo y contiene 101 × 13 filas con posición, tiempo y tres contrastes por método.

```bash
python3 -B Research/ModeloActual/actual.py Research/Ciclos590/ejemplos/par-identico.json --retirada-us 4000000 --guardar-color zonas.csv
```

Desde Research/Ciclos608 se pueden comprobar los pesos y el lector sin nube. La repetición completa usa una copia limpia en macOS Apple Silicon con Xcode, varios GB de espacio temporal y las ponderaciones incluidas.

```bash
bash reproducir612.sh --pruebas
CAPILAR_610=mps bash reproducir612.sh
```

Los resultados de la repetición quedan en build/ciclos608. Las variantes 611T, 611S, 611B, 612 y 612R pueden compararse en lector612.py con la opción --modo. El ajuste guardado en Ajuste611.json permite repetir las decisiones sin volver a calibrar. Para volver a ajustar se necesitan los bancos previos de 602–607, sus archivos raw y sus predicciones, scikit-learn y SciPy. El entrenamiento de las redes se documenta en nube/entrenar609.py. La comprobación de integridad se basa en el contenido exacto de los archivos originales del entrenamiento. Entre plataformas pueden variar los últimos decimales.
