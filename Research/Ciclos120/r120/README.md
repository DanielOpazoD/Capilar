# 120 · Color y porcentaje de recuperación

[Ensayo](../residual120.py) con los 3.328 perfiles válidos históricos de 96–101. Hay 442 cruces desde seis segundos. El eje de comparación son 38 ventanas desde 0,50 a 9,75 s. Se proyecta el RGB residual de cada zona sobre su primer vector visible. El primer cruce descendente interpolado del 10 % restante se usa para diagnosticar la señal. Las cifras siguientes son de relojes internos sin mecanismo de abstención.

| Señal en los lentos | Aciertos de 442 | Controles con cruce aparente en el banco completo |
|---|---:|---:|
| Déficit de referencia del simulador | 442 | 335 |
| RGB ideal en el centro | 369 | 453 |
| RGB ideal conjunto de las 13 zonas | 376 | 419 |
| RGB ideal conjunto con déficit inicial real conocido | 390 | 591 |
| RGB observado, restando cambio del halo y falange | 58 | 611 |
| RGB reconstruido por 116 | 121 | 1.073 |

Los 335 controles sin cambio parten con déficit cero y satisfacen la prueba mecánica de estar por debajo del 10 % sin que haya ocurrido recuperación. Un detector tiene que comprobar también la existencia de un cambio previo. La mediana del déficit verdadero al entrar en la primera ventana de las recuperaciones es 85,5 %. Tratar ese primer vector como 100 % inicial altera el tiempo. Incluso conocer su magnitud real y el color perfecto no recupera la ponderación fisiológica del simulador. La hipótesis para 121 es que una parte del error esté compartida entre zonas. [Resultados](Contraste.json) · [Crítica externa de Gemini Neon](Neon.md).
