# Capilar 236 · ¿Cuándo conviene confiar en el halo o en la falange?

La referencia puede recoger parte del cambio de color que buscamos medir. El objetivo aquí es averiguar si aprender dos pesos que cambian durante la toma ayuda a conservar la señal del pulpejo. Una segunda pregunta es cuánto protege la continuidad espacial al cambiar el ángulo o pasar un brillo.

Se trabaja con perfiles de desarrollo sintéticos. Esta prueba evalúa las predicciones de las redes antes de aplicar el criterio que decide si se informa una cifra. La evaluación de videos y los falsos positivos del lector completo se documentan por separado.

## Diseño factorial con dos inicializaciones por familia

| Familia | Referencia | Tratamiento de las 13 zonas | Redes |
|---|---|---|---|
| 0 · Control | Entradas originales y contraste respecto al promedio | Original | 0 y 1 |
| 1 · Luz | Contrastes relativos y pesos aprendidos | Original | 2 y 3 |
| 2 · Tejido | Como el control | Corrección según vecinos y brillo | 4 y 5 |
| 3 · Ambas | Como luz | Como tejido | 6 y 7 |

Cada factor incluye aumentos de entrenamiento. Los cuatro brazos comparan las intervenciones completas. Las dos semillas de pesos y de muestreo se repiten por familia, con un generador adicional para las perturbaciones. Cada ejemplo de cruce y su control emparejado comparten los parámetros de la perturbación. La amplitud física del cambio puede diferir entre las dos secuencias porque se calcula a partir de la propia señal.

**Luz.** Una red compartida compara cada referencia con el centro, la corona externa y la media de las referencias. Incluye cuatro indicadores auxiliares de cada testigo. Un segundo módulo combina la ventana actual, la media de cinco ventanas y la media del video para obtener los dos pesos normalizados. Cada testigo aporta entre el 8 y el 92 %. Se restan la referencia ponderada y, en otra rama, el promedio de la periferia. Un desplazamiento RGB aditivo idéntico en todas las zonas y testigos desaparece por construcción. Esa propiedad se limita al dominio de cuatro veces el logaritmo del cambio de intensidad.

Durante el entrenamiento se inyecta una fracción de la cromaticidad central en un testigo, de forma fija o progresiva, además de deriva de color con un gradiente espacial. Solo cuando se inyecta fuga, una pérdida auxiliar ponderada por su intensidad orienta los pesos hacia el testigo menos contaminado. La red recibe el perfil y desconoce la máscara de fuga al inferir. La identificación falla potencialmente si ambas referencias cambian junto con el pulpejo.

**Tejido.** El centro y dos coronas de cuatro y ocho zonas se conectan por distancia. La calidad y la discordancia deciden cuánto mezclar cada señal con la de sus vecinos. Un exceso positivo local de intensidad aumenta esa mezcla. Se conserva al menos el 5 % de la señal propia. Los aumentos incluyen mezcla angular entre zonas adyacentes, una mancha luminosa que se suma en intensidad lineal relativa y oclusión parcial. El aumento de brillo durante el entrenamiento omite la saturación. En la prueba de estrés se aplica un reposo virtual y recorte de intensidad.

Este modelo opera sobre zonas previamente registradas. La mezcla angular aproxima un giro y mantiene los ejes de los gradientes. Un cambio biológico localizado también puede verse atenuado. La prueba evalúa sensibilidad a cambios de perfiles y deja pendiente la fidelidad del registro y la cámara frente a grabaciones reales.

**Tiempo.** Las 38 ventanas alimentan una red recurrente bidireccional. El vector de 156 salidas por familia conserva el orden de 229. Contiene 38 probabilidades temporales, la probabilidad de ausencia de cruce, dos de suficiencia temporal, una de detención y 114 cuantiles del déficit óptico. La tarea de detención mantiene la pérdida binaria auxiliar con peso 0,35. Las predicciones y la ponderación por ventana son retrospectivas porque usan información posterior en la misma toma.

## Datos y comprobaciones

Se cotejó [el manifiesto](matrices.json) congelado de la serie con 6.285 secuencias de entrenamiento y 1.915 de selección. Cada una contiene 38 ventanas de 92 entradas y 44 etiquetas por toma. El criterio de selección del punto de entrenamiento evalúa la distribución temporal y el cruce. Los videos reales, las campañas de examen y la reserva 2.1.5 quedaron fuera de la nube.

1. [pruebas236.py](pruebas236.py) verifica once propiedades sin pesos ni credenciales, incluidas la permutación de testigos, la fuga unilateral, el aprendizaje por gradiente y la invariancia ante cambios ópticos comunes.
2. [comprobar.py](comprobar.py) recalcula en CPU la pérdida de las ocho redes exportadas y verifica los controles del lote y el orden temporal.
3. [estres.py](estres.py) repite 16 condiciones de [229](../../Ciclos228/nube/Estres.json). Añade un gradiente espectral y dos casos de fuga que intercambian testigo a mitad de la toma. En ocho condiciones sustituye los pesos aprendidos por 50 % y 50 % al inferir con las mismas redes. Sirve para separar el efecto inmediato de la ponderación. Reentrenar con pesos fijos podría dar otro resultado.
4. [auditar.py](auditar.py) comprueba las huellas de código, banco y pesos, las métricas, los tiempos y la estimación económica contra los archivos de resultados.

Desde esta carpeta, ejecutar `python -B pruebas236.py` con PyTorch y NumPy. La verificación de los resultados archivados con `python -B auditar.py` requiere solo Python y las aserciones activas. Para recalcular la selección se necesita el banco sintético histórico identificado por su huella en matrices.json. Tanto comprobar.py como estres.py aceptan `--banco` seguido de su ruta. El entrenamiento usa [entrenar236.py](entrenar236.py) con [Dockerfile](Dockerfile) en dos grupos de dos tareas.

## Resultados de selección

Se reutilizan los 862 cruces y 1.053 controles que sirvieron para seleccionar los pesos. Los 589 casos de detención pertenecen a los controles. Las dos inicializaciones de cada familia se promedian antes de calcular el T90 condicional. Esta media temporal supone que hay cruce incluso cuando la red le asigna poca probabilidad. Los controles con probabilidad de cruce superior al 90 % indican riesgo de error. Este umbral diagnóstico es distinto del 90 % de recuperación del color del tejido.

| Familia | Error absoluto medio (s) | Error <0,5 s de 862 | Aciertos en 6 a <8 s de 478 | Brier de cruce | Pares ordenados de 480 | Controles con P >90 % de 1.053 |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 0,692 | 454 | 294 | 0,1166 | 455 | 16 |
| 1 | 0,759 | 446 | 299 | 0,1341 | 454 | 4 |
| 2 | 0,713 | 465 | 319 | 0,1247 | 454 | 15 |
| 3 | 0,752 | 453 | 302 | 0,1345 | 452 | 6 |

El par queda ordenado si la probabilidad de cruce del evento supera la del control por más de 10⁻⁶. Las celdas siguientes indican **aciertos con error <0,5 s / controles con probabilidad de cruce >90 %**. Son ensayos repetidos sobre las mismas tomas.

| Perturbación | Control | Luz | Tejido | Ambas | Ambas en 229 |
|---|---:|---:|---:|---:|---:|
| Original | 454 / 16 | 446 / 4 | 465 / 15 | 453 / 6 | 425 / 6 |
| Cuantización | 462 / 20 | 428 / 1 | 453 / 16 | 423 / 15 | 400 / 7 |
| Ventana repetida | 454 / 17 | 443 / 3 | 469 / 15 | 456 / 6 | 429 / 6 |
| Ambas alteraciones | 463 / 21 | 422 / 1 | 454 / 14 | 420 / 13 | 396 / 8 |
| Fuga al halo | 423 / 12 | 446 / 6 | 441 / 9 | 450 / 8 | 418 / 5 |
| Fuga a la falange | 442 / 21 | 429 / 6 | 444 / 14 | 440 / 5 | 409 / 24 |
| Fuga a ambos | 414 / 21 | 423 / 14 | 409 / 14 | 430 / 20 | 391 / 14 |
| Fuga al halo y luego a la falange | 441 / 32 | 429 / 19 | 432 / 29 | 373 / 32 | — |
| Fuga a la falange y luego al halo | 405 / 9 | 425 / 3 | 423 / 4 | 426 / 2 | — |
| Mitad del contraste | 433 / 28 | 423 / 6 | 416 / 8 | 437 / 11 | 400 / 7 |
| Ruido | 453 / 18 | 444 / 3 | 462 / 18 | 444 / 8 | 427 / 5 |
| Mitad del contraste y ruido | 434 / 29 | 422 / 9 | 400 / 8 | 432 / 10 | 401 / 9 |
| Deriva global | 264 / 143 | 446 / 4 | 256 / 115 | 453 / 6 | 425 / 6 |
| Gradiente de color | 457 / 23 | 425 / 11 | 462 / 21 | 399 / 21 | — |
| Destello | 333 / 63 | 364 / 35 | 379 / 32 | 384 / 18 | 366 / 15 |
| Giro | 450 / 13 | 442 / 3 | 470 / 13 | 436 / 6 | 428 / 3 |
| Destello y giro | 321 / 48 | 362 / 23 | 365 / 30 | 378 / 14 | 352 / 9 |
| Oclusión marcada | 230 / 184 | 184 / 239 | 364 / 45 | 276 / 86 | 282 / 104 |
| Oclusión sin aviso | 231 / 179 | 191 / 226 | 306 / 59 | 229 / 134 | 234 / 144 |

## ¿Cambia la referencia elegida?

En cada perfil se compara la misma ventana con fuga hacia un testigo y con fuga hacia el otro. El cambio esperado es dar más peso al halo cuando la falange recibe la fuga que cuando el halo la recibe. La columna de dirección favorable cuenta los cambios superiores a 10⁻⁵. El porcentaje agrupa ventanas que pueden depender entre sí. No estima la probabilidad clínica de identificar una referencia limpia.

| Familia | Prueba | Cambio medio del peso del halo (puntos porcentuales) | Dirección favorable | Dirección opuesta |
|---|---|---:|---:|---:|
| 1 | Testigo constante | 40,41 | 98,26 % | 1,74 % |
| 1 | Antes del intercambio | 23,15 | 91,92 % | 8,08 % |
| 1 | Después del intercambio | 4,64 | 57,95 % | 42,04 % |
| 3 | Testigo constante | 38,57 | 98,18 % | 1,82 % |
| 3 | Antes del intercambio | 21,71 | 91,48 % | 8,51 % |
| 3 | Después del intercambio | 4,61 | 57,19 % | 42,80 % |

La tabla siguiente fuerza la media uniforme en esas mismas redes, sin modificar los demás parámetros. Cada celda vuelve a indicar aciertos y controles con alta probabilidad de cruce.

| Perturbación | Luz aprendida | Luz fija | Ambas aprendida | Ambas fija |
|---|---:|---:|---:|---:|
| Original | 446 / 4 | 440 / 4 | 453 / 6 | 459 / 5 |
| Fuga al halo | 446 / 6 | 433 / 4 | 450 / 8 | 449 / 6 |
| Fuga a la falange | 429 / 6 | 449 / 9 | 440 / 5 | 446 / 16 |
| Fuga a ambos | 423 / 14 | 413 / 14 | 430 / 20 | 426 / 13 |
| Fuga al halo y luego a la falange | 429 / 19 | 428 / 10 | 373 / 32 | 434 / 16 |
| Fuga a la falange y luego al halo | 425 / 3 | 436 / 4 | 426 / 2 | 440 / 3 |
| Gradiente de color | 425 / 11 | 426 / 12 | 399 / 21 | 408 / 21 |
| Destello y giro | 362 / 23 | 360 / 25 | 378 / 14 | 380 / 13 |

## Ejecución y alcance

Cuatro tareas de Google Cloud Run con una NVIDIA L4 cada una entrenaron ocho redes en dos regiones. El máximo de 4 entrenamientos simultáneos duró 91,7 segundos. Se completaron 25.600 pasos y 2.457.600 presentaciones con repetición. La mayor diferencia absoluta de la pérdida seleccionada al recalcularla en CPU fue 1.7e-05.

La estimación de ejecución y compilación fue de USD 0,2435 y aumenta a USD 0,4201 al incluir la espera desde la solicitud. La estimación acumulada de la serie desde el ciclo 77 asciende a USD 26,2841 sobre el presupuesto de USD 100. Se usan las tarifas de trabajo de la serie. El importe final de facturación puede variar. Se verificó la retirada de los dos trabajos, dos depósitos de almacenamiento, dos cuentas de servicio temporales y el repositorio de imagen, y la restauración de servicios y permisos.

## ¿Qué aporta el historial de la referencia?

[La prueba adicional](memoria236.py) nació después de observar la caída de respuesta al intercambiar el testigo contaminado. Es exploratoria. Compara los mismos pesos y las mismas señales reemplazando exclusivamente el resumen de toda la toma en el módulo de referencias. En la familia 3, la dirección favorable después del intercambio sube del 57,19 % al 95,15 % al calcular ese resumen por mitades. Esta intervención conoce el instante artificial del cambio. La alternativa que sustituye el resumen completo por la media móvil de cinco ventanas llega al 94,17 %. [Memoria.json](Memoria.json) conserva los datos de ambas familias y la amplitud de la perturbación.

¿Mejorar esa respuesta intermedia protege el T90? Esta tabla compara la familia 3 antes y después de imponer el resumen de cinco ventanas, sin reentrenar. Las parejas de cifras vuelven a mostrar aciertos y controles con alta probabilidad. Las últimas dos columnas identifican los controles que cambian de lado al modificar la memoria.

| Alteración | Toma completa | Cinco ventanas | Nuevos controles altos | Controles altos retirados |
|---|---:|---:|---:|---:|
| Original | 453 / 6 | 452 / 6 | 0 | 0 |
| Fuga al halo | 450 / 8 | 456 / 17 | 9 | 0 |
| Fuga a la falange | 440 / 5 | 440 / 9 | 4 | 0 |
| Del halo a la falange | 373 / 32 | 369 / 38 | 7 | 1 |
| De la falange al halo | 426 / 2 | 378 / 4 | 2 | 0 |

La red ajusta sus pesos en la dirección esperada con mayor frecuencia, pero empeora el resultado temporal en ambos intercambios. Puede importar la continuidad de la señal al cambiar de referencia. También es posible que el lector haya aprendido a compensar el patrón de la red original. El experimento deja abiertas ambas explicaciones.

## Decisión

La familia 2 gana 25 aciertos en los 478 rellenos de 6 a <8 segundos respecto al control, aunque el error absoluto medio global sube de 0,692 a 0,713 s. Los controles con probabilidad de cruce alta bajan de 16 a 15 y cambian de identidad. Hay siete nuevos y ocho retirados. El mismo fenómeno ocurre en la oclusión marcada, donde aparecen seis y salen 145.

En la familia 3 la fuga constante hacia la falange muestra una mejora respecto al 229. El intercambio de testigo a mitad de la toma expone una debilidad que el ensayo de fuga constante ocultaba. Los resultados justifican comparar entrenamientos con cambios de referencia, continuidad del color corregido y controles emparejados antes de considerar el reemplazo de un lector. Conservamos la configuración entrenada como candidata de investigación. Estas pruebas internas por sí solas no acreditan un aumento de cobertura ni la ausencia de falsos positivos nuevos.
