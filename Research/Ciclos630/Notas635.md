# Por qué se descartó 633A

[Abrir los dos ensayos del ciclo 635](Capilar635.html) · [Criterios](Criterio633.md) · [Confirmación prefijada](Confirmacion.md)

En la selección inicial se compararon ocho lecturas en 3.072 familias que ocuparon 73.728 secuencias. Se repitieron las mismas escenas con iluminación de base, ajuste local de la cámara y deriva cromática. Las exposiciones se mantienen emparejadas. El beneficio medio de 633A en U2 fue de 2,26 puntos, con intervalo descriptivo del 95 % de 1,83 a 2,74. 633B dio una cifra nueva de 6,64 s en una escena de recuperación parcial y quedó fuera pese a su mayor puntuación.

| Exposición | Cifras 629 → 633A | Aciertos <0,5 s | Error absoluto medio en comunes | Falsos positivos | Anticipaciones |
|---|---:|---:|---:|---:|---:|
| Base | 1.069 → 1.145 | 1.065 → 1.141 | 0,068 → 0,066 s | 152 → 136 | 8 → 6 |
| Ajuste de cámara | 1.142 → 1.195 | 1.106 → 1.161 | 0,147 → 0,146 s | 175 → 159 | 56 → 37 |
| Deriva cromática | 329 → 339 | 319 → 335 | 0,145 → 0,120 s | 52 → 50 | 0 → 0 |

En cada exposición hubo 3.072 llegadas, 18.432 controles y 3.072 pendientes a los 8 s. No hubo falsas alarmas ni anticipaciones nuevas en esas réplicas para 633A. Con ajuste de cámara, entre 7,5 y 8 s la cobertura bajó de 214 a 204 de 768 y los aciertos de 203 a 195. La reducción del rango medio entre las tres mediciones fue de 0,187 a 0,161 s en las 282 llegadas que ambos lectores midieron bajo las tres exposiciones.

## Una tercera prueba cambió la decisión

Sobre otras 1.536 familias, con 9.216 controles y 1.536 pendientes por exposición, el beneficio promedio en U2 se reprodujo. Al revisar cada escena aparecieron tres alarmas nuevas en dos familias. Las tres corresponden a una recuperación parcial cuya diferencia de color compensa la luz local. Las cámaras obtuvieron una señal parecida a la de una recuperación completa. En ausencia de un cruce real, calcular una diferencia de segundos con la escena completa sería comparar dos sucesos distintos.

| Exposición | Cifras 629 → 633A | Aciertos <0,5 s | Falsos positivos | Nuevos | Anticipaciones |
|---|---:|---:|---:|---:|---:|
| Base | 483 → 534 | 480 → 531 | 71 → 66 | 1 | 4 → 4 |
| Ajuste de cámara | 543 → 578 | 525 → 561 | 85 → 81 | 2 | 20 → 14 |
| Deriva cromática | 142 → 147 | 133 → 143 | 34 → 32 | 0 | 0 → 0 |

En 9300172.6 la recuperación simulada alcanzó un máximo de 83,48 %. El lector informó 6,45 s y 6,40 s según la cámara. En 9300416.6 llegó al 86,51 % y el lector informó 1,44 s con ajuste. Los porcentajes se reconstruyen con la curva de la variante mixta, índice 6, de la función `family` del [generador](../Ciclos602/transferencia602.py). El programa usa solo la señal capturada.

Se mantuvo 629 al cierre de esta fase. Los archivos [CambiosConfirmacion635.csv](CambiosConfirmacion635.csv), [Seguimiento635.json](Seguimiento635.json) e [Individual635.json](Individual635.json) detallan las decisiones, el origen de las admisiones y la comparación de tomas individuales en CPU frente a lotes. La prueba de confirmación no se reutilizó para seleccionar ni comprobar otra regla.

## Qué aportó la red espectral

Error absoluto medio en segundos del reloj neuronal sin filtrar sobre las 3.072 llegadas de la selección. Se incluye incluso cuando el lector final se abstendría. El contraste entre 631 sin y con perturbación compara redes con la misma semilla inicial y las mismas familias. La combinación usa tres redes con perturbación. Las columnas se refieren al reloj interno.

| Exposición | Red anterior 624 | 631 sin perturbación | 631 con perturbación | 631 combinada |
|---|---:|---:|---:|---:|
| Base | 0,122 | 0,130 | 0,144 | 0,134 |
| Ajuste de cámara | 0,174 | 0,187 | 0,198 | 0,180 |
| Deriva cromática | 0,478 | 0,494 | 0,262 | 0,215 |

La perturbación mejoró la tolerancia a cambios de color y empeoró el reloj en las otras dos exposiciones. La [comparación completa](contraste631_examen.json) distingue estos resultados de la capacidad para separar controles. Con deriva el área bajo la curva ROC pasó de 0,908 en 624 a 0,960 en 631 combinada. Una separación media mejor todavía permite falsas alarmas. Este resultado motivó conservar el reloj previo en la combinación.
