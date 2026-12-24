# Capilar 463 · Cuatro referencias para interpretar el color del pulpejo

[Explorar tres cambios de luz](Identidad463.html) · [Mediciones históricas](Resultados463.json) · [Contrafactual local](Limites463.json)

## Qué mide

El objetivo de 463 es estimar el déficit cromático que queda en la huella respecto de su propio aspecto en reposo. El lector usa solo las imágenes y la trayectoria reconstruida por 462. Conserva la función de apoyo. La decisión de T90 desde el inicio de la retirada corresponde al motor conjunto.

1. La referencia es el promedio de los primeros 0,35 s de video que 462 interpreta como reposo. Si ya había presión o el centro inicial estaba equivocado, la referencia también puede estar equivocada.
2. En el plano de reposo se lanzan 64 rayos desde el centro y se busca una banda continua de tejido con color similar al del ancla. De esta forma se aproxima el eje de la falange sin asumir que el dedo está vertical. No se demuestra identidad anatómica en todas las posiciones ni tonos de piel.
3. Se mide un grupo central de nueve parches de 5 × 5 píxeles y cuatro grupos exteriores disjuntos, también de nueve parches cada uno. Dos miran ambos lados a distancias de 28–40 píxeles en el eje y los otros dos a 47–59 píxeles. Cada conjunto se transporta mediante la transformación afín local de 462, en una imagen de 144 × 256. Errores de rotación se amplifican al alejarse del centro.
4. Para cada canal se calcula 100 × log((valor actual + 0,5) / (reposo + 0,5)). El cambio de color de cada celda es 0,75 × verde + 0,25 × azul − rojo, con estos valores logarítmicos. Se resta la mediana de los cambios regionales exteriores a la mediana central. Compartir la misma iluminación es una hipótesis. El diseño reduce la dependencia de una referencia individual, pero las cuatro tienen errores comunes.
5. Las 19 observaciones abarcan de 0,5 a 9,5 s, a intervalos de 0,5 s. Una muestra requiere al menos cinco celdas centrales y dos regiones exteriores con al menos tres celdas cada una. El análisis requiere al menos diez muestras, incluida la primera, y dos de las tres últimas. El contraste corregido a 0,5 s debe superar dos unidades. La serie se divide por ese contraste y se deja sin recortar.

`end` resume el déficit normalizado entre 8,5 y 9,5 s. `rawEnd` conserva la deriva externa en el numerador y usa el mismo denominador corregido para aislar la contribución de restar la luz tardía. `endLow` y `endHigh` resumen la sensibilidad a escoger una sola región exterior. No forman un intervalo de confianza. `spread` resume la dispersión de las referencias. `score` combina cobertura, desacuerdo y contraste mediante reglas fijas. Una calidad alta puede coexistir con un cruce equivocado. `time` interpola el primer descenso al 10 % del contraste **visible a los 0,5 s**, con una muestra de confirmación. Difiere del primer cruce del 90 % programado desde la retirada.

## Evaluación del déficit tardío

Se usan las 72 manos históricas de 460, incluidas las 16 adicionales. Son diagnósticos retrospectivos de simulador. Para cada toma con recuperación programada se compara con la mediana del déficit latente a 8,5, 9 y 9,5 s, dividida por el déficit a 0,5 s. La asignación se basa en los tiempos nominales, por lo que el error incluye un posible desplazamiento al detectar la retirada. Las proporciones se expresan en unidades de la amplitud visible. No son segundos de T90.

De las 648 películas, 216 no tienen blanqueamiento y carecen de un denominador de recuperación verdadero. En nueve de ellas se pudo construir una curva aparente y ninguna cumplió el criterio de señal fuerte. De los otros 432 videos hubo 321 comparables (74,3 %), repartidos entre 64 de las 72 manos. Se cuentan por separado los videos y las manos, pues una mano aporta hasta seis videos con déficit definido.

| Subgrupo de 460 | Videos comparables | Error absoluto medio bruto | Corregido | Manos que mejoran |
|---|---:|---:|---:|---:|
| Total | 321 | 0,183 | 0,040 | 50/64 |
| Descenso de luz | 161 | 0,316 | 0,036 | 33/33 |
| Luz estable | 160 | 0,048 | 0,044 | 17/31 |
| RGB conservado | 124 | 0,167 | 0,018 | 46/62 |
| Compresión moderada | 118 | 0,176 | 0,034 | 43/59 |
| Compresión fuerte | 79 | 0,218 | 0,083 | 30/41 |

La mejoría media al dar el mismo peso a cada mano comparable fue de 0,135 de la amplitud visible. El intervalo empírico del 95 % fue de 0,095 a 0,176 con 5.000 remuestreos de manos. El mayor beneficio estuvo en las escenas con deriva óptica. El intervalo entre los dos testigos extremos contuvo el déficit programado en solo 191 de 321 videos.

Hubo 159 de 216 parejas completa–detenida con señal en ambos videos, conservando mano y codificación. El déficit residual de la recuperación completa fue menor en 144 parejas antes y 148 después de la corrección. Dos parejas empataron en ambas comparaciones. En las restantes, el orden fue incorrecto. Una mejora de la calibración media en muchas manos puede coexistir con poca mejora en esta distinción más difícil.

Como análisis descriptivo, 255 tomas alcanzaron una calidad de al menos 0,6 y amplitud mayor de siete unidades logarítmicas. Entre ellas hubo 128 recuperaciones completas y 127 detenidas. Un déficit final menor de 0,07 habría admitido 94 completas y 69 detenidas antes de corregir, y 55 completas y cuatro detenidas después. Si se exige que también el déficit superior sea menor de 0,07, quedan 32 completas y una detenida. El cruce temporal aislado de 463 apareció en 90 completas y 29 detenidas. Estos conteos ilustran el costo en cobertura y el peligro de usar solo la coincidencia cromática para declarar una recuperación. Las decisiones de 465 y la evaluación reservada de 466 se informan por separado.

## Qué ocurre si cambia solo la luz de la huella

En una silueta idealizada la recuperación completa continúa y la otra se detiene al 85 % de la amplitud visible. Se construye una perturbación cromática que cancela la diferencia en el centro. Cuando la perturbación afecta también a la falange, el déficit tardío bruto es 0,000 y el corregido es 0,147 para un objetivo de 0,150. Si la perturbación coincide exactamente con la huella, las 19 imágenes de las dos trayectorias físicas son idénticas. El estimador devuelve en ambas una calidad de 1 y un cruce aparente a los 5,72 s. Este ejemplo demuestra una ambigüedad del modelo de observación. No mide la frecuencia de tal coincidencia en personas ni demuestra que el lector conjunto emitiría esa cifra.

## Reproducción

Ejecutar en el repositorio completo desde Research/Ciclos462, después de generar el banco histórico 460 con sus cuatro particiones. Si los mapas ya están disponibles, se pueden omitir las dos primeras llamadas a mapas462. El panel necesita Playwright y Chromium solo para la prueba automatizada.

```bash
source ./entorno.sh
"$P" -B mapas462.py cache 460 desarrollo examen replica extra
"$P" -B mapas462.py map 460 desarrollo examen replica extra
"$P" -B evaluar463.py
"$P" -B pruebas463.py
"$P" -B limites463.py
"$P" -B panel463.py
node pruebasPanel463.cjs
```
