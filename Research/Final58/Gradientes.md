# Qué aporta seguir las diferencias de color en el espacio

**La geometría ayudó a localizar el tiempo en las curvas con cruce. Fue menos útil para decidir si la curva había llegado al 90 %.** Son preguntas distintas. Dos tomas pueden mostrar el mismo inicio y la misma detención transitoria, aunque solo una vaya a reanudar la recuperación.

## Mapa y física de la medición

El registro anterior estima el pulpejo comprimido y desplaza una malla de 5 × 5 con ese tejido. En cada instante se conservan 25 zonas, una segunda malla y dos grupos de referencia en la falange. Las 40 aristas horizontales y verticales representan diferencias entre vecinos. No se fuerza una onda que avance siempre del centro a la periferia. El seguimiento es una aproximación en la imagen. Puede perder el tejido en cambios de orientación u oclusiones.

El lector toma 46 muestras del tramo disponible. Cada una se basa en la mediana de tres cuadros vecinos elegibles dentro del corte. Combina el contraste corregido de 57 con el contraste medido y la iluminación de referencia. En la rejilla se calcula la parte del gradiente cromático que queda al proyectar fuera el cambio de iluminación. Para el vector de diferencias de color G y de iluminación L usa

```
β = media(G × L) / (0,36 + media(L²))
G residual = G − β L
```

La red recibe además la semejanza del campo con su estado inicial, cambios por segundo y su aceleración, diferencia centro–borde, curvatura, dispersión espacial y fracción de parches que avanzan o retroceden. La comparación del residuo con la huella inicial también se realiza sobre un canal sin anclar a la cola, retirando un plano de iluminación y parte del cambio ligado al rojo. Se trata de variables ópticas aproximadas. Un reflejo que coincida con la recuperación puede hacer que la proyección elimine parte de la señal útil.

El reloj local contrasta estas trayectorias alrededor de la propuesta de 57, a ±0,35, ±0,85 y ±1,65 s, además de fases relativas. Los puntos fuera del tramo toman el extremo observado. Todos los cálculos usan como límite la visita. Las derivadas centradas y el suavizado describen el pasado visible en esa visita. Las curvas internas calculadas para una visita tardía no estaban disponibles en tiempo real al comienzo de la grabación.

## Prueba de geometría fijada antes del examen

Se buscó una visita desde 9,8 hasta 10 s, aunque la lectura del prototipo ya se hubiera emitido. Hubo mapa en 2.572 de 3.904 videos. En 1.457 de esos mapas el cruce ya se había producido. Los relojes experimentales de esta tabla se evaluaron sin aplicar filtros de confianza. Sus tiempos no se presentan al usuario.

| Entrada | AUC para reconocer cruce | Error medio en 1.457 cruces | Aciertos < 0,50 s |
|---|---:|---:|---:|
| Media y contexto | 0,723 | 1,184 s | 435 |
| Campo espacial y contexto | 0,730 | 1,124 s | 490 |
| Mismo campo con posiciones desordenadas | 0,732 | 1,149 s | 459 |

El brazo de media comparte la reconstrucción y las señales comunes que ya pueden contener información espacial. Se anulan las variables adicionales de geometría. La permutación cambia el vecindario de cada punto durante todo el video y conserva los promedios, la historia cromática de cada punto y el modelo entrenado. Es una sola permutación. Una AUC de 0,5 equivale al azar al ordenar un positivo frente a un negativo. La AUC no es el porcentaje de mediciones correctas.

## Una misma mano con tres desenlaces

Se comparan continuidad, detención y pausa con reanudación. La detención ocurre con recuperación del 76, 80, 84, 88, 89 o 89,5 %. En 72 manos con y sin reflejo se verificó que las matrices de color decodificadas de los 144 tríos coincidieran hasta la bifurcación, y las de pausa y detención hasta la reanudación. Ningún lector ve a los otros integrantes del trío.

En 187 de 288 pares posibles de 51 manos se dispuso de ambos mapas con estados opuestos. El campo dio mayor puntuación al que ya había cruzado en un 72,2 % de los pares, frente al 75,9 % de la media y el 76,5 % del campo permutado. La diferencia campo menos media fue −3,7 puntos, con intervalo del 95 % de −11,5 a +3,8 por remuestreo de manos. El campo acertó un 82,8 % sin reflejo y un 60,2 % con reflejo en las parejas disponibles. En los otros ensayos de luz móvil y doble destello acertó el 71,1 % de 97 y el 73,3 % de 60 parejas, respectivamente.

**El error al 89 % se puede reproducir.** En la mano 1597006 sin reflejo se emitieron dos estimaciones de 2,24 s al llegar a los 4,53 s. Una recuperación nunca cruzó y la otra permanecía en pausa hasta aproximadamente 4,6 s. En ese momento las imágenes de ambas eran idénticas. Una decisión de recuperación completa necesitaba evidencia adicional. La opción 02 del visor lo muestra.

## Comprobaciones posteriores a la elección

Estas pruebas exploratorias no modifican el reloj. Con los datos de antes de presionar se compara el residuo final de cada punto con el inicial, una vez descontadas las referencias de la falange. Se hace también entre sus vecinos. La proyección regularizada del residuo de las aristas es el producto escalar de las diferencias finales e iniciales dividido por la suma de cuadrados inicial más 15. Un valor próximo a cero indica poca semejanza con el patrón inicial. Tanto un cambio de luz como una mala alineación pueden reducirlo. En 58B el reposo solo puede vetar y queda fuera de la regresión de segundos.

| Final alternativo | Reloj 58, estudio de mapas | Réplica 58B, estudio de mapas |
|---|---:|---:|
| Mapas disponibles | 287 / 432 | 113 / 144 |
| Pares con cruce frente a detención | 187 | 72 |
| Orden correcto por residuo entre vecinos | 87,2 % | 95,8 % |
| Orden correcto por residuo de color frente al reposo | 98,4 % | 100 % |
| AUC del contraste frente al reposo en estos mapas | 0,895 | 0,940 |

Las comparaciones dentro de cada mano cancelan diferencias individuales y comparten luz y cámara. El 100 % de orden en 72 parejas no garantiza que se pueda determinar el cruce de una toma aislada. Al incluir las siete series del primer examen, la AUC del contraste respecto al reposo fue 0,756 en 2.540 mapas con referencia. La proyección sin reposo y sin plano de luz obtuvo 0,543 en 2.572 mapas.

También se ajustó una superficie robusta de tiempos locales al 50 % del rango observado. Para estudiar la dirección se exigió al menos el 90 % de los puntos y una duración del tránsito de tres intervalos de muestreo. Se pudo estimar en 201 y 66 mapas de las dos series de finales. El centro de energía llegó al último quinto del orden de llegadas antes de apagarse en solo 8 y 2 casos, respectivamente. Esa regla rígida descartaría muchos cruces. El rango observado puede estar incompleto y una dirección bien ajustada puede corresponder a un foco móvil.

Los datos están en [Espacio.json](datos/Espacio.json), [Llegadas.json](datos/Llegadas.json) y [Control.json](datos/Control.json). En la entrega, Mapas.csv y Llegadas.csv contienen el detalle. La prueba siguiente más informativa sería enfrentar una recuperación tenue pero completa a otra más intensa detenida al 89 %, incluyendo pérdida del reposo inicial y variación independiente de exposición.
