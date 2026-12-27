# Capilar 660–665 · Qué queda del cambio de color cuando se estabiliza la luz

[Explorar las decisiones](Capilar665.html) · [Ver las 13 zonas](Luz665.html) · [Comparar seis escenas](Contraste664.html) · [Tabla de resultados](Totales665.csv)

**663C pasa a ser el lector de investigación de Directa 570 para iPhone sin accesorios.** Superó a 657P en selección y confirmación bajo las [reglas fijadas antes de evaluar](Plan660.md). El incremento de cobertura es pequeño y se concentra en recuperaciones de menos de 6 s. La referencia con dos luces moduladas sigue siendo 588B. La aplicación instalada en el iPhone permanece igual.

Se mide el tiempo desde el primer movimiento de retirada hasta el primer cruce del 90 % programado. La observación dura 10 s después de la retirada. Las últimas dos sirven de comprobación retrospectiva. El lector devuelve una cifra hasta 8 s o se abstiene. Una abstención deja el tiempo sin determinar. La prueba parte de un sitio y una retirada identificados. Las cifras proceden de simulaciones y carecen de validación clínica.

## Qué ganó y qué perdió

Se compararon los dos lectores sobre las mismas 8.192 familias de examen, de las que 3.072 corresponden al grupo general. Cada familia produjo ocho escenas y tres exposiciones correlacionadas. Hay 196.608 secuencias en total. En cada exposición, una escena alcanza T90 durante los primeros 8 s, seis son controles y una cruza más tarde. Cada acierto tiene error absoluto inferior a 0,5 s. La cobertura divide el número de tiempos emitidos en llegadas por todas las llegadas, incluidas las rechazadas.

| Medida | General 657P | General 663C | Todos 657P | Todos 663C |
|---|---:|---:|---:|---:|
| Llegadas | 9.216 | 9.216 | 24.576 | 24.576 |
| Mediciones | 4.155 | 4.171 | 7.569 | 7.588 |
| Cobertura | 45,08 % | 45,26 % | 30,80 % | 30,88 % |
| Aciertos | 4.088 | 4.103 | 7.463 | 7.479 |
| Error absoluto medio en lecturas comunes | 0,10241 s | 0,10130 s | 0,09925 s | 0,09847 s |
| Falsos positivos | 739 / 55.296 | 739 / 55.296 | 1.004 / 147.456 | 1.004 / 147.456 |
| Anticipaciones | 40 / 9.216 | 40 / 9.216 | 83 / 24.576 | 83 / 24.576 |

Las 16 mediciones nuevas del grupo general fueron correctas. En las lecturas previas, cuatro errores se corrigieron y cinco aciertos pasaron a error. Se conservaron todas las cifras. De las 1.133 familias generales que carecían de cifra en las tres exposiciones, siete obtuvieron su primer acierto. Las 16 mediciones corresponden a 14 familias. En todas las fuentes hubo 19 lecturas nuevas correctas, cuatro errores corregidos y siete aciertos perdidos. [Familias en selección](Familias664.csv) y [confirmación](Familias665.csv).

La [cobertura por exposición](Balance665.csv) en el grupo general pasó de 55,83 % a 55,99 % en cámara base, de 60,35 % a 60,55 % con ajuste de tono y de 19,08 % a 19,24 % con deriva de luz. El error medio en las mediciones comunes de la cámara base aumentó 0,00092 s. En las otras dos exposiciones disminuyó 0,00290 s y 0,00140 s.

Entre 6 y 8 s la cobertura general se mantuvo en 40,36 %, con un acierto adicional y un error medio que pasó de 0,11239 s a 0,10999 s. Entre 7,5 y 8 s ambos midieron 666 de 2.304 y acertaron 647. El error medio bajó de 0,12091 s a 0,11691 s. En el total de fuentes entre 6 y 8 s se perdió un acierto. La diferencia temporal es pequeña.

## Qué impide medir más rellenos lentos

La [auditoría de exclusiones](Perdidas665.csv) reproduce las decisiones de 663C y examina después cada condición. La columna «quedan» depende del orden de los filtros. «solo_este_filtro» cuenta las tomas que pasarían al quitar únicamente ese requisito. La franja de 7,5 a 8 s está incluida en la de 6 a 8 s.

De las 3.435 llegadas generales de 6 a 8 s sin cifra previa, 2.075 superaron los controles de entrada e historial. Tras los requisitos temporales y de concordancia quedaron 538. De ellas, 23 llegaron hasta la última prueba. Cambiar solo el margen temporal de 7,8 s habría recuperado cero. Quitar solamente el último filtro admitiría 23 lentas, 13 más cortas y seis controles de recuperación parcial compensada por luz. Es una exploración posterior al examen. Ninguna de esas cifras se ha añadido a la cobertura.

El último filtro de rescate exige que la proyección media del color residual entre 8,8 y 10 s sea inferior a 0,02 respecto al contraste inicial estimado. Es un requisito auxiliar más estricto que el cruce del 90 %. La proyección y el porcentaje programado del simulador son magnitudes distintas.

| Escenas que solo fallan por el residuo | Tomas | Mediana estimada | Mediana bajo luz ideal | Con error menor de 0,5 s si se aceptaran |
|---|---:|---:|---:|---:|
| Llegada antes de 6 s | 13 | 5,52 % | 0,05 % | 13 |
| Llegada entre 6 y 8 s | 23 | 4,17 % | 3,06 % | 22 |
| Recuperación parcial con luz | 6 | 3,12 % | 13,27 % | Sin T90 |

En 17 de las 23 tomas lentas el propio color ideal incumple ese requisito. Las seis parciales corresponden a cinco familias. Su residuo ideal varía entre 10,89 % y 17,12 %, mientras que la reconstrucción estima entre 2,25 % y 4,75 %. En estos casos la corrección elimina parte de la señal de tejido que interesa conservar. [Datos por toma](Residuo665.csv). La siguiente hipótesis es estimar el residuo esperable según la pendiente y el tiempo transcurrido desde el posible cruce, y comprobarlo con zonas de referencia independientes. Se requieren otras familias para evaluarla.

## Reconstrucción y aprendizaje

- **660** conserva las diferencias espaciales de 609. Cinco regresores aprenden cuánto desplazar conjuntamente las 13 zonas hacia la media estimada por 654. Un único peso por toma evita saltos artificiales de método. [Fórmula y entrenamiento](Color660.md).
- **661** entrena dos especialistas ópticos y dos temporales. Los primeros comparan tejido, sombras, reflejos, iluminación extendida y giro. Los temporales proponen curvas de recuperación continua y limitada. Las curvas representan hipótesis, incluso cuando la escena carece de perfusión simulada. Por sí solas no acreditan que se haya producido el evento.
- **662** combina 257 variables de una misma captura. Cuatro conjuntos de árboles y un comparador lineal se entrenaron con 25.174 tomas utilizables, 8.753 llegadas y 12.024 contrastes emparejados. Los árboles usan las señales cromáticas previas al ajuste de 660. La inferencia recibe una sola toma.
- **663C** corrige hasta 0,22 s la fecha de una lectura previa con evidencia válida. Para incorporar otra exige acuerdo de relojes, respaldo óptico y temporal, poca variación perpendicular y el control de residuo descrito arriba. Las reglas están en [decision663.py](decision663.py).
- **664–665** separan por familia selección y confirmación. Los exámenes de la ronda anterior forman parte del desarrollo. Se mantuvo apartada la reserva 2.1.5. [Diseño del banco](Banco660.md) y [adopción](Adopcion665.json).

## Color bajo iluminación constante

La [auditoría cromática](Color664y665.csv) incluye 73.728 secuencias del grupo general, también las que quedaron sin cifra. Mide error absoluto por zona en los tres canales relativos de color durante 101 instantes de 0 a 10 s. Las unidades son 22 × Δlog. El valor es menor cuando la estimación se acerca más al mapa del simulador bajo luz ideal.

| Escenario | 609 | 654 | 660 | Cambio de 660 frente a 609 |
|---|---:|---:|---:|---:|
| Todas las escenas | 0,027018 | 0,049079 | 0,021366 | −20,9 % |
| Llegadas | 0,047495 | 0,037019 | 0,031138 | −34,4 % |
| Llegadas con deriva de luz | 0,066121 | 0,039695 | 0,037975 | −42,6 % |
| Recuperación parcial compensada por luz | 0,048912 | 0,057879 | 0,043468 | −11,1 % |
| Sombra | 0,043542 | 0,083926 | 0,034621 | −20,5 % |
| Reflejo | 0,000885 | 0,064655 | 0,000950 | +7,4 % |
| Iluminación extendida | 0,000053 | 0,028988 | 0,000077 | +44,7 % |

El cambio en las últimas dos categorías es pequeño en unidades absolutas. Por construcción, el error espacial tras retirar la media se mantiene igual al de 609. Mejora sobre todo la reconstrucción de la media. La exactitud del color y la del tiempo se evaluaron por separado.

## Controles y reproducibilidad

Los 739 falsos positivos generales fueron los mismos por identidad. Hubo 616 recuperaciones parciales compensadas por luz, 95 sombras y 28 giros. [Causas en 664](Causas664.csv) y [665](Causas665.csv). En el [visor de seis escenas](Contraste664.html), una llegada da 5,12 s frente a 5,07 s del simulador. En otro ejemplo la señal aparente conduce a 6,91 s aunque el tejido se queda en 81,8 %. Los ejemplos se eligieron para explicar errores y aciertos.

Solo 663C superó la [selección](Decision664.json) y se volvió a evaluar en la [confirmación](Decision665.json). Ganó siete y ocho aciertos generales, respectivamente. El cambio de la puntuación U2 general, con remuestreo por familia, fue de +0,087 puntos con intervalo descriptivo del 95 % de −0,217 a +0,369 y de +0,217 con intervalo de +0,022 a +0,434. El primer intervalo incluye cero. La [comparación de variantes](Lecturas665.csv) explica por qué se descartó 663L. Aunque añadió 39 aciertos netos y evitó 41 alarmas en el total de selección, creó tres nuevas y otra en Swift. 663R evitó 41 sin añadir ninguna, pero retiró diez aciertos y perdió dos aciertos netos en total.

El [extractor Swift](MetricasSwift664.json) recibió 1.176 secuencias RGB simuladas. Los 26 rechazos de entrada siguen en el denominador correspondiente. Se pasó de 146 a 147 aciertos sobre 288 llegadas, con las mismas 22 alarmas sobre 792 controles y cero anticipaciones sobre 96 pendientes. El error medio de lecturas comunes aumentó 0,00111 s. Queda por contrastar con grabaciones independientes de iPhone.

Se procesaron de nuevo en CPU [6.594 tomas de selección](Comprobacion664.json) y [6.557 de confirmación](Comprobacion665.json), incluidas todas las que recibieron cifra de algún candidato evaluado y una muestra fija de las abstenciones. Se mantuvieron el orden, los vetos, las decisiones de admisión y los aciertos de 657P y 663C. La mayor diferencia numérica de 663C fue de 0,0082 s.

Cuatro NVIDIA L4 de Google Cloud ejecutaron 56.000 pasos en total con 16.384 familias distintas y 7.168.000 presentaciones repetidas. Se enviaron únicamente programas de simulación y entrenamiento. El coste de cómputo estimado con espera es de US$0,40, pendiente de facturación definitiva. [Registro del entrenamiento](nube/Nube.json) y [cierre de los recursos temporales](nube/Restauracion.json).

## Uso local

Desde esta carpeta, en el entorno Python de Capilar, el siguiente ejemplo usa la entrada sintética del repositorio. Los archivos de salida deben ser nuevos. Se exportan 1.313 observaciones por zona e instante y 101 pares de hipótesis. Exportar curvas tampoco implica que se haya confirmado el T90.

```bash
python3 -B ../ModeloActual/actual.py ../Ciclos590/ejemplos/par-identico.json \
  --retirada-us 4000000 --guardar-fusion zonas.csv --guardar-hipotesis curvas.csv
bash reproducir665.sh --pruebas
```

Para repetir los exámenes locales con los pesos guardados se usa `bash reproducir665.sh` en macOS con Swift y las dependencias de investigación. Reservar unos 25 GB para datos intermedios en `build/ciclos660`. La opción `--desarrollo` requiere las matrices archivadas de 653. Para repetir las transformaciones en Apple Silicon pueden activarse las variables de [banco660.py](banco660.py) y `CAPILAR_661=mps`. Las exportaciones de 609 y 654 se mantienen mediante `--guardar-color` y `--guardar-luz-constante`. El lector 657P continúa disponible en [su módulo original](../Ciclos653/lector659.py).
