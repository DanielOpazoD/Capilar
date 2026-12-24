# Capilar 492–496 · Cuándo ocurrió el cruce y cuándo se pudo comprobar

[Panel interactivo sin conexión](Capilar496.html) · [Comparación por toma](Comparacion496.csv) · [Resultados](Resultados496.json) · [Reproducir](Reproducir.md)

**Capilar 496 pasa a ser la referencia experimental.** Cumplió los [criterios fijados](Plan492.md) antes de consultar los resultados de las 96 manos reservadas. El [registro de la decisión](Referencia496.json) conserva las huellas de los datos y las métricas. Se compararon todos los lectores en las mismas tomas. Las tasas de otras rondas corresponden a distribuciones de duración distintas.

**El avance se concentra antes de ocho segundos.** Frente a 489T hubo cinco aciertos útiles más, ninguna pérdida de aciertos, tres lecturas adicionales y un falso positivo menos. El cambio de clasificación alrededor de los ocho segundos sigue siendo insuficiente. De 72 recuperaciones entre 8 y 8,5 s, 496 clasificó correctamente solo dos, fechó 17 demasiado pronto y se abstuvo en 53.

## Cuánto mide y con qué error

Se excluyeron las 16 manos nuevas de desarrollo. Las 96 de prueba originaron 288 recuperaciones y 576 controles. Cada mano aporta tres codificaciones por desenlace. Los resultados por archivo y por mano responden a preguntas diferentes. Un resultado útil es una cifra con error absoluto inferior a medio segundo cuando el T90 real es menor de 8 s, o un aviso de prolongación cuando el T90 es de al menos 8 s. Una respuesta en un control o antes del cruce real cuenta como falso positivo. Se registra aparte una respuesta en el lado equivocado del límite.

| En las mismas tomas | 478R anterior | 489T comparación | **496** |
|---|---:|---:|---:|
| Respuestas en 288 recuperaciones | 82 | 82 | **85** |
| Cobertura de respuesta | 28,5 % | 28,5 % | **29,5 %** |
| Aciertos útiles | 46 | 49 | **54** |
| Cobertura útil | 16,0 % | 17,0 % | **18,8 %** |
| Manos con al menos una lectura útil de 96 | 32 | 34 | **37** |
| Cifras acertadas en 144 recuperaciones de menos de 8 s | 34 | 37 | **42** |
| Avisos correctos en 144 recuperaciones desde 8 s | 12 | 12 | **12** |
| Errores de lado | 24 | 24 | **24** |
| Abstenciones en recuperaciones | 206 | 206 | **203** |
| Falsos positivos entre 576 controles | 4 | 4 | **3** |
| Error medio de todas las cifras en recuperaciones | 0,573 s | 0,523 s | **0,479 s** |
| Error medio de las 67 cifras comunes en recuperaciones | 0,573 s | 0,523 s | **0,497 s** |
| Error medio de las 46 cifras comunes con T90 real menor de 8 s | 0,353 s | 0,319 s | **0,308 s** |

**El denominador importa.** Se emitieron 73 cifras, 3 en controles y 70 en recuperaciones. En 21 de esas 70, repartidas entre 16 manos, correspondía avisar ≥8 s. En 47 de 70 el error numérico fue menor de medio segundo, pero solo 42 satisficieron también el requisito de lado. Si se restringe la evaluación a las 49 cifras emitidas con T90 real menor de ocho segundos, el error baja a 0,293 s y 42 de 49 aciertan. Esa selección excluye precisamente los 21 casos prolongados mal clasificados. El panel destaca el error de todas las cifras con T90 conocido.

En las 46 cifras comunes con T90 menor de 8 s, mejoraron 18, empeoraron 18 y 10 no cambiaron. Tras 10.000 remuestreos de manos completas dentro de cada serie, el intervalo percentil del 95 % para el cambio de error frente a 489T fue de −0,044 a +0,020 s. Incluye el cero. El intervalo para el aumento de aciertos útiles fue de +1 a +11 videos y el de falsos positivos de −3 a 0. Estos intervalos describen esta simulación y no representan certeza de mejora en otras cámaras o personas.

## Qué cambió con la duración

| T90 programado | Recuperaciones | Respuestas 489T → 496 | Útiles 489T → 496 | Lado equivocado con 496 |
|---|---:|---:|---:|---:|
| Menos de 6 s | 42 | 17 → 20 | 12 → 15 | 0 |
| 6 a menos de 8 s | 102 | 32 → 32 | 25 → 27 | 3 |
| 8 s o más | 144 | 33 → 33 | 12 → 12 | 21 |
| Solo en 7,5–8,5 s, incluido en las filas anteriores | 144 | 38 → 38 | 15 → 17 | 20 |

Los tres videos que se pudieron leer por primera vez corresponden a **dos manos** de 2,10 y 2,60 s. Dos correcciones sobre cifras previas dejaron el error por debajo de medio segundo en T90 de 7,77 y 7,90 s. En la banda central, el error de las 16 cifras comunes pasó de 0,264 a 0,234 s. La regla de acercarlas hacia 7,75 s sin añadir información de imagen produjo 0,215 s y 16 aciertos útiles frente a los 17 de 496. La ventaja de la imagen para fechar estos cruces merece otra prueba.

| Serie | Útiles 489T → 496 | Error en las cifras comunes cuando T90 <8 s | FP 489T → 496 |
|---|---:|---:|---:|
| Concentrada, 96 recuperaciones | 16 → 17 | 0,207 → 0,182 s | 1 → 1 |
| Amplia, 96 recuperaciones | 16 → 20 | 0,459 → 0,483 s | 2 → 2 |
| Confirmación, 96 recuperaciones | 17 → 17 | 0,234 → 0,189 s | 1 → 0 |

La réplica amplia empeoró en cifras comunes aunque mejoró al incorporar las tres lecturas nuevas. Con RGB conservado, 496 acertó en 36 de 96 recuperaciones, frente a 14 de 96 con compresión intermedia y 4 de 96 con compresión intensa. Con esta última el error de las cifras de menos de ocho segundos subió de 0,464 a 0,496 s. Las condiciones simuladas de los grupos se describen en [Banco496.md](Banco496.md).

## Qué aporta mirar después del cruce

En la toma RGB 31047029 el cruce óptico se situó a los 2,02 s. La primera ventana que lo corroboró terminó a los 3,02 s. Para interpolar ese instante se necesitó la muestra de los 3,50 s. La combinación de relojes fechó el T90 a los 2,22 s y el simulador lo había programado a los 2,10 s. Ese segundo de confirmación no se suma al tiempo estimado.

Por sí solo, el filtro óptico de ventanas corroboró 28 recuperaciones y ningún control. En 19 bastaron 0,5 s, en siete se necesitaron 1,0 s y en dos se necesitaron 1,5 s. Por separado, el detector espacial de persistencia propuso un cruce en 40 recuperaciones y dos controles. Los módulos pueden compartir errores.

Para aislar el efecto de esperar, la red estimó si el T90 **ya se había alcanzado al segundo ocho** usando sucesivamente más muestras. Aquí el cruce exactamente a 8 s se considera alcanzado. El error de Brier es el promedio de los errores de probabilidad al cuadrado. Valores menores indican mejor predicción.

| Videos considerados | Hasta 8 s | 8,5 s | 9 s | 9,5 s |
|---|---:|---:|---:|---:|
| 864, incluidos controles | 0,101 | 0,098 | 0,097 | 0,096 |
| 288 recuperaciones | 0,232 | 0,234 | 0,237 | 0,237 |
| 144 recuperaciones en la banda | 0,333 | 0,341 | 0,341 | 0,343 |

El resultado agregado mejora al incluir controles. En la banda, la capacidad de ordenar los casos por su probabilidad de cruce pasó de un área bajo la curva ROC de 0,502 a 0,486. El intervalo del cambio de Brier con 1,5 s adicionales fue de −0,002 a +0,023. El [análisis de actualización](Evolucion496.json) conservó la primera predicción y los cambios sucesivos. En la banda obtuvo 0,338 frente a 0,341 usando solo la última recalibrada. El intervalo de la diferencia incluyó el cero. No hay evidencia suficiente para automatizar una espera fija mayor.

## De dónde salen las mejoras y los fallos

- Al retirar el seguimiento de persistencia de 496 quedan 52 aciertos útiles y cuatro FP. Al retirar el ajuste temporal quedan 52 y tres. Al retirar las aperturas quedan 51 y tres. Al retirar las ventanas explícitas se mantienen 54 y tres, con error ligeramente menor en las cifras de menos de ocho segundos. Se conservaron los módulos de la versión sellada.
- Las redes nuevas aisladas tuvieron un error de 0,426 s en la banda frente a 0,314 s del reloj anterior. Fuera de ella pasaron de 0,896 a 0,799 s. Las cuatro distribuciones de entrenamiento difirieron al menos medio segundo en 51 de 288 recuperaciones. La combinación final evita depender siempre de un solo reloj.
- Los intervalos de duración cubrieron 241 de 288 archivos, pero solo 70 de 96 manos en todas sus codificaciones, con una amplitud media de 1,97 s. El objetivo agrupado del 80 % no se alcanzó. Hubo varias explicaciones compatibles en 411 de 864 tomas. Los conjuntos por clase cubrieron por completo 37 de 48 manos antes de ocho segundos, 46 de 48 prolongadas y 88 de 96 para controles.
- Entre 203 abstenciones en recuperaciones, 144 carecían de persistencia con lado determinado, 33 tenían contacto insuficiente, 20 mostraban contradicción regional y seis quedaron sin suficiente respaldo neuronal o del calibrador.
- La [revisión adicional 496R](Revision496.md) encontró dos aperturas útiles en el examen usado para diseñarla. Después añadió cero en la prueba separada de 64 manos. Queda descartada como sustituta.

### Los tres falsos positivos que persisten

En las 576 tomas de control, las tres emisiones indebidas fueron detenciones al 89 % en dos manos. Hubo cero respuestas en los 288 controles sin blanqueo y cero emisiones prematuras en recuperaciones. No aparecieron falsos positivos nuevos frente a 478R, 484R, 489T ni 490. En comparación con 478R y 489T se conservaron los mismos errores de lado. La comparación individual con 484R muestra dos errores de lado adicionales y la comparación con 490 muestra uno.

* **31046023, compresión intensa.** Las referencias de déficit terminal discreparon, con −4,9 % en el seguimiento regional y +4,2 % tras corregir la luz. Las versiones RGB y CRF 18 del control quedaron sin respuesta.
* **31047002, RGB y compresión intermedia.** Ambas referencias conservaban más del 10 % de déficit sin un cruce óptico local. Los relojes heredados emitieron igualmente. En la recuperación emparejada de 9,47 s también dieron una cifra inferior a ocho segundos.

La estimación del origen difirió del comienzo de retirada por cero o un cuadro. Las dos manos compartían guante, movimiento y un vecino que cambiaba de color. El registro no demuestra un cambio de dedo. No es posible atribuir el error al vecino con estas observaciones. El veto de persistencia retiró una cuarta emisión, de la mano 31048022 detenida al 89,5 %.

Dos alertas elaboradas tras inspeccionar las primeras series habrían detectado los tres FP, a costa de una lectura útil y un error de lado. Al repetirlas en el histórico 490 habrían retirado cuatro aciertos y ningún FP. No se activaron en la última serie y no se usan para decidir. [Revisión por caso](Casos496.json).

## Siguiente contraste

Priorizar los casos de 8 a 8,5 s que recibieron una cifra prematura. Separar la evidencia de que hubo recuperación de la evidencia de que ya se había producido a los ocho segundos. Para ello conviene fijar la misma mano y variar por separado la detención, el cambio del dedo vecino y la compresión, conservando el flujo directo de la cámara como comparación. Exigir una prueba nueva antes de convertir una contradicción óptica en veto. El grupo de confirmación de esta ronda ya fue analizado.

## Las cinco intervenciones

| Ciclo | Cambio | Comprobación |
|---|---|---|
| 492 | Fechar el primer cruce propuesto y revisar 0,5, 1 y 1,5 s más de imagen. | [Prueba de ventanas](Ventanas492.md). Se separan el instante reconstruido, el plazo de la primera ventana válida y el primer cuadro que permite comprobarla. |
| 493 | Separar la detección y el cronometraje en dos redes convolucionales temporales sin parámetros entrenables compartidos. | [Arquitectura](train494.py) y [pruebas de independencia](pruebas493.py). La detección juzga cuatro plazos y el reloj estima una distribución de 76 intervalos de 0,125 s. |
| 494 | Entrenar con cuatro distribuciones temporales y cuatro particiones por familia. | Se usaron 387 manos históricas para entrenamiento por pliegues y 85 para elegir pesos. Se compararon la mezcla original, una equilibrada, una con más recuperaciones rápidas y otra con más lentas. |
| 495 | Estimar por separado la confianza en el cruce y en la prolongación. | [Calibración](Calibracion495.json) en el histórico 490. Se ajustaron los modelos con 48 manos y se calcularon conjuntos por clase e intervalos con otras 64. Se conserva la peor discrepancia por mano entre codificaciones. |
| 496 | Seguir el mismo tejido, excluir regiones por turnos y contrastar el color con la referencia local. | [Persistencia](Persistencia496.md) y [regla final](Decision496.md). Para abrir una lectura se requiere seguimiento del contacto, cruce persistente y suficiente separación del límite. |

Se entrenaron 16 redes de dos ramas en cuatro NVIDIA L4 simultáneas de Google Cloud. Fueron 28.800 pasos y 4.608.000 presentaciones de ejemplos con repetición. El volumen de entrenamiento representa reutilización de las mismas escenas. La entrada de cada toma tiene 19 muestras de 372 variables. Incluye 25 posiciones del pulpejo y cuatro referencias de la falange, además de la evolución temporal. Las dos ramas comparten las señales de origen y sus errores pueden estar correlacionados.

El [registro de ejecución](nube/Nube.json) estima 0,275 USD para los trabajos de esta ronda, incluida la espera. El importe facturado y el saldo de créditos no se verificaron. El [registro de cierre](nube/Restauracion.json) confirma la retirada de dos trabajos, un depósito temporal y una cuenta de servicio. La preparación de los videos y la lectura comparativa se hicieron en el Mac. La nube recibió matrices sintéticas y código de entrenamiento.

## Qué puede distinguir el video

Las [pruebas de compresión](Banco496.md) encontraron cinco parejas con distinto desenlace y las mismas imágenes decodificadas. En cuatro coincidían también los archivos. En la quinta, de la mano 31048001, los fotogramas de la recuperación de 9,47 s y de la detención al 89 % coinciden pese a las diferencias entre los contenedores. Un lector determinista que solo use esos píxeles no puede aceptar una y rechazar la otra. Si se exigen cero falsos positivos, las colisiones por sí solas dejan un máximo de 283 recuperaciones distinguibles entre 288 y de 142 entre 144 en la banda. Esta restricción explica una parte pequeña de las abstenciones.

Se mide la recuperación óptica programada del tejido. La primera retirada del operador marca el tiempo cero. El contraste visible puede estar afectado por sombras, la compresión del video, el movimiento y el cambio de color de otro dedo. Las señales locales se calculan a intervalos de 0,5 s y las entradas temporales a intervalos de 0,25 s. Los valores interpolados no implican precisión metrológica de centésimas. La lectura final revisa la secuencia hasta 9,9 s después de la retirada estimada. Los pasos de registro y selección pueden usar la secuencia disponible completa.

## Verificaciones

Se superaron 81 pruebas automatizadas. En [43 videos seleccionados para la relectura individual](Paridad496.json) coincidieron las decisiones, el lado y la justificación del lector con la ejecución en lotes. La máxima diferencia de tiempo fue inferior a 0,000001 s entre ambas rutas. Esa concordancia mide reproducibilidad computacional. El panel se comprobó en 216 combinaciones de filtros y anchos de pantalla. La descarga se verificó en un directorio aislado mediante 18 pruebas portátiles y la comparación de las salidas recalculadas.

## Alcance

Estas pruebas corresponden a nuevas manos sintéticas de la misma familia de simulación. Incluyen guantes, varios dedos, iluminación, contraste y codificación variables. No incluyen los reflejos especulares intensos ni acreditan transferencia a la cámara del iPhone. Ni el T90 programado ni la categoría ≥8 s establecen un umbral clínico de riesgo. No se ha hecho una comparación nueva con observadores humanos, no se utilizó la reserva 2.1.5 y no se cambió la app ni se desplegó un modelo.
