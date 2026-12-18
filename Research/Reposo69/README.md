# Capilar 69 · El color de reposo del pulpejo

17 de diciembre de 2026 · Laboratorio de investigación · Resultados en video simulado

**La referencia mejoró. La ganancia independiente de cobertura fue pequeña.** En 1.536 videos de 256 manos nuevas, 69B añadió tres cifras válidas sobre 512 recuperaciones, una ganancia de 0,59 puntos porcentuales. Las tres tuvieron error absoluto inferior a medio segundo. No se observó ningún falso positivo añadido. Las tres proceden del grupo general, en recuperaciones de menos de seis segundos y sin guante. Queda pendiente demostrar mejora con otra óptica, en casos lentos y en personas.

La referencia de investigación sigue siendo Capilar 67. Ni la aplicación Swift ni el prototipo de iPhone se modificaron. En el adaptador, `medir` conserva la decisión previa y `candidato` permite estudiar la extensión tras una abstención. Se mantienen las decisiones, los tiempos y también los errores previos. El objetivo de error inferior a medio segundo sigue pendiente para el lector completo. No hay validación clínica.

## La prueba que decide

El protocolo de 69B se fijó tras detectar un error de 69A. Se congelaron la regla nueva y los archivos de la anterior. El segundo banco permaneció separado por semilla de mano. Cada mano generó dos cruces y cuatro controles que comparten anatomía y cámara. Se repitió primero el lector de referencia en todas las manos con propuestas y después en el banco entero.

| Prueba independiente | Referencia 67 | Con 69B |
|---|---:|---:|
| Cifras válidas de 512 cruces | 43 | 46 |
| Cobertura | 8,40 % | 8,98 % |
| Error absoluto inferior a 0,5 s | 27 de 43 | 30 de 46 |
| Proporción de aciertos entre cifras válidas | 62,8 % | 65,2 % |
| Error absoluto medio | 0,546 s | 0,534 s |
| Falsos positivos en 1.024 controles | 2 | 2 |
| Cifras válidas en 256 cruces lentos | 7 | 7 |

El incremento exacto es 3/512, redondeado a 0,59 puntos porcentuales. El intervalo percentil del 95 % para la diferencia de cobertura, con 4.000 remuestreos pareados por mano, va de 0 a 1,37 puntos porcentuales. No se puede asegurar que la ganancia se reproduzca en otro grupo. Los dos falsos positivos anteriores corresponden a detenciones. El total de cifras emitidas pasó de 45 a 48, incluidas esas dos. En la serie general las cifras válidas subieron de 19 a 22. En la de óptica distinta se mantuvieron en 24.

El archivo `Banco-independiente.csv` permite comprobar cada decisión. `Comparacion.csv` muestra 69A en las 6.144 películas iniciales. `Exploracion-69B.csv` aplica el veto posterior a esas mismas películas. `Confirmacion-69B.csv` permite contrastar ambas variantes en el banco nuevo.

En las tres cifras nuevas, los valores simulados fueron 3,74, 3,41 y 2,58 s. Los tiempos informados fueron 4,10, 2,93 y 2,35 s, respectivamente. Los errores absolutos fueron 0,354, 0,476 y 0,226 s, con media de **0,352 s**. Dos corresponden a presiones de cinco segundos y una a tres segundos. Las tres están cerca del objetivo, con una a solo 24 ms del límite. Las otras dos propuestas ya aceptadas por el lector previo se conservaron.

El veto de 69B tuvo un coste. En este banco 69A habría agregado cinco aciertos y tampoco produjo errores nuevos. No se ha demostrado que 69B tenga mejor especificidad poblacional. En 256 manos sin falsos positivos nuevos, el límite superior unilateral exacto del 95 % para presentar al menos uno por mano es aproximadamente 1,16 %, suponiendo manos independientes del mismo generador. Los cuatro controles de cada mano están correlacionados. El resultado no implica riesgo cero en el uso real.

## Qué se observa

1. El archivo puede durar hasta 40 s. Se leen las marcas de presentación de los cuadros. El módulo exige una toma vertical 9∶16, suficiente continuidad, un pulpejo descubierto y un intervalo de presión reconocible. Se usa una sola maniobra por video. Si el tejido se vuelve a ocultar, se rechaza ese episodio. Conviene conservar entre 1 y 2 s de reposo al inicio y diez segundos tras comenzar a retirar el operador.
2. La detección separa la entrada del operador, la estabilidad de la presión y la salida. Busca el primer movimiento persistente respecto de la posición de contacto. El instante de primer blanqueamiento visible no define el inicio. La presión puede durar 1,5, 3, 5 o 10 s en este banco. Tiempo de compresión y T90 son variables independientes.
3. La referencia procede de muestras anteriores a la entrada, con margen y prueba de visibilidad. Se proyectan retrospectivamente las trece zonas. La posición precontacto se supone relativamente estable. El seguimiento posterior se reancla a los contornos del dedo. Solo se acorta la parte central oculta para el rastreador de 4 Hz. El tiempo real se conserva en el reloj de retirada y en las ventanas de color.
4. El motor integra hasta 30 muestras por segundo en ventanas de 250 ms. Las tres redes observan color crudo con contraste logarítmico y a* aproximado, reconstrucción difusa de 68 y una combinación con anillo y falange. La conversión supone sRGB y D65. El RGB de cámara carece de calibración instrumental. Volver al verde inicial por sí solo no certifica un T90.
5. La verdad sintética es la primera recuperación ponderada del 90 % de la huella. Se exige una señal visible en varias zonas, coherencia con el reposo y acuerdo temporal. Los tres relojes deben quedar como mínimo 0,45 s antes del cierre de 9,90 s. Se informa su mediana después de observar la ventana completa. La dispersión y la escala aprendida son índices internos de error, sin interpretación de intervalo clínico. El costo de esperar es que un video que finaliza antes de 9,9 s tras la retirada no recibe este rescate.
6. Un acierto requiere una cifra válida con error absoluto estrictamente menor de 0,5 s. Es falso positivo emitir en un control o antes del cruce real. Una cifra comunicada después del cruce pero imprecisa cuenta como válida y falla el objetivo de exactitud. La cobertura usa como denominador los cruces, nunca todos los archivos.

## Origen de la corrección

En 2.112 videos con presión variable se reconstruyó el criterio antiguo de referencia, usando la misma retirada estimada. La ventana previa a retirada menos 2,15 s incluía al operador. El nuevo muestreo excluyó todos los cuadros posteriores al inicio de la entrada en este ensayo. Son muestras de tasas distintas y con un margen conservador. El cálculo es una comparación de reglas de referencia, no una repetición de todo el lector 68.

| Presión | Videos | Contacto en la referencia anterior | Contacto con 69 | Mediana de tiempo posterior antes disponible, hasta 10 s |
|---|---:|---:|---:|---:|
| 1,5 s | 606 | 0 de 3.588 | 0 de 23.016 | 10 s |
| 3 s | 600 | 3.114 de 6.996 | 0 de 21.570 | 10 s |
| 5 s | 606 | 7.998 de 11.940 | 0 de 22.044 | 8,82 s |
| 10 s | 300 | 9.966 de 11.940 | 0 de 11.208 | 3,78 s |

El lector logró seguimiento en 2.097 de los 2.112 videos. El error medio de retirada fue de 0,012 s y su percentil 95 fue de 0,033 s. El centro inferido se desvió una mediana de 0,93 píxeles en la rejilla de 48 × 80. En ocho videos la distancia superó cinco píxeles, con máximo de 15,91. Ninguno recibió una cifra añadida. Un buen inicio y una referencia descubierta aún permiten equivocarse de tejido.

## Lo que se aprendió del fallo

La primera política, 69A, produjo una cifra falsa de 2,55 s para un gemelo detenido al 89,5 %. La presión duraba diez segundos, sin guante y con exposición automática. El centro estaba a 0,99 píxeles del objetivo. El aumento verde observado entre 0,75 y 1,25 s respecto al reposo fue de 1,05 niveles, mientras que la reconstrucción estimaba 7,67. La desviación del verde en la cola fue 0,69. La separación óptica seguía siendo ambigua.

La regla de 69B exige que el aumento verde inicial y su caída posterior superen cuatro veces el ruido tardío, con un mínimo de medio nivel para estimar el ruido. Es una protección de ingeniería. No representa una probabilidad de error. Este caso motivó el cambio y quedó excluido de la confirmación.

| Primer banco, uso exploratorio para 69B | Válidas sobre 2.048 cruces | Cobertura | Aciertos | FP | Error medio |
|---|---:|---:|---:|---:|---:|
| Referencia 67 | 253 | 12,35 % | 155 | 27 | 0,570 s |
| Con 69A | 271 | 13,23 % | 172 | 28 | 0,549 s |
| Con 69B | 270 | 13,18 % | 171 | 27 | 0,550 s |

El primer banco contiene 2.112 videos nuevos y 4.032 históricos. En los históricos 68 había logrado 181 cifras válidas y 108 aciertos con 17 falsos positivos. Con 69B se obtuvieron 182, 110 y 17 respectivamente. En los 2.112 nuevos se pasó de 81 a 88 cifras, y de 54 a 61 aciertos con los mismos diez falsos positivos. Uno de esos diez fue una emisión previa al cruce. Las siete cifras nuevas correspondieron a rellenos cortos. En los 352 lentos se mantuvieron 17 cifras y diez aciertos. Los 352 controles adicionales de estrés incluyen 96 sin reposo, 96 recontactos, 96 videos recortados y 64 detenciones suaves. La extensión se abstuvo en todos.

## Qué cambia al aislar cada componente

En los 2.112 videos de presión variable, la vía 69A aislada produjo los resultados siguientes, sin sumar el lector anterior. Las condiciones comparten clips. La fila de toque emplea el centro conocido con un desplazamiento fijo de un píxel. Representa una prueba de sensibilidad. No hay estudios de uso del toque real.

| Variante | Cifras válidas | Aciertos | FP |
|---|---:|---:|---:|
| Misma duración y referencia antigua | 14 | 11 | 1 |
| Referencia corregida, 4 Hz | 20 | 16 | 1 |
| Referencia corregida, 15 Hz | 20 | 18 | 1 |
| Referencia corregida, hasta 30 Hz | 20 | 18 | 1 |
| Centro de toque simulado | 12 | 9 | 0 |
| Redes sin protecciones y con puntuación media positiva | 425 | 192 | 273 |

La frecuencia de 15 Hz obtuvo los mismos totales que 30 Hz en esta prueba. De las 21 emisiones de cada versión coincidieron 20 clips. El cambio medio absoluto de la cifra entre los 20 comunes fue de 0,014 s, con un máximo de 0,041 s. Una película entró y otra salió. Falta medir el costo en iPhone. Entre los 704 cruces de este banco, los principales motivos para no rescatar una abstención fueron desacuerdo temporal (326), discrepancia entre cola y referencia (133) y registro inestable (65).

Se comparó también la ordenación del verde tardío entre recuperaciones lentas y sus gemelos detenidos. En las parejas con amplitud verde inicial superior a un nivel en ambos miembros quedaron 180 de 192 y 151 de 160 manos. Normalizar por amplitud propia mantuvo la concordancia intramano del 92,2 % y 90,1 %. Entre manos distintas el verde normalizado se quedó cerca del 52 % y la reconstrucción alcanzó 58,6 % y 60,8 %. La diferencia entre pares controlados es mucho más sencilla que la decisión en una mano desconocida.

## Entrenamiento y límites

Los datos de aprendizaje y selección fueron 2.688 videos de 448 manos y 384 de otras 64. Las pérdidas enmascararon 24 entradas sin seguimiento de entrenamiento. Otras 192 manos calibraron la regla y 112 probaron sus límites. Se generaron trayectorias simples, dobles y con pausa. La auditoría contó 12.976 MP4 distintos de 2.184 semillas, incluidos los históricos, los de aprendizaje y los controles. Se reprodujeron individualmente 55 casos seleccionados. Se conservaron las decisiones y el reposo al truncar al plazo y al alterar lo posterior. La mayor diferencia de tiempo entre CPU y lotes con Metal fue de 0,0011 s. Una comparación inicial con tolerancia de 0,0002 s falló. Se verificaron las decisiones exactas y una tolerancia numérica inferior a un cuadro de 30 Hz sin cambiar el modelo. La variación de amplitud es un escenario de sensibilidad. No equivale a medir temperatura, fuerza, concentración de hemoglobina ni perfusión clínica. Una semilla nueva representa otra simulación y no garantiza un sujeto humano distinto ni una textura anatómica inédita.

Tres NVIDIA RTX PRO 6000 de Cloud Run ejecutaron 7.200 pasos cada una y entrenaron 1.010.917 parámetros por red. La pérdida en manos de selección favoreció los pasos 720, 840 y 840. Los lotes enviados contenían números derivados de simulaciones y etiquetas docentes. Ningún video personal se usó para entrenamiento ni se transfirió. La creación, descarga y eliminación se verificaron. La estimación conservadora de cómputo se basa en [Cloud Run](https://cloud.google.com/run/pricing) y [Cloud Build](https://cloud.google.com/build/pricing), usando el tiempo de espera del cliente para las tres tareas y la compilación. Aproximadamente US$0,67 antes de red, almacenamiento, impuestos o créditos. La factura y el saldo efectivo no se verificaron.

Fable 5.2 en modo máximo revisó la censura, los controles y la coherencia entre el reloj aceptado y el informado. Gemini Neon con esfuerzo extraalto señaló el problema de convertir retardos de cuadros en segundos, recomendó separar observación rápida y lenta y contrastar el tejido con la falange. Ambos revisaron material técnico simulado. Las mediciones proceden de ejecutar el código.

## Uso local y reproducción

Abrir **Capilar-69.html** para explorar el fallo, un rescate y una abstención. El control de tiempo mueve las imágenes observadas en la rejilla de análisis. Cada punto del gráfico representa una media temporal en su ventana. La imagen mostrada corresponde al cuadro central. Los ejemplos están seleccionados para explicar el mecanismo.

En el Mac de desarrollo, **Ver-Reposo-69.command** permite elegir un archivo y usar centro automático o un clic en el pulpejo de reposo. Muestra fases y color. El T90 experimental está reservado a las simulaciones. La versión de consola admite `--video ruta` y `--tocar`. No hay subida de archivos.

Los módulos se ejecutan desde `Research/Reposo69`. Se requieren los componentes previos y el entorno del proyecto. Los videos generados, los bancos anteriores y las credenciales operativas se mantienen fuera de Git. Los pesos versionados permiten repetir la inferencia sin iniciar recursos de nube. El proceso de comparación contra 67 requiere sus archivos locales de investigación.

```bash
P="$PWD/../../../work/env/bin/python"
. ./entorno.sh
"$P" -B banco69.py piloto entrena verifica ajuste limites examen replica estres
"$P" -B muestras69.py piloto entrena verifica ajuste limites examen replica estres
"$P" -B muestras69.py h-examen h-camara h-desafio h-otra h-otra_camara h-otro_giro
"$P" -B comparar69.py piloto examen replica
"$P" -B banco_lectura69.py piloto verifica ajuste limites examen replica estres h-examen h-camara h-desafio h-otra h-otra_camara h-otro_giro
"$P" -B retos69.py --generar
"$P" -B retos69.py
"$P" -B evaluar69.py
"$P" -B confirmar69.py --generar
"$P" -B confirmar69.py --leer
"$P" -B contrastar69.py --anteriores
"$P" -B contrastar69.py
"$P" -B completo69.py
"$P" -B pruebas69.py
"$P" -B pruebas69.py --segunda
"$P" -B repetir69.py
"$P" -B huella69.py
"$P" -B entregar69.py
```

Los módulos `calibrar69.py` y `confirmar69.py --cerrar` se ejecutaron una vez. No sobrescriben reglas cerradas. `paquete69.py` exporta exclusivamente las particiones de aprendizaje. `entrenar69.py` requiere CUDA, el índice de tarea de Cloud Run y el destino temporal de resultados configurados en el proyecto autorizado. No ejecutar sobre un banco de prueba. El verificador de interfaz requiere Chrome y playwright-core.
