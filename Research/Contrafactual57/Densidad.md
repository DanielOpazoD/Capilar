# Gradientes de color y densidad de muestreo

**La malla ayuda a estudiar si hay una respuesta. El final requiere una prueba distinta.** [Gradientes.md](Gradientes.md) recoge el protocolo complementario definido antes de medir la reserva. El visor **Gradientes.html** compara las tres condiciones de cada ejemplo con el mismo recorrido del foco. Los puntos amarillos son los incorporados a la malla inicial.

## Qué se comparó

Se generaron 96 manos nuevas con ocho videos por mano. Se excluyeron por diseño las dos condiciones sin contraste emparejado en cada mano, sin foco y foco fijo. Quedaron 576 videos con recorridos de ida o vuelta. En cada dirección hay un cambio completo, otro que se detiene antes del 90 % y un control de solo luz. Hay una o dos exposiciones, con movimiento y cámara variables.

Se recuperaron mapas en 348 de 576 videos (60,4 %) de 71 manos. Hubo 111 recuperaciones completas, 117 parciales y 120 controles evaluables. Los otros 228 videos quedaron sin clasificación. Por tanto, detectar 152 de 228 respuestas evaluables equivale a detectar 152 de 384 respuestas programadas si se cuentan los fallos de seguimiento (39,6 %). De 192 controles se pudieron evaluar 120. Los resultados están condicionados por esa selección.

## ¿Hubo cambio del tejido o solo brillo?

Cada modelo tiene su propio corte, fijado en la mayor puntuación negativa de desarrollo obtenida con la mano fuera del entrenamiento. El modelo se activa únicamente por encima del corte. Las puntuaciones son experimentales. El área bajo la curva ROC resume la separación a través de todos los umbrales.

| Método | Corte | Detectadas de 228 | Falsos de 120 | Área ROC | Pares ordenados de 211 |
|---|---:|---:|---:|---:|---:|
| Media en 25 puntos | 0,979 | 119 | 0 | 0,985 | 209 |
| Gradiente de 25 | 0,990 | 81 | 0 | 0,989 | 208 |
| Gradiente de 49 fijos | 0,968 | 133 | 0 | 0,990 | 208 |
| Gradiente de 49 adaptativos | 0,952 | 152 | 0 | 0,991 | 208 |
| Gradiente de 81 | 0,966 | 132 | 0 | 0,991 | 208 |

La malla adaptativa detectó 77 de 111 respuestas completas y 75 de 117 parciales. En tomas con doble reflejo detectó 69 de 109 frente a 52 con 49 fijos. Al comparar adaptativa y fija, 26 respuestas se ganaron y 7 se perdieron. La diferencia de sensibilidad fue de 8,3 puntos porcentuales, con intervalo de remuestreo del 95 % por mano de 3,0 a 13,9 puntos, condicionado a los modelos y cortes elegidos en desarrollo.

**¿Se debe a la densidad?** Hicimos una comprobación descriptiva posterior. A igual corte de 0,95 detectaron 155 y 154 casos, respectivamente. A 0,97 fueron 127 y 129. Los dos métodos ordenaron correctamente las mismas cantidades de pares de tejido frente a solo brillo. Las puntuaciones de bosques distintos pueden tener escalas distintas. Falta evidencia de que concentrar puntos, por sí mismo, mejore la discriminación. Tampoco hay evidencia de que siempre convenga tomar 81 puntos. Cero alertas en 120 controles observados deja incertidumbre sobre controles futuros.

## ¿El cambio alcanzó el 90 %?

Un segundo clasificador se entrenó exclusivamente con respuestas completas y parciales. En la malla adaptativa ordenó correctamente 80 de 103 parejas de la misma mano y dirección, pero el área ROC entre manos fue 0,622. Con el corte conservador solo señaló 2 de 111 completas y confundió 1 de 117 parciales. Una buena parte del orden relativo dentro de una mano se pierde al comparar manos distintas. La comparación por parejas exige una segunda toma que en la práctica no está disponible.

Esta clasificación auxiliar se mantiene fuera de la decisión de tiempo. La prueba de tejido incluye respuestas parciales entre sus positivos. Utilizar directamente su puntuación como prueba de cruce sería incorrecto.

## Cómo se calcula

1. Se usa la localización del pulpejo comprimido y su desplazamiento estimado. En la misma región se muestrean valores del MP4 original mediante interpolación bilineal y cinco submuestras por posición. Se agregan tres cuadros cercanos por instante. La red anterior aporta una corrección óptica de baja frecuencia que se interpola desde los 25 puntos. Cada punto adicional conserva su propio color medido.
2. La malla adaptativa parte de 5 × 5. Se miden diferencias cromáticas y de brillo entre vecinos. Se favorece la parte de la variación de color que permanece al descontar la asociada a la luz. Se añaden 24 ubicaciones de una cuadrícula de 9 × 9 según la energía local y la distancia a lo ya cubierto. La selección utiliza la malla inicial y permanece fija para toda la ventana. Los videos del experimento se decodifican densamente para comparar todos los métodos. Los 49 puntos son el presupuesto de representación. No se ha demostrado ahorro de tiempo de cómputo.
3. Cada arista une puntos cercanos. Se divide el cambio por la distancia en coordenadas normalizadas. Si C y L son los vectores de gradientes de color corregido y brillo, se estudia el residuo C − βL, con β = (C·L)/(1 + L·L). Las medias globales usan pesos de área aproximados por proximidad. La densidad local también influye en algunas medidas de dispersión. Se miden persistencia, reversión, amplitud, centro y borde, dirección y alineación de los gradientes.
4. El visor dibuja flechas con la pendiente espacial local y un fondo interpolado. Los colores representan diferencias respecto a la cola de la trayectoria. «Aislado» muestra la corrección adicional de brillo por instante. Ni la flecha ni el color identifican flujo sanguíneo de forma directa.
5. Se usaron 563 mapas históricos de 864 tomas de 56, con agrupación por mano en cinco pliegues, y 160 árboles por tarea y método. Conservar los controles de cada visita, la posición y el brillo del mismo video es importante porque los puntos cercanos comparten ruido y compresión.

[Resultados por exposición](datos/Gradientes.json) · [Control de umbrales](datos/ControlDensidad.json) · [Desarrollo](datos/GradienteDesarrollo.json)
