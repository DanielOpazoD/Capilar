# Capilar 498 · ¿Quedaba más del 10 % por recuperar a los ocho segundos?

La medición aislada a los 8 s perdió información. La reconstrucción temporal mejoró la discriminación en el desarrollo 496 y aportó poco en el histórico 490. La diferencia entre ambos aconseja usarla como voto complementario. Los dos archivos sirvieron para desarrollar el método. Estas cifras son exploratorias en simulación y carecen de validación clínica.

## Qué observa el lector

1. Exige seguimiento del tejido, cobertura local de al menos el 75 % y datos cada medio segundo entre 4,5 y 9,5 s desde la retirada. Corrige por la ganancia de la parte inicialmente oculta. El voto requiere dos señales del mismo video, con peso de tres cuartos para la región local y un cuarto para la segunda reconstrucción. Comparten información óptica.
2. Calcula la mediana de cuatro pendientes logarítmicas a un segundo entre 4,5 y 7 s. Combina esa pendiente con un valor de referencia que depende de la ganancia. Traslada cada déficit observado entre 5,5 y 9,5 s al instante de 8 s mediante `D(t) × exp(k × (t − 8))`. Calcula las medianas antes de 8, desde 8 y en conjunto. El centro de esta rejilla corresponde al índice 5 con índices desde cero. Una prueba exponencial detectó un desplazamiento inicial de medio segundo, ya corregido.
3. Resta una corrección empírica continua de entre −0,3 y 1,1 puntos porcentuales según el contraste óptico. La incertidumbre aumenta con la dispersión, el desacuerdo espacial y la diferencia entre ambas ventanas. Los índices `event` y `late` ordenan observaciones y carecen de calibración probabilística.
4. Para votar exige persistencia por debajo del 10 % en los dos últimos instantes de ambas señales, caída compatible con la velocidad anterior, concordancia regional y ruido limitado. Si `side = 1`, informa del lado prolongado, sin asignar segundos adicionales. `estimate` es un diagnóstico interno. `side = −1` ofrece una cifra experimental. La última muestra llega a los 9,5 s, por lo que el voto es retrospectivo.

## Comparación de puntuaciones

Área bajo la curva ROC para distinguir llegadas de 8 a 8,5 s frente a llegadas de 7,5 a menos de 8 s. Cada fila compara las mismas observaciones con datos suficientes para calcular el índice. Excluye controles y abstenciones sin señal. El filtro óptico usa la señal de compresión estimada del propio video.

| Desarrollo | Videos con índice | Déficit observado a 8 s | Reconstrucción previa | Desde 8 s | Conjunta | Ajustada por incertidumbre |
|---|---:|---:|---:|---:|---:|---:|
| 490 | 165/216 | 0,584 | 0,585 | 0,551 | 0,590 | 0,587 |
| 490 con opt ≤ 0,45 | 119/216 | 0,666 | 0,671 | 0,647 | 0,680 | 0,679 |
| 496 | 112/144 | 0,549 | 0,623 | 0,594 | 0,639 | 0,663 |
| 496 con opt ≤ 0,45 | 83/144 | 0,600 | 0,701 | 0,656 | 0,730 | 0,731 |

## Votos de prolongación

| Desarrollo | Aciertos en 8–8,5 s | Semillas acertadas | Confusiones entre llegadas <8 s | Activaciones en controles |
|---|---:|---:|---:|---:|
| 490 | 5/108 | 4 | 5/144 | 0/576 |
| 496 | 9/72 | 8 | 1/144 | 0/576 |
| 496 y risk.event ≥ 0,85 | 8/72 | 7 | 0/144 | 0/576 |

En 496, con la confirmación adicional, tres de los ocho aciertos recuperan abstenciones, cuatro corrigen una cifra anterior a 8 s y uno ya era correcto. Seis corresponden a RGB y dos a CRF 18. Ninguno corresponde a CRF 28. Los resultados agrupan tres codificaciones por escena y cada archivo comparte 96 semillas entre escenarios. El histórico 490 carece de `risk`. La elección de puertas viendo ambos archivos impide inferir de estos ceros una tasa futura de error nula.

El voto temprano aislado clasificó como temprana una recuperación de más de 8,5 s en 496 y dos de 8 a 8,5 s en 490. Recomiendo evaluar solo el voto prolongado con comprobación adicional de recuperación y mantener el control de errores sobre todas las manos nuevas.

## Reproducción

Desde `Research/Ciclos498`, ejecutar las pruebas analíticas y la auditoría. La auditoría verifica las 1.728 predicciones con y sin metadatos y exige resultados serializables sin valores no finitos.

```sh
cd ../Ciclos492
. ./entorno.sh
cd ../Ciclos498
"$P" -B pruebasResidual498.py
"$P" -B pruebasResidual498.py --medir
```
