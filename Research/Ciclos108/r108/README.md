# 108 · Qué se puede resolver solo a partir del color

Se usan 192 trayectorias de 96 manos sintéticas de la serie histórica 107, dos recuperaciones sin rebote por mano y sus detenciones. La referencia se calcula en 13 zonas materiales antes de iluminación variable, brillo, movimiento y compresión de video. Se interpola entre las ventanas que rodean la primera llegada a 89 % y 90 % en luz lineal, con gamma fija 2,2. Son estimaciones entre muestras y no observaciones con esa precisión temporal.

| Comparación cerca del 90 % | Mediana del error absoluto RGB por canal en niveles de 0 a 255 |
|---|---:|
| Sin cambiar la iluminación | 0,161 |
| Ganancia gris propia de cada zona | 0,113 |
| Tres ganancias RGB comunes a todas las zonas | 0,029 |
| Tres ganancias distintas por zona | Menos de 0,000001 |

La comparación usa la mediana de los promedios absolutos de cada trayectoria. En la trayectoria mediana, el 82,05 % de los 39 componentes no cambia al redondear a ocho bits. Solo una de las 192 parejas tiene los 39 componentes iguales tras redondear. Por tanto, hay información espacial potencial aunque el cambio por componente sea pequeño. Las medias reales de muchos píxeles pueden conservar fracciones de nivel.

## El límite depende del tipo de luz

En el modelo multiplicativo, un canal lineal observado es el producto de una reflectancia efectiva R y una ganancia L. Para que una detención B parezca una recuperación A basta imponer L = R_A / R_B en cada región, instante y canal. Se comprobó en las 192 secuencias completas. Para el salto del 89 al 90 %, la mediana de la mayor variación de ganancia necesaria por trayectoria fue de 0,68 %. Para igualar secuencias completas fue de 7,96 %.

Esta igualdad es una construcción algebraica con mucha libertad. No se asegura que una lámpara física, un iPhone o una deriva espectral suave puedan realizar el campo exacto. Con iluminación de espectro constante y un cambio de intensidad común por zona se conserva parte de la señal cromática. Una referencia fuera del tejido sirve si describe la misma luz que llega al tejido. Si la perturbación está confinada al pulpejo, los testigos externos pueden permanecer idénticos.

## Prueba de sensibilidad al ruido

Un clasificador conoce ambos patrones ideales de cada mano y elige el más próximo en distancia euclídea antes de redondear las plantillas. Las observaciones contienen ruido gaussiano añadido tras gamma y redondeo posterior a ocho bits. Se realizan 128 réplicas por patrón y condición. La segunda columna de resultados añade al ruido independiente un desplazamiento RGB aleatorio común a las 13 zonas, con la misma desviación por canal. La potencia total aumenta. No se aísla solo el efecto de la correlación espacial.

| Desviación por canal | Independiente | Con desplazamiento común añadido |
|---|---:|---:|
| 0 niveles | 94,0 % | 94,0 % |
| 0,25 niveles | 90,4 % | 74,8 % |
| 1 nivel | 73,6 % | 58,4 % |
| 2 niveles | 63,7 % | 54,2 % |

Estos porcentajes corresponden a una tarea artificial de dos alternativas, no al T90 del programa. Las escalas son hipótesis y no se midió el ruido de un dispositivo concreto. El resultado motiva separar los testigos espaciales antes de combinar sus señales. [Experimento](limite.py) · [Datos](Limite.json) · [Crítica de Gemini](Neon.md)
