# Bancos de la serie 102–107

Cinco lotes consecutivos de desarrollo y una confirmación. Se conserva el [generador 82](../../Invariancia82/simulador/README.md) con semillas nuevas. La unidad de partición y comparación es la mano. Las variantes de una mano comparten tejido, cámara y operador. Cambian la trayectoria de recuperación y, en dos controles, un artefacto óptico localizado. Una mano de prueba y su homóloga de testigo son manos distintas.

| Lote | Prueba | Testigo | Manos | MP4 |
|---|---|---|---:|---:|
| 102 | 4600001–4600024 | 4600101–4600124 | 48 | 480 |
| 103 | 4601001–4601024 | 4601101–4601124 | 48 | 480 |
| 104 | 4602001–4602024 | 4602101–4602124 | 48 | 480 |
| 105 | 4603001–4603024 | 4603101–4603124 | 48 | 480 |
| 106 | 4604001–4604024 | 4604101–4604124 | 48 | 480 |
| 107 | 4605001–4605048 | 4605101–4605148 | 96 | 960 |

Se añaden dos [desafíos de intervención](../reto/README.md), con 96 manos para el cruce de luz y movimiento y 48 para el cruce de recuperación y deriva cromática. En total se generan 4.320 videos sintéticos con 480 semillas de mano. Los perfiles de evaluación permanecen separados de los bancos de aprendizaje.

## Composición de una mano

| Índice | Estado | Gemelo de referencia |
|---:|---|---:|
| 0 | Recuperación corta | — |
| 1 | Detención corta | 0 |
| 2 | Recuperación larga | — |
| 3 | Detención larga | 2 |
| 4 | Sin blanqueamiento | — |
| 5 | Activa sin cruce a los 10 s | — |
| 6 | Recuperación corta con rebote posterior al cruce | 0 |
| 7 | Recuperación larga con rebote posterior al cruce | 2 |
| 8 | Detención larga con brillo móvil | 3 |
| 9 | Detención larga con cambio cromático local | 3 |

Cada mano aporta dos T90 positivos simulados. Uno se sortea en [1,25, 4) s y otro en [4, 6), [6, 8) u [8, 9,5) s. Cada tiempo se repite con y sin rebote. La mitad de cada brazo corresponde a cada una de las dos cámaras. Por brazo y cámara hay cuatro manos por intervalo largo en los cinco lotes iniciales y ocho en 107. La composición busca probar el algoritmo en cada intervalo y no representa prevalencias clínicas.

El brazo testigo fija los factores de exposición y contraste tisular en 1. El brazo prueba reparte por igual los factores de contraste 2, 3,25 y 4,5. En 102–106 la exposición se reparte por igual entre 0,88, 1,16, 1,48 y 1,80. En 107 el procedimiento heredado asigna seis manos por cámara a cada uno de los tres primeros niveles y tres por cámara tanto a 1,80 como a 2,10. La comparación entre brazos combina los efectos de la composición de las manos y los del contraste y la exposición.

## Integridad y alcance

El archivo local `build/ciclos102/sets.json` establece la asignación antes de generar películas. Para cada mano se comprueban los diez MP4 y los prefijos decodificados en los seis pares. Solo después se publica el manifiesto numérico. Las observaciones de los 150 puntos se extraen desde el video. Se conservan los archivos sin perfil mediante la codificación vacía del extractor. El sello `ready.json` identifica los dos manifiestos y la referencia de déficit de 38 ventanas. La publicación de los perfiles compactos y del color de referencia ocurre por separado.

La [auditoría de los seis lotes](Integridad.json) coteja claves, semillas y SHA-256 con los manifiestos históricos disponibles en r74–83, las series 84–89, 90–95 y 96–101, y los retos previos de 90 y 96. La [auditoría conjunta](IntegridadGlobal.json) incluye además los dos desafíos nuevos y contrasta el número de perfiles y la igualdad del déficit estimado por el simulador en ambos archivos de referencia. La independencia por semilla no acredita independencia anatómica ni generalización clínica. Todas las imágenes proceden de familias de generadores relacionadas.

### Prefijos de imagen y ventanas de color

[Prefijos.json](Prefijos.json) informa sobre las observaciones de cada par de versiones con y sin artefacto. Se comprueban el reposo, las marcas de retirada y las ventanas terminadas antes del primer fotograma distinto. Para el centro 0,50 + 0,25 × j s se exige que el borde posterior 0,625 + 0,25 × j s desde la retirada estimada no rebase dicho fotograma. Se comparan sin tolerancia numérica las 150 muestras de RGB y calidad almacenadas por el extractor, sin consultar sus decisiones. Los resúmenes de error y adelanto contienen la mediana, el percentil 95 y el máximo por pareja. El núcleo comprende los primeros 13 puntos. Se cuentan aparte las parejas con un perfil ausente o distinto inicio.

Una diferencia previa indicaría que cambió alguna etapa anterior al reloj. La igualdad solo aporta evidencia para las perturbaciones examinadas. La captura completa condiciona la segmentación y la prueba de visibilidad. Además los lectores heredados pueden incorporar información posterior. Para evaluar un lector en tiempo real habría que repetir el procedimiento desde los fotogramas disponibles a cada instante, con una regla explícita para decidir si la observación es suficiente.

### Qué significa una ausencia de perfil

[Ausencias.json](Ausencias.json) distingue los filtros de entrada de la posterior decisión de estimar el T90. Se vuelve a decodificar cada MP4 con datos de entrada vacíos, se comprueba su huella y se repite únicamente la segmentación y el seguimiento anatómico de entrada. No se consulta ningún dictamen del T90. El filtro de reposo de `reposo69.points` exige al menos seis fotogramas basales y tres de cuatro muestras espaciadas con visibilidad media estimada mayor de 0,55. La etiqueta «reposo oculto» significa que el filtro rechazó el reposo. Por sí sola no demuestra que el dedo estuviera realmente tapado o que la mano fuera imposible de seguir. `baselineFrames` y `visibleSamples` permiten separar la duración de la visibilidad.

## Comprobación local de los ocho bancos

Se comprobaron 4.320 claves y 4.320 huellas SHA-256 distintas en 480 manos, 260 con guante. Ninguna de las semillas o huellas coincide con las 5.322 semillas y 38.188 huellas históricas cotejadas. En los seis lotes principales se preservó el prefijo de cada uno de los 2.016 pares protegidos. Todos presentaron alguna diferencia de imagen posterior.

La prueba de prefijos de color abarca 672 pares de detención y perturbación óptica de los lotes principales y 96 pares simétricos del desafío de deriva. Seis pares carecían de perfiles. Los 762 pares evaluables tenían el mismo origen y las mismas muestras de reposo. Las 19.601 ventanas completas anteriores a la primera diferencia de imagen coincidieron exactamente en RGB y calidad de los 150 puntos.

El extractor produjo 4.300 perfiles. Las 20 ausencias se reprodujeron con sus mismas causas operativas. Ninguna falló al ubicar la ventana de retirada. Ninguna se eliminó del banco.

| Lote | Disponibles / total | Motivo de la ausencia |
|---|---:|---|
| 102 | 480 / 480 | — |
| 103 | 470 / 480 | 10 por visibilidad del reposo |
| 104 | 480 / 480 | — |
| 105 | 480 / 480 | — |
| 106 | 480 / 480 | — |
| 107 | 954 / 960 | 6 por pérdida de seguimiento |
| Foco y movimiento | 768 / 768 | — |
| Deriva cromática | 188 / 192 | 4 por visibilidad del reposo |

Las diez tomas de la mano 4601022 disponían de 40 fotogramas basales y las cuatro de la mano 4800040 tenían 31. En ambas manos el rastreador calificó como visibles cero de cuatro muestras de reposo. En cambio, las dos manos afectadas de 107 superaron las cuatro muestras basales. El filtro posterior exige al menos un 90 % de las 37 muestras de seguimiento con visibilidad media superior a 0,55. La mano 4605012 alcanzó 33 de 37 (89,2 %) en los índices 2, 3, 7, 8 y 9. La mano 4605023 alcanzó 29 de 37 en el índice 5. Los campos `visibleAfter` y `samplesAfter` permiten comprobarlo. No se alteraron los umbrales. Cinco rechazos de una misma mano a una ventana del mínimo de 34 justifican estudiar la continuidad del seguimiento y la localización temporal de sus pérdidas en un banco posterior.

## Reproducción

Se necesitan el repositorio completo, las dependencias históricas y el simulador local. Desde esta carpeta, definir P como ruta absoluta a Python con esas dependencias y ejecutar en una copia separada.

```sh
. ./entorno.sh
"$P" -B sets102.py
"$P" -B integridad102.py --diseño
"$P" -Bu banco102.py
"$P" -B integridad102.py
"$P" -B controles102.py -v
```

El coordinador utiliza doce trabajadores y procesa un lote cada vez. Es reanudable a partir de las manos ya publicadas. Tras generar los dos desafíos y referencias conforme a la [guía de retos](../reto/README.md), extraer los perfiles y completar las comprobaciones.

```sh
cd ..
. ./entorno.sh
"$P" -B extraer102.py 102 103 104 105 106 107 estres deriva
cd simulador
. ./entorno.sh
"$P" -B prefijos102.py
"$P" -B ausencias102.py
"$P" -B ausencias102.py --repeat
"$P" -B integridadGlobal102.py
```
