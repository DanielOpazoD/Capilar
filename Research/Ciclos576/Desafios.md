# Capilar 582 · Sombras con relieve en el pulpejo

¿Puede una variación de luz local imitar tanto la recuperación media como sus diferencias espaciales? ¿Se pierde una llegada real cuando el tejido cambia de forma casi uniforme? Estas son las dos preguntas del [generador de desafíos](desafios582.py).

## Cinco tomas por familia

El banco usa 240 familias nuevas de [banco576.family](banco576.py), con semillas 5 830 000 a 5 830 239. Son 1.200 tomas sintéticas. Se conserva el ruido, la trayectoria angular, el reposo inicial y los ocho testigos periféricos de cada familia. Solo se interviene sobre el cambio local de las 13 posiciones centrales y, en la última toma, su textura.

| Índice | Causa | Referencia | Qué cambia |
|---|---|---|---|
| 0 | `original` | Llega | Se reproduce la llegada de la familia sin alteraciones. |
| 1 | `relieve` | Sombra | La luz reproduce en cada instante el promedio de los tres canales. Cambia la distribución entre las 13 zonas. En un subconjunto reproduce también cada posición. |
| 2 | `deriva` | Sombra | Se conserva el mismo relieve y el mismo log(R/G) por zona de la fila 1. La dirección del cambio en log(B/G) y log(G) gira conforme avanza la señal. |
| 3 | `plana` | Llega | La recuperación tiene un gradiente débil y lineal en el espacio, sin detalles finos propios. Cada zona progresa de forma monótona. La curva media del tejido cruza el 90 % en el T90 programado. |
| 4 | `aditiva` | Mixta | El tejido se detiene entre el 88 y el 89,9 %. Una contribución óptica local reproduce la diferencia de color hasta igualar la toma original. Se conserva del 4 al 19 % de la perturbación de textura prevista por el modelo aditivo si había textura. |

## Cómo se separan fondo y cambio local

Solo durante la generación se usan dos contrastes entre las tomas de 576. La diferencia del anillo periférico entre la iluminación extendida y la llegada al soltar da el vector cromático simulado. La diferencia de textura entre la llegada y el control aditivo de 576 permite reconstruir la magnitud de ese vector en cada zona. Al sustraerlo queda el fondo con el movimiento, ruido e iluminación originales. En las familias donde 576 genera una toma sin perturbación local, el código comprueba que el fondo reconstruido coincide con ella.

La sombra intervenida combina cuatro manchas gaussianas de anchos distintos y variación individual por posición. Dos configuraciones evolucionan con el avance de la curva, una de forma progresiva y otra de forma transitoria. Cada configuración tiene media ponderada cero para conservar la curva global. Se comprueba que queda relieve después de eliminar el mejor ajuste espacial de grado dos. En la llegada plana se comprueba lo contrario sobre el cambio biológico aislado. La imagen final sigue incluyendo ruido y variaciones del fondo.

## Límites de la observación

Se preservan los casos en que dos causas dan exactamente la misma entrada al lector. El campo `variante=identica` marca ambos miembros de esos pares. Hay 48 sombras de relieve que reproducen todo el cambio de la llegada y 10 detenciones con textura ausente. Una familia reúne ambas condiciones, de modo que 57 llegadas originales tienen al menos un control idéntico. El generador verifica igualdad exacta en las 60 variables durante los 101 instantes. Una regla determinista que solo recibe esas variables deberá tomar la misma decisión en ambos casos. En el resto de las tomas, `distinta` solo indica que existe una diferencia numérica con la original.

Estas equivalencias son hipótesis de estrés impuestas en el espacio de color observado. No se ha demostrado que una cámara real produzca esas combinaciones de luz y textura ni con qué frecuencia lo haría. El banco reutiliza la generación de 576 y comparte su definición de T90 y su instante de retirada conocido. Las dos llegadas y los tres controles de cada familia son comparaciones emparejadas. Para cuantificar incertidumbre corresponde agrupar por familia.

## Reproducción

Ejecutar `python3 -B Research/Ciclos576/desafios582.py` desde la raíz de Capilar con NumPy disponible. La ejecución escribe únicamente dos archivos de datos en `build/ciclos576/`.

- `relieve_x.npz` contiene `x` con 81 instantes y `largo` con 101, a 10 Hz y con las 60 variables de [observación](observacion576.py).
- `relieve_y.json` contiene una fila por toma con identificador único, índice dentro de la familia, grupo, caso, verdad, reposo, causa y variante. La verdad es el T90 programado para las dos llegadas y nula para los tres controles. Los metadatos se reservan para el análisis posterior.
