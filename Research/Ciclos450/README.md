# Capilar 450–454 · Cuánto color llega al lector

[Abrir panel local y visor del iPhone](Capilar454.html) · [432 lecturas](Evaluacion454.csv) · [Casos que cambiaron y errores](Incidencias454.json) · [Repetir las pruebas](Reproducir.md)

**Decisión.** Incorporar la exportación directa de 450 al laboratorio del iPhone. Conservar 448 como comparador de investigación y 376 como base histórica. No promover 454. En los tiempos de 7 a menos de 8 s bajamos de 10 a 5 aciertos entre 54 videos. De 6 a menos de 7 s mantuvimos 15 de 36. Se preserva el motor de la app. La reserva 2.1.5 queda intacta.

## El hallazgo útil para el teléfono

La compresión puede eliminar la diferencia que buscamos. Frente a un control que se detiene cerca del 90 %, la versión CRF 28 conservó píxeles idénticos en 11 de 48 pares hasta el T90, en ocho hasta medio segundo después y en tres hasta el final. Los tres pares completos son idénticos incluso en sus bytes. El lector 454 se abstuvo en los tres pares. Con RGB conservado y CRF 18 apareció alguna diferencia antes o al alcanzar el T90 en los 48 pares. Una diferencia de píxel puede proceder del codificador y no garantiza que se pueda interpretar. [Banco y método](Banco454.md) · [Auditoría por píxel](Pixeles454.json)

Sobre las mismas 30 manos lentas y con 448 fijo, cambiar de CRF 28 a CRF 18 dio cuatro cifras y dos aciertos adicionales. Se eliminaron las dos falsas alarmas del brazo más comprimido, con un nuevo error de lado de 8 s. Al pasar de CRF 28 a RGB se ganaron ocho cifras y cinco aciertos, con intervalo percentil de 0 a 10 aciertos adicionales al remuestrear manos. Desaparecieron dos falsas alarmas y apareció una distinta. Por eso **el cambio a RGB tampoco cumple el criterio de cero falsas alarmas nuevas por escena**. El formato RGB es una referencia del simulador. El sensor, la óptica y el procesado físico del teléfono siguen pendientes de comparación.

## Qué puede probar Daniel

Con una compilación actualizada del proyecto en Xcode, abrir **Prueba de cámara · Laboratorio → Directa 450**. Tras la captura, seleccionar **Serie 450 · cada cuadro → Guardar archivo… → En mi iPhone**. Conservar la señal en privado. La tercera sección del panel permite abrir el JSON localmente sin enviarlo y alternar entre 13 zonas. La zona 7 es la central. Este visor compara la señal, sin deducir el instante de retirada.

En el Mac, con una rampa sintética cuyo centro, inicio y cambio total eran conocidos, el H.264 desplazó un cruce de 6 a 5 s, otro de 7,5 a 9,3 s y ocultó el de 8,5 s. La entrada directa reprodujo los tres. Ambas fuentes rechazaron el único control al 89 %. Es una sonda del codificador y no un ensayo del motor de la app. Se compiló para iOS y se compiló el objetivo de pruebas del simulador. No se ejecutó en un iPhone físico ni en un runtime de simulador. [Ensayo de captura y contrato](Captura450.md)

## Diseño del ensayo

Se generaron 576 videos con 64 manos simuladas. Las primeras 16 manos se usaron para desarrollo. Examen y réplica comprenden 24 manos nuevas cada uno, con 9 videos por mano. Son 432 observaciones y 429 archivos distintos por contenido. Las copias y los pares nunca cuentan como manos independientes. La prueba comparte generador con el desarrollo. El T90 es el primer cruce programado desde el inicio de la retirada. Las cifras se reservan a tiempos inferiores a 8 s. La decisión retrospectiva utiliza hasta 9,9 s tras la retirada estimada. Las categorías prolongadas no reciben un número mayor.

La cobertura usa como denominador las recuperaciones de la franja seleccionada. El numerador cuenta cifras del lado correcto emitidas después del cruce. Un acierto exige además error absoluto estrictamente menor de 0,5 s. El promedio del error solo incluye esas cifras del lado correcto, acertadas o no. El FP es toda emisión en un control o antes del cruce. Todos los FP observados de 448 y 454 correspondieron a detenciones. Las columnas de seguridad abarcan el formato completo.

## Qué cambió en los rellenos de 6 a menos de 8 s

| Fuente | Lector | Cifras | Cobertura | Aciertos <0,5 s | Error medio absoluto | FP en controles de esa fuente | Errores de lado en todas las llegadas |
|---|---:|---:|---:|---:|---:|---:|---:|
| RGB conservado | 376 | 14/30 | 46,7 % | 9/30 | 0,441 s | 2/96 | 3/48 |
| RGB conservado | 448 | 18/30 | 60,0 % | 11/30 | 0,426 s | 1/96 | 2/48 |
| RGB conservado | 454 | 17/30 | 56,7 % | 10/30 | 0,448 s | 1/96 | 2/48 |
| H.264 CRF 18 | 376 | 10/30 | 33,3 % | 6/30 | 0,518 s | 3/96 | 2/48 |
| H.264 CRF 18 | 448 | 14/30 | 46,7 % | 8/30 | 0,520 s | 0/96 | 1/48 |
| H.264 CRF 18 | 454 | 13/30 | 43,3 % | 7/30 | 0,549 s | 0/96 | 1/48 |
| H.264 CRF 28 | 376 | 6/30 | 20,0 % | 1/30 | 1,221 s | 3/96 | 1/48 |
| H.264 CRF 28 | 448 | 10/30 | 33,3 % | 6/30 | 0,728 s | 2/96 | 1/48 |
| H.264 CRF 28 | 454 | 8/30 | 26,7 % | 3/30 | 0,929 s | 2/96 | 1/48 |
| Tres formatos | 376 | 30/90 | 33,3 % | 16/90 | 0,623 s | 8/288 | 6/144 |
| Tres formatos | 448 | 42/90 | 46,7 % | 25/90 | 0,529 s | 3/288 | 4/144 |
| Tres formatos | 454 | 38/90 | 42,2 % | 20/90 | 0,584 s | 3/288 | 4/144 |

## Todos los tiempos y componentes del lector

| Método | Cifras | Aciertos <0,5 s | Error medio absoluto | ≥8 s correctos | Lado incorrecto | FP | FP nuevos frente a 448 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 376 | 41/108 | 21/108 | 0,611 s | 1/36 | 6 | 8/288 | 6 |
| 448 | 51/108 | 31/108 | 0,498 s | 5/36 | 4 | 3/288 | 0 |
| Solo corregir el reloj | 51/108 | 30/108 | 0,496 s | 5/36 | 4 | 3/288 | 0 |
| Corregir y proteger la frontera | 47/108 | 26/108 | 0,525 s | 5/36 | 3 | 3/288 | 0 |
| Corregir y ampliar sin veto | 51/108 | 30/108 | 0,496 s | 5/36 | 5 | 3/288 | 0 |
| 454 completo | 47/108 | 26/108 | 0,525 s | 5/36 | 4 | 3/288 | 0 |

## Qué falló y qué conservar

* **La protección de la frontera fue demasiado amplia.** Retiró cuatro aciertos de dos manos de 7,0 y 7,8 s, y evitó una cifra errónea sobre una recuperación de 8,0 s. La única apertura apareció con RGB en la mano 31018007. Dio 7,42 s para una recuperación de 8,07 s. Aunque el total de errores de lado siguió en cuatro, hubo un error nuevo.
* **El cambio del reloj perjudicó a los lentos.** En las 38 cifras lentas compartidas el error pasó de 0,572 a 0,584 s. En el conjunto de 47 cifras compartidas pasó de 0,530 a 0,525 s. Entre los 90 lentos, el intervalo percentil del cambio en aciertos fue de −11 a 0 y el del cambio en cifras de −10 a 0. Se hicieron 10 000 remuestreos por mano dentro de cada serie. Los límites describen esta simulación y no establecen equivalencia o seguridad clínica.
* **Las tres falsas alarmas persistieron.** Dos detenciones al 89,5 % y una al 88 % produjeron respuestas de ambos lectores. Ningún caso sin blanqueamiento generó respuesta. En el examen los aciertos puntuales globales bajaron de 13 a 12 y en la réplica de 18 a 14. El desarrollo anticipaba una ganancia que no se reprodujo.
* **La mejor clasificación no bastó.** La red global de 452 obtuvo AUC de 0,954 para distinguir llegada y control, frente a 0,947 del índice 448 y 0,953 del conjunto 452. El índice óptico detectó ambos niveles de compresión en los 288 videos CRF 18 y 28. Esta separación del códec no garantiza tiempos acertados. Es posible que reconozca rasgos del simulador. [Resultados por brazo](Resultados454.json) · [Diagnóstico óptico](Optica451.md) · [Regla sellada](Decision453.md)
* **Siguiente prueba.** Comparar primero las trayectorias directas y guardadas del mismo evento con iguales zonas, marcas y pérdidas. Separar los casos que ya llegan sin contraste de aquellos donde el MOV lo elimina. Probar después una alerta de incertidumbre cerca de 8 s que conserve el reloj previo en modo de investigación, en manos inéditas y antes de volver a ajustar cortes. Ninguna salida se ha validado clínicamente.

## Trazabilidad

El trabajo se dividió entre captura, óptica, generación del banco e integración. Cuatro GPU NVIDIA L4 de Google Cloud entrenaron 16 redes en 27 200 pasos y 4 352 000 presentaciones con repetición de perfiles sintéticos. Se retiraron dos trabajos, el depósito temporal y la cuenta de servicio temporal. Se comprobaron los servicios y roles tras el cierre. Las 24 relecturas desde MP4 coincidieron con el procesamiento en lote, incluidas cinco emisiones de 454. La discrepancia temporal máxima fue inferior a una millonésima de segundo. [Paridad](Paridad454.json) · [Método y costos](Reproducir.md)
