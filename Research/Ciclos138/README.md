# Capilar 138–142 · Confirmar antes de medir

[Abrir laboratorio con 34 videos](Panel.html) · [Resultados por duración y cámara](Tablas.md) · [Predicción del color](Pronostico.md) · [Método y reproducción](Metodo.md)

**Se conserva Capilar 85 como referencia de investigación.** En los controles del examen 143, el 142 no produjo falsos nuevos frente a ninguno de los cuatro comparadores. Sí repitió un falso. En las recuperaciones lentas dio menos cifras y acertó menos videos en total. No superó los [criterios previos](Protocolo.md). No se modificaron las aplicaciones de Mac ni iPhone.

## Qué cambió

El reloj parte de la retirada estimada del dedo que comprime. Se estudia el color del pulpejo hasta 10 s. El lector decide a los 9,9 s del video desde la retirada, de forma retrospectiva. Una espera sin señal suficiente deja la lectura sin confirmar. Desde 8 s el resultado comunicado se agrupa en 8–10 s. Se conservan los valores internos para medir el error.

| Ciclo | Pregunta | Resultado |
|---|---|---|
| 138 | ¿La exponencial aporta información distinta? | En desarrollo, los errores de la red anterior y del ajuste a reposo tenían correlación 0,89. Se añadió un comparador con destino libre. |
| 139 | ¿La recuperación estimada ya se sostiene? | Se exigen tres ventanas consecutivas, corroboración espacial y un margen aprendido con controles. La confirmación prescinde de la proyección y de la fecha propuesta. |
| 140 | ¿Cómo seguirá el color? | Doce redes en cuatro familias aprendieron a combinar la evolución local exponencial y la neuronal. Dos familias usan zonas disjuntas. Sus referencias luminosas son compartidas. |
| 141 | ¿Cuándo se alcanzó el 90 %? | Sólo tras confirmar se revisa el tejido, se comparan predicciones vencidas con observaciones y se corrige el reloj anterior. Se eligió una combinación entre doce mediante seis particiones por mano. |
| 142 | ¿Se sostiene la mejora en casos nuevos? | Se cerraron pesos y reglas antes del examen 143. La cobertura en el reto lento bajó y hubo dos errores de al menos 1 s entre los tres bancos. |

## Resultado en 1.920 videos simulados

Se evaluaron 240 manos nuevas del mismo simulador. Hubo 864 recuperaciones y 1.056 controles. Las cinco tomas sin seguimiento permanecen en los denominadores que les corresponden. Cada acierto exige un error absoluto **menor de 0,50 s**. La cobertura divide las cifras válidas por todas las recuperaciones. La precisión de la tabla divide aciertos por cifras válidas. El error medio absoluto se calcula en las cifras válidas. Los falsos se cuentan por separado.

| Prueba | Lector | Cobertura | Aciertos y precisión | Error medio | Errores ≥1 s | Falsos |
|---|---|---:|---:|---:|---:|---:|
| General | 85 | 95/384 · 24,7 % | 80/95 · 84,2 % | 0,284 s | 0 | 1/576 |
| General | 136 | 108/384 · 28,1 % | 98/108 · 90,7 % | 0,266 s | 2 | 1/576 |
| General | **142** | **95/384 · 24,7 %** | **83/95 · 87,4 %** | **0,285 s** | 1 | 1/576 |
| Luz y movimiento, 6 a <8 s | 85 | 60/384 · 15,6 % | 49/60 · 81,7 % | 0,267 s | 0 | 0/384 |
| Luz y movimiento, 6 a <8 s | 136 | 70/384 · 18,2 % | 60/70 · 85,7 % | 0,260 s | 1 | 0/384 |
| Luz y movimiento, 6 a <8 s | **142** | **42/384 · 10,9 %** | **38/42 · 90,5 %** | **0,246 s** | 1 | 0/384 |
| Deriva | 85 | 10/96 · 10,4 % | 9/10 · 90,0 % | 0,206 s | 1 | 0/96 |
| Deriva | 136 | 12/96 · 12,5 % | 11/12 · 91,7 % | 0,342 s | 1 | 0/96 |
| Deriva | **142** | **7/96 · 7,3 %** | **7/7 · 100 %** | **0,198 s** | 0 | 0/96 |

En los tres bancos combinados, 142 acertó 128 de 144 cifras válidas frente a 138 de 165 del 85 y 169 de 190 del 136. Esta suma depende de la composición artificial de los bancos. En el tramo general de 8 a 10 s, el 142 sólo dio una cifra en 64 recuperaciones. El ensayo no demuestra fiabilidad en ese tramo.

**Falso compartido.** El control de la mano 6400123 se detuvo al 87,8 % del cambio óptico simulado. El 142 estimó al menos 97,4 % en las ventanas terminales y fechó un cruce inexistente a 1,83 s. Todos los lectores se equivocaron en esa toma. El laboratorio permite inspeccionarla en «El falso compartido». No se añadieron falsos por identidad ni hubo anuncios prematuros. La observación de cero falsos nuevos en esta muestra no garantiza riesgo cero. Los dos errores grandes del 142 fueron adelantos de 7,03 a 5,94 s y de 7,93 a 6,88 s.

## Por qué se pierden lecturas lentas

De 384 recuperaciones del reto óptico, 154 superaron la comprobación de persistencia y 42 superaron también el margen adicional. Entre 384 controles, uno superó la primera comprobación y ninguno la segunda. Eliminar el margen sin más pondría en riesgo la condición de seguridad.

- En las 29 lecturas compartidas con el 85, el 142 acertó 28 frente a 24. Ganó 13 lecturas con 10 aciertos, pero perdió 31 que contenían 25 aciertos del 85.
- Frente al 136, las 32 lecturas perdidas superaron la persistencia y fallaron en el margen. De ellas, 25 eran aciertos del 136.
- Al remuestrear 10.000 veces por mano, el cambio de cobertura frente al 85 fue de −4,7 puntos porcentuales, con intervalo del 95 % de −8,9 a −0,8. El cambio de precisión fue +8,8 puntos, con intervalo de −4,1 a +21,3. La mejora de precisión entre las aceptadas es incierta.

[Motivos de las pérdidas](r143/Perdidas.json) · [Comprobaciones intermedias](r143/Diagnostico.json) · [Comparación pareada](r143/Secundario.json) · [Dictamen](r143/Dictamen.json)

### ¿Bastaría con mover el umbral?

**Un umbral único no puede resolver los dos problemas a la vez en esta muestra.** El falso compartido obtuvo una puntuación mayor que dos recuperaciones lentas que el 142 acertó. Elevar el corte hasta eliminarlo también descartaría esos dos aciertos.

En sentido inverso, 23 de los 25 aciertos del 136 perdidos en el reto lento recibieron una puntuación igual o menor que la de algún control correctamente descartado de los otros bancos. Bajar el corte global lo suficiente para incluir cualquiera de esos 23 admitiría al menos un falso nuevo. Si sólo se mirara el reto lento, ninguno de los 25 tendría ese conflicto. Por eso la prueba debe incluir varios tipos de video. Este [análisis de orden](r143/Orden.json) es posterior al examen y no modifica la regla ni presupone que el reloj nuevo hubiera acertado esos casos.

## Qué aporta realmente la extrapolación

En el reto lento, desde la ventana centrada a 5,75 s, se pronosticó el color un segundo después. El error medio fue 6,02 puntos porcentuales manteniendo el nivel actual, 2,59 con la red, 2,37 con la exponencial a reposo, 3,81 con el destino libre y 2,43 con la mezcla aprendida. La diferencia de la mezcla frente a la exponencial fue compatible con cero. La correlación de errores de ambas ramas rondó 0,91.

Al mantener **las mismas 42 confirmaciones** y cambiar sólo la proyección dentro del reloj, la rama neuronal obtuvo 37 aciertos y 0,247 s de error, la exponencial 38 y 0,244 s, la media simple 38 y 0,246 s y la mezcla aprendida 38 y 0,246 s. No se demostró una ventaja sistemática del mezclador. Este análisis secundario no sustituye la política evaluada.

En 244 pares con inicio idéntico, la capacidad de anticipar cuál tendría mayor recuperación un segundo después pasó del 50 % a los 5,75 s al 67,0 % a los 6,75 s y al 85,0 % a los 7,75 s. A los 8,75 s llegó al 93,6 %, cuando los cruces verdaderos ya habían ocurrido. Congelar el color devolvió el resultado al 50 %. El modelo utiliza información visual, pero ordenar dos videos no basta para fechar el T90 de uno.

[Comparación de ramas](r143/Factorial.json) · [Intercambio de señales](r143/Intercambio.json) · [Primera revisión de Gemini Neon](r138/Neon.md) · [Segunda revisión](r142/Neon.md)

## Siguiente prueba prioritaria

La hipótesis es que el sesgo compartido de la referencia de reposo permite que dos zonas concuerden en una recuperación inexistente. Mantendría la persistencia y probaría dos referencias de iluminación por separado, con una estimación del error de cada referencia. Compararía el margen actual con uno condicionado por esa incertidumbre, entrenado únicamente en desarrollo. Incluiría pares de igual inicio, detenciones entre 85 y 90 %, cambios de exposición locales y cruces verdaderos entre 6 y 10 s. El objetivo sería recuperar aciertos totales sin añadir identidades falsas ni errores grandes en otro examen congelado.

## Relectura de los MP4

En la primera prueba individual se perdieron 22 decisiones de 137 por diferencias numéricas entre dos métodos de seguimiento. Se unificó el extractor de ambas pasadas en el [lector local](local142.py) y se conservó el original sellado. Una de las 22 correspondía al falso compartido. Tras la corrección, el Mac reprodujo las 1.920 decisiones del lote, incluido ese falso, y los 128 aciertos. La diferencia máxima de tiempo fue 0,00000113 s o menos. Esta comprobación se hizo después del examen. [Informe de reproducibilidad](r143/Reproducibilidad.json).

Al hacer el seguimiento por CPU se reprodujeron las 1.920 decisiones de emitir o abstenerse. En 117 de 145 emisiones cambió algún tiempo al menos 0,0001 s. La diferencia máxima fue 0,1274 s. Un error de 0,3740 s pasó a 0,5014 s, por lo que el total por CPU bajó de 128 a 127 aciertos. [Caso fronterizo sin redondear](r143/LimiteCPU.json). Conviene congelar también el dispositivo y el modo de ejecución en cada comparación.

## Alcance y recursos

Se entrenó con 6.968 perfiles y 480 de verificación en seis NVIDIA L4 de Google Cloud, con 36.000 pasos en total. Se estimaron USD 0,56 de cómputo con esperas y USD 18,62 acumulados desde el ciclo 77. Es una estimación técnica, pendiente de conciliación con la factura. Se retiraron los recursos temporales y se restauraron los servicios compartidos. [Registro](Nube.json) · [Procedimiento](nube/README.md).

El 90 % es una fracción del cambio de color simulado. La medición no demuestra directamente flujo sanguíneo. La reserva 2.1.5 se mantuvo fuera del desarrollo. La prueba es experimental y carece de validación clínica.
