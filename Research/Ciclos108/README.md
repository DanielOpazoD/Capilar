# Capilar 108–112 · Qué puede resolver el video

**Se mantiene el lector 85 como referencia de investigación.** El 110 pasó la confirmación principal frente al 85, pero conservó un falso por deriva cromática que el 82B evitó. El [criterio de seguridad](Protocolo.md) exige no añadir falsos frente a ambos. El [dictamen](r113/Dictamen.json) es negativo. Las aplicaciones de iPhone y macOS siguen intactas. Ninguna cifra representa validación clínica.

[Abrir laboratorio interactivo](Panel.html) · [Tablas por duración y lector](Tablas.md) · [960 decisiones](r113/Comparacion.csv) · [Auditoría](verificar.py)

## Confirmación en 96 manos nuevas

| Medida | Capilar 85 | Candidato 110 |
|---|---:|---:|
| Cifras válidas entre 384 recuperaciones | 120 (31,3 %) | 122 (31,8 %) |
| Aciertos entre cifras válidas | 103 (85,8 %) | 108 (88,5 %) |
| Aciertos entre todas las recuperaciones | 26,8 % | 28,1 % |
| Error absoluto medio entre cifras válidas | 0,266 s | 0,261 s |
| Falsos en 576 controles | 1 | 1 |
| Cifras desde 6 s | 15/128 | 17/128 |
| Aciertos desde 6 s | 11/128 | 13/128 |
| Error medio desde 6 s entre cifras válidas | 0,405 s | 0,321 s |

Las dos nuevas admisiones fueron recuperaciones lentas con rebote. Para 7,19 s se estimaron 7,68 s y para 7,89 s se estimaron 8,43 s. Solo la primera cumplió el margen de medio segundo. Entre las 120 cifras previas se ganaron seis aciertos y se perdieron dos. [Descomposición por tipo de cambio](r113/Componentes.json).

El cambio del error medio global fue −0,005 s. Su intervalo descriptivo del 95 % por remuestreo de manos fue de −0,028 a +0,019 s. En los lentos fue de −0,136 a −0,012 s, con muy pocas mediciones. En un brazo el error global empeoró de 0,257 a 0,261 s y se acertaron menos pares completos. En el otro bajó de 0,285 a 0,261 s. El efecto no se replicó de forma uniforme. La mayor dificultad continúa en 8 a 10 s, con solo cuatro cifras y tres aciertos de 64 recuperaciones. En total, de 262 abstenciones en recuperaciones, solo ocho se debieron a la ausencia de perfil.

## Qué impidió adoptar el 110

| Examen | Aciertos 85 → 110 | Falsos 82B | Falsos 85 | Falsos 110 |
|---|---:|---:|---:|---:|
| Principal, 960 videos | 103 → 108 | 1 | 1 | 1 |
| Foco y movimiento, 768 videos | 70 → 71 | 3 | 3 | 3 |
| Deriva cromática, 192 videos | 13 → 14 | 0 | 1 | 1 |

En la mano simulada 5100041 se detuvo el relleno. Con luz original los tres lectores se abstuvieron. Al cambiar únicamente la luz, el 82B se abstuvo, el 85 informó 4,55 s y el 110 corrigió esa cifra a 4,25 s. El primer fotograma distinto aparece a los 4,33 s. El anuncio se hizo a los 9,9 s. Dar una fecha anterior a la perturbación no demuestra que esta no influyera.

El voto final de cruce del 110 pasó de 19,3 % a 33,4 %. La regla heredó la admisión del 85 incluso con esa evidencia débil. Este es un error del proceso de decisión que mejorar la fecha por sí solo no resuelve. [Datos de las curvas](r113/Ejemplo.json) · [Original](r113/testigo0.mp4) · [Con deriva](r113/testigo1.mp4).

## Qué probaría después

1. Reexaminar **la existencia del cruce antes de corregir la fecha**, incluso en lecturas heredadas. Contrastar el pulpejo con varias referencias y repetir el cálculo usando solo las ventanas anteriores al cambio de luz. Conservar una abstención si el supuesto cruce desaparece al cambiar de referencia. Medir también cuántos aciertos previos se pierden.
2. Distinguir en la captura cuándo la saturación de un canal o la compresión ocultan el cambio que se quiere medir. Comparar grabaciones simultáneas con exposición fija y automática, conservando una señal de referencia independiente. No elegir el umbral con estas dos tomas.
3. Reservar manos nuevas y evaluar por cámara y por sujeto. El protocolo debe incluir mediciones lentas, detenciones, rebote y controles de iluminación. Mantener el T90 y el horizonte de 10 s. No declarar un cruce cuando solo puede sostenerse un intervalo.

## Qué se midió

Cada cruce es el primer retorno al 90 % de la recuperación simulada en el pulpejo comprimido. El reloj comienza al iniciarse la retirada. Se observa hasta 10 segundos. Las nuevas cifras se deciden a los 9,9 s desde la retirada estimada. El tiempo anunciado para el cruce es retrospectivo. La detección del dedo, el registro y los lectores anteriores pueden usar el video completo. No se ha demostrado funcionamiento en directo.

Un acierto requiere error absoluto inferior a 0,50 s. Una cifra en un control o anunciada antes del cruce real cuenta como falsa. Un error de tiempo de 0,50 s o más en una cifra válida cuenta como fallo de precisión. En las tablas se distinguen cobertura, aciertos entre cifras válidas y aciertos sobre todas las recuperaciones. Una abstención no suma un acierto. Además, exigimos que no aparezca ningún falso nuevo por identidad. Compensar un falso nuevo eliminando otro incumple el criterio.

El [protocolo](Protocolo.md) se fijó antes del primer examen. El [análisis secundario](AnalisisSecundario.md) separa aperturas y correcciones desde antes de la confirmación. El 113 identifica el examen final. No hay una sexta arquitectura seleccionada con sus resultados.

## Cinco ciclos

### 108 · ¿La imagen contiene la respuesta?

En 192 trayectorias históricas, el paso de 89 a 90 % modificó el color en una mediana de 0,161 niveles RGB de 255. Tras redondear, solo un par tuvo idénticos los 39 componentes. Una ganancia común por canal reducía la diferencia mediana a 0,029. Si se permiten ganancias independientes por canal y zona, la iluminación simulada puede reproducir exactamente el cambio. [Supuestos y resultados del experimento](r108/README.md).

Una prueba de estrés nueva mostró el problema en video. Dos versiones de una misma mano terminaban en 90,80 % y 89,77 %. Solo la primera cruzaba, a los 9,47 s. De 462 fotogramas RGB, únicamente los últimos 21 diferían y por un máximo de un nivel. Tras H.264 en YUV420p y CRF 27 los dos MP4 fueron **idénticos byte por byte**. Con CRF 18 se distinguieron 19 fotogramas. El codificador también puede introducir diferencias artificiales. El experimento no establece una configuración óptima para teléfonos. [Contraste de compresión](simulador/README.md#contraste-posterior-de-compresión) · [A](r113/gemelo0.mp4) · [B](r113/gemelo1.mp4).

### 109 · ¿Qué zona sirve de referencia de luz?

Separamos ocho puntos del halo y quince de falange. Sobre cada perfil temporal se agrupan 127 puntos interiores en trece celdas. En la prueba de independencia, modificar la referencia externa excluida dejó exactamente iguales todas las salidas de cada rama pura. Eso verifica la implementación, no la independencia fisiológica. En desarrollo hubo 40 admisiones adicionales fuera de su lote de entrenamiento, de las que 33 acertaron y una fue falsa. Se bloquearon todas. En 480 videos nuevos conservó las decisiones del 85. [Regla y crítica de Neon](r109/Hipotesis.md) · [Prueba de las ramas](r109/Contraste109.json).

### 110 · ¿Aporta algo la vecindad del tejido?

Se compararon cuatro grafos con igual número de parámetros. En 472 perfiles del lote inicial, mezclar las posiciones durante la lectura empeoró la puntuación de Brier final del conjunto de 0,124 a 0,145. Una puntuación menor indica que el voto se acercó más a la etiqueta. La variante anatómica reconstruyó mejor el color que la variante sin vecinos, pero su fecha directa tuvo mayor error. El conjunto también usa señales anteriores. No podemos atribuir el avance del lector únicamente a la geometría.

La regla corrigió parcialmente las fechas existentes y añadió una medición acertada. De 61 fechas válidas revisadas, 36 mejoraron en error absoluto. Tres pasaron a ser aciertos y tres dejaron de serlo. El error medio del conjunto bajó de 0,274 a 0,248 s. El intervalo descriptivo del cambio abarcó de −0,063 a +0,014 s. Se mantuvieron tres falsos y solo ocho cifras entre 64 recuperaciones desde 6 s. [Descripción](r110/Hipotesis.md) · [Contraste](r110/Contraste110.json).

### 111 · ¿Pueden equivocarse juntos los dos relojes?

Un reloj estima cuánto tiempo ha pasado desde la recuperación. El otro localiza el cruce con una red recurrente que recibe cromaticidad y cambios entre ventanas. Usan los mismos píxeles y parámetros distintos. Un estimador de riesgo posterior se ajusta con predicciones de redes que no entrenaron en esas manos. Se inspecciona también qué cambia al atenuar un canal durante el entrenamiento. [Plan y límites](r111/Hipotesis.md) · [Resultados del acuerdo](r113/Acuerdo.json).

En la confirmación hubo 376 recuperaciones con perfil. En 124 las fechas internas discreparon menos de 0,25 s. En 32 de esas 124 **ambas fallaron por 0,50 s o más**. A igual selección de 187 perfiles estratificados por duración y calidad, priorizar acuerdo dejó 58 fallos simultáneos y priorizar el riesgo estimado dejó 36. El reloj directo falló en 69 de 187 con ambas selecciones. El estimador identificó parte del error compartido, sin aumentar los aciertos de ese reloj. El lector del 111 se había descartado al subir el error en las seis fechas lentas de su lote de 0,218 a 0,226 s.

### 112 · ¿Se parecen las grabaciones disponibles a la simulación?

Se analizaron localmente dos ejemplos conocidos, uno de presión directa y la [demostración pública de I‑MICRO](https://link.springer.com/article/10.1186/s13063-020-04549-y#MOESM1) con guante y lámina transparente. Ninguno tiene T90 independiente. Se conservaron 229 de 240 pares históricos con geometría comparable. En la demostración pública, mover la referencia proximal cambió la señal en 3,76 unidades, frente a medianas de 0,64 y 0,63 simuladas. El movimiento global era comparable. La posición del testigo óptico puede importar aunque el dedo esté quieto. [Método, fuentes y límites](real/README.md).

En una intervención separada sobre 954 perfiles históricos, elevar el canal rojo en 25 % y recortar en 255 redujo el contraste temporal del rojo aproximadamente 28 % frente a la misma ganancia sin límite. En el 109 el error de fecha directa pasó de 0,865 a 1,017 s en las 382 recuperaciones con perfil. Esto mide el efecto del recorte después del seguimiento. No es la exactitud del programa sobre grabaciones reales. [Protocolo de recorte](r112/Hipotesis.md) · [Resultados de los tres modelos](Tablas.md).

## Cómputo

El [registro de la nube](Nube.json) documenta 36 redes, 108.000 pasos y hasta seis GPU NVIDIA L4 simultáneas. El cómputo estimado de esta serie fue USD 1,26 contando preparación y esperas, y el acumulado desde el 77, USD 15,14. No son importes facturados ni un saldo de créditos verificado. Se eliminaron los recursos temporales y se comprobaron servicios y permisos.

## Alcance y reproducción

Se repitió el análisis desde los 960 MP4 individuales de confirmación, incluyendo los casos sin perfil. Se reprodujeron las 960 decisiones de emisión o abstención. La mayor diferencia numérica del T90 fue inferior a 0,000001 s. Es una prueba de consistencia informática. [Registro por archivo](r113/RelecturaCompleta.json).

* Las redes profundas usaron 6.968 perfiles históricos de 718 manos. Otros 480 perfiles se emplearon para elegir época. La calibración local empleó 6.672 perfiles de las series 96–107. Las antiguas confirmaciones se consideran desarrollo. Se excluyó la reserva 2.1.5.
* [Integridad](simulador/IntegridadGlobal.json) cubre 3.360 tomas nuevas de 384 manos simuladas disjuntas, 187 con guante. Hay 3.359 archivos distintos por contenido. Hubo 3.319 perfiles y 41 ausencias en ocho manos, 27 por pérdida de tejido y 14 por retirada discordante. Todas las tomas cuentan en la evaluación. La red recibe 38 ventanas de 244 variables disponibles y selecciona solo las necesarias. Se comprobó la invariancia al sustituir las ventanas futuras. El seguimiento sigue siendo retrospectivo.
* La nube recibió datos sintéticos. Se consultó a Gemini 4 Neon con esfuerzo xhigh sobre cada hipótesis. Se conservan los textos en cada carpeta de ciclo. Son críticas del diseño, no replicaciones independientes. Los ejemplos del panel fueron seleccionados después de la evaluación.
* El paquete permite abrir [Panel.html](Panel.html) sin red, inspeccionar las [tablas](Tablas.md) y repetir la auditoría con Python estándar. Para ejecutar inferencia o regenerar bancos se necesitan el repositorio completo, sus dependencias y los artefactos históricos indicados en [simulador](simulador/README.md) y [nube](nube/README.md).

Desde la carpeta de este informe se pueden comprobar los resultados con estos comandos.

```sh
python3 -B verificar.py
python3 -B auditoria/pruebas.py
python3 -B nube/auditar.py
python3 -B tablas.py
```

Ejemplo de uso en la copia de investigación del repositorio con el entorno de Python ya instalado. El argumento de ciclo activa explícitamente el lector experimental. Omitirlo conserva la referencia 85.

```sh
. ./entorno.sh
../../build/r63/verificar/.venv/bin/python -B lector108.py --ciclo 110 --color salida.csv r110/muestra0-0.mp4
```
