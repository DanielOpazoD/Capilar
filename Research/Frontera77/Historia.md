# Capilar · Revisión crítica hasta la ronda 76

La prioridad es **demostrar cuándo la imagen aporta evidencia suficiente para afirmar que hubo cruce y para fecharlo**. El mayor avance anatómico apareció al enfrentar al lector con el dedo equivocado. Los avances temporales más convincentes combinaron información espacial, ejemplos emparejados y comprobación de que el cambio persiste. Entrenar más especialistas sobre las mismas trayectorias ha cambiado poco la cantidad de casos resueltos en manos nuevas.

Esta auditoría usa informes del proyecto y un recuento nuevo de los CSV de 76. La reserva 2.1.5 queda intacta. Los números de tiempo proceden de simulación. La unidad para estimar incertidumbre es la mano o familia completa, incluidas sus variantes.

## Qué se compara

- El T90 de las pruebas recientes transcurre entre la primera retirada del operador y el primer retorno del 90 % de la señal ponderada simulada en la región comprimida. El cese de fuerza, la primera imagen despejada y el final percibido por un observador pueden ocurrir en otros instantes.
- Una cifra válida se emitió tras el cruce. Puede ser inexacta. La cobertura es el número de cifras válidas dividido por todos los cruces. Un acierto exige además error absoluto menor de 0,50 s. La fracción de aciertos **sobre todos los cruces** penaliza tanto errores como abstenciones.
- En las pruebas recientes se cuenta como falso positivo una cifra en un control sin cruce o una emisión antes del cruce. El retraso hasta recibir la respuesta se informa aparte del T90 estimado. Una cifra calculada con la película completa no prueba rendimiento en tiempo real.
- Cada fila compara lectores sobre los mismos casos de su propia ronda. Entre rondas cambian las duraciones, el número de negativos, la compresión, el simulador, la definición de salida y el tiempo disponible. Sumar las mejoras o dividir dos coberturas de bancos distintos produciría una estimación engañosa.

## Dónde cambió el rendimiento

| Etapa y fuente | Resultado dentro del banco correspondiente | Qué aprendimos |
|---|---|---|
| [Segmentación inicial](../../Informe.md) | En dos videos públicos, centros dentro del contorno de 98 a 107 de 117. En recortes, solapamiento de 91,1 % en imágenes limpias y 72,9 % con oclusión simulada de piel. | Las marcas de un video están correlacionadas. La anatomía visible por sí sola no valida una duración. |
| [2.1.7 a 2.1.16](../../README.md) y [revisión 17](../Cifras17/README.md) | En 960 recuperaciones anteriores, 332 interpretaciones incluían 308 intervalos y solo 24 cifras, 18 en margen. Las vías nuevas de la revisión añadieron 19 propuestas en margen en dos series lentas y una en cinco generales. | Separar cifras, intervalos y rechazos. El muestreo dirigido puede exagerar una ganancia. |
| [18](../Local18/README.md) a [21](../Local21/README.md) | Tiempo de proceso en Mac de 811 a 615 ms por video en 15 archivos. La [revisión 19](../Fuentes19/README.md) pasó de 42 a 55 aciertos en 720 recuperaciones originales. | Medir rendimiento del dispositivo aparte del error. La revisión opcional y las copias comprimidas necesitan denominadores propios. |
| [22](../Curva22/README.md) a [30](../Ritmo30/README.md) | Óptica, cámara y referencia de falange. En [27](../Densidad27/README.md), 467 a 529 aciertos en 815 cifras. En 30, 291 a 62 falsos en 3.264 controles, con cobertura de 63,1 a 62,4 %. | Adaptar la luz ayudó, aunque [28](../Adaptacion28/README.md) retrocedió en lentos al releer otros bancos. |
| [31](../Estabilidad31/README.md) a [34](../Espacio34/README.md) | En [32](../Anatomia32/README.md), 236 a 363 aciertos en 800 recuperaciones y 385 a cero falsos en 2.000 controles con vecino activo. En la réplica de 34, 172 a 267 aciertos en 768 maniobras. | Una tarea anatómica explícita y ejemplos que varían solo el ruido fueron valiosos. Son pruebas diseñadas para esas confusiones. |
| [35](../Tejido35/README.md) a [41](../Color41/README.md) | En [36](../Final36/README.md), 8 a 55 aciertos en 320 casos con tres segundos después del T99. En [38](../Prolongado38/README.md), error de 2,100 a 1,215 s en 147 cortes comunes de rellenos mayores de 10 s. | La información posterior pesa mucho. Esos resultados no son alcanzables automáticamente cerrando a 9,90 s desde la retirada estimada. |
| [42](../Pausas42/README.md) a [47](../Innovacion47/README.md) | En [45](../Umbral45/README.md) se confirmaron 13 y 19 cruces, pero el error subió de 1,59 a 2,14 s. En 47 solo se acertó en 2 de 288 casos tras pausa. | La detención cercana al umbral, la reanudación y el truncamiento deben evaluarse aparte. |
| [48](../Huella48/README.md) a [54](../Eleccion54/README.md) | En [51](../Centro51/README.md), 209 a 242 aciertos tras incorporar el centro óptico. En [52](../Espera52/README.md), 213 a 246 aciertos y 21 a 3 falsos. Con menos de cinco segundos adicionales se perdió de 195 a 189 aciertos. | Esperar ayudó, con un coste de latencia. En [53](../Confianza53/README.md) el error de transferencia empeoró de 0,525 a 0,546 s. |
| [55](../Propagacion55/README.md) a [60](../Trayectorias60/README.md) | En 55 se ganaron 22 aciertos, pero la dirección cambió con la luz en 34 de 36 manos. En 60 se ganaron 19 netos y hubo un solo acierto de 238 cruces entre 8 y 10 s. | El gradiente puede representar luz. En la réplica de 60 bajó el error sobre las mismas cifras y el intervalo de ganancia de aciertos admitió cero. |
| [61](../Secuencias61/README.md) a [67](../Zonas67/README.md) | En [63](../Rastreo63/README.md), el error de posición se redujo de 1,76 a 0,88 píxeles y se añadieron 17 cifras en luz intensa, todas sin superposición fuerte en el cruce. En 67 se ganaron cinco lentas correctas y quedaron 361 de 384 sin cifra. | Los [pliegues](../Hibrido65/README.md) y el registro ayudan a mantener la identidad. El [filtro 66](../Capas66/README.md) no repitió su ganancia al cambiar la cámara. |
| [68](../Color68/README.md) a [72](../Espectro72/README.md) | En 68 y [69](../Reposo69/README.md) se añadieron cifras cortas. En [70](../Incertidumbre70/README.md), cobertura de la banda de verde de 89 % a 33 % al variar las detenciones. En [71](../Contrastes71/README.md), 11 a 17 aciertos en 640 lentas. En 72B se igualó a 71 en la confirmación. | La calidad de reconstrucción y la calibración de color requieren sus propias pruebas. Ninguna garantiza mejor T90. |
| [73](../Trayectorias73/README.md) a [76](../Luz76/README.md) | En 73B se añadieron dos cifras correctas en 640 lentas. En la confirmación de [74B](../Revision74/README.md), 9 a 11 aciertos en 20 cifras. En [75](../Especialistas75/README.md), 57 a 58 en 83 cifras. En 76, 62 a 64 en 93 cifras sobre 880 cruces. | Las últimas ganancias afectan principalmente a cifras que ya existían. 76B añadió dos en desarrollo y ninguna en las 120 manos reservadas para comprobarlo. |

## Recuentos nuevos de las 440 manos de 76

Se tomaron los grupos `prueba76` y `replica76` de [Comparacion.csv](../Luz76/Comparacion.csv) y exclusivamente `extra76` de [ComparacionB.csv](../Luz76/ComparacionB.csv). Las otras nueve filas del segundo archivo son cambios ya representados en el primero. Se usaron siempre las columnas de **76**. Las 4.928 filas corresponden a 880 cruces, 1.760 controles ordinarios y 2.288 variantes ópticas. Estas manos se consideran ahora desarrollo para nuevas hipótesis.

### Dónde se comprimen los tiempos

Para cada cruce con `route_t` se calculó el sesgo como media de `route_t − T`. Se trata del selector interno, antes del permiso de emisión. Los aciertos publicados se obtienen de `76_hit`, que puede incluir estimaciones heredadas.

| T90 real | Cruces | Con perfil | Sesgo interno | Error absoluto medio interno | Aciertos publicados / cruces |
|---|---:|---:|---:|---:|---:|
| <3 s | 158 | 101 | +0,640 s | 0,711 s | 26/158 · 16,5 % |
| 3 a <6 s | 282 | 212 | +0,611 s | 0,942 s | 28/282 · 9,9 % |
| 6 a <8 s | 252 | 170 | −0,108 s | 0,732 s | 10/252 · 4,0 % |
| 8 a 9,5 s | 188 | 114 | −1,049 s | 1,083 s | 0/188 |
| Total | 880 | 597 | | | 64/880 · 7,3 % |

**Una corrección fija de un segundo sería injustificada.** Al agrupar por el tiempo que el algoritmo realmente conoce, entre 7 y <8 s estimados hay 180 perfiles con sesgo +0,096 s. Entre 8 y <9 s estimados hay 40 con sesgo −0,114 s. Seleccionar por el T90 verdadero revela una compresión de los extremos, pero ese criterio está oculto durante el uso.

De los 114 perfiles con referencia desde 8 s, el [selector](../Luz76/selector76.py) dio el mayor peso al reloj 1 en 56 y al 0 en dos. Sus [límites](../Especialistas75/red75.py) son 7,75 y 4,75 s respectivamente. El reloj 2 quedó primero en los otros 56. Contando en esas mismas 114 señales cuántas veces cada estimación distó menos de medio segundo de la referencia se obtiene lo siguiente.

| Estimación interna | Principal, 56 | Réplica, 25 | Adicional, 33 | Total |
|---|---:|---:|---:|---:|
| Especialista lento, `clock2` | 24 | 9 | 8 | 41 |
| Reloj con mayor peso, `route_pick` | 13 | 4 | 4 | 21 |
| Promedio ponderado, `route_mix` | 6 | 1 | 3 | 10 |
| Promedio corregido, `route_t` | 19 | 3 | 5 | 27 |

Este diagnóstico usa la duración verdadera para definir el subgrupo. No permite adjudicar al especialista 41 mediciones adicionales. En los 101 perfiles de menos de 3 s ese mismo reloj acertó cero veces. El desafío es distinguir las recuperaciones tardías de las detenciones y los reflejos antes de elegir un reloj. También falta evidencia en 74 de los 188 casos tardíos sin perfil. La [extracción de entradas](../Especialistas75/luces75.py) exige un perfil de 74. Una cabeza nueva que conserva esa puerta nunca llegará a esos casos.

### ¿Se aprende a reconocer el rebote?

En 6 a <8 s, agrupando por `mode`, se obtienen 9 cifras de 75 cruces con rebote (7 aciertos), 2 de 127 con recuperación completa sin rebote (1 acierto) y 2 de 50 con color residual (2 aciertos). La cobertura con rebote es 12,0 % frente a 1,6 % en la recuperación completa. El recuento es pequeño y las otras variables pueden diferir.

En el [generador](../Espectro72/banco72.py), el rebote se añade después del T90 solo a recuperaciones positivas. En el [subconjunto nuevo de entrenamiento de 74](../Revision74/banco74.py), se obliga a las recuperaciones base a ser completas y se duplican con rebote o bajo contraste. [76](../Luz76/entrenar76.py) reutiliza un banco con varios subconjuntos. Esto **permite un atajo** que todavía hay que comprobar. El ensayo decisivo es mantener la misma mano, luz y referencia, variar solo el rebote y crear imitaciones ópticas parecidas en controles sin cruce.

De los 28 falsos observados en estas manos, 13 proceden de 440 variantes `cromatica` y uno de las 440 `pulso`. Los 28 afectan a 23 semillas distintas. En controles ordinarios se observaron 4/1.760. No se deben mezclar ambas tasas para predecir frecuencia en usuarios. El objetivo de cero falsos nuevos protege frente a regresiones. Conservar automáticamente toda emisión previa también preserva errores, por lo que merece una prueba separada de corrección de falsos heredados.

## Hipótesis que vale la pena enfrentar en paralelo

1. **Distribución del instante frente a promedio de tiempos.** Comparar el selector vigente con una distribución de primer cruce que reserve probabilidad para seguir bajo el umbral al cierre. La cadena previa ya incluye supervivencia. Medir qué añade usar esa distribución para decidir y fechar, frente a mantener el mismo extractor y variar solo la decisión. Probar cortes de la misma secuencia y verificar que la información futura no entre en el seguimiento.
2. **Contraste del tejido frente a cambio cromático externo.** Cruzar luz local, cámara, rebote y recuperación con positivos y negativos emparejados. Medir deriva del tiempo bajo iluminación alterada, falsos de cada familia y pérdidas dentro de los mismos pares. Un modelo que solo mejora al ver rebote queda descartado como solución general.
3. **Cobertura antes de la red temporal.** Revisar la identidad y la visibilidad de los 283 cruces sin perfil con una vía de seguimiento independiente y controles con vecino activo. Medir por separado el error del primer movimiento y del instante final. Registrar cuánto tejido conserva el seguimiento hasta el final y cuánto queda oculto.
4. **Transferencia.** Reservar mecanismos de generación, cámaras y personas completas. Para tomas reales autorizadas, obtener marcas independientes del primer movimiento y de la huella, una referencia óptica sincronizada con incertidumbre conocida y una serie separada de observadores humanos ciegos. Concordar con el cronómetro y recuperar el T90 óptico son objetivos distintos.

Antes de abrir otra cohorte, fijar versión y criterio. Informar aciertos por cruce, cobertura, error sobre las mismas cifras, pérdidas individuales, retraso de emisión, falsos por familia y nuevos falsos por identidad. Remuestrear por mano. Comparar siempre contra un reloj sin imagen y el modelo congelado. Una ganancia exclusiva del desarrollo o de una subpoblación elegida después de ver los resultados debe replicarse. Hasta entonces la aplicación y la investigación deben mantenerse separadas.
