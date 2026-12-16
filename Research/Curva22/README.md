# Capilar · representación del pulpejo y estimación independiente

15 de diciembre de 2026. Investigación local en Python con video sintético. El código Swift, el resultado principal, la revisión instalada y el CSV se conservan. Ninguna cifra de este laboratorio está validada en personas.

## Qué se intenta distinguir

Una curva media pierde información sobre qué zona cambió primero, si el dedo vecino también se aclaró y si la cámara se movió al retirarse el operador. El módulo [campo.py](campo.py) describe una escena con variables separadas.

- Localiza las puntas a partir del contorno final. Compara los cambios rápidos alrededor del borde que el operador deja al descubierto. Sigue la región elegida en los cuadros anteriores mediante correlación de plantillas.
- Conserva el inicio de movimiento estimado hacia atrás, el comienzo de la ráfaga y su máximo. Las tres observaciones pueden discrepar. El máximo de movimiento no determina el inicio del relleno.
- Registra nueve regiones móviles en el pulpejo, una referencia en la misma falange y una señal independiente de los dedos vecinos. Estima el cambio de iluminación compartido por canal en escala logarítmica. Se conservan las curvas antes y después de la corrección.
- Describe el gradiente espacial mediante tiempos locales al 50 %, la trayectoria en unidades de radio, el contraste cromático y la respuesta del vecino. El T50 sirve para mapear el cambio local. El objetivo de la aplicación sigue siendo el T90.
- La causa fisiológica queda indeterminada. La luz de referencia puede variar por la propia perfusión, el movimiento o la compresión. Un valor de color no identifica por sí solo el mecanismo que lo produjo.

## Pruebas que cambian una sola condición

Se construyeron dos bancos de 32 maniobras independientes, cada una con nueve variantes. Son 576 archivos de 64 escenas. En el primer banco el dedo elegido cambió en seis parejas al modificar el vecino. Se introdujo entonces el criterio de cambio rápido del contorno. En el segundo se comparó la localización con el centro programado al final de cada escena, admitiendo hasta un radio del pulpejo. Las ocho variantes de cada escena se comparan con su propia referencia. No son sujetos independientes.

| Prueba del segundo banco | Antes | Con representación ampliada |
|---|---:|---:|
| Dedo correcto al cambiar también el vecino | 26/32 | 32/32 |
| Dedo correcto al mover la cámara | 30/32 | 32/32 |
| Desplazamiento mediano del cruce por exposición | 1,621 s | 0,281 s |
| Error absoluto medio del cruce con exposición variable | 1,985 s | 0,451 s |

Las dos primeras filas comparan criterios de localización. Las dos últimas comparan la señal verde sin corregir y con referencia distal en el mismo motor. Menor desplazamiento frente a la referencia simulada no garantiza un error individual inferior a medio segundo. La diferencia lateral del T50 aumentó en las 32 pruebas con gradiente, con un cambio mediano de 0,793 s. Las nueve zonas registraron el mismo resultado cuando una luz externa coloreada imitó exactamente los píxeles de la respuesta del tejido. Es una ambigüedad diseñada deliberadamente. Un reflejo real no tiene que comportarse así.

Las formas de los dedos se generaron orientadas hacia arriba con un fondo simple. El conjunto emparejado vincula algunas familias de curvas con configuraciones específicas de dedo y guante. Permite estudiar cambios dentro de cada escena, sin estimar el efecto independiente de esos factores sobre una población.

## Prueba separada de predicción

El [motor experimental](riesgo.py) se congeló **antes** del cambio de selección por contorno y el mapa de nueve zonas. Sus aciertos no miden el efecto de estas dos mejoras. El motor trabaja sobre todos los videos y no recibe la respuesta anterior. Recupera la trayectoria, calcula contraste en cinco ventanas del pulpejo y dos referencias y estima el T90 por una combinación de regresión directa, corrección del cruce y comparación de cuatro familias de curva con amplitud libre. Es una estimación alternativa. No reemplaza el cruce observado. La calibración se hizo con 303 curvas elegibles de otro lote. Una observación corta no genera una cifra.

| Originales completos de los dos lotes nuevos | Cifras | Error < 0,50 s | Errores ≥ 0,50 s | Falsos positivos en 480 controles |
|---|---:|---:|---:|---:|
| Revisión 21 | 75 | 73 | 2 | 0 |
| Nuevo motor sin restricción de incertidumbre | 499 | 341 | 158 | 2 |
| Nuevo motor con semiancho ≤ 0,49 s | 53 | 53 | 0 | 0 |
| Revisión 21 más las adiciones estrictas | 109 | 107 | 2 | 0 |

La revisión previa entregaba 303 intervalos y 582 rechazos en los 960 completos. Se añadieron 20 estimaciones de los primeros y 14 de los segundos. El máximo error añadido fue de 0,436 s. No hubo cifras estrictas en los 160 cortes. La cifra de 107 aciertos equivale a 1,47 veces los 73 previos. Hacían falta 365 para alcanzar el objetivo de cinco veces. El ensayo A pasó de 48 a 71 aciertos y el B de 25 a 36. En T90 de al menos cinco segundos se pasó de 17 a 23 aciertos sobre 480. Solo una de las 34 mejoras correspondió a una pausa artificial. La observación de cero falsos positivos en 480 controles deja una cota binomial superior unilateral del 95 % de aproximadamente 0,62 % bajo independencia.

La banda calibrada incluyó el valor de referencia en 477/499 casos elegibles. El ancho mediano fue de 2,40 s. La cobertura de la banda cayó a 61/69 en HEVC y fue 70/72 en H.264. Las copias aportaron una adición estricta en HEVC y dos en H.264, con cero errores añadidos y cero cifras estrictas en controles. Esas copias provienen de las mismas escenas. Tras permutar conjuntamente las muestras de color entre instantes no sobrevivió ninguna estimación en los 1.600 originales del ensayo. El criterio de activación no se cumplió.

La siguiente prueba prioritaria es distinguir el comienzo de la retirada de un movimiento previo de la mano con referencias temporales independientes y comprobar la identidad en fondos reales. El nuevo mapa debe ensayarse junto con el estimador en videos nuevos antes de atribuirle cualquier ganancia de precisión.

[Plan](Plan.md) · [Resultados](resultados.json) · [Contrastes por pares](efectos.json) · [Prueba de permutación](permutacion.json) · [Reproducción](Reproducir.md)
