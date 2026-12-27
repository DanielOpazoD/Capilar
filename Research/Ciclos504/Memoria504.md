# Capilar 504 · Memoria temporal del tejido

El nuevo voto identifica recuperaciones prolongadas que los lectores anteriores omitieron. Su índice de llegada por sí solo discriminó peor que el lector local en cada histórico completo. Conviene evaluar el voto como corroboración adicional y mantener la confirmación de llegada por otra vía.

## Reconstrucción

La función `memoria504.predict(r)` toma `valid`, `tracked`, `opt`, `local`, `occlusion` y `stability`. El informe usa etiquetas exclusivamente después de inferir. Se comprueba que la salida coincida exactamente al retirar todos los demás campos de cada fila.

- Ajusta el peso de la corrección de luz usando la variación de segundas diferencias. Solo mezcla la curva previa a la corrección si disminuye la irregularidad y el cambio de nivel es pequeño. Dos lecturas del mismo tejido se ponderan 60/40 cuando ambas están disponibles.
- Compara seis ventanas solapadas de 5 a 9,5 s desde el comienzo de la retirada. La pendiente mediana entre pares separados por al menos 1 s mide el cambio en una escala temporal exponencial. Cada ventana admite una asíntota libre. Las medianas reconstruyen el déficit a 8 y 9,25 s.
- Repite el ajuste retirando de una en una las observaciones de 7 a 9,5 s. Mide cuánto cambia el resultado y conserva la peor estimación del déficit final. Penaliza rebotes, discrepancias entre regiones, casi repeticiones y predicciones previas que fallan en la cola.
- `event` y `late` son índices entre 0 y 1 sin calibración. `time` es un candidato experimental en segundos, incluso si supera ocho. `side` vale 1 para un voto prolongado, −1 para un voto temprano y nulo ante abstención. Solo los dos primeros activan `supported`. `persistence` y `stability` miden continuidad y robustez. `influence`, `shift`, `rebound`, `deficit8`, `end` y `drop` están expresados en fracciones de la amplitud. `contraction` es la caída relativa al déficit a 8 s. `repeated` cuenta cambios casi nulos en las señales, sin asegurar que sean fotogramas duplicados.

## Desarrollo retrospectivo

Los tres históricos sirvieron para desarrollar las reglas. Cada uno repite codificaciones por escena. Hay 96, 96 y 64 semillas respectivamente. Los resultados describen simulación y carecen de validación clínica.

| Histórico | Votos prolongados correctos entre 8 y 8,5 s | Votos prolongados sobre llegadas <8 s | Cualquier voto en controles | Error absoluto medio de los candidatos con voto sobre llegadas |
|---|---:|---:|---:|---:|
| 490 | 5/108 | 8/144 | 0/576 | 0,428 s en 27 |
| 496 | 10/72 | 2/144 | 0/576 | 0,360 s en 24 |
| 502 | 5/72 | 2/84 | 1/384 | 0,415 s en 20 |

La comprobación adicional `risk.event ≥ 0,80`, externa a este lector y disponible en 496 y 502, conservó 10/72 en 496 y 4/72 en 502 con cero activaciones entre sus controles. De estos últimos cuatro, tres eran abstenciones de 502. Los dos errores de lado en 502 ya estaban clasificados como prolongados en la política anterior. El umbral se exploró con estos históricos y requiere evaluación posterior.

## ¿Se reconoce la recuperación cuando cambia la imagen?

Área bajo la curva ROC de llegadas frente a detenciones, en los videos donde ambos índices de llegada están disponibles. Se excluyen los controles sin blanqueo de esta comparación. Cada par muestra primero `local.event` y luego `memoria504.event`.

| Histórico | Todos | Luz descendente | CRF 28 |
|---|---:|---:|---:|
| 490 | 0,866 / 0,795 | 0,861 / 0,804 | 0,712 / 0,663 |
| 496 | 0,861 / 0,792 | 0,846 / 0,781 | 0,650 / 0,659 |
| 502 | 0,848 / 0,801 | 0,839 / 0,802 | 0,645 / 0,659 |

Con luz descendente la regla conservó siempre la corrección local completa. La mezcla se activó solo en escenas de iluminación estable. La rama de luz intermitente requiere pruebas específicas adicionales a las perturbaciones analíticas. Con compresión CRF 28, el voto fuerte apareció en dos llegadas del histórico 490 y en ninguna de 496 o 502. En un par comprimido 502, una llegada de 9,5 s y un control detenido produjeron candidatos de 8,241 y 8,245 s. El filtro se abstuvo en ambos. Los agregados disponibles limitan la capacidad de recuperar esas señales. Para la siguiente prueba conviene conservar la resolución temporal antes de resumir por intervalos de medio segundo.

## Reproducción

Desde `Research/Ciclos504` se pueden ejecutar las ocho pruebas y repetir la medición sobre las 2.304 filas históricas.

```sh
cd ../Ciclos492
. ./entorno.sh
cd ../Ciclos504
"$P" -B pruebasMemoria504.py
"$P" -B pruebasMemoria504.py --medir
```
