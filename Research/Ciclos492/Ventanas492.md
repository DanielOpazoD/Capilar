# Capilar 492 · Qué ocurre después del primer cruce óptico

[Motor](ventanas492.py) · [Pruebas](pruebas492.py) · [Auditoría](evaluar492.py) · [Resultados](Resultados492.json)

**Hallazgo de desarrollo.** En 39 videos con cruce corroborado, 33 estimaciones quedaron a menos de medio segundo del T90 simulado. Sin embargo, 11 cayeron del lado equivocado de 8 s. Nueve de esas 11 también estuvieron dentro del margen de medio segundo. La precisión temporal y la decisión sobre duración requieren comprobaciones distintas.

## Qué momento se conserva

El origen es el comienzo estimado de la retirada. El motor toma el déficit de color local de 488 y lo divide por su ganancia para aproximar la escala original. Se interpola la primera transición de déficit superior al 10 % a déficit igual o inferior al 10 %. Si la transición está oculta, queda sin candidato. Un rebote posterior puede invalidarla. Nunca se sustituye por un segundo cruce más favorable.

Se examinan plazos de 0,5, 1 y 1,5 s después de ese instante. En cada plazo se comprueba lo siguiente.

1. El déficit debe permanecer en el 10 % o menos durante la ventana. Solo se interpola entre cuadros presentes y contiguos. Un hueco deja la ventana sin confirmar.
2. Se compara el avance con el de una exponencial cuyo T90 coincidiera con el primer cruce. Para una demora h y cruce t, el descenso de déficit esperado es `0,1 × (1 − 10^(-h/t))`. Se admite entre el 40 % y el 250 % de ese descenso, con margen superior por incertidumbre. El cambio debe superar también el ruido estimado. Este intervalo amplio es una hipótesis experimental.
3. Las dos curvas de recuperación estimadas por las redes de 483 y 489 deben alcanzar al menos 90 % al vencer el plazo. Estas redes reutilizan imágenes de la misma toma, por lo que su acuerdo no constituye una réplica independiente.

A continuación, el motor revisa el resto de la toma. Exige persistencia, respaldo terminal de las cuatro referencias locales, concordancia temporal y evidencia del cruce frente a una detención. Si la malla conserva un déficit apreciable, comprueba que haya descendido al menos 10 % respecto de su propio valor un segundo antes. Esta comprobación evita algunas lecturas compatibles con una detención pese al aparente progreso local. Una referencia ausente no cuenta como rebote. El veto requiere que el color haya vuelto a alejarse del corte y que la malla o el color terminal apoyen esa interpretación.

## Cómo interpretar la salida

Todos los tiempos se expresan en segundos desde la retirada. Es un análisis retrospectivo. La normalización local y los relojes se estimaron con la toma completa.

| Campo | Significado |
|---|---|
| `forecast` | Pronóstico de tiempo del reloj de 489. Puede existir aunque falte el cruce. |
| `candidate` | Primer cruce óptico observado e interpolado. |
| `windows` | Observaciones disponibles, avance esperado y observado, corroboración neural y resultado de cada plazo. |
| `firstPassAt`, `firstFrameAt` | Primer plazo favorable y último instante óptico usado para interpolarlo. Se conservan si el final contradice la lectura. |
| `time`, `delay`, `confirmedAt` | Si se confirma, `time` es idéntico a `candidate`, `delay` es el primer plazo favorable y `confirmedAt` es su suma. |
| `readAt` | La decisión se evalúa a 9,9 s, con muestras ópticas hasta 9,5 s y curvas neuronales hasta 9,75 s. `confirmedAt` no acredita disponibilidad en vivo. |
| `spread`, `agreement`, `regional` | Máxima distancia del candidato a los dos relojes, distancia entre ambos y distancia al cruce del panel fijo de 487. |
| `sustained`, `flat`, `terminal`, `veto` | Persistencia, progresión insuficiente en malla, apoyo final y rebote corroborado. |
| `score` | Respaldo heurístico del cruce. Carece de calibración clínica. |

## Auditoría sobre los videos simulados de 490

Se utilizó exclusivamente [Evaluacion490.jsonl](../Ciclos486/Evaluacion490.jsonl). Se inspeccionaron casos de este mismo conjunto para elegir las reglas, incluida la comprobación del avance terminal de la malla. Son 96 manos, cada una con tres escenas y tres codificaciones. Las nueve observaciones de cada mano están relacionadas. La inferencia individual ignora referencias, identificadores, códec y videos relacionados.

Las filas siguientes son comparaciones exploratorias. El pronóstico neural se admite cuando ambas redes apoyan el evento con índice de al menos 0,80 y el final con índice de al menos 0,70. La fila de ventanas permite cualquier plazo favorable antes de la revisión del final.

| Criterio | Respuesta en 288 recuperaciones | Abstenciones | Falsos positivos en 576 controles | Lado erróneo | Útiles |
|---|---:|---:|---:|---:|---:|
| Pronóstico neural con apoyo del evento | 154 | 134 | 21 | 56 | 77 |
| Primer cruce óptico sin confirmar | 219 | 69 | 144 | 72 | 109 |
| Alguna ventana favorable | 99 | 189 | 22 | 28 | 58 |
| Confirmación completa de 492 | 39 | 249 | 0 | 11 | 26 |

Se considera útil una cifra antes de 8 s con error absoluto menor de 0,5 s, o la clasificación correcta de un T90 de 8 s o más. Una lectura en un control o una decisión anterior al cruce de referencia cuenta como falso positivo. No hubo decisiones anticipadas al evaluar la toma completa.

| Plazo | Ventana observable en recuperaciones | Favorables sin revisar el final | Favorables en detenciones | Primera ventana de una lectura confirmada |
|---|---:|---:|---:|---:|
| +0,5 s | 208 | 57 | 14 | 26 |
| +1,0 s | 183 | 78 | 15 | 11 |
| +1,5 s | 127 | 52 | 7 | 2 |

Las ventanas se solapan. Esperar hasta 1 s aportó 11 confirmaciones que no cumplían el criterio a 0,5 s y el plazo de 1,5 s aportó dos más. El número de ventanas observables cae al prolongar el plazo por el límite del registro.

Las 39 lecturas corresponden a 33 manos. En los mismos 39 archivos, comparando tiempos internos incluso en recuperaciones prolongadas, el error absoluto medio pasó de 0,344 s con el pronóstico a 0,301 s con el primer cruce. Hubo 14 y 11 errores de lado respectivamente. En la banda de 7,5 a 8,5 s quedaron 27 de 216 lecturas disponibles y solo 16 útiles. El error medio en las 12 cifras de banda evaluables fue de 0,155 s. Esta última cifra excluye las abstenciones y las confusiones de lado.

La cobertura depende de la codificación. Se obtuvieron 30, 7 y 2 lecturas en los 96 videos de recuperación de cada grupo RGB, compresión moderada y compresión fuerte. En la detención simulada 31042009 con compresión moderada, el candidato fue 7,983 s. Los dos relojes respaldaron un cruce, pero el déficit de malla solo disminuyó un 4,3 % en el segundo final. Esa lectura fue descartada. El caso motivó la regla y exige contraste posterior en manos distintas.

### ¿Conviene incorporarlo sin condiciones?

Añadir las nueve aperturas de 492 a las decisiones de 489T habría aportado seis resultados útiles y tres clasificaciones erróneas de lado. En la banda, los útiles habrían pasado de 29 a 33 y los errores de lado de 28 a 31. Se habrían conservado los nueve falsos positivos de 489T. Aplicar el veto por sí solo habría quitado tres falsos positivos y tres resultados útiles. La combinación merece evaluación independiente con una regla específica para la incertidumbre de lado. Las cifras proceden de simulación y no validan desempeño clínico.

## Reproducción local

```bash
source ./entorno.sh
"$P" -B pruebas492.py
"$P" -B evaluar492.py
```

El segundo comando de Python comprueba los tiempos y regenera el resumen, incluida la huella SHA-256 del único conjunto de datos utilizado.
