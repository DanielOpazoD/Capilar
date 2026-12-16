# Capilar 40 · Estado del relleno y tiempo del cruce

**Resultado de laboratorio.** En la réplica, 40B confundió con «terminado» una sola observación frente a ocho de 40. Las cifras de T90 siguieron siendo imprecisas. La variante 40C recuperó más mediciones en una revisión retrospectiva, con los mismos dos cierres falsos de 39C. Ninguna variante se incorporó a las aplicaciones. No hay validación clínica ni comparación nueva con observadores humanos.

## Qué mide

Se mantiene el T90 del pulpejo presionado. Empieza al iniciarse el movimiento de retirada del operador, incluso cuando el pulpejo aún está oculto. El cruce corresponde al 90 % de recuperación del color estimado. La fotografía de reposo solo permite vetar resultados. Se guardan por separado la retirada, el cruce calculado y el instante en que se pudo confirmar una cifra. Pueden transcurrir varios segundos entre los dos últimos.

| Estado observado | Referencia del simulador | Conducta |
| --- | --- | --- |
| Activo | Falta más del 10 % y sigue avanzando | Esperar más evidencia |
| Terminado | Queda como máximo el 10 % de déficit | Comprobar si se puede localizar el cruce |
| Estancado | Falta más del 10 % y avanzó como máximo un punto porcentual en dos segundos | Admitir que puede reanudarse |
| Sin señal | Control sin recuperación local | Abstenerse de medir |
| Indeterminado | La evidencia no basta para decidir | Abstenerse de medir |

El criterio de pausa es una definición experimental. Para asignar la verdad de cada fotograma se observa la historia hasta ese instante, sin exigir que el caso siga estancado en el futuro. Se puede estimar «terminado» sin poder dar un tiempo. Una cifra falsa aparece en un control, en una recuperación incompleta o antes de que se alcance el T90 verdadero. Un error de varios segundos en una cifra emitida después del cruce también importa y se informa por separado.

## Del video a la decisión

1. Se vuelve a localizar la retirada y el pulpejo con cada prefijo del MP4. Dos observaciones compatibles deben concordar en origen temporal, contacto y radio. La tolerancia es de 0,12 s en el origen y de 0,38 veces el radio menor para el centro, con una razón de radios inferior a 1,4. Son comprobaciones geométricas y no prueban la identidad anatómica.
2. Se comparan centro, periferia, dos zonas del extremo distal y referencias de la falange en 87 puntos. Las 80 características incluyen diferencias de densidad óptica, componentes de color por zona y dependencia del brillo. Se ajusta también una familia de curvas con asíntota libre. Una cola plana por sí sola no basta para declarar el final.
3. Tres redes convolucionales temporales ven ventanas de longitud variable. Aprenden el estado, la deuda de recuperación, el paso por el 90 % y una distribución temporal del cruce. Sus salidas son puntuaciones experimentales. Las visitas de 40 son a los segundos 7, 9, 11 y así hasta 39. Las variantes posteriores admiten visitas intermedias si el propio prefijo aporta evidencia.
4. El control de señal y el acuerdo de los relojes deciden si se entrega un valor. La primera cifra queda fija para el mismo prefijo y las mismas marcas temporales. Una recodificación, un recorte del inicio o marcas de tiempo distintas pueden modificar la señal.
5. La banda se obtiene con el percentil 90 de los errores divididos por la dispersión de los relojes, agrupados por mano de desarrollo. Es descriptiva. No garantiza un 90 % de cobertura en otras cámaras o personas.

## Diseño de las pruebas

La formación usó 1.317 videos simulados de 814 manos tras filtrar registros inadecuados. Se incluyeron 215 curvas sin recuperación completa y 52 controles. El ajuste inicial se hizo con otras 216 manos y 573 archivos. El video personal y la reserva 2.1.5 quedaron fuera. Cada comparación se realiza en los mismos archivos para todos los lectores de esa prueba.

| Etapa | Material | Uso |
| --- | --- | --- |
| 40 | 704 MP4 de 272 manos nuevas | Primer examen tras fijar pesos y política en Git |
| 40B | 368 MP4 de 144 manos nuevas | Réplica de 40 y examen de 40B. Los primeros 704 ya son desarrollo para 40B |
| 40C | 1.220 MP4 de 460 manos de la ronda 39 | Contraste retrospectivo. Ambos bancos nuevos ya se usaron para desarrollar 40C |

Todos son datos sintéticos del mismo generador, con compresión, distintas cámaras simuladas, guantes, reflejos, cambios de luz y dedos vecinos. Las familias se separan por semilla. Tener manos nuevas no demuestra generalización a videos reales. Los cortes de una mano están correlacionados.

### Estados en las 144 manos de la réplica

Se fijaron 17 instantes regulares por archivo para comparar ambos lectores. Se incluyen archivos que perdieron el seguimiento. Las columnas corresponden a lo que dijo 40B.

| Estado real simulado | Activo | Terminado | Estancado | Sin señal | Indeterminado |
| --- | ---: | ---: | ---: | ---: | ---: |
| Activo | 356 | 1 | 4 | 7 | 988 |
| Terminado | 29 | 527 | 3 | 1 | 1.548 |
| Estancado | 35 | 0 | 108 | 2 | 471 |
| Control | 4 | 0 | 1 | 1.138 | 1.033 |

En las tres primeras filas, 40B clasificó 1.073 de 4.080 observaciones (26,3 %). Acertó en 991 de esas 1.073 (92,4 %). Capilar 40 clasificó 1.062 y acertó en 995. Los falsos «terminado» bajaron de 8 a 1, pero las confusiones de estancado con activo subieron de 20 a 35. Al incluir controles, 40B clasificó el 35,4 % de las 6.256 visitas y acertó en el 96,1 % de las clasificadas. Este último porcentaje no describe la precisión del T90.

**Pausas idénticas.** Se compararon 22.781 fotogramas decodificados de 48 pares. Las decisiones de cada par coincidieron antes de la bifurcación y no hubo cierres anticipados en el tramo compartido. Solo se reconoció la pausa antes de la separación en 6 de 32 pares de 40 y 4 de 16 de 40B. Después de separarse, 40B reconoció el estancamiento continuo en 15 de 16 ramas y el estado activo tras reiniciar en 5 de 16. El intervalo hasta el cruce puede ser menor que el intervalo entre visitas.

### Cifras en videos completos

El denominador incluye todas las recuperaciones verdaderas de cualquier duración. Los aciertos tienen error absoluto estrictamente inferior a 0,50 s. El error absoluto medio se calcula exclusivamente entre cifras emitidas tras el cruce.

| Banco | Lector | Cifras tras T90 | Aciertos | Error absoluto medio | Errores ≥ 1 s | Archivos con cierre falso |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 704 | 39C | 51/352 | 17 | 1,34 s | 25 | 0 |
| 704 | 40 | 37/352 | 16 | 1,19 s | 14 | 0 |
| 368 | 39C | 36/192 | 10 | 1,33 s | 15 | 0 |
| 368 | 40 | 25/192 | 5 | 1,11 s | 12 | 0 |
| 368 | 40B | 39/192 | 5 | 1,39 s | 18 | 0 |
| Histórico | 39C | 112/620 | 41 | 1,12 s | 45 | 2 |
| Histórico | 40C | 131/620 | 50 | 1,06 s | 52 | 2 |

En 40 no hubo cifras falsas entre 7.277 cortes negativos. En la réplica tampoco las hubo para 40B entre 3.581. El resultado observado no garantiza riesgo cero. El contraste 40C mantuvo los mismos 10 de 12.096 cortes negativos con cifra falsa que 39C, concentrados en los mismos dos archivos. En uno se confundió una curva incompleta con un T90 de 11,66 s. En el otro se emitieron 10,50 s cuando apenas habían transcurrido 15,60 s desde la retirada y el T90 verdadero era de 16,61 s.

### Con menos de cinco segundos adicionales

Primera cifra disponible en los cortes de 1, 3 y 4,5 s tras el T90 verdadero de 10 a 18 s, una observación por video. Se incluye cualquier cifra ya emitida al llegar al corte y se auditan además los cierres prematuros. La comparación de cada duración aislada y del T99 se encuentra en el informe.

| Banco | Lector | Medidos | Aciertos | Error absoluto medio |
| --- | --- | ---: | ---: | ---: |
| 704 | 39C | 19/160 | 8 | 1,24 s |
| 704 | 40 | 17/160 | 5 | 1,20 s |
| 368 | 39C | 12/96 | 4 | 1,33 s |
| 368 | 40 | 7/96 | 1 | 1,00 s |
| 368 | 40B | 10/96 | 2 | 1,27 s |
| Histórico | 39C | 41/320 | 10 | 1,20 s |
| Histórico | 40C | 45/320 | 12 | 1,12 s |

La ganancia histórica de cobertura fue de 1,25 puntos porcentuales. El intervalo del 95 % por 5.000 remuestreos de manos va de −0,31 a 3,13 puntos. En los 39 archivos medidos por ambos, los dos acertaron en 10 y el error subió de 1,069 a 1,092 s. Con cortes tras el T99, la cobertura histórica aumentó de 74/277 a 81/277 y el error pasó de 1,06 a 1,09 s. Se excluyen los cortes que no caben en 40 s. No se demuestra una mejora general de precisión.

### Estabilidad y alcance del contraste histórico

40C usa la clasificación de fase como veto de las propuestas de 39C y, cuando hay concordancia adicional, de 38c. Conserva el tiempo del lector que hace la propuesta. Para acelerar el contraste se reextrajo la señal en las visitas candidatas de los bancos de 39. En la aplicación experimental local se calcula también el estado del resto de las visitas. La tabla retrospectiva solo evalúa cifras.

Se reabrieron las 37 cifras de 40, las 39 de 40B y las 133 de 40C, incluidas las dos falsas. Coincidieron con el cálculo por lotes con tolerancia de 0,0001 s para el T90. Para las 209, el historial del lector individual fue idéntico con el MP4 completo, con una copia recortada en el cuadro de emisión y con todos los fotogramas posteriores sustituidos por blanco en memoria. La estabilidad también conserva los errores.

### ¿Qué parte del cronómetro falla?

En las 39 cifras de 40B, el error absoluto medio de la retirada fue 0,004 s y el de la posición del cruce fue 1,389 s. Con la misma selección de casos, quitar la corrección de 40B habría reducido el error de 1,39 a 1,26 s. Este contraste posterior al examen sirve para diagnosticar el problema. No se modificaron los pesos para mejorar esa tabla. En videos de 18 a 26 s, 40 midió dos casos en el primer banco y subestimó ambos en 6,94 y 2,99 s. En la réplica 40B no emitió cifras en ese tramo.

La semiamplitud mediana de la banda fue 2,53 s en 40, 3,09 s en 40B y 3,19 s en 40C. Las bandas incluyeron el T90 simulado en 32/37, 34/39 y 125/131 cifras emitidas después del cruce, respectivamente. Es una incertidumbre demasiado grande para el objetivo de medio segundo.

## Uso local

Los archivos de video permanecen en el equipo. Cada lanzador abre el selector de macOS y acepta también una ruta. La opción de texto muestra la secuencia observada y, si existe, el tiempo. Sin `--texto`, el lector Python devuelve JSON. Un estado ambiguo o una grabación corta pueden dejar la medición sin cifra.

```bash
cd Research/Estados40
./Capilar40.command
./Capilar40B.command
./Capilar40C.command
./verificar.sh
```

Los lectores requieren el entorno local de Python con NumPy, SciPy, PyTorch y OpenCV, los modelos de las rondas anteriores y los pesos de `build/r40`. Los MP4, pesos y cachés permanecen fuera de Git. El comando de verificación contrasta las huellas SHA-256, los resúmenes y las regresiones. Para recrear el ensayo desde cero, `reproducir.sh` usa una copia de laboratorio sin `build/r40`, con los artefactos de las rondas anteriores y FFmpeg. Vuelve a formar redes y escribe huellas en esa copia. El entrenamiento en GPU puede variar. El repositorio público por sí solo no contiene todos los datos locales.

- [Plan inicial](Plan.md) y [plan de la réplica](PlanB.md).
- [Examen](datos/resultado.json), [réplica](datos/resultadoB.json), [contraste retrospectivo](datos/resultadoC.json) y [atribución de errores](datos/atribucion.json).
- `informe40.py` reconstruye el informe HTML y los CSV en `outputs/Capilar-40`. `interfaz.sh` verifica las vistas de escritorio y móvil con Chromium o Chrome.

Gemini Neon revisó los riesgos del diseño con esfuerzo xhigh. Se adoptaron la prueba de pausas con prefijos idénticos, la comprobación de cierres en todo el video, el ajuste óptico como apoyo y la separación de la decisión de estado y el reloj. La calibración utilizada es empírica. No se implementó una garantía estadística de parada secuencial.


## Decisión

Se conserva el lector actual de la app. El siguiente examen debe fijar por adelantado la ventana, la comparación por mano y los errores que impedirían incorporar el modelo. Hay que medir el resultado en manos inéditas, con referencias independientes del cruce, e informar por separado los videos que solo admite cada lector. El contraste histórico no sustituye ese examen.
