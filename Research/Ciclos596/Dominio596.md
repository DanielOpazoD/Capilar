# Capilar 596 · Aproximación a los cuadros de la cámara

[dominio596.py](dominio596.py) reproduce en NumPy una selección de mecanismos de [Banco594.swift](../Ciclos590/Banco594.swift). Calcula las medias RGB y el contraste de textura en las 13 regiones centrales y ocho testigos. La ventaja de simular estos momentos es el coste menor que renderizar y procesar cada píxel. Las distribuciones son hipótesis técnicas escogidas a partir del código del simulador.

## Curva de referencia

Cada familia mantiene constantes el material, la orientación inicial, el movimiento de base, la luz y la realización del ruido. El reloj comienza en la retirada programada. Hay 20 instantes de reposo y 101 instantes a partir de la retirada, a 10 Hz. La fase de contacto queda fuera de los puntos de medida.

Para un tiempo positivo, sea x = t / T90. La fracción media recuperada es

    p(t) = 1 − 10^(−[(1 − m) x^g + m x^(2,15 − 0,45g)])

Ambos exponentes son positivos y el exponente combinado vale uno al llegar al T90. En cada punto se usa pᵢ = p + aᵢ p (1 − p). Los coeficientes se fijan en coordenadas del mismo tejido. La media de aᵢ en los 13 puntos es cero. El cruce de la media de fracciones sigue siendo el T90 programado. Las amplitudes y la óptica pueden diferir entre puntos, por lo que el cruce del color observado puede separarse del cruce latente.

Por bloques completos de ocho semillas, tres duraciones son inferiores a 6 s y cinco están entre 6 y 8 s. Dos de estas últimas caen en la franja 7,5–8 s. El estrato se asigna con el resto de la división de la semilla por ocho. Es importante variar ese resto al muestrear un dominio.

| Escena | Fuente del cambio |
|---|---|
| llega | Recuperación completa con cruce hasta 8 s |
| detenida | Límite individual inferior al 90 % |
| sombra | Cambio cromático local que se desplaza lateralmente |
| reflejo | Fuente aditiva coloreada, uniforme o modulada por la superficie |
| extendida | Variación de la luz que también alcanza los testigos |
| giro | La orientación del teléfono cambia en el sentido que simula la recuperación |
| mixta | La recuperación se detiene y un cambio de luz local compensa parcialmente la diferencia |
| pendiente | Cruce programado entre 8,011 y 10,6 s |

En la condición mixta, la diferencia de iluminación es proporcional a la parte de recuperación que falta en cada zona. Si la compensación fuese exacta en los tres canales se observaría el mismo color que en la llegada. La perturbación usa una ganancia aleatoria por canal. La señal resulta idéntica a la de llegada hasta que ambas trayectorias divergen. Los testigos permanecen idénticos en ese par.

## Observación y límites

Se aproxima una celda de 27 × 27 píxeles con medias de cuantización 1/729. La componente multiplicativa escala la reflectancia difusa y su desviación local. El brillo uniforme aditivo aumenta la media sin elevar proporcionalmente la desviación, lo que reduce el contraste. La curvatura del dedo, el ángulo del teléfono y la posición aparente de la fuente desplazan la reflexión. El dominio alterado amplía la variación de la cámara, el ruido, la deriva cromática y las diferencias espaciales de la cinética.

La salida de color consta de cambios en 22 log(R/G), 22 log(B/G) y 22 log(G). La textura sigue 22 log(desviación verde / media verde). Ambos se centran con la mediana del primer segundo. El giro se entrega en grados relativos con ruido. Si se simula su ausencia, falta en toda la familia.

El método presupone que los puntos se siguen correctamente. La cuantización de la media aproxima el efecto del sensor y no reproduce la saturación individual, la compresión de video, el registro de cada píxel o los rechazos de la captura Swift. El generador comparte ecuaciones con el simulador de cuadros y las evaluaciones derivadas miden transferencia técnica entre implementaciones relacionadas. Ninguna equivale a una validación en un iPhone físico.

[Pruebas](pruebas596d.py) de contrato, reposo común, continuidad hasta la interrupción, escala de color y textura y repetibilidad.
