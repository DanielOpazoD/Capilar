# Capilar 168–172 · ¿Cuándo terminó realmente el relleno?

[Laboratorio interactivo](Panel.html) · [Tablas](Tablas.md) · [Método y límites](Metodo.md) · [Protocolo previo](Protocolo.md) · [Cómo reproducir las pruebas](Reproducir.md)

**Se conserva el motor habitual.** El candidato 172 ganó cuatro aciertos frente al 166 y aumentó la cobertura. La precisión entre cifras bajó levemente y el error absoluto medio aumentó. En el reto específico de 6 a menos de 8 segundos encontró más cifras y el mismo número de aciertos. No superó los [requisitos de promoción](r173/Dictamen.json). Se mantienen las mejoras como herramientas experimentales.

## El examen que decide

Se fijó el [lector](r173/Sello.json) antes de evaluar las 240 manos sintéticas nuevas. Los 1.920 videos reúnen 864 recuperaciones y 1.056 controles. Se obtuvieron perfiles en 1.882 videos, con 38 pérdidas reproducibles. Todas las recuperaciones cuentan al calcular la cobertura. El error absoluto medio y la proporción de aciertos entre cifras usan solo mediciones válidas. Una cifra emitida en un control o un anuncio anterior al cruce cuentan como falsos.

| Versión | Cifras válidas de 864 | Aciertos con error <0,50 s | Aciertos entre cifras | Error medio | Errores ≥1 s | Falsos |
|---|---:|---:|---:|---:|---:|---:|
| 85 | 171 · 19,8 % | 147 | 86,0 % | 0,267 s | 6 | 2 |
| 136 | 190 · 22,0 % | 164 | 86,3 % | 0,276 s | 4 | 0 |
| 154 | 161 · 18,6 % | 144 | 89,4 % | 0,233 s | 1 | 0 |
| 166 | 165 · 19,1 % | 147 | 89,1 % | 0,232 s | 2 | 0 |
| **172** | **170 · 19,7 %** | **151** | **88,8 %** | **0,261 s** | **3** | **0** |

El 172 acertó en **151 de las 864 recuperaciones (17,5 %)**. Los 694 casos sin cifra se distribuyen en 511 sin señal persistente de cruce, 167 sin suficiente respaldo frente a controles y 16 sin seguimiento. Estas causas describen cómo decide el algoritmo. No indican que el paciente carezca de recuperación. Las 1.056 observaciones de control representan varias condiciones de las mismas manos. Cero falsos observados no garantiza riesgo cero.

| Comparación 166 → 172 | Cifras válidas | Aciertos | Aciertos entre cifras | Error medio |
|---|---:|---:|---:|---:|
| Principal, 384 recuperaciones | 99 → 100 | 88 → 92 | 88,9 → 92,0 % | 0,231 → 0,227 s |
| Deriva de luz, 96 | 7 → 8 | 7 → 7 | 100 → 87,5 % | 0,181 → 0,412 s |
| Reto lento, 384 | 59 → 62 | 52 → 52 | 88,1 → 83,9 % | 0,241 → 0,296 s |

En el [análisis por mano](r173/Cambios.json), seis manos ganaron aciertos, tres los perdieron y 231 empataron. La prueba bilateral de signos da p = 0,508. El intervalo descriptivo del 95 % para el cambio en aciertos por recuperación va de −0,24 a +1,27 puntos porcentuales. Para el cambio de error medio va de +0,002 a +0,060 s. Los [intervalos](r173/Errores.json) conservan juntas las condiciones de cada mano. La mejora en aciertos es incierta y hay evidencia de un aumento de error en este banco.

## Qué aprendimos de los cinco cambios

### 168 · Reconstrucción de la trayectoria

Al revisar las 768 secuencias del reto lento con información posterior, el error medio del déficit bajó de 4,76 a 3,84 puntos porcentuales. En las 5.724 ventanas con recuperación entre 87 % y 93 % pasó de 1,92 a 1,86 puntos. La [ganancia cerca del umbral](r168/Trayectoria.json) es pequeña. Una curva mejor en conjunto todavía puede fechar mal el T90.

### 169 · Detección de un final prematuro

La fecha inicial tuvo un error medio de 0,012 s en las 170 recuperaciones medidas, mientras el error del instante final fue 0,261 s. Nueve duraciones se adelantaron al menos medio segundo y diez se retrasaron en esa magnitud. **El veto temporal no se activó en ninguna de las 170 propuestas.** Ninguna superó su requisito de exceso de déficit. El [diagnóstico posterior](r173/Diagnostico.json) identifica la condición que falló y deja intacto el umbral. El [contraste de los prefijos](r173/Prefijo.json) cuenta ocho adelantos de medio segundo en el reto lento, tres de ellos en la parte donde ambas imágenes aún eran idénticas.

La [regresión de la mano 8000074](r168/Regresion.json) separa dos problemas. Se evitó el falso del control con cámara móvil. En la recuperación real del simulador, el lector dio 3,93 s frente a 6,02 s, pese a que las dos películas eran idénticas hasta 5,93 s. Los dos recorridos estimaron un déficit cercano al 10 % demasiado pronto. En otro control histórico con deriva local volvió a dar 4,57 s. Esos ejemplos se conocen desde antes y quedan fuera de la tasa de falsos del examen nuevo.

### 170 · Entrenamiento de las redes

Se entrenaron doce redes de 221.730 parámetros en seis GPU L4 de Google Cloud. Completaron 54.000 pasos y 5.184.000 presentaciones de perfiles con repeticiones. Los pesos reprodujeron en CPU las pérdidas de verificación. Cambiar el final de la secuencia dejó intactas las predicciones causales en 888 comparaciones en doble precisión y modificó las revisiones retrospectivas en las 888. Esto identifica de dónde viene la información. El beneficio se mide aparte. [Pruebas de CPU](nube/VerificacionCPU.json) · [Ejecución y cierre](Nube.json).

### 171 · Qué reloj seguir y qué casos admitir

En las 164 recuperaciones medidas por ambos lectores, el 172 consiguió 150 aciertos frente a 146 del 166 y redujo los errores de un segundo o más de dos a uno. El error medio subió de 0,233 a 0,238 s. Se perdió una cifra correcta y se incorporaron seis, con un solo acierto y error medio de 0,872 s. En una [descomposición descriptiva](r173/Diagnostico.json) que primero retira la cifra perdida, después cambia el reloj y finalmente incorpora las seis nuevas, esas seis explican 0,022 de los 0,028 s de empeoramiento total.

Sobre las 161 cifras compartidas con el 154, el reloj del 172 obtuvo 148 aciertos frente a 144. El error medio pasó de 0,233 a 0,234 s. Las nueve añadidas respecto al 154 aportaron tres aciertos. Conviene separar los dos objetivos al diseñar el siguiente experimento.

### 172 · Imagen directa y comprimida

Se repitieron 96 recuperaciones lentas y sus 96 detenciones, con el mismo contenido antes de comprimir y después de H.264. Se realizaron cuatro comparaciones cambiando por separado imagen y ruta. Ninguna generó falsos en esos controles. [Resultados emparejados](r168/Pares.json).

| Imagen | Ruta de análisis | Cifras de 96 | Aciertos | Error medio |
|---|---|---:|---:|---:|
| H.264 | H.264 | 16 | 12 | 0,359 s |
| H.264 | RGB | 15 | 12 | 0,338 s |
| RGB | H.264 | 23 | 17 | 0,391 s |
| RGB | RGB | 23 | 17 | 0,387 s |

Con la ruta correspondiente a cada imagen, el RGB conservó siete cifras más y ganó cinco aciertos netos. El intervalo del 95 % para el aumento de cobertura fue de +2,08 a +12,50 puntos. Para el aumento de aciertos por recuperación fue de −1,04 a +11,46 puntos. La comparación favorece conservar la señal original y deja incierto el beneficio de especializar el lector. Las réplicas no aumentan el tamaño de la muestra.

En las [cinco pruebas de captura en Mac](captura/Resultados172.md), ambas rutas confirmaron la misma toma de referencia de 6,381 s. El RGB dio 5,437 s y el MOV 5,499 s. Ambas se adelantaron más de medio segundo. Se verificaron 2.894 cuadros por rama en secuencias sintéticas. No se activó el motor en iOS y falta probarlo en una cámara física.

## Qué tan estable fue el resultado

Las [365 relecturas de MP4](r173/Relectura.json) reprodujeron las decisiones, incluidas las 170 cifras. Las [192 relecturas RGB](r168/RelecturaRGB.json) coincidieron también, incluidas las 23 cifras. Las diferencias de tiempo quedaron por debajo de una millonésima de segundo. Esta comprobación mide reproducibilidad.

La sensibilidad a la iluminación sigue siendo importante. Al [perturbar los descriptores](r173/Intervenciones.json) del reto lento, las 62 cifras pasaron a 27 u 88 según el sentido de la deriva común, a 63 con cambios en el anillo, a 72 en la falange y a 20 con el cambio no lineal. Ninguna intervención activó una cifra en los mismos 384 controles. Son repeticiones sobre los mismos casos, con parte del seguimiento y de las decisiones previas fijada.

El [registro de Google Cloud](Nube.json) estima 1,01 USD para esta ronda incluyendo las esperas y 22,23 USD acumulados desde el ciclo 77, sobre el límite de 100 USD. La cifra es una estimación de cómputo pendiente de conciliación con la factura. Se verificaron el cierre de las tareas y la restauración de los servicios compartidos.

## Experimento prioritario

La [revisión inicial de Gemini Neon](r168/Neon.md) propuso separar el instante candidato de la comprobación posterior. La [segunda consulta](r168/ConsultaFinal.md) agotó el tiempo de respuesta. Fechar demasiado pronto dentro de dos secuencias idénticas es preocupante, pero por sí solo no demuestra que se usara información futura. También podría faltar señal para distinguir la recuperación de la deriva.

En manos nuevas, fijaría primero los casos admitidos por el 154 y por el 136. Compararía los relojes sobre las mismas imágenes, impidiendo que la confirmación posterior adelante la fecha. Después repetiría el contraste con una referencia óptica independiente, fuera de la zona comprimida, y con la iluminación real conocida del simulador como control experimental. Si solo mejora al proporcionar esa información adicional, la prioridad será recuperar la referencia en la captura. Si mejora con las mismas imágenes, la prioridad será localizar el cruce. Las admisiones nuevas se evaluarán por separado, incluyendo todos los controles. El examen 173 queda cerrado para ajustes.

Uso de investigación. Estos resultados proceden de simulaciones y no acreditan rendimiento clínico.
