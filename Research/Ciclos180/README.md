# Capilar 180–184 · ¿Cuándo confiar en el reloj?

[Laboratorio interactivo](Panel.html) · [Protocolo previo](Protocolo.md) · [Resultados](Resultado.json) · [Cómo reproducir](Reproducir.md)

**Decisión. Conservar el 178 como referencia de investigación y mantener intacta la aplicación.** El 184 dio nueve cifras adicionales y siete aciertos netos más. Falló dos requisitos del examen 185. Bajó la proporción de cifras precisas y perdió un acierto en el reto lento. La cobertura alcanzó el 19,44 %, por debajo de la meta del 30 %. Son simulaciones sin validación clínica.

## Comparación en las mismas 240 manos

Los [1.920 videos nuevos](banco/README.md) incluyen 864 recuperaciones y 1.056 controles. Se obtuvieron 1.904 perfiles. Las 16 pérdidas de seguimiento permanecen en el denominador, seis en recuperaciones y diez en controles. Las distintas condiciones de una misma mano están relacionadas.

| Lector | Cifras válidas | Cobertura | Aciertos | Precisión | Error absoluto medio | Error ≥1 s | Falsos | Manos con cifra |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 136 | 185 | 21,41 % | 157 | 84,86 % | 0,2999 s | 6 | 1 | 77 |
| 178 | 159 | 18,40 % | 142 | 89,31 % | 0,2414 s | 6 | 0 | 69 |
| Mediana | 159 | 18,40 % | 142 | 89,31 % | 0,2641 s | 5 | 0 | 69 |
| 180 | 159 | 18,40 % | 142 | 89,31 % | 0,2444 s | 5 | 0 | 69 |
| 181 | 159 | 18,40 % | 142 | 89,31 % | 0,2451 s | 5 | 0 | 69 |
| 182 | 168 | 19,44 % | 150 | 89,29 % | 0,2435 s | 5 | 0 | 72 |
| 184 | 168 | 19,44 % | 149 | 88,69 % | 0,2403 s | 5 | 0 | 72 |

El T90 es el tiempo desde el inicio de la retirada del operador hasta el 90 % de recuperación del color simulado en el pulpejo. Para comparar fechas se conserva el tiempo sin truncar. La presentación agrupa los valores ≥8 s. Los lectores 178 y 184 disponen del registro retrospectivo y anuncian a 9,9 s de la retirada estimada. No se ha demostrado que puedan hacerlo en vivo.

Una cifra es válida si existe cruce y el anuncio sucede después o al llegar al cruce real. Un falso es una emisión en un control o antes de que haya ocurrido el cruce. Una fecha estimada adelantada dentro de un anuncio posterior se penaliza por su error. En el 184 hubo nueve fechas adelantadas al menos medio segundo, frente a ocho del 178. **Cero falsos observados deja abierta la posibilidad de que ocurran en otras muestras.**

La cobertura mide cifras válidas entre las 864 recuperaciones. La precisión mide errores estrictamente menores de 0,50 s entre esas cifras. Si contamos todos los videos con recuperación, incluidos los que quedaron sin cifra, los aciertos subieron del 16,44 % al 17,25 %. De las 159 tomas comunes se acertaron 142 con el 178 y 141 con el 184. Los nueve rescates de siete manos dieron ocho aciertos y ningún error de un segundo o más. Todos proceden de la corroboración óptica del 182. La vía adicional de admisión entrenada con las redes aportó cero. No se perdió ninguna admisión.

### ¿Es estable la diferencia?

En 30.000 remuestreos bayesianos con pesos compartidos por mano dentro de cada banco, la diferencia de cobertura tuvo un intervalo central del 95 % de +0,41 a +1,95 puntos porcentuales. El de precisión fue de −2,72 a +0,63 puntos y el de error medio de −0,0142 a +0,0109 s. Solo el 23,4 % de los remuestreos favoreció al 184 en precisión. Estos intervalos son condicionales a esta mezcla de escenarios y al simulador. [Comparador](comparar185.py) · [Lecturas](Lecturas.json).

## Qué pasó en cada ciclo

1. **180.** Se entrenó un [combinador de fechas](reloj180.py) que pondera el 178, la mediana de la mezcla y la ventana de un segundo de mayor masa. El desacuerdo contrae el ajuste hacia el 178 y el cambio máximo es 0,38 s. Se conservaron las admisiones. El error medio aumentó 0,003 s.
2. **181.** La [máscara óptica](mascara181.py) pondera los 127 puntos antes de resumirlos en 13 regiones. Se incorporó el reloj recalculado con esa señal. El recuento de aciertos permaneció igual. Es una segunda lectura del mismo tejido, con errores potencialmente compartidos.
3. **182.** De [572 rechazos ópticos históricos](diagnostico/README.md), 555 también carecían de corroboración. Se exigió concordancia temporal entre el modelo, el ajuste físico y la señal reponderada para reconsiderar una toma. Esta intervención aportó el mayor incremento de aciertos. La sugerencia de [Gemini Neon](Neon.md) de separar admisión y estimación permitió identificarlo.
4. **183.** Se entrenaron [ocho redes en Google Cloud](nube/README.md), dos inicializaciones por cada combinación de detalle y muestreo. Los 5.709 perfiles sintéticos de entrenamiento proceden de 125, 131 y 137. Se seleccionaron los pesos con 1.915 perfiles de 143. El muestreo activo priorizó perturbaciones inciertas de datos ya etiquetados. Las cuatro tareas L4 sumaron 21.600 pasos. Se verificaron las pérdidas en CPU y la retirada de recursos. Estimación conservadora de cómputo de 0,31 USD y acumulado estimado de 22,87 USD sobre 100 USD, pendiente de facturación efectiva.
5. **184.** Se agregaron los relojes neuronales y se evaluaron por separado el cruce, la exactitud y el riesgo de errores grandes. Se rotó la campaña excluida en 149, 155, 161 y 167 para el [desarrollo](Desarrollo.json). Al introducir las redes, el error medio entre las mismas 168 cifras bajó 0,0032 s frente al 182, pero se perdió un acierto. No se eligió una nueva regla mirando el examen.

En los [1.904 perfiles](Brazos.json), el error de la distribución temporal (RPS, menor es mejor) fue 0,05985 con 66 variables y selección uniforme, 0,06150 con 192 y selección uniforme, 0,06295 con 66 y selección activa y 0,06466 con 192 y selección activa. Las redes densas respondieron a invertir el detalle, pero una rotación de los sectores periféricos apenas cambió la salida. La agregación de la periferia pierde orientación angular. El experimento deja abierta la utilidad de preservar la posición de cada zona.

## Dónde falla la medición lenta

| Grupo | Recuperaciones | 178, aciertos / cifras | 184, aciertos / cifras |
|---|---:|---:|---:|
| Principal | 384 | 82 / 93 | 90 / 102 |
| Deriva de color | 96 | 9 / 9 | 9 / 9 |
| Reto lento, contraste base | 192 | 0 / 0 | 0 / 0 |
| Reto lento, contraste aumentado | 192 | 51 / 57 | 50 / 57 |

En el reto lento, una toma con T90 de 6,987 s pasó de 7,464 a 7,498 s. Un movimiento de 34 ms cambió el error de 0,477 a 0,511 s. También hubo dos cambios opuestos cerca de medio segundo en el grupo principal. El único error que salió de la categoría ≥1 s pasó de 1,014 a 0,965 s. Esto justifica informar el error continuo junto al corte. [Cambios individuales y duraciones](Exploracion.json).

Al agrupar **todos** los bancos por tiempo verdadero, entre 6 y menos de 8 s hubo 480 recuperaciones. Los aciertos pasaron de 56/64 cifras a 57/67. Esta agrupación descriptiva incorpora otras 96 recuperaciones y no sustituye la prueba prevista en el reto de 384.

### Mismo tejido y misma recuperación con otro contraste

En [48 manos adicionales](contraste/README.md) se conservaron las curvas y la cámara. Cada mano tuvo una recuperación y una detención en dos condiciones. El contraste tisular se multiplicó por 3,25 dentro del simulador. Se ignoró cualquier equivalencia con la exposición del iPhone, que queda por medir.

| Condición | 178 | 184 | Controles con falso del 184 |
|---|---:|---:|---:|
| Base | 1/48 | 2/48 | 0/48 |
| Aumentado | 14/48 | 15/48 | 0/48 |

Todas las cifras emitidas en este ensayo acertaron. Trece manos pasaron de abstención a acierto al aumentar el contraste con el 184 y dos se midieron en ambas condiciones. Una pareja de recuperación y detención generó archivos idénticos a contraste base. Se conservaron ambas filas. [Pares](Pares.json) · [Comparación](Contraste.json).

### La pista para el próximo ciclo

En el [análisis exploratorio posterior](explorar185.py), el promedio de las ocho redes asignó una puntuación de cruce mayor a la recuperación que a su detención asociada en 176 de 192 parejas lentas de contraste base. Frente a controles de cualquier mano del mismo grupo, el área bajo la curva ROC fue 0,848. Con contraste aumentado se ordenaron bien 189 de 192 parejas y el área fue 0,976. En las 48 manos adicionales, se ordenaron bien 41 de 48 parejas base y 45 de 47 evaluables con contraste aumentado. El orden relativo aporta información incluso cuando la fecha sigue siendo incierta.

Al mirar una toma aislada de contraste base del reto, **51 recuperaciones y 4 detenciones** superaron 0,90 en la salida neuronal. La confianza de la red en un cruce es distinta del porcentaje de color que ha recuperado el tejido. Usarla por sí sola para declarar un cruce habría introducido falsos. Tampoco resuelve cuándo ocurrió.

Propongo estudiar dos cambios por separado en otras manos, manteniendo el lector 178 y la vía óptica del 182 como comparadores.

* Entrenar para distinguir una recuperación de su detención emparejada. Durante el uso, generar una hipótesis de detención a partir de las primeras ventanas de la propia toma y comparar ambas predicciones con cuadros posteriores reservados. Medir por separado detección, fecha y falsos en controles con deriva o brillo. La prueba en una única toma debe prescindir del control simulado.
* Extraer ventanas móviles cada 125 ms y conservar la orientación de los sectores. A la hora del T90, 13 y 127 posiciones distinguían las mismas 311 de 384 parejas. En otras 46 ya difería algún píxel y faltaba cerrar la siguiente ventana. El [análisis de horarios](banco/README.md) estima 336 oportunidades de observar diferencias frente a 313 con el paso actual de 250 ms. Es una posibilidad de observación, sin garantía de acierto.

## Auditoría

El [sello inicial](SelloInicial.json) se fijó antes de la evaluación. Tras guardar las lecturas, el comparador falló al resumir el grupo vacío de casos perdidos. Se corrigió una línea para devolver recuentos cero y tasas indefinidas en grupos vacíos. El [sello actualizado](Sello.json) cambia solo la huella de comparar185.py. La comparación se calculó con las lecturas ya guardadas. Se [releyeron 39 MP4](Relectura.json) con el lector individual, incluidos los nueve rescates. Coincidieron todas las decisiones de los cinco lectores probados, con diferencia máxima de tiempo inferior a 0,000001 s.

No se usó la reserva 2.1.5 ni se entrenó con material clínico. La separación por mano reduce la repetición entre muestras, pero se comparte el generador. Faltan mediciones físicas del contraste del pulpejo, pruebas entre cámaras y una referencia independiente en video real.
