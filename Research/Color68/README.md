# Capilar 68 · El color del pulpejo bajo luz constante

17 de diciembre de 2026 · Laboratorio de investigación · Resultados técnicos en simulación

**Mejoró la reconstrucción del color. El lector de T90 sigue en Capilar 67.** En dos exámenes independientes de 2.016 videos cada uno, el candidato consiguió cinco y cuatro lecturas adicionales sin ningún falso positivo nuevo. Todas fueron cortas. En ninguna de las dos pruebas consiguió un acierto lento adicional. El plan exigía mejorar también en ese grupo para recomendar el cambio. El resultado del segundo examen tampoco confirmó una reducción del error medio de tiempo.

## Un experimento que puedes repetir en pantalla

Abre **Laboratorio.html** en la carpeta de entrega. Funciona sin conexión. La mano inicial tiene dos dedos visibles y el operador usó guante. Mantén el centro a los 7,55 s y pulsa **Reflejo**. En ese instante, al quitar el reflejo, el canal verde observado pasa de +89,2 a −3,2 niveles frente al reposo. El cambio reconstruido pasa de +1,2 a +2,2 y el del simulador permanece en +2,5. Se trata de un ejemplo seleccionado de interferencia intensa.

- Cambia entre el centro, cuatro puntos interiores y ocho exteriores. Puedes pulsar directamente los puntos del video.
- Combina giro, reflejo, sombra y exposición. Cada combinación es un MP4 distinto generado con la misma anatomía y la misma recuperación.
- Alterna entre una recuperación que cruza el 90 % y otra que se detiene al 89,5 %. Pulsa **Ampliar** para examinar el final. La selección de ejemplos incluye una cifra añadida, un error de un segundo y un falso positivo previo que persiste.

El gráfico usa un canal a la vez. El color de referencia ideal proviene del simulador. El trazo verde es una predicción en las coordenadas del tejido seguidas por el lector. Cada muestra de color se compara con su propio reposo. El T90 mide la recuperación ponderada de la zona comprimida, que puede diferir del punto en que un único canal vuelve al 90 %.

## ¿Qué cuenta el programa?

El reloj parte del **primer movimiento de retirada** del operador. En los videos sintéticos la verdad es el tiempo desde ese instante hasta que el déficit ponderado de la huella de compresión desciende al 10 %. La observación se limita a 10 s. La visibilidad del pulpejo determina cuándo se puede observar su color. No cambia el origen físico del reloj. El reposo ayuda a estimar cambios de iluminación y color. Por sí solo nunca certifica el cruce.

Medimos cobertura entre los videos que realmente cruzan. Una cifra es válida cuando se emite después del cruce simulado. Un acierto exige además un error absoluto **menor que 0,5 s**. Una cifra emitida en un control o antes de que ocurra el cruce es un falso positivo. Un tiempo estimado demasiado corto que se comunica después del cruce es un error de tiempo. Lo contabilizamos por separado. El error medio y el percentil 90 solo describen las cifras válidas. La abstención puede ser adecuada en un control y reduce la cobertura en una recuperación verdadera.

## Examen principal y réplica

Cada examen contiene 336 manos nuevas, 672 cruces y 1.344 controles. Se compara el mismo archivo antes y después de añadir la vía experimental. La réplica se planeó tras conocer el resultado principal, con la política intacta y otras semillas. Se informa aparte.

| Indicador | Principal · 67 | Principal · candidato 68 | Réplica · 67 | Réplica · candidato 68 |
|---|---:|---:|---:|---:|
| Cifras válidas entre 672 cruces | 82 | 87 | 90 | 94 |
| Cobertura | 12,20 % | 12,95 % | 13,39 % | 13,99 % |
| Aciertos con menos de 0,5 s de error | 50 | 54 | 51 | 54 |
| Aciertos entre cifras válidas | 61,0 % | 62,1 % | 56,7 % | 57,4 % |
| Error absoluto medio | 0,5664 s | 0,5555 s | 0,5575 s | 0,5582 s |
| Percentil 90 del error absoluto | 1,139 s | 1,108 s | 1,358 s | 1,383 s |
| Cifras válidas en 336 lentos | 18 | 18 | 18 | 18 |
| Aciertos en 336 lentos | 9 | 9 | 8 | 8 |
| Falsos positivos entre 1.344 controles | 7 | 7 | 10 | 10 |
| Falsos positivos nuevos por identidad de archivo | — | 0 | — | 0 |

La cobertura aumentó **0,74 puntos porcentuales** en el principal y **0,60** en la réplica. Los intervalos del 95 % por remuestreo de manos completas fueron de +0,15 a +1,49 y de +0,15 a +1,19 puntos, con 10.000 repeticiones. La diferencia de aciertos por cruce en la réplica es compatible con cero en ese cálculo. Las seis películas de cada mano se mantienen juntas. Cero manos con un error nuevo entre 336 deja un límite superior unilateral del 95 % de aproximadamente 0,89 % por mano en esa población simulada, suponiendo independencia entre manos. No demuestra riesgo cero.

Las nueve lecturas añadidas se emitieron entre 9,63 y 9,95 s después del comienzo real de la retirada. Siete tuvieron menos de medio segundo de error. Las otras dos estimaron 2,06 s frente a 3,10 s y 2,94 s frente a 4,74 s. El tiempo de emisión es una limitación práctica para grabaciones breves. En el principal, los siete falsos positivos previos correspondieron a cinco detenciones cortas y dos lentas. En la réplica fueron nueve cortas y una lenta. Ningún control nulo o todavía activo produjo una cifra en esos dos exámenes.

### Dónde funciona peor

| Subgrupo del examen principal | Cruces | Cifras 67 → 68 | Aciertos 67 → 68 | Falsos positivos 67 → 68 |
|---|---:|---:|---:|---:|
| Condiciones de referencia | 288 | 53 → 56 | 30 → 33 | 5 → 5 |
| Otras cámaras y compresión | 192 | 27 → 29 | 18 → 19 | 2 → 2 |
| Giro con sombra y reflejos intensos | 192 | 2 → 2 | 2 → 2 | 0 → 0 |
| Con guante, en las tres condiciones | 352 | 40 → 42 | 23 → 24 | 6 → 6 |
| Sin guante, en las tres condiciones | 320 | 42 → 45 | 27 → 30 | 1 → 1 |

Los dos últimos renglones son otra partición de los mismos videos. La columna de cruces excluye controles. Los errores se cuentan sobre los controles del grupo. Con los cambios de cámara, el error medio de las cifras válidas subió de 0,369 a 0,392 s. En el grupo más exigente la casi total abstención explica la ausencia de falsos positivos.

## Reconstrucción del color

Se comparó el **cambio RGB respecto del reposo** con el cambio ideal de las mismas 13 zonas bajo orientación, exposición e iluminación fijas. Primero se calcula el error absoluto medio sobre canales, puntos visibles y tiempos de cada video tras despejarse la huella. Después, cada video tiene el mismo peso. La columna tardía comienza a los 6 s. Son niveles RGB sobre una escala de 0 a 255.

| Forma de estimar el cambio | Examen completo | Desde los 6 s |
|---|---:|---:|
| Cámara sin corregir | 11,565 | 16,853 |
| Restar el cambio mediano de la falange | 10,390 | 14,862 |
| Estimar ganancia y luz aditiva en el anillo exterior | 10,949 | 15,695 |
| Devolver siempre el color de reposo | 3,080 | 1,200 |
| Red instantánea | 0,908 | 0,725 |
| Media de las tres redes | **0,819** | **0,639** |

El **error del cambio** bajó un 92,9 % en el examen principal. En la réplica pasó de 11,397 a 0,817. El **error del RGB absoluto**, que incluye el color de base, pasó de 28,18 a 6,15 en el principal y de 28,88 a 6,52 en la réplica. Estas cantidades describen la fidelidad al simulador. No son porcentajes de recuperación ni error en segundos.

### Causas aisladas

En otras 32 manos se generaron las 16 combinaciones de cuatro factores, con y sin detención. En cada una de las 512 comparaciones por factor se modifica solo ese grupo de variables y se conservan los otros tres. Se mide cuánto cambia la señal al cambiar la óptica con el mismo tejido. Son comparaciones emparejadas, no 512 manos independientes.

| Factor modificado | Variación en cámara | Variación reconstruida |
|---|---:|---:|
| Reflejo móvil | 14,419 | 0,738 |
| Sombra y contacto | 6,808 | 0,600 |
| Giro con movimiento | 4,998 | 0,744 |
| Ganancia, exposición y balance | 3,687 | 0,664 |

Una predicción constante podría eliminar toda esa variación. Por eso se comparó también cuánto preserva de la señal que sí debe cambiar.

### Qué se perdió al corregir la luz

Comparamos versiones de la misma mano idénticas hasta el punto de separación. Una sigue recuperándose, la otra se detiene al 89,5 %. Entre 9,25 s y el cierre, el verde y el azul ideales del caso detenido tienen una diferencia media de +0,787 niveles con respecto al que cruza. La cámara conserva +0,627 y la reconstrucción +0,270. La dirección fue correcta en **297 de 336 pares** con la cámara y **264 de 336** tras reconstruir. Es una comparación entre dos videos emparejados, imposible de hacer directamente en una grabación real aislada. La red aprendió a descontar parte de una señal pequeña junto con el ruido.

El análisis por fase confirma el problema. Cuando faltaba entre el 5 % y el 10 % de recuperación, el error reconstruido fue 0,534 frente a 0,901 si se devolvía siempre el reposo. En el tramo final con déficit mayor que cero y hasta 5 %, devolver el reposo dio 0,258 frente a 0,513 de la red. Ver el apartado `byDeficit` de `Resultados.json`.

En un subestudio posterior entrenamos cinco correctores que penalizaban la pérdida del contraste entre versiones. En las manos de comprobación, el más intenso pasó de 113 a 114 pares bien ordenados de 127, pero el error individual de la señal final subió de 0,639 a 1,620. El criterio fijado conservó el modelo sin corregir. Con las 13 zonas visibles en la réplica, la cámara ordenó 304/332 pares y la red 263/332. Quedaron fuera cuatro pares por visibilidad. El resultado de esta prueba auxiliar no modifica el T90.

## Qué impide recuperar los lentos

En el examen principal, de 336 lentos había 18 con cifra previa. De los 318 restantes, 15 no pasaron las comprobaciones iniciales de datos y tiempo. En los otros 303 se pudieron evaluar todas las condiciones. Varias fallan a la vez.

| Condición incumplida | Principal, de 303 | Réplica, de 301 |
|---|---:|---:|
| Puntuación conjunta de la red | 301 | 301 |
| Clasificador de apoyo | 300 | 295 |
| Confianza del motor de 67 | 298 | 289 |
| Mínimo de las tres redes | 240 | 245 |
| Residuo de color frente a la huella inicial | 120 | 123 |
| Diferencia de tiempos entre motores | 102 | 104 |

Estas condiciones se solapan. La tabla no cuantifica qué pasaría al retirar cada una. Una comparación sencilla sí se ejecutó. Al aceptar una sola estimación temporal con puntuación neural mayor de 0,50 y tiempo en rango, manteniendo las cifras previas, la cobertura subió a 441/672 y aparecieron **296 falsos positivos** en el principal. Con las protecciones quedaron 87/672 y 7 falsos positivos. Las salidas internas no son probabilidades calibradas.

En los 2.304 videos históricos de Capilar 67, la vía nueva añadió diez cifras, nueve aciertos, dos cifras lentas y un acierto lento, sin sumar falsos positivos a los 15 previos. Ese resultado favorable no se repitió para lentos en las manos nuevas. En la prueba independiente con luces activas desde el inicio se abstuvo por completo en 288 videos. Tampoco dio cifras por sí sola en los 1.024 del estudio de factores. No hay evidencia ahí de que sepa seguir dos velocidades en una misma mano.

**Siguiente hipótesis de trabajo.** Mantener un registro del cambio de color corregido y un segundo registro del detalle que se acaba de retirar. Entrenar explícitamente para conservar el contraste local cerca del cruce, con una señal de calidad que indique si el cambio sobrevivió a la cámara. Antes de emitir un tiempo, comprobar con videos emparejados que ese detalle no recupera también el destello. El subestudio lineal de esta ronda muestra el coste de hacerlo sin esa comprobación.

## Cómo se hizo

**Diseño.** Fable 5.2 y Gemini Neon revisaron el planteamiento. La revisión señaló que algunas perturbaciones del simulador comenzaban al retirar el dedo y podían revelar el inicio. Se agregó una prueba con luz y movimiento que comienzan con la cámara, tiempos de recuperación emparejados y una fuente blanca local. Se separó el aprendizaje del color del aprendizaje del reloj. Se comprobó además la corrección analítica a partir de ocho referencias externas y que las variantes se regeneraran sin depender del orden.

1. **Seguimiento.** El seguimiento de 67 detecta la retirada y conserva 13 zonas materiales. Se muestrean también 8 puntos periféricos, 15 de la falange y 4 cuadrantes de la escena. La red recibe 40 ternas de color por instante y una estimación de reposo. La rejilla es de 4 Hz sobre imágenes de 48 × 80. La referencia espacial previa se reconstruye retrospectivamente al identificar el tejido. Esta etapa requiere suficientes imágenes antes de presionar.
2. **Objetivo óptico.** En cada zona se integra la luz difusa de la piel del simulador bajo condiciones constantes, sin el reflejo fijo. Se ponderan las bandas de demora y se aplica una gamma de 2,2 tras la integración. Se comparan los colores en coordenadas del tejido, sin entregar a las redes la posición verdadera. La rama óptica estima la base, el cambio RGB, el déficit y una señal de error. Esa última señal carece de calibración clínica.
3. **Tres redes.** Una usa el instante actual. Las otras dos alcanzan hasta 0,50 y 0,75 s hacia atrás. Combinan cambios RGB, contrastes logarítmicos y componentes de luz lineal, neutra y relativa a la falange. Los gradientes de la pérdida temporal se cortan antes del reconstructor. Dos ramas temporales reciben también rasgos directos de la cámara. Esto limita la dependencia del reloj sin garantizar que toda pista de la simulación desaparezca.
4. **Decisión.** Solo se consideran abstenciones de 67. Se contrastan cinco retiradas posibles desplazando el origen detectado 0, ±0,10 y ±0,20 s. Se exige visibilidad, estabilidad, concordancia y margen ante detenciones. Se compararon 168 combinaciones en desarrollo. En la elegida se mezclan el estimador de árboles, el lineal, el de 67 y el nuevo temporal con pesos de 30 %, 35 %, 20 % y 15 %. El clasificador auxiliar y el regresor usan 256 árboles cada uno. Los datos de fusión son 618 rasgos de 2.112 videos del desarrollo de 67, con 704 cruces. La comprobación adicional de 128 manos solo podía vetar la selección.
5. **Decisión de uso.** Los archivos de pesos y código de lectura están identificados en `Politica.json`. El lector `Lector68.medir` conserva la decisión de 67, incluida su abstención, al no cumplirse los criterios. `candidato` reproduce el ensayo de investigación. `reconstruir` permite inspeccionar el color y oculta las muestras que no son visibles. La decisión corresponde al primer examen y quedó registrada antes de completar la réplica.

### Datos y reproducibilidad

El entrenamiento usó 672 manos y 5.376 películas, con otras 80 manos y 640 películas para elegir pesos. Se usaron 224 manos nuevas y 208 de desarrollo de 67 para la calibración, más 128 nuevas de comprobación. Los exámenes tienen un caso corto de 1,2 a 5,88 s y uno lento de 6 a 9,5 s por mano, con formas simple, doble o con pausa. Cada uno tiene un gemelo detenido. Se añade un control sin cambio de absorción y uno que no alcanza el umbral durante los 10 s. Las cohortes diagnósticas tienen sus propios protocolos. Las proporciones de casos se eligieron para someter el sistema a prueba. No estiman la frecuencia clínica.

Se comprobaron semillas, identificadores y hashes sin solapamientos entre particiones. Dentro del entrenamiento, cuatro pares de videos con etiquetas de cruce distintas tenían los mismos bytes. Los cuatro cruces programados superaban los 9 s. En el factorial hubo 1.021 MP4 distintos para 1.024 variantes. En cada examen hubo 2.016 archivos distintos. Si dos secuencias son idénticas, el lector solo puede dar la misma respuesta. La cuantización y la compresión limitan lo que cabe inferir de estas simulaciones.

- Las predicciones coincidieron antes de la separación de los gemelos. En 156 secuencias con la referencia fijada, cambiar el futuro, cortarlo o sustituir el pasado anterior a la ventana corta no alteró las salidas correspondientes. La identificación retrospectiva del tejido requiere observar parte de la retirada.
- Se regeneró una variante aislada de cada una de las 32 manos factoriales. En todas coincidió el hash.
- Se decodificaron de nuevo los 4.032 MP4 de ambos exámenes. La vía complementaria recibió la decisión previa congelada de 67 en cada archivo. Coincidieron las decisiones y tiempos con tolerancia de 0,001 s. En las nueve incorporaciones se repitió con el video truncado al instante de emisión y con una muestra menos. El primer corte reprodujo la cifra y el segundo produjo abstención.
- Se mantuvo cerrada la reserva 2.1.5. No se utilizaron videos personales para entrenar ni para seleccionar umbrales. Las simulaciones comparten un motor generativo. El cambio de semillas no prueba generalización a grabaciones humanas.

### Cómputo y privacidad

Se entrenaron tres variantes en paralelo, cada una con una GPU NVIDIA RTX PRO 6000 Blackwell Server Edition, 20 CPU virtuales y 80 GiB de RAM en Iowa. Cada una completó 10.800 lotes de 64. En total fueron 2.073.600 presentaciones, contando repeticiones. El mejor resultado en verificación apareció en los pasos 4.680, 2.520 y 2.520. Se conservaron esos pesos. La generación de videos, la fusión, las evaluaciones y la réplica se ejecutaron en el Mac.

El trabajo de GPU duró 151,9 s en el servicio. La estimación de **US$0,75** usa el tiempo de cliente más largo de 259,43 s para las tres tareas y 564,91 s de construcción. Se emplearon las tarifas de [Cloud Run](https://cloud.google.com/run/pricing) y [Cloud Build](https://cloud.google.com/build/pricing). Es una estimación de cómputo, sin confirmar cargo final, créditos, almacenamiento, transferencias ni impuestos. Se verificó la eliminación de los recursos temporales y la reversión de los cambios operativos del piloto. En la nube se procesaron datos sintéticos de puntos y etiquetas de entrenamiento y verificación, junto al código necesario.

### Ver una grabación propia en el Mac

En la carpeta de entrega, abre **Ver-Color-68.command**. Elige una toma vertical 9∶16. Este visor experimental procesa hasta los primeros 16 s del archivo. Debe verse el pulpejo descubierto antes de la presión. El lector necesita por lo menos tres muestras previas a 2,15 s antes de la retirada estimada. Una grabación que empieza con el pulpejo tapado puede ser ilegible para esta vía. Para la prueba conviene mostrar 1 a 2 s de reposo, aplicar el protocolo habitual y mantener la cámara quieta durante la observación posterior. El reloj de investigación termina a los 10 s de la retirada.

El visor local se limita a mostrar puntos y color estimado. Sin referencia ideal conocida, no informa T90 ni interpreta el estado clínico. Genera un HTML privado con fotogramas en `Capilar/build/r68/privado/`, con permisos de lectura y escritura del propietario. Se puede borrar al terminar. El archivo de inicio utiliza el repositorio y el entorno de Python presentes en este Mac. La aplicación Swift para iPhone se mantuvo sin cambios.

## Archivos de entrega

| Archivo | Contenido |
|---|---|
| Laboratorio.html | Cinco ejemplos interactivos, incluidos los 32 videos de una mano con dos evoluciones y 16 variantes ópticas |
| Evaluacion-68.csv y Replica-68.csv | Una fila por video de cada examen, con tiempos, errores y falsos positivos |
| Resultados.json y Replica.json | Comparaciones por duración, cámara, guante, número de dedos, condición y tipo de recuperación |
| Barreras.json | Primera condición incumplida y recuentos de todas las condiciones incumplidas, con solapamientos |
| Plan.md, Reloj.md, Replica.md y Contraste.md | Definiciones y orden de las pruebas |
| Politica.json, Entrenamiento.json y Nube.json | Configuración del candidato, firmas de modelos, evolución de entrenamiento y estimación de cómputo |
| Codigo-68.zip | Código y pesos de esta ronda para el repositorio de Capilar. Depende de módulos de rondas anteriores |

En los CSV, `T` es el tiempo simulado y queda vacío en los controles. `base` representa 67, `simple` la prueba con pocas protecciones y `color` la extensión candidata. `new` indica una lectura añadida y `newFP` un falso positivo nuevo. `at` y `onset` se expresan en segundos desde el inicio del archivo. La columna `color_seconds` es la estimación de T90 del candidato. Los archivos separados por condición contienen subconjuntos de los exámenes o pruebas auxiliares. No se deben sumar a los CSV principales.

## Reproducción técnica

Ejecutar con Bash desde `Capilar/Research/Color68` en el entorno del proyecto. Los pesos y resúmenes están en Git. El ensayo íntegro necesita los módulos anteriores y los resultados intermedios de 67 descritos en `../Zonas67/README.md`. Emplear una copia independiente si se vuelven a generar bancos. El códec y la plataforma pueden modificar los últimos decimales. Los comandos siguientes usan los pesos guardados y no crean recursos de nube.

```bash
export P="${P:-$PWD/../../../work/env/bin/python}"
. ./entorno.sh
"$P" -B pruebas68.py
"$P" -B banco68.py piloto entrena verifica ajuste limites examen camara desafio factores
"$P" -B muestras68.py piloto entrena verifica ajuste limites examen camara desafio factores
"$P" -B paquete68.py
"$P" -B reloj68.py crear puntos
"$P" -B referencia68.py piloto desarrollo67 ajuste limites
"$P" -B puente68.py
"$P" -B inferir68.py piloto desarrollo67 verifica ajuste limites causal
"$P" -B optica68.py piloto verifica ajuste limites
"$P" -B calibrar68.py fijar
"$P" -B evaluar68.py desarrollo67 ajuste limites
"$P" -B reproducir68.py desarrollo67 ajuste limites
"$P" -B referencia68.py historico examen camara desafio factores
"$P" -B inferir68.py historico reloj examen camara desafio factores
"$P" -B optica68.py examen camara desafio factores
"$P" -B evaluar68.py historico reloj examen camara desafio factores
"$P" -B reproducir68.py historico reloj examen camara desafio factores
"$P" -B reloj68.py comprobar
"$P" -B entregar68.py
"$P" -B contraste68.py fijar
"$P" -B replica68.py crear
"$P" -B replica68.py puntos
"$P" -B replica68.py evaluar
"$P" -B replica68.py resumen
"$P" -B contraste68.py replica
"$P" -B diagnostico68.py
"$P" -B visor68.py
"$P" -B pruebas68.py
NODE_PATH="$PWD/../../build/r46/check/node_modules" B="$PWD/../../build/r68" node verificar68.cjs ../../../outputs/Capilar-68/Laboratorio.html
```

El verificador de pantalla usa Chrome y playwright-core. El paso de fijación comprueba la identidad de la política ya registrada. Para reentrenar en otro experimento, el contenedor requiere `red68.py`, `entrenar68.py` y `build/r68/banco68.npz` en el mismo directorio, PyTorch 2.15.0 con CUDA 13.2, NumPy y google-cloud-storage. Las tres tareas usan índices de 0 a 2 en `CLOUD_RUN_TASK_INDEX`, un proyecto y un destino privado en `PILOTO_PROYECTO` y `PILOTO_SALIDA`. El verificador `paquete68.py --verificar` lee las salidas descargadas en `build/r68/gpu`. El reentrenamiento de la fusión se hace por separado con `combinar68.py` y scikit-learn. Reentrenar cambia las firmas y requiere una evaluación nueva.
