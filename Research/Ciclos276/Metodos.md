# Qué mide cada experimento

El programa estima el tiempo hasta el 90 % de recuperación **del color del pulpejo** tras el inicio de la retirada. Una grabación RGB no observa directamente el volumen ni el flujo sanguíneo. La señal incluye iluminación, movimiento, exposición y codificación. El T90 de referencia del examen se calcula con la trayectoria programada y no con la reconstrucción. La cercanía entre ambos es una propiedad del banco de simulación.

## Señal óptica y geometría

La retícula contiene 127 puntos del pulpejo, ocho en el anillo circundante y quince sobre tres franjas de la falange. Las referencias son disjuntas espacialmente y pueden compartir el mismo error de cámara. El estimador usa logaritmos de cocientes de color respecto al reposo de cada punto. Descarta saturación y reduce el peso de muestras mal registradas. El rojo aporta una estimación del cambio de iluminación respecto a las normales de una superficie curva aproximada. Se limita la corrección por inclinación para evitar pesos enormes cerca del contorno. No se infiere profundidad en milímetros.

Se estima la deriva común de las cuatro referencias y se repite la reconstrucción omitiendo una cada vez. La amplitud del intervalo entre las reconstrucciones describe sensibilidad a la elección de testigos. Con solo una cámara no se puede garantizar la separación de una sombra localizada y una verdadera recuperación. El modelo plano usa las mismas muestras y carece de proyección por normales. El ensayo de [registro denso](superficie/README.md) evalúa por separado qué sucede al proyectar cada parche con un modelo ajustado a las imágenes.

## Selección de la corrección

En 384 parejas de la campaña 143, el peso 3 de la pérdida de diferencia redujo el error del nivel al final de la trayectoria al 3,24 % del rango. El peso 12 conservó una diferencia mayor, pero elevó a 92 los pares con sesgo común de más de dos puntos frente a 58 con peso 3. El estimador 274 registró un error de 3,07 % en la misma comparación. Aquí se evalúa el residuo óptico de cada componente antes de decidir si se emite T90. [Resultados](Seleccion278.json).

Al intercambiar aleatoriamente las referencias entre perfiles, el error subió del 3,24 % al 3,97 % y 132 de las 768 clasificaciones simples por color cambiaron de lado del 90 %. Los perfiles pueden pertenecer a una misma mano. Es una prueba de dependencia de los testigos. [Perturbaciones](Falsacion278.json).

Después se penalizó la variación de la predicción ante derivas sintéticas comunes en el entrenamiento. En selección se obtuvieron los siguientes errores medios absolutos de nivel, en puntos porcentuales del rango de color. Los porcentajes no son tiempos ni tasas de falsos positivos.

| Cambio en los píxeles | Inicial | Con penalización |
|---|---:|---:|
| Sin perturbación añadida | 3,24 | 3,36 |
| Rampa de rojo y verde opuestos | 15,20 | 3,54 |
| Ganancia variable | 6,55 | 3,90 |
| Salto cromático brusco | 15,13 | 3,61 |
| Rampa solo en el tejido | 19,85 | 16,05 |

Mejora la estabilidad ante luz común. En la condición sin perturbación aumentan de 173 a 185 los controles que superan el 90 % óptico en la media de la cola. El lector completo exige corroboración adicional. [Comparación de geometrías](Deriva278.json).

## Evidencia retrospectiva

Se combinan dos señales ópticas y una neuronal. Se buscan el primer y el último cruce en la curva suavizada y se comprueba si el cambio alrededor del tiempo propuesto sigue la dirección esperada. El reloj compara ambas mitades de las seis muestras finales y la sensibilidad a quitar una referencia. No se fuerza el valor final al 100 %.

Una biblioteca paramétrica compara explicaciones con el mismo modelo de ruido, correlación temporal, sesgo común y deriva. Se ajustan exponentes entre 0,72 y 2,1, detenciones desde un déficit de 10,005 % y tiempos de hasta 10,75 s. Los candidatos fuera del horizonte solo se usan para cuestionar un cruce temprano. Un ajuste mantiene la escala de color y otro la deja variar entre 0,6 y 1,4 veces la nominal. El margen compara el coste del mejor cruce anterior a 8 s con el de una detención y un cruce posterior. Una hipótesis paramétrica incompleta puede favorecer una explicación equivocada.

La estimación neuronal por prefijos se calcula a partir de los perfiles registrados. El registro y la decisión final usan información retrospectiva. No equivale a predecir desde vídeo en vivo. Los relojes de desarrollo se recalibran excluyendo una campaña cada vez. Se elige una sola política con esos datos antes de abrir los resultados independientes. La primera causa de abstención depende del orden de los filtros. Las exclusiones pueden solaparse.

El [instrumento externo](captura/README.md) mide un estímulo óptico conocido. La discrepancia en ese ensayo cuantifica el error de la vía de adquisición en el montaje simulado. No es una validación de la medición de tejido en un paciente.
