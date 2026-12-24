# Capilar 457 · ¿Cuánto cambia el resultado al mover el corte?

T90 sigue siendo el primer cruce del 90 % desde el inicio de retirada. En una curva simulada conocemos esta fracción. En una película solo vemos la transformación óptica de la escena. La respuesta humana también incluye el instante elegido para arrancar el cronómetro, la reacción al final y posibles redondeos.

## Cambiar el objetivo cambia los controles

[Resultados de desarrollo 454](Umbrales457.json). Hay 16 manos con recuperación completa, una versión detenida y otra sin blanqueamiento para cada mano. Se cuenta una sola vez cada trayectoria aunque tenga tres codificaciones. El simulador conserva 301 muestras entre la retirada y 10 s a 30 Hz. De las 16 recuperaciones completas, 10 tienen T90 entre 6 y menos de 8 s.

| Fracción | Completas que cruzan en 10 s | Detenidas que cruzan | Lentas que cruzan | Desplazamiento mediano en lentas frente al T90 |
|---|---:|---:|---:|---:|
| 85 % | 16/16 | 14/16 | 10/10 | −1,500 s |
| 88,5 % | 16/16 | 8/16 | 10/10 | −0,517 s |
| 90 % | 16/16 | 0/16 | 10/10 | 0,000 s |
| 95 % | 7/16 | 0/16 | 5/10 | +2,767 s |

La mediana solo incluye cruces presentes en la ventana. El tiempo al 95 % se observa solo en cinco de las diez lentas, por lo que ese desplazamiento podría subestimar el retraso para la serie completa. Los nulos carecen de amplitud de recuperación y de tiempos de referencia. Una detención al 89 % alcanza efectivamente un objetivo del 88,5 % pero sigue siendo un control negativo para T90. Derivar una ventaja de cobertura cambiando el corte confundiría dos preguntas.

## Protocolo de comparación visual del piloto 441

Las doce respuestas corresponden a un solo observador y a simulaciones históricas. La tabla privada enlaza cada respuesta identificable a su curva programada. La reproducción aleatoria deja dos controles con orden indeterminado. Para ellos se calculan ambas asignaciones y se comprueba que el análisis de las recuperaciones completas es idéntico. No se redistribuyen el archivo de respuestas ni su análisis personal.

La métrica es respuesta humana menos tiempo al corte. Se calculan el sesgo, el error absoluto medio y los aciertos estrictamente por debajo de 0,5 s. Las respuestas de duda se contabilizan aparte. Un corte que sigue sin observarse a 10 s queda censurado. Comparar siempre el subconjunto común de tomas con los cuatro cortes además de mostrar todos los pares disponibles por corte. Si un cruce censurado ocurriera después de la ventana, su diferencia absoluta respecto a una respuesta inferior a 10 s sería, como mínimo, el tiempo restante hasta el segundo 10. La cota condicional no presupone que el cruce vaya a ocurrir.

No seleccionar el mejor corte de una persona como parámetro clínico. Un siguiente piloto puede medir por separado el arranque y el final del cronómetro, con repeticiones aleatorizadas y varios observadores. El proyecto dispone de [la prueba 447](../Ciclos444/Guia447.md).

## Reproducción

Desde Research/Ciclos456, con las matrices y los metadatos históricos disponibles, ejecutar en el entorno de investigación. Las dos variables finales representan las cifras originales de los controles ambiguos, sin asumir un orden. Conservar la salida del piloto en una carpeta privada.

```sh
source ./entorno.sh
"$P" -B percepcion457.py
"$P" -B percepcion457.py --piloto "$CSV_PRIVADO" "$Z7/visual/data.json" --ambiguas "$A" "$B"
"$P" -B -m unittest pruebas456
```
