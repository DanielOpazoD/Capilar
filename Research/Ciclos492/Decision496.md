# Decisión previa al examen de 496

Se fija una única política completa y una variante restringida al tiempo. El banco nuevo ya está generado. Conocemos sus estratos, su dificultad óptica por pares y sus colisiones. El cálculo de las señales está en curso. Hasta este cierre se han consultado las salidas de los lectores únicamente en el histórico 490 y en las 16 manos nuevas de desarrollo. Las 96 manos restantes se analizarán con el programa sellado. Los tres grupos cuentan para la decisión de [Plan492](Plan492.md).

## Qué cambió durante el desarrollo

El primer ensayo de apertura aceptaba la ventana óptica **o** la persistencia regional. En las 112 manos históricas añadió dos errores de lado respecto de 489T. Una sola curva podía fechar demasiado pronto una recuperación o confundir una fluctuación con una cola tardía. También vimos que condicionar todas las estimaciones a un tiempo inferior a ocho segundos podía adelantar una cifra cuando la curva seguía avanzando.

Se contrastaron tres variantes preliminares y se cerró la siguiente regla. Todas las medidas de esta tabla proceden del ajuste y son optimistas para elegir un método.

| Material de desarrollo | Método | Respuestas en recuperaciones | Útiles | Error medio de las cifras evaluables | Falsos positivos | Lado erróneo |
|---|---|---:|---:|---:|---:|---:|
| 112 manos históricas | 489T | 104/336 | 53 | 0,486 s | 9/672 | 32 |
| 112 manos históricas | 496 | 109/336 | 62 | 0,426 s | 4/672 | 29 |
| 16 manos nuevas | 489T | 11/48 | 8 | 0,385 s | 1/96 | 0 |
| 16 manos nuevas | 496 | 11/48 | 9 | 0,327 s | 1/96 | 0 |

## Regla fijada

* **496T** conserva exactamente las admisiones, el lado y el momento de emisión de 489T. Da más peso a la observación local cuando la recuperación ya estaba clara antes de los seis segundos. Cerca del límite combina los relojes continuos antes de acotar el desplazamiento de la cifra. No emite al otro lado del límite. La comparación con la regla de aproximar siempre a 7,75 s es obligatoria.
* **496** parte de esa corrección. Puede retirar respuestas ante un salto regional, un rebote o desacuerdo relevante con otros lectores. Solo puede abrir si sigue el contacto, las regiones confirman el mismo lado y existe margen respecto de ocho segundos. Para añadir la categoría prolongada, el tejido debe apuntar al menos a 8,5 s y el reloj continuo nuevo también debe estar en el lado prolongado. Para añadir cifras, el seguimiento regional debe apuntar a 7,5 s o antes. Si el déficit residual es pequeño y el cruce es temprano se admite menor certeza del detector con tiempos concordantes. Las reglas completas y sus topes están en [politica496.py](politica496.py).
* El primer cruce, la primera ventana local que lo apoya y el momento de emitir son distintos. El candidato completo espera hasta 9,9 s de la retirada estimada. El registro y las referencias regionales pueden usar la toma completa disponible. Las ventanas no certifican funcionamiento en directo.
* El calibrador puntúa cruce y lado por separado. Los conjuntos e intervalos se auditan como medidas de incertidumbre. Se permite que la política use la evidencia óptica cuando el conjunto incluye varios desenlaces. Retirar la red nueva retira también el calibrador que depende de ella. Retirar solo la calibración mantiene las estimaciones de la red. Las pruebas de retirada comparan componentes de 496 y mantienen los lectores anteriores.
* Cada decisión usa una sola película. La identidad de archivo, semilla, compresión y trayectoria programada se usan para auditarla. Las películas indistinguibles se conservan en todos los denominadores. El entrenamiento, la elección y la prueba son sintéticos. No se modifica la reserva 2.1.5 ni el lector de la app.
