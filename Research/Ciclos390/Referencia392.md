# Capilar 392 · ¿Qué cambió en el tejido y qué cambió alrededor?

El testigo externo calibrado redujo la discrepancia entre películas de la misma mano bajo distinta luz frente a la corrección externa simple. La referencia que combina el exterior y la falange siguió siendo mejor. Las redes de la ronda pueden utilizar ambas representaciones. Una calibración adicional de la mezcla mejoró la estabilidad cromática un 1,98 % en otro banco histórico. Queda por probar si esta última variante mejora el tiempo de relleno.

## Lo que recibe la red

[referencia392.py](referencia392.py) recibe perfiles de 38 ventanas de 0,50 a 9,75 segundos. Deshace de forma aproximada la corrección de luz del lector histórico en las diferencias logarítmicas verde/rojo y azul/rojo. Puede quedar error por saturación y agregación previa. La estimación de luz usa el cambio cromático externo respecto al reposo. La falange sirve para detectar desacuerdo. El cálculo de la ganancia durante una lectura no recibe los valores del pulpejo, el T90 ni la hora del final.

El exterior se toma de cuadrantes filtrados por el lector de 342. Un perfil conserva un resumen común ponderado por distancia al centro. Se aprendieron 13 respuestas cromáticas distintas a ese resumen usando 720 pares de películas de 60 manos de 360 con el mismo RGB de partida y distinta iluminación. Tras exigir presencia exterior en ambas películas quedaron 21.697 ventanas pareadas. La regresión robusta de cada zona se aproxima a la proyección nominal de 74 % verde y 26 % azul mediante regularización. Los coeficientes se guardan en [Respuesta392.json](Respuesta392.json). El ajuste es una calibración de cómo cambia el contraste observado al variar la luz. El seguimiento, el color inicial del tejido y el códec pueden alterar ese contraste.

| Canal desde cero | Contenido |
|---|---|
| 0–12 | Contraste corregido por zona dividido por 25, con límites de −2 y 3 |
| 13 | Confianza de la referencia, cero cuando se excluye |
| 14 | Desacuerdo entre exterior y falange en relación con la dispersión de la falange |
| 15 | Mediana de la ganancia de las zonas dividida por 10 |

Se exigen al menos dos cuadrantes, una confianza exterior inicial de 0,4 y una confianza residual de 0,2 tras penalizar dispersión, fluctuación rápida y discrepancia. Si faltan referencias, las zonas corregidas y la confianza se anulan. El lector debe distinguir una referencia ausente de una medición de cero. Los 56 canales históricos permanecen disponibles. El procesamiento es retrospectivo.

**Límite espacial.** Son 13 respuestas a una misma observación exterior. Para recuperar un campo bidimensional local harían falta las coordenadas seguidas de cada testigo y de cada zona. En una comparación secundaria se recuperaron los cuatro cuadrantes de los archivos originales y se interpoló al centro del pulpejo según su posición, área y dispersión. La distancia entre condiciones de luz subió de 1,309 a 1,348 sobre las mismas ventanas elegibles. Esta interpolación no se añadió a la red.

## Control de contaminación

En una intervención sobre los perfiles se restaron nueve unidades logarítmicas al verde y al azul de cada referencia. Se volvió a calcular su confianza manteniendo fijos los indicadores de calidad previos. De 39.006 ventanas inicialmente utilizables se bloquearon 17.125 si se modificaba el exterior y 17.122 si se modificaba la falange. Cuando ambas referencias sufrían el mismo cambio se bloquearon **cero**. La concordancia entre testigos deja pasar una deriva común que no afecta al pulpejo. En un teléfono sería útil una referencia adicional de iluminación conocida y sincronizada para reconocer ese caso. No se ensayó ese sensor.

## Primera comparación, 1.280 películas históricas

Se usaron 80 manos simuladas de 378 y 384. De 960 pares potenciales entre luz modificada y estable, 951 tenían perfiles válidos y origen coincidente. En 783 quedó al menos una ventana con testigo utilizable en ambas películas. Todas las comparaciones de esta tabla utilizan esas mismas ventanas. La distancia es la diferencia absoluta media del contraste por zona y tiempo, promediada después por par, en unidades de 100 veces logaritmo natural. Es una medida de estabilidad cromática. Para el orden final se exige un mayor residuo en la detención que en la recuperación correspondiente, con la misma iluminación, usando las tres últimas ventanas disponibles en ambos videos. De 320 pares de desenlace, 250 cumplieron los criterios.

| Representación | Distancia entre luces ↓ | Pares ordenados ↑ |
|---|---:|---:|
| Sin corrección adicional tras invertir 342 | 4,036 | 227/250 |
| Exterior con proyección nominal | 1,374 | 225/250 |
| Exterior calibrado con respuesta media | 1,332 | 223/250 |
| Exterior calibrado por zona 392 | 1,332 | 220/250 |
| Mezcla 378 | 1,149 | 222/250 |

La calibración reduce la discrepancia frente al exterior nominal. No se observa una ventaja de ajustar coeficientes separados por zona frente a compartirlos. La mejora de estabilidad entre luces tampoco implica acertar el final del relleno. [Desglose por serie y controles](Estudio392.json).

## Segunda comparación, 1.280 películas históricas distintas

Tras los resultados anteriores probamos una corrección residual común a todas las zonas. [mezcla392.py](mezcla392.py) aprende sobre las mismas 60 manos de 360, con datos externos, de la falange y de su acuerdo. La corrección está limitada a ±3 unidades y se evalúa en 80 manos distintas de 366 y 372. Se conservaron 948 de 960 pares de iluminación y 316 de 320 de desenlace, con perfil y origen coincidente.

| Representación | Distancia entre luces ↓ | Pares ordenados ↑ |
|---|---:|---:|
| Referencia 342 | 1,292 | 279/316 |
| Mezcla 378 | 1,214 | 272/316 |
| Mezcla recalibrada 392 | 1,189 | 274/316 |

El cambio frente a 378 fue de −0,024 unidades, con intervalo exploratorio del 95 % de −0,041 a −0,011 por 10.000 remuestreos de manos dentro de cada serie. Se redujo la distancia en las cuatro series. Esta variante queda para estudio posterior y no altera los canales 392 usados en el entrenamiento. [Resultados y coeficientes](Mezcla392.json).

Estas pruebas exploran la óptica en simulaciones de desarrollo abiertas. No estiman falsos positivos del sistema completo ni demuestran precisión clínica. No se consultó el banco 390 para definir o probar estos módulos.

## Reproducción

La prueba de ocho casos funciona con NumPy y los archivos 392 del paquete. La calibración y los estudios necesitan los perfiles históricos del repositorio. Ejecutar desde Research/Ciclos390.

```bash
source ./entorno.sh
"$P" -B pruebas392.py
"$P" -B ajustar392.py
"$P" -B estudio392.py
"$P" -B mezcla392.py
```
