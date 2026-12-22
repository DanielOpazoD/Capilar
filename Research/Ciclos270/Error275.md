# Pareja 303 · Un falso final inducido por el movimiento

El banco principal contiene una nueva lectura falsa de 274 frente a 244. La mano sintética 20300060 tiene dos dedos visibles, sin guante, y se grabó a 30 fotogramas por segundo. La recuperación con pausa cruza a los 7,974 s y su control se detiene en el 89,9886 %. La separación entre el límite de la detención y el umbral equivale a 0,0114 puntos porcentuales. Ambos relojes empiezan en el instante correcto.

En el [panel](Panel.html) pulsar **Examinar el falso positivo**. Cambiar entre la curva programada y la reconstruida. Las parejas 301–304 representan la misma mano con distintas intervenciones.

| Condición original | Recuperación | Control |
|---|---:|---:|
| Sin perturbación añadida | Sin cifra | Sin cifra |
| Luz | Sin cifra | Sin cifra |
| Movimiento | 7,096 s | **7,016 s · FP** |
| Luz y movimiento | Sin cifra | Sin cifra |

En la condición de movimiento la primera separación programada de los fotogramas ocurre a los 8,000 s, la primera diferencia en píxeles se detecta a los 8,067 s y el primer contraste persistente según la regla del banco aparece a los 8,875 s. El lector procesa el video hasta los 9,9 s. Al mirar retrospectivamente ubicó los dos finales casi un segundo antes de que apareciera evidencia que distinguiera las trayectorias. Esto es un error de estimación de tiempo además de un error al identificar el desenlace.

## Prueba posterior a la decisión

Se repitieron cuatro tomas desde los píxeles originales con tres niveles de compresión H.264. Se controló que los hashes SHA-256 de las cuatro reconstrucciones con CRF 23 coincidieran exactamente con los del examen. La única variable que se modificó dentro de cada fila fue el CRF. Se evaluaron las películas con el lector congelado.

| Intervención y desenlace | CRF 14 | CRF 23 original | CRF 27 |
|---|---:|---:|---:|
| Sin perturbación, cruza | 7,322 s | Sin cifra | Sin cifra |
| Sin perturbación, se detiene | Sin cifra | Sin cifra | Sin cifra |
| Movimiento, cruza | 7,186 s | 7,096 s | Sin cifra |
| Movimiento, se detiene | Sin cifra | 7,016 s · FP | Sin cifra |

Con CRF 14 se evitan las dos emisiones en controles, aunque las dos recuperaciones se estiman 0,65 y 0,79 s antes de tiempo. Ninguna entra en la tolerancia de 0,50 s. Con CRF 27 el lector se abstiene en los cuatro videos. Se trata de una mano elegida por su fallo. Este diagnóstico no permite recomendar ningún valor de CRF para la población.

[Registro de las 12 lecturas](Caso275.json) · [Tiempos de divergencia de los pares](banco/Gemelos275.csv) · [Método de comparación](banco/Visibilidad.md)
