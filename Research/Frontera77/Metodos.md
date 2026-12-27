# Qué observa Capilar 77

La referencia sigue siendo la recuperación al 90 % de la señal simulada en la huella de compresión del pulpejo. El origen es el inicio del movimiento de retirada. La red opera retrospectivamente sobre 38 instantes, desde 0,50 hasta 9,75 s, con pasos de 0,25 s. La cadena reserva 9,90 s para poder extraer esas observaciones. El tiempo registrado como T90 puede ser bastante anterior a la entrega del resultado.

## Entrada y reloj

Las capas anteriores deciden si hay tejido identificable y calculan 24 canales por zona en 13 zonas. Antes del modelo se mantiene el filtro de la ronda 74. En total hay 11.856 números por perfil. No todos son independientes. No se suministran la duración real del evento, el compañero de la pareja, la identidad del archivo ni la configuración de la escena.

Se ensayan tres representaciones ópticas. Una resta el cambio de la falange, otra resta un anillo vecino y otra utiliza una transformación logarítmica relativa. Las tres mantienen información de la señal inicial, diferencias espaciales, velocidad, contraste cromático y desplazamiento del registro. Se procesan 25 rasgos por zona mediante capas densas de 48 y 32 unidades. La red produce pesos espaciales y concatena el promedio ponderado y el simple con el contraste proyectado y el tiempo de la muestra. Una GRU bidireccional de 48 unidades por dirección integra la secuencia para tres parametrizaciones.

- **Masa conjunta.** Las 38 posiciones y el estado sin cruce compiten en una distribución de 39 salidas.
- **Riesgo discreto.** Cada instante tiene una fracción de cruce entre los ejemplos aún sin resolver. El producto de probabilidades de continuidad da la masa restante.
- **Condicional.** Una salida separada estima si hubo cruce y otra distribuye su instante suponiendo que sí ocurrió.

Son distintas formas de parametrizar la misma pregunta. El carácter bidireccional impide interpretar sus salidas iniciales como pronósticos en vivo. La clase sin cruce reúne detenciones y recuperaciones aún activas. No permite distinguirlas por sí sola ni conocer un T90 posterior a la ventana.

## Qué aprende cada capa

Se combinan tres objetivos en progresión. El primero ajusta la masa con penalización por error acumulado a lo largo del tiempo. El segundo añade reconstrucción de la fracción residual global y local e indicador de cruce. El tercero premia la masa a menos de medio segundo y separa las parejas de una misma mano que continúan o se detienen. Cada combinación de vista, objetivo y parametrización tiene una inicialización. Las diferencias de las nueve redes de cada familia mezclan efectos de semilla y perturbación. No son nueve ensayos clínicos.

La ventana de máxima masa se centra entre cuatro posiciones consecutivas y se usa como alternativa a la mediana cuando la distribución es asimétrica. Su presencia no garantiza que deba mostrarse una cifra. El segundo nivel usa árboles de gradiente para estimar evidencia de cruce, error firmado y tiempo directo. La comparación local usa 120 variables. La completa agrega 90 resúmenes de distribución, con diez grupos de nueve valores cada uno. La regla exacta quedó fijada en [Elección](Eleccion.md). No se suman segundos por el mero hecho de tratarse de un relleno lento.

## Qué sabemos y qué sigue incierto

El simulador permite conocer el T90 asignado y crear contrafactuales. La fecha observada en humanos depende de la referencia óptica elegida. La sombra del operador puede ocultar el comienzo y una zona que parece estable puede representar cambios cromáticos opuestos. Esta prueba no identifica de manera unívoca el flujo sanguíneo. Para saber si las redes aprenden una señal transferible hay que retener cámaras, personas y protocolos completos. Cámara, brillo, guante y dedo vecino deben variar independientemente del tipo de curva, incluidos controles con rebote aparente.

La prueba de prefijos usa perfiles elegibles con seguimiento calculado sobre la toma completa. Se entrena un estimador óptico sencillo con distintos tramos de la curva. No es válida como prueba de lectura en tiempo real. La prueba de censura congela las señales tras el T90 de referencia únicamente para diagnóstico. Ni el tiempo verdadero ni la duración tras el cruce forman parte de la inferencia normal.
