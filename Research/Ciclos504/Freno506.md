# 506 · Evitar avisos de prolongación en recuperaciones de siete a ocho segundos

[Regla](freno506.py) · [Resultados por archivo](Desarrollo506.json) · [Reproducción](desarrollo506.py) · [Pruebas](pruebasFreno506.py)

En los históricos sintéticos 490, 496 y 502, **506 conservó los diez avisos nuevos correctos de 502, descartó sus cuatro errores de lado y añadió dos aciertos**. Se estudian únicamente las aperturas sobre abstenciones de 496. Los tres archivos se utilizaron para elegir la regla. La estimación de rendimiento independiente queda pendiente.

## Comparación de aperturas

De 2.592 películas de 288 manos, 496 ya respondía en 269. El freno conserva todas esas respuestas, incluidos sus errores. Entre sus 2.323 abstenciones había 223 recuperaciones de 8 a 8,5 s, 193 de 7 a menos de 8 s y 1.717 controles. Solo 1.222 abstenciones tenían seguimiento válido.

| Política sobre abstenciones de 496 | Avisos correctos de 8 a 8,5 s | Avisos erróneos de 7 a menos de 8 s | Avisos en controles |
|---|---:|---:|---:|
| Aperturas de 502 | 10 | 4 | 0 |
| Nuevos mínimos de llegada y tiempo | 12 | 3 | 0 |
| Mínimos y límite de dispersión | 12 | 2 | 0 |
| Mínimos y conflicto exponencial | 12 | 1 | 0 |
| Mínimos y ambos vetos | 12 | 0 | 0 |

Las doce aperturas de 506 pertenecen a diez manos. Cada histórico aporta cuatro archivos. Se recupera el 5,4 % de las 223 abstenciones entre 8 y 8,5 s. Ninguna apertura corresponde a un T90 fuera de esa franja ni se emite antes del cruce. La ausencia de errores nuevos en este subconjunto coexiste con los 11 controles que 496 ya había respondido.

## Por qué cambiaron las decisiones

Se mantienen las condiciones ópticas de 502 y la identidad del tejido. Para comprobar la llegada se exige al menos 0,80 en los índices de 495, 498 y 500 y al menos 0,75 en la revisión de llegada de 500. Antes se exigía 0,85 en las señales de 495 y 500. El tiempo medio neuronal debe llegar a ocho segundos. Con ello se excluye el error de 7,13 s y se recuperan dos casos de 8,17 y 8,50 s. Si la dispersión entre redes del tiempo global o del tiempo condicionado a un cruce temprano supera 0,20 s, se descarta el aviso. Esto excluye el error de 7,53 s.

El segundo veto pregunta si la velocidad tardía resulta compatible con extrapolar el déficit desde la retirada. Suponiendo un déficit inicial unitario y una tasa constante `k`, el T90 sería `ln(10)/k`. Si este tiempo fuese anterior a ocho segundos y además se adelantara en más de 0,50 s al tiempo estimado por 498, la prolongación queda sin confirmar. Se comprueba mediante una desigualdad sin emitir tiempos extrapolados.

| T90 programado | Reloj local de 498 | Exponencial desde la retirada | Resultado |
|---|---:|---:|---|
| 7,97 s | 8,39 s | 7,71 s | Se descarta el aviso |
| 7,87 s | 8,09 s | 7,35 s | Se descarta el aviso |
| 8,23 s | 8,23 s | 7,90 s | Se conserva el aviso |

**El conflicto por sí solo también descarta recuperaciones correctas.** En 130 abstenciones seguidas con T90 de 7 a 8,5 s y estimación local de al menos 8 s, eliminaría 10 de 39 errores de lado y también 15 de 91 prolongaciones verdaderas. Ambos cálculos utilizan la misma tasa de 498, estimada en una ventana y regularizada. La extrapolación es una hipótesis de sensibilidad. Un margen de 0,25 s redujo las aperturas correctas a 11 y uno de 0,75 s dejó pasar dos errores. Esta sensibilidad justifica fijar el margen antes de consultar cualquier banco nuevo.

## Uso

`predict(r)` recibe una sola fila de señales. Cuando 496 ya responde, se conserva esa decisión. En sus abstenciones solo se admite una propuesta de aviso si `veto` es falso. El índice `score` promedia el apoyo al lado tardío de 498 y 500 entre las propuestas admitidas. No se interpreta como probabilidad clínica. El módulo utiliza la biblioteca estándar de Python y también admite un archivo JSON o la entrada estándar con `-`. La extracción de señales del video corresponde al lector.

```bash
python3 -B freno506.py fila.json
python3 -B -m unittest pruebasFreno506
python3 -B desarrollo506.py
```

La última orden requiere la caché de predicciones históricas de 500 y los resultados de 502. Las pruebas cubren inferencia portátil, estímulos incompletos, preservación de 496, límites y reproducción histórica cuando están disponibles los archivos.
