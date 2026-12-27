# Capilar 182 · Qué impidió medir las 572 recuperaciones

[Resultados completos](Resultados.json) · [Filas sintéticas](Observaciones.csv) · [Auditoría reproducible](auditar.py)

En el examen histórico 179, **quitar la barrera óptica recuperaría solo 17 de las 572 tomas rechazadas por ese motivo**. Las demás 555 tampoco tienen corroboración suficiente. En el reto de 6 a menos de 8 s, todas las mediciones procedían de las tomas con contraste aumentado en el simulador. El 178 no entregó una sola cifra en las 192 tomas lentas con el contraste de partida.

Este análisis retrospectivo mantiene intactos los pesos y umbrales del 178. No usa el examen nuevo, la reserva 2.1.5 ni imágenes de pacientes. Las cifras describen la simulación.

## Qué significa «incertidumbre óptica»

Entre 864 recuperaciones, hubo 2 sin seguimiento, 17 rechazadas por geometría, 572 por el filtro óptico, 98 sin corroboración posterior y 175 mediciones. Entre 1.056 controles, las cifras correspondientes fueron 4, 18, 1.029, 5 y 0. El programa registra el primer motivo de rechazo. Una toma puede fallar en varias comprobaciones.

El filtro exige que la escala de error del déficit terminal estimada por la red 170 sea menor de 0,026 y que su indicador de persistencia sea positivo. La escala promedia las tres ventanas finales. La persistencia promedia las dos últimas puntuaciones del modelo entrenado para reconocer una recuperación mantenida. Ninguna de las dos es una desviación estándar del tiempo en segundos.

| Condición que falló | Recuperaciones | Controles | Recuperaciones que cumplen las demás condiciones | Aciertos de esas cifras |
|---|---:|---:|---:|---:|
| Solo escala | 123 | 28 | 11 | 9 |
| Solo persistencia | 27 | 293 | 2 | 2 |
| Ambas | 422 | 708 | 4 | 3 |
| **Total** | **572** | **1.029** | **17** | **14** |

Las 17 cifras potenciales procederían de 15 manos. Ninguna tuvo error de un segundo o más. El error absoluto medio habría sido 0,312 s. El acierto exige error estrictamente menor de medio segundo. En este banco la cobertura pasaría de 175/864 a 192/864, con 166 aciertos en 192 cifras y cero falsos. La precisión condicional bajaría de 86,9 % a 86,5 %. Esta comparación aislada oculta un problema de seguridad.

### El filtro protegió casos difíciles en el desarrollo

Al desactivar cada condición en los bancos antiguos de desarrollo 155, 161 y 167, manteniendo la corroboración, reaparecieron controles que se habrían considerado recuperaciones antes de revisar la geometría. Solo para 179 se reproduce también la decisión geométrica final. Los bancos de desarrollo ya sirvieron para diseñar el 178, por lo que este contraste es una prueba de regresión.

| Condición omitida | Controles indebidamente admitidos antes de geometría | Casos históricos |
|---|---:|---|
| Solo escala | 4 | 161 · mano 7500003, tomas 3, 8 y 9, y mano 7600039, toma 3 |
| Solo persistencia | 1 | 161 · mano 7500002, toma 9 |
| Ambas a la vez | 7 en total | Se añaden 155 · 7200014, toma 3 y 161 · 7600031, toma 3 |

En las tres tomas de 7500003 la probabilidad de cruce de la mezcla superaba 0,93. Compartir una fuente óptica puede inducir errores correlacionados aun cuando los modelos aparentan estar muy seguros. Eliminar la corroboración manteniendo solo geometría y filtro óptico en el 179 también habría producido cinco falsos.

## El contraste domina la cobertura de los rellenos lentos

El factor `tissue81` multiplica el cambio de color del tejido en el simulador. Su valor no está disponible en un paciente. Tampoco conocemos qué factor refleja mejor una grabación real.

| Factor | Recuperaciones rastreadas de los tres bancos del 179 | Rechazos ópticos | Cifras | Cifras en el reto lento | Aciertos en el reto lento |
|---|---:|---:|---:|---:|---:|
| 1,00 | 432 | 389 | 27 | 0 de 192 | 0 |
| 2,00 | 144 | 91 | 28 | 8 de 64 | 7 |
| 3,25 | 144 | 47 | 61 | 27 de 64 | 26 |
| 4,50 | 142 | 45 | 59 | 24 de 64 | 23 |

En el reto lento, 187 de las 192 tomas con factor 1 fallaron en el filtro óptico. El resultado de 56 aciertos en 59 cifras representa a 23 de las 96 manos del reto. En el conjunto completo las 175 cifras provienen de 75 de 240 manos. Los factores de contraste se asignaron a manos distintas. Esta asociación no permite medir cuánto mejoraría una mano concreta al cambiar de cámara.

### La misma mano bajo cuatro condiciones

Se comparó cada una de las 96 recuperaciones lentas con sus tres variantes. Los cambios de rechazo cuentan entradas y salidas con respecto a la toma base de la misma mano.

| Variante | Rechazos ópticos | Nuevos rechazos | Dejan de ser rechazos ópticos | Cifras |
|---|---:|---:|---:|---:|
| Base | 63 | 0 | 0 | 18 |
| Cambio de luz | 73 | 13 | 3 | 8 |
| Movimiento | 59 | 3 | 7 | 23 |
| Ambos | 71 | 13 | 5 | 10 |

La iluminación fue una perturbación particularmente costosa en este diseño. El movimiento aislado produjo más cifras que la base. Esto exige revisar el seguimiento y el procesamiento de la cámara antes de atribuir todo movimiento a pérdida de información. En el banco de deriva, las 47 parejas de recuperación rastreadas en ambas variantes mantuvieron la misma clasificación del filtro óptico.

### Factores que se superponen

Entre los perfiles de recuperación disponibles, fallaron en el filtro óptico 52/102 por debajo de 3 s, 100/186 entre 3 y menos de 6 s, 336/478 entre 6 y menos de 8 s y 84/96 desde 8 s. Los rechazos fueron 301/462 sin guante y 271/400 con guante, 373/578 con dos dedos y 199/284 con tres. Estos cortes son descriptivos. Los mismos videos contribuyen a varias comparaciones.

## Qué señal se conserva en los rechazos

Se comparó el déficit de color estimado por el 170 con el déficit latente del simulador en las tres últimas ventanas, alineado con la retirada estimada. El error con signo fue de +5,95 puntos porcentuales en las 572 recuperaciones rechazadas y +0,90 en las 273 que superaron el filtro óptico y la geometría. En los 1.029 controles rechazados fue de −2,04 puntos. La selección depende de estas mismas señales, por lo que el contraste describe un grupo seleccionado y no justifica restar una constante.

Las 123 recuperaciones que fallaron únicamente por escala tenían un déficit final estimado menor o igual al 10 %. También lo tenían los 28 controles de esa categoría, aunque el déficit real de esos 28 superaba el 10 %. El color final aislado no resuelve esa ambigüedad.

El 136 ofreció cifra en 21 de las 572 recuperaciones y acertó en 18. Los lectores 154, 166 y 172 no emitieron en ninguna. Forzar la fecha del 178 en las 572 habría dado 208 aciertos y 233 errores de al menos 1 s. Usar directamente la mediana condicional de la mezcla habría dado 209 aciertos y 209 errores de al menos 1 s. Forzar cualquiera de estas fechas también daría cifra en los 1.029 controles rechazados.

En 454 recuperaciones rechazadas existía una detención emparejada con perfil. La mezcla asignó mayor probabilidad de cruce a la recuperación en **416 parejas**, la misma en una e inferior en 37. En 453 parejas ambas tomas fallaron en el filtro óptico. La comparación entre cualquier recuperación y cualquier control rechazado, dando medio crédito a los empates, da un área bajo la curva ROC de 0,831. La capacidad de ordenar dos tomas no garantiza una decisión segura ante una toma aislada.

## Hipótesis para otra prueba

1. Variar el contraste en la misma mano conservando el resto de la secuencia, y estimar qué información se pierde al pasar de píxeles a descriptores. Mantener oculto el multiplicador al lector.
2. Usar pares de recuperación y detención para aprender a distinguir señales débiles mientras se conserva la comprobación de persistencia. Exigir que sobreviva a los siete controles históricos, antes de buscar mejora en otras manos.
3. Informar por separado la precisión y la cobertura con el contraste de partida, el número de manos con al menos una cifra y la tasa de admisión en controles. Una mejora concentrada en el contraste aumentado no demuestra utilidad fuera del simulador.

## Reproducción

Con Python 3.12 ejecutar `python3.12 -B auditar.py` desde esta carpeta. Usa únicamente la biblioteca estándar y vuelve a calcular las tablas de [Resultados.json](Resultados.json) desde [Observaciones.csv](Observaciones.csv). Las filas del 179 incluyen todos los perfiles disponibles. De 155, 161 y 167 se conservan solo los que cumplen la corroboración antes de geometría. Los campos de tiempo son estimaciones internas contrafactuales salvo las columnas de cada lector, que se mantienen vacías cuando no hubo cifra.

Para reconstruir el CSV en el repositorio completo se necesita NumPy y los archivos históricos de desarrollo y evaluación de Ciclos174 bajo build. Ejecutar `python3.12 -B extraer.py` con ese entorno y después la auditoría. El extractor comprueba el sello, alinea las claves, contrasta las decisiones originales y verifica la duración de las cifras del 178. El alias interno 173 identifica el grupo principal del 179. Los grupos son sintéticos y no constituyen validación clínica.
