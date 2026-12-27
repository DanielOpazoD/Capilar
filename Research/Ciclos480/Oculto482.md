# Capilar 482 · Qué se puede reconstruir cuando se descubre el pulpejo por partes

[Motor auxiliar](oculto482.py) · [Pruebas](pruebas482.py) · [Auditoría de desarrollo](evaluar482.py) · [Resultados](Resultados482.json)

Cuando un sector sigue cubierto al inicio, ¿puede la trayectoria de sus vecinos recuperar parte del contraste perdido? ¿Alcanza esa información para afirmar que la señal medida llegó al 90 %?

## Dos trayectorias del mismo tejido

1. Se toman los 19 instantes de 468, entre 0,5 y 9,5 s desde la retirada estimada. Se exigen al menos tres regiones con contraste visible desde el primer instante y suficientes observaciones. Si se proporcionan los cuadros, una segunda lectura afín busca zonas inicialmente ocultas y visibles a más tardar a los 2 s. Se conservan las regiones de la malla original y se excluye cualquier candidato visible desde el inicio que haya fallado su filtro de contraste.
2. Para cada aparición tardía se estima la escala que le faltaba a los 0,5 s. Se usa la mediana de las razones entre su contraste y el déficit fraccional de las zonas vecinas visibles desde el comienzo, con al menos tres instantes coincidentes durante los primeros 4 s. La escala se descarta si resulta inverosímil o la desviación absoluta mediana relativa alcanza el 15 %. Para rellenar cada hueco se necesitan al menos dos vecinos directos a un máximo de 15 píxeles del plano de reposo. Un dato discordante también puede quedar enmascarado. Las imputaciones nunca sirven como fuente de otra imputación.
3. La serie `observed` conserva las mediciones de las regiones visibles desde el inicio. La serie `restored` añade el contraste reconstruido y reduce al 45 % el peso inicial de las regiones que aparecieron tarde. Ambas expresan déficit normalizado respecto del primer instante visible común. Se usa una media robusta y se registra el soporte. Se comparan dos ajustes de trayectorias continuas y detenidas de [475](../Ciclos474/Oculto475.md). El segundo ajuste combina ambas series y reserva los cuatro últimos instantes a la vía directa.
4. El apoyo al cruce `event` toma el menor valor entre ambos ajustes. Además, se examinan las mediciones directas finales, el acuerdo entre regiones, el ruido y el riesgo de rebote. Para emitir `time` a partir de 7,5 s se exige un descenso terminal también en la pendiente transversal entre déficit absoluto e intensidad inicial. Esta pendiente elimina un desplazamiento aditivo común. Puede fallar frente a una sombra localizada o al confundir el dedo de interés.
5. `forecast` y `late` describen el T90 y la masa relativa desde 8 s si la recuperación continúa. `sensitivity` mide cuánto se movió el pronóstico respecto de `directForecast`. `uncertainty` resume el ruido y el cambio de escala del déficit. `score` pondera el respaldo de la cifra auxiliar. Ninguno de estos índices se ha calibrado en personas.

## Desarrollo retrospectivo

Se emplearon los 648 archivos de 478 correspondientes a 72 manos sintéticas. Cada escena tiene tres grados de compresión. Los controles incluyen una detención y un objetivo sin blanqueamiento por mano y compresión. Se inspeccionaron errores en este conjunto para desarrollar los criterios de rebote y desacuerdo espacial. La comparación describe el reloj aislado en datos conocidos y carece de valor confirmatorio.

| Medida en 478 | 475 | 482 |
|---|---:|---:|
| Cifras en recuperaciones | 63/216 | 42/216 |
| Error absoluto medio de las cifras | 0,536 s | 0,483 s |
| Cifras con error inferior a 0,5 s | 32/216 | 23/216 |
| Cifras en controles | 10/432 | 0/432 |
| Error absoluto en las 39 recuperaciones medidas por ambos | 0,476 s | 0,472 s |
| Cifras entre 7,5 y 8,5 s de referencia | 21/81 | 14/81 |
| Error absoluto medio en esa franja | 0,538 s | 0,533 s |
| Mismo lado del corte de 8 s en esa franja | 16/21 | 10/14 |

El menor error medio coincide con más abstenciones. En mediciones emparejadas la diferencia fue de apenas 0,004 s. La contribución a comprobar es si el acuerdo con otro lector ayuda a descartar falsos finales sin perder tantos aciertos. La selección original del tejido descartó o dejó sin soporte inicial 59 de las 216 recuperaciones. En ninguna de las 648 mallas se recuperó una zona que apareciera tarde. Los valores reconstruidos en estas escenas corresponden a huecos posteriores y datos discordantes.

## Prueba de ocultación parcial

Se separó aproximadamente el cuarto superior derecho de las mallas con nueve o más celdas disponibles. Se ocultaron las primeras una, dos y tres observaciones y se retiró la información de la escala inicial de esas celdas. El contraste inicial realmente observado se conservó para evaluar. Se comparó el error al reconstruir cada punto recuperado frente a copiar hacia atrás el primer valor que volvió a verse. El error se expresa en porcentaje del contraste a 0,5 s de esa celda.

| Duración oculta | Puntos reconstruidos en recuperaciones | Copiar el primer valor disponible | Vecindad |
|---|---:|---:|---:|
| 0,5 s | 1.044/1.265 | 14,46 % | 9,44 % |
| 1,0 s | 2.032/2.494 | 19,46 % | 10,36 % |
| 1,5 s | 3.009/3.696 | 23,13 % | 10,45 % |

La simulación de pérdidas se hizo sobre una huella ya elegida. La prueba presupone que ya se conoce dónde medir. En los tres ensayos, omitir el sector completo produjo 41 cifras en recuperaciones por condición con error absoluto medio de 0,498 s, 19 aciertos a menos de 0,5 s y un control positivo. Al rehabilitar regiones tardías el error de las cifras disponibles fue 0,471 s, con los mismos recuentos. Con el sector íntegro se obtuvieron 42 cifras, 23 aciertos y cero controles positivos en esos subconjuntos.

El falso final se repite en la misma mano 31033006, con compresión CRF 28, otro dedo activo y detención programada al 89,5 %. Se estimaron 3,9 s tanto al descartar el sector como al reconstruirlo. El indicador de apoyo `score` quedó cerca de 0,09 y `sensitivity` fue cero. Es posible que dos ajustes concuerden al perder las mismas referencias. Conviene exigir corroboración independiente antes de emitir una medición.

## Sensibilidad a la posición

En una segunda prueba se dividió cada malla de al menos nueve zonas en cuatro sectores disjuntos, primero por la mediana horizontal y luego por la vertical en cada mitad. Se volvió a estimar el T90 cuatro veces, omitiendo un sector completo por turno. Las muestras solapadas de cada prueba comparten el mismo video.

- De las 42 recuperaciones con cifra inicial, 20 conservaron una cifra en las cuatro omisiones. En esas 20, la estimación de la malla completa tuvo un error absoluto medio de 0,420 s y situó 19 del lado correcto de 8 s. Exigir cuatro cifras tiene un coste alto en cobertura.
- En 5 de 42 recuperaciones, al menos una omisión cambió el lado de 8 s respecto de la estimación con la malla completa. En 5 de 42, el desplazamiento fue de al menos 0,5 s. Los dos recuentos pueden solaparse.
- De los 168 controles con una malla de ese tamaño, 5 archivos de 4 manos activaron alguna vez el reloj al omitir un sector. Fueron tres detenciones y dos objetivos sin blanqueamiento. Ningún control activó el reloj en los cuatro ensayos.

La sensibilidad al sector elegido merece una comprobación específica en manos nuevas. Tomar la primera combinación que produzca una cifra puede seleccionar un falso final. Los índices de esta prueba solo documentan el problema y quedan fuera de la inferencia.

## Reproducir

Desde esta carpeta, las once pruebas sintéticas requieren NumPy. La auditoría también utiliza OpenCV, las superficies y las capturas de 478 almacenadas en `build/ciclos474`. Se verifica la correspondencia de cada captura con el identificador de contenido de su manifiesto. El comando de auditoría vuelve a generar el resumen JSON.

```bash
source ./entorno.sh
"$P" -B pruebas482.py
"$P" -B evaluar482.py
```
