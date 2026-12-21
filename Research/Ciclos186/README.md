# Capilar 186–190 · Más cifras y más errores de fecha

[Explorar el laboratorio](Panel.html) · [Tabla por video](Tomas.csv) · [Método](Metodo.md) · [Reproducir](Reproducir.md)

**Se conserva el 178 como referencia y el 182 como comparador de cobertura.** El 190 logró 16 aciertos adicionales sobre 864 recuperaciones, sin falsos observados. La precisión entre cifras bajó 3,08 puntos porcentuales y los errores de al menos un segundo aumentaron de uno a dos. No cumple el [protocolo previo](Protocolo.md). La aplicación para iPhone y Mac permanece sin cambios. Investigación con videos sintéticos, sin validación clínica.

## Qué se ganó y qué se perdió

La comparación se hizo en las mismas [240 manos y 1.920 películas nuevas](banco/README.md). Se verificó que no se repitieran las 69.860 huellas históricas disponibles. Las 16 pérdidas de seguimiento, seis en recuperaciones y diez en controles, permanecen en los denominadores. Se obtuvieron 1.904 perfiles. Excluir las tres manos del piloto de geometría deja iguales los recuentos de cifras, aciertos y falsos de 178 y 190.

| Lector | Cifras / 864 | Cobertura | Aciertos | Precisión | Error absoluto medio | Error ≥1 s | Falsos / 1.056 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 178 | 143 | 16,55 % | 137 | 95,80 % | 0,190 s | 1 | 0 |
| 182 | 156 | 18,06 % | 149 | 95,51 % | 0,188 s | 0 | 0 |
| 184 | 158 | 18,29 % | 149 | 94,30 % | 0,185 s | 1 | 0 |
| 190 | 165 | 19,10 % | 153 | 92,73 % | 0,199 s | 2 | 0 |

El objetivo es contar desde que comienza la retirada del dedo que comprime hasta el 90 % de recuperación del color del pulpejo observado. La pantalla agrupa valores ≥8 s. La evaluación usa fechas internas sin redondear. Un acierto exige error absoluto inferior a 0,50 s. La precisión corresponde a los aciertos entre cifras válidas. La cobertura corresponde a las cifras válidas entre todas las recuperaciones. Una emisión en un control o antes del cruce físico se considera un falso. Una cifra anunciada después del cruce puede tener la fecha equivocada.

**699 recuperaciones quedaron sin cifra en el 190.** Sobre el total de 864, el porcentaje medido con error inferior a medio segundo pasó del 15,86 % al 17,71 %. Las manos con alguna medición pasaron de 74 a 81. La cobertura sigue lejos de la meta del 30 %.

En las 143 mediciones que ya daba el 178, el 190 redujo el error medio de 0,190 a 0,181 s pero perdió un acierto. En las 13 incorporaciones de la vía óptica acertó 11. De las nueve incorporaciones propias acertó seis. El aumento de cobertura incorporó casos más difíciles y el cambio de reloj también influyó. La [relectura directa de 51 MP4](Relectura.json), incluidos los 22 adicionales frente al 178, reprodujo todas las decisiones. La diferencia máxima en la fecha fue inferior a una millonésima de segundo.

Con 30.000 remuestreos bayesianos por mano y estrato, el intervalo central del 95 % para la diferencia de cobertura frente al 178 fue de +1,46 a +3,97 puntos. Para la precisión fue de −7,84 a −0,21 puntos y para la diferencia de error medio de −0,009 a +0,039 s. Solo el 1,26 % de los remuestreos favoreció al 190 en precisión. Esto cuantifica la variación en este simulador. No permite afirmar que el riesgo de falsos sea cero en pacientes. [Resultados completos](Resultado.json) · [Lecturas](Lecturas.json).

## ¿Se equivocó al empezar o al terminar?

El [análisis posterior](Diagnostico.json) identificó 12 errores de al menos medio segundo. Dos dieron fechas demasiado tempranas en una misma mano y diez demasiado tardías en seis manos. En ninguno de estos 12 casos el error de inicio alcanzó 0,25 s. Incluso corrigiendo el origen con el instante verdadero y dejando fija la fecha final, **11 de los 12 errores persistirían**. El final merece prioridad en la siguiente ronda. Esta descomposición depende de las etiquetas del simulador.

| Duración de referencia en todo el banco | Recuperaciones | 178, aciertos / cifras | 190, aciertos / cifras |
|---|---:|---:|---:|
| Menos de 3 s | 136 | 55 / 55 | 60 / 60 |
| 3 a menos de 6 s | 152 | 28 / 33 | 30 / 37 |
| 6 a menos de 8 s | 480 | 53 / 54 | 62 / 67 |
| Desde 8 s | 96 | 1 / 1 | 1 / 1 |

### Reto lento de contraste e iluminación

Este subconjunto específico contiene 384 de las 480 recuperaciones de 6 a menos de 8 s. El 178 acertó 47 de 48 cifras y el 182 acertó 52 de 52. El 190 acertó 56 de 61. A contraste base solo emitió 5 de 192, todas correctas. Con señal tisular amplificada por el simulador, acertó 51 de 56 en otras 192 recuperaciones. La equivalencia del contraste con el de un teléfono real sigue sin determinarse.

El 190 también pasó el [control histórico de regresión](Regresion.json) en 48 manos del ensayo 185. Acertó dos de 48 recuperaciones con contraste base y quince de 48 con contraste aumentado, sin falsos en 96 controles. Estas películas se habían explorado previamente y se informan por separado.

**Los cinco errores del reto lento fueron retrasos en tres manos con T90 de 6,047 a 6,171 s.** En el primer cuarto de segundo del reto, el 190 acertó 8 de 13 cifras. En el resto acertó 48 de 48. Este agrupamiento se detectó después de la prueba. No se usó para ajustar el reloj.

En las [estimaciones sin filtro](Bordes.json), la mediana condicional de las ocho redes se atrasó en promedio 0,479 s cuando la verdad estaba entre 6 y 6,25 s y se adelantó 0,272 s entre 7,75 y 8 s. Las cuatro campañas de desarrollo presentaron el mismo sentido de sesgo en ambos extremos. Dos de los tres retos usados para entrenar concentran sus recuperaciones entre 6 y 8 s. Una hipótesis es que el modelo aproxima los tiempos inciertos al centro del rango aprendido. El patrón también puede proceder de señales débiles o de la forma de las curvas. Falta separar estas explicaciones.

## Qué aportaron los experimentos

* **186, pérdida por parejas.** La ordenación mejoró de 367 a 373 entre 382 parejas lentas alineadas. Los controles del reto con puntuación bruta superior al 90 % subieron de uno a siete. La capacidad de ordenar dos tomas deja pendiente la calibración para una sola.
* **187, pronóstico a un segundo.** En los 382 controles lentos, el error de contraste de color bajó de 0,1885 a 0,1442 frente a mantener el color fijo, con mejora en 317. En el banco de selección mejoraron ambos desenlaces. La red puede anticipar cambios compartidos como la deriva.
* **188, ventanas intermedias.** El anclaje corregido eliminó 30 anticipaciones de registro en desarrollo. Al combinar las dos fases el RPS del reto subió de 0,04589 a 0,04673. Menos es mejor. El muestreo más frecuente no justificó modificar la regla de emisión. Persisten anticipaciones por iluminación en el seguimiento retrospectivo.
* **189, orientación.** Con los gradientes y la geometría el RPS subió de 0,04589 a 0,05071. La comparación por mano también fue desfavorable. El conjunto de las ocho redes obtuvo 0,04498. [Comparación de brazos](Brazos.json).
* **190, integración.** La vía adicional combina evidencia física, redes y estimación de riesgo. La caída de precisión y los dos errores grandes bloquean su promoción. El examen se ejecutó después del [cierre](Sello.json) y se conserva íntegro.

Los ocho modelos completaron 24.000 pasos en cuatro tareas NVIDIA L4. La [auditoría de Google Cloud](nube/README.md) verificó la eliminación de los recursos temporales y la restauración de servicios y permisos. El cómputo estimado, incluyendo espera, fue de 0,31 USD en esta ronda y 23,18 USD acumulados sobre un límite de 100 USD. La factura efectiva puede diferir. No se usó la reserva 2.1.5.

## Decisión para el siguiente experimento

Probaría en paralelo un entrenamiento con duraciones continuas de 4 a 9 s y otro con la distribución histórica. Mantendría fijas las cámaras, las condiciones de luz y la arquitectura. Separaría familias completas de recuperación para el examen. La predicción es que ampliar las duraciones debe reducir a la vez el retraso cerca de 6 s y el adelanto cerca de 8 s en manos nuevas. Si los signos se mantienen, investigaría la visibilidad de la última parte del cambio y la pérdida de color por compresión. La comprobación física con un iPhone y una referencia temporal independiente sigue siendo indispensable.
