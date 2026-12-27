# Capilar · Laboratorio 64 de fidelidad del simulador

17 de diciembre de 2026. Investigación exploratoria local, con el lector de Capilar 63 congelado. No se modificó la aplicación de macOS o iPhone. Sin validación clínica.

## Respuesta corta

El generador sirve para preguntar qué le ocurre al lector al cambiar una variable concreta. Sigue habiendo una distancia grande entre las imágenes generadas y las imágenes de piel humana. Una fotografía puede comprobar un pliegue y una toma puede mostrar una confusión con el operador. Para saber si la cifra es correcta en personas hace falta una referencia temporal independiente en videos reales.

**La próxima mejora prioritaria es seguir varias zonas de piel, incluir el pliegue cuando se vea y conservar la incertidumbre sobre la parte oculta.** Un pliegue puede ayudar a identificar el dedo y su orientación. La recuperación se mide en la huella comprimida del pulpejo. La primera retirada inicia el reloj y el T90 sigue siendo el objetivo. La ventana de interés termina a los diez segundos.

## Qué representa el modelo

| Pregunta | Capacidad comprobable | Qué falta contrastar en personas |
|---|---|---|
| ¿Qué dedo sigo? | Se simulan dos o tres dedos y una superficie objetivo conocida. El operador cubre la zona con o sin guante. | Anatomías diversas, articulaciones, uñas, piel seca o húmeda, oclusiones parciales y distintas maneras de sujetar. |
| ¿Qué punto material observo? | El generador proyecta la superficie visible con giro e inclinación, deforma localmente la zona y registra correspondencias. | Deslizamiento de la piel al retirar la presión, torsión, flexión de las falanges y reaparición de piel antes oculta. |
| ¿Qué causa el cambio de color? | Hay absorción espectral aproximada, iluminación difusa, reflejos, sombra, exposición, ruido y codificación. | Calibrar con cámaras reales el balance de blancos, reducción de ruido, HDR, saturación y desenfoque. La cámara y la biología pueden producir señales parecidas. |
| ¿Qué se recupera? | Trece zonas con retrasos relativos y curva simple, doble o con pausa. Se fija el tiempo al 90 % del cambio medio simulado. | La relación entre la recuperación del color observada por la cámara y la variable fisiológica de interés. Tampoco se conoce la distribución real de las formas temporales. |
| ¿Cuándo dejo de informar una cifra? | Hay controles sin cambio y controles que se quedan en el 89,5 %. Se admite la abstención. | Un conjunto real con clips cortos, controles, varios dispositivos y una referencia externa que permita medir error e incertidumbre. |

La app en Swift ya usa el pliegue como comprobación de cara palmar en [Pulp.swift](../../Sources/Pulp.swift). La rama experimental de 63 alinea parches de bordes y falange y estudia un campo registrado de 24 × 32 píxeles. No sigue explícitamente la identidad de un pliegue. [La anatomía de las líneas de flexión](https://pubmed.ncbi.nlm.nih.gov/8222413/) y los [experimentos de deformación del pulpejo bajo carga](https://pmc.ncbi.nlm.nih.gov/articles/PMC4780562/) aconsejan comprobar por separado el movimiento local. Estas fuentes no establecen el T90 ni validan este algoritmo.

## Cómo se aisló la variable

- A y B comparten las mismas 80 manos. C utiliza otras 80. En cada serie hay cuatro trayectorias por mano y tres apariencias por trayectoria. Los 2.880 archivos corresponden a 160 manos y 640 combinaciones distintas de mano y trayectoria. Los archivos de una mano están correlacionados.
- La serie A cambia los surcos transversales del [modelo original](../Optica23/escena.py). Se mantienen, se suprimen o se varían en posición, número, inclinación, curvatura, anchura, visibilidad y contraste. La variante sin pliegues conserva las estrías finas. El cambio se aplica al componente difuso de los dedos simulados antes del procesado de cámara. No se modifica la superficie del operador ni la geometría del dedo.
- La serie B vuelve a generar A con CRF 0 de x264 sobre YUV 4:2:0. Se conserva el resto de la cadena, incluida la conversión de color. La codificación de A y C utiliza CRF de 14 a 27. Menos compresión puede conservar también más ruido.
- La serie C compara el original, los pliegues variables y esos mismos pliegues con textura a distintas escalas, fijada a las coordenadas de la piel. Se usaron parámetros exploratorios, sin copiar huellas de personas.
- En el piloto observamos que el peso de cada zona de la curva dependía del color de la escena. En las tres series se fijó la ponderación del original. Se verificaron la misma profundidad, los mismos materiales visibles, la misma configuración entre variantes y la identidad binaria de la curva media por tríos. Cada MP4 tiene huella SHA-256. El lector solo recibe observaciones y decisiones anteriores. Las etiquetas se abren al puntuar.
- Las parejas miden el efecto de intervenir sobre la apariencia a través de toda la cadena. El medidor de exposición y el códec pueden propagar a otros píxeles el efecto de un cambio de textura. Una diferencia en T90 no demuestra que el lector use el pliegue como referencia anatómica.

## ¿Se conserva la señal anatómica?

Usamos exclusivamente el subconjunto de entrenamiento anatómico de [11K Hands](https://sites.google.com/view/11khands/home). Hay 1.793 candidatos y una foto seleccionada por contorno y geometría de cada una de 70 personas. Se excluyeron las divisiones de validación y la reserva 2.1.5. Las primeras 30 orientaron el diseño. Las otras 40 se leyeron visualmente antes de ejecutar el detector. En 37 se pudo marcar una referencia exploratoria y en 3 resultó ambigua. La lectura la hizo el asistente sobre mosaicos. No hay anotación independiente de especialistas. Las fotos son estáticas y el filtro de color y de contorno puede sesgar la selección.

El buscador mide la segunda menor de cinco diferencias de verde a ambos lados del posible surco. Se inspiró en el umbral de 1,8 % de Swift. Explora varias inclinaciones desde la punta. Usé una tolerancia espacial de ±0,12 anchos de dedo. Es una convención de ingeniería. Las referencias sintéticas proceden de la proyección del surco central. La escala se iguala por el ancho local del dedo. Una banda remuestreada a 18 píxeles por ancho aproxima una escala de interés. No reproduce la red ni sus umbrales de salida.

| Origen | A 18 píxeles | Contraste máximo mediano |
|---|---:|---:|
| Fotos con referencia | 30/37 | 3,74 % |
| A · Patrón original | 2/75 | 0,91 % |
| A · Pliegues variables | 39/75 | 1,94 % |
| B · Patrón original | 3/75 | 1,15 % |
| B · Pliegues variables | 44/75 | 2,14 % |
| C · Patrón original | 1/78 | 0,92 % |
| C · Pliegues variables | 27/78 | 1,48 % |
| C · Pliegues y textura | 25/78 | 1,36 % |

El contraste se resume sobre todas las imágenes, incluidas las 3 sin referencia en fotos. En A se descartaron 5 manos y en C, 2 por falta de contorno estable en el análisis estático. Todas siguen contando en la evaluación de videos. En A sin pliegues hubo 0 detecciones sobre 75 bandas en reposo a esta escala. En el rango 12–48 píxeles se localizaron 29–30 de 37 referencias en las fotos. La distancia de Wasserstein entre las distribuciones de posición proyectada y posición visual bajó de 0,100 a 0,060 anchos de dedo al variar los surcos de A. La discrepancia en el perfil medio de contraste axial aumentó de 0,265 a 0,307 puntos. Mejorar la posición no resolvió todas las diferencias.

### ¿Se reconoce la procedencia en la punta, lejos del pliegue?

Una regresión logística recibe siete medidas de variabilidad espacial y gradientes de un recorte interior del canal verde a 24 píxeles por ancho de dedo, descontando nivel medio y tendencia plana. Se ajusta una sonda por condición con las primeras 30 personas y las primeras manos simuladas. Se evalúa en las otras 40 personas y las últimas 40 manos de cada serie. El azar equilibrado da una expectativa de 40 aciertos sobre 80.

- En A la sonda acertó 75/80 con el patrón original y 75/80 con pliegues variables. En B obtuvo 70/80 en ambos casos.
- En C obtuvo 74/80 en el original, 74/80 al variar pliegues y 67/80 con textura. Con suavizado común los resultados de C fueron 75, 75 y 64. La nueva textura reduce una diferencia visible, pero siguen existiendo pistas de procedencia.
- Las mismas fotos se reutilizaron en la exploración. Se trata de dos fuentes de imagen distintas. La sonda puede estar reconociendo cámara, pose, compresión, iluminación o muestreo. Su rendimiento no estima el porcentaje de realismo ni el error de T90.

## ¿Conviene exigir el pliegue para seguir el dedo?

En 400 perturbaciones 2D de las 40 fotos de comparación se impusieron desplazamientos, inclinación, cambios de luz, ruido y oclusión de la punta. La puntuación mide únicamente el desplazamiento longitudinal con tolerancia estricta de 0,05 anchos de dedo. La propuesta exige concordancia entre varias filas y columnas. No hay 400 personas ni 400 grabaciones reales.

| Método | Aciertos | Errores | Abstenciones |
|---|---:|---:|---:|
| Conservar la posición | 162 | 238 | 0 |
| Votar con parches de falange sin exigir pliegue | 393 | 0 | 7 |
| Exigir el pliegue y usar también los parches | 298 | 0 | 102 |
| Exigir el pliegue y seguir solo los parches inferiores | 225 | 1 | 174 |

En C, sobre 780 perturbaciones por variante, el seguimiento con parches sin exigir pliegue pasó de 450 aciertos y 10 errores con pliegues variables a 683 aciertos y 3 errores añadiendo textura. La falta de textura hace más difícil esta prueba concreta. Un control de identificabilidad asignó a las mismas imágenes otra trayectoria oculta de la punta, desplazada ±0,08 anchos respecto de la falange. Bajo esa hipótesis los 298 aciertos de la referencia de pliegue dejaron de ser aciertos en la punta. Es una construcción matemática deliberada, sin estimación de la frecuencia de ese deslizamiento en personas.

## Qué cambió en la medición del T90

La recuperación rápida se sortea entre 1,35 y 3,75 s, la lenta entre 6 y 9,2 s. La distribución incluye curvas simples, dobles y con pausa. Es un banco de pruebas deliberadamente difícil, sin ponderación por frecuencia de uso. No muestrea de forma continua el intervalo entre 3,75 y 6 s. Hay presión con y sin guante, 40 manos de cada tipo en A y B, 44 con guante en C. La mitad de las manos de cada serie tiene movimiento y reflejo más intensos. Se utilizaron MP4 de 108, 144 o 180 píxeles de ancho a 20, 24 o 30 fps.

Cada fila contiene 160 cruces y 160 controles. Una cifra es válida si al emitirla ya ocurrió el cruce simulado. Un acierto requiere además error absoluto menor de 0,5 s. El error absoluto medio se calcula solo entre las cifras válidas. Se puntúa la cadena completa de investigación de 63 incluidas las decisiones que mantiene de etapas anteriores.

| Serie y apariencia | Cifras válidas | Aciertos | Error medio | Falsos positivos |
|---|---:|---:|---:|---:|
| A · Original | 42/160 | 28/160 | 0,431 s | 0/160 |
| A · Sin pliegues | 41/160 | 28/160 | 0,419 s | 2/160 |
| A · Pliegues variables | 39/160 | 24/160 | 0,482 s | 0/160 |
| B · Original | 37/160 | 30/160 | 0,230 s | 1/160 |
| B · Sin pliegues | 35/160 | 29/160 | 0,257 s | 2/160 |
| B · Pliegues variables | 40/160 | 30/160 | 0,276 s | 2/160 |
| C · Original | 29/160 | 22/160 | 0,330 s | 4/160 |
| C · Pliegues variables | 32/160 | 24/160 | 0,396 s | 3/160 |
| C · Pliegues y textura | 32/160 | 23/160 | 0,421 s | 4/160 |

**Los errores se concentran cerca del objetivo.** Hubo 18 falsos positivos en los 720 controles que frenan al 89,5 %, repartidos entre nueve manos. Hubo cero en los 720 controles sin relleno y cero lecturas emitidas antes del cruce en las recuperaciones completas. De los 18 errores, 16 ya estaban en las decisiones heredadas de 60 y 2 aparecieron después. Las 720 variantes rápidas produjeron 262 cifras válidas y 199 aciertos. Las 720 lentas produjeron 65 cifras válidas y 39 aciertos. Estos recuentos contienen repeticiones de la misma mano.

**Una diferencia visual sí puede cambiar la cifra.** En A, variar los pliegues ganó seis y perdió nueve lecturas válidas. En las 33 con dos cifras válidas, la mediana del cambio absoluto de T90 fue de 0,213 s y 8 cambiaron al menos 0,5 s. En las 25 recuperaciones con cifra válida en las cuatro combinaciones de pliegues y códec, la mediana del cambio absoluto al variar los pliegues fue de 0,199 s en A y 0,025 s en B. Hubo 6 y 1 cambios de al menos 0,5 s respectivamente. Cambiar solo la codificación con el patrón original produjo una mediana de 0,190 s en esos mismos 25 casos. El procesamiento de cámara y los pliegues interactúan en esta muestra seleccionada.

En C, al cambiar el original por la textura nueva, la diferencia de aciertos sobre todos los cruces fue de +0,625 puntos porcentuales. El intervalo exploratorio del 95 % abarca de −3,75 a +5,00 puntos, con 10.000 remuestreos de manos completas. El error espacial medio del seguimiento bajó de 0,760 a 0,693 píxeles en coordenadas de 90 × 160 sobre los 260 clips emparejados con referencia en los tres brazos. La mejora espacial no demostró una mejora del T90.

### Qué oculta el motivo «sin blanco»

La ruta de imágenes de 63 no consiguió una referencia en 64/960 de A, 231/960 de B y 139/960 de C. Se repitió su último intento anatómico conservando los mismos umbrales. Esta es una auditoría del último intento, no una reconstrucción causal de todos los intentos.

| Primer requisito fallido en la comprobación de soporte | A | B | C |
|---|---:|---:|---:|
| Más de 0,85 s sin muestras aceptables | 51 | 87 | 81 |
| Primera muestra útil después de 0,85 s | 11 | 48 | 13 |
| Menos de 24 instantes útiles | 0 | 36 | 14 |
| Otros vetos de identidad, posición o continuidad | 2 | 60 | 31 |

El detector grueso de movimiento quedó dentro de ±0,5 s del inicio simulado en esos rechazos. Eso no valida la retirada al fotograma. La codificación mínima de B estuvo asociada a más pérdidas de continuidad. Los datos no permiten atribuir el cambio solo al ruido o al códec específico de un iPhone.

## Decisión y siguiente comprobación

Mantener el generador anterior como referencia y añadir los pliegues variables, la textura y la codificación como pruebas de sensibilidad. Conservar fondos, tipos de cámara y fuerzas de contacto diversos, incluyendo controles con presión sin recuperación, reflejo móvil y retirada parcial. No usar el pliegue como criterio único para aceptar un T90.

1. En videos autorizados, anotar de forma independiente el dedo, la punta, el pliegue, el borde del operador, la primera retirada, la primera zona descubierta y la huella realmente comprimida. Permitir que dos lectores marquen incertidumbre o ausencia de visibilidad.
2. Obtener una referencia sincronizada independiente de la cámara que se evalúa, con verificación del instante de retirada y curva óptica de la misma zona. Registrar compresión y temperatura como condiciones de captura, manteniendo el origen y el criterio temporal. Separar la confiabilidad de la referencia del rendimiento del algoritmo.
3. Filmar en diferentes teléfonos, con y sin guantes, varios dedos, tonos de piel y reflejos. Conservar 1–2 s de reposo y al menos 10 s estables después de la retirada para la comparación. Probar prefijos cortos del mismo video y separar todos los recortes por persona y dispositivo antes de ajustar.
4. Entrenar la localización y la estabilización solo después de conocer el error de transferencia. Contrastar una rama con y otra sin seguimiento del pliegue, con el mismo lector temporal. Exigir menos error sin falsos positivos adicionales en manos nuevas, revisando especialmente los controles detenidos y los rellenos lentos.

## Reproducción local y privacidad

Los resultados agregados están en [Resultados.json](Resultados.json). El archivo no contiene fotografías ni la toma personal. El CSV de decisiones se genera en la salida local y conserva una fila por MP4 con semilla, huella, trayectoria, brazo, motivo, propuesta interna y lectura final. Una propuesta interna no es una cifra comunicada.

Desde esta carpeta, ejecutar `bash reproducir.sh` con el entorno de investigación original, ffmpeg con libx264, el subconjunto anatómico de entrenamiento autorizado y los artefactos locales de los lectores anteriores, incluidos los pesos de 63. Se pueden definir `P` como ruta absoluta al Python de trabajo, `FOTOS64` como raíz de los insumos anatómicos preprocesados y `NCPU` para los procesos. Se requieren aproximadamente 9 GB libres. El informe se crea en `outputs/Capilar-64` junto al repositorio. Los binarios, pesos y material fotográfico no se distribuyen con el código. Una clonación sin esos insumos solo permite inspeccionar el protocolo y los resultados agregados.

La variable opcional `EJEMPLO_LOCAL_64` activa el análisis privado de la única toma de referencia, con posiciones iniciales y fotogramas específicos de esa toma. No se debe usar ese ajuste manual en otras personas. El informe local solo incorpora trayectorias numéricas y las películas sintéticas. Las comprobaciones se ejecutan con `python probar64.py` en el entorno preparado y `node verificar.cjs /ruta/al/Informe.html` con Playwright Core y Chrome.
