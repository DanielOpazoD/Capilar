# Capilar 62 · Separar el color del pulpejo, el reflejo y el movimiento

17 de diciembre de 2026. Estudio técnico con videos simulados, sin validación clínica. **Se conserva Capilar 60 como referencia en la aplicación.** El laboratorio para macOS permite estudiar las hipótesis adicionales de 62 con comprobación del reposo. No se modificaron las aplicaciones de iPhone ni de macOS.


## Resultado principal tras la corrección

Se probaron 1.536 MP4 independientes de 128 manos simuladas, 1.024 con un cruce y 512 sin él. El lector corregido añadió 11 cifras válidas frente a 60. Ocho acertaron por menos de 0,50 s y tres quedaron fuera de tolerancia. Todas las adicionales fueron en rellenos de 6 a 9,5 s. Conservó exactamente los mismos cuatro falsos de 60. La falta de falsos nuevos en este conjunto no garantiza que estén ausentes en futuras grabaciones.

| Lector sobre los mismos 1.536 videos | Cifras válidas | Cobertura | Aciertos < 0,50 s | Precisión | Error medio | Falsos |
|---|---:|---:|---:|---:|---:|---:|
| Capilar 60 | 112 | 10,94 % | 70 | 62,50 % | 0,531 s | 4 |
| Candidato 61 | 124 | 12,11 % | 77 | 62,10 % | 0,525 s | 4 |
| 62 inicial | 131 | 12,79 % | 83 | 63,36 % | 0,522 s | 5 |
| 62 corregido | 123 | 12,01 % | 78 | 63,41 % | 0,518 s | 4 |

| Solo los 640 cruces lentos | Cifras válidas | Cobertura | Aciertos < 0,50 s | Precisión | Error medio | Percentil 90 del error |
|---|---:|---:|---:|---:|---:|---:|
| Capilar 60 | 31 | 4,84 % | 15 | 48,39 % | 0,650 s | 1,361 s |
| Candidato 61 | 43 | 6,72 % | 22 | 51,16 % | 0,602 s | 1,302 s |
| 62 inicial | 50 | 7,81 % | 28 | 56,00 % | 0,583 s | 1,320 s |
| 62 corregido | 42 | 6,56 % | 23 | 54,76 % | 0,581 s | 1,309 s |

La ganancia del lector corregido frente a 60 fue de 1,25 aciertos por cada 100 cruces lentos, con intervalo descriptivo del 95 % de 0,47 a 2,34. Frente a 61 obtuvo un acierto más y una lectura válida menos. El error medio lento continúa por encima de medio segundo y la mayoría de los videos sigue sin cifra.

| Banco de confirmación | MP4 | Aciertos lentos 60 → 62 corregido | Cifras válidas totales 60 → 62 corregido | Falsos 60 → 62 corregido |
|---|---:|---:|---:|---:|
| Habitual | 576 | 8 → 10 | 64 → 67 | 2 → 2 |
| Estrés | 384 | 0 → 0 | 0 → 0 | 0 → 0 |
| Otra respuesta de cámara | 576 | 7 → 13 | 48 → 56 | 2 → 2 |

**No se cumplió el criterio para sustituir el lector.** En estrés, con giro, reflejo tardío y compresión fuerte, los cuatro lectores se abstuvieron en los 384 videos, incluidos 256 cruces reales. Cero falsos en ese banco coexistió con cero cobertura. El intervalo de la ganancia en el banco habitual también incluye cero.

Con giro local hubo 24 cifras y 11 aciertos sobre 400 lentos, frente a 17 y 5 con 60. Con brillo añadido, solo 3 cifras y 2 aciertos sobre 400. Con ambos factores juntos hubo una cifra acertada sobre 280. Los grupos se solapan. Entre los 320 lentos con guante, hubo 16 cifras y 9 aciertos frente a 13 y 8 con 60. En las curvas dobles no hubo nuevas lecturas válidas. Las pausas aportaron cinco aciertos nuevos. Solo 1 de 140 cruces de 9 s o más recibió una cifra del lector corregido.

En otras 200 manos se añadieron 600 controles difíciles, entre ellos detenciones al 89,9 %. Los lectores tardíos inicial y corregido dieron cero cifras en esos controles al probarlos por separado del motor 60. Hubo seguimiento en 514 y abstención anterior a la red en 86. No se suman a la tabla de cobertura.


## Cómo apareció el problema

En el primer estudio de 3.264 MP4, la ruta inicial de 62 incorporó 32 cifras válidas y 25 aciertos frente a 60. Sin embargo, los falsos aumentaron de cinco a siete. Los dos nuevos pertenecían a la réplica y habían alcanzado solo el 89 %. En uno informó 6,36 s y en el otro 8,88 s. Ninguno tenía el brillo añadido y solo el segundo tenía giro local. La discrepancia final frente al reposo era del 9,92 % y el 9,25 % de la caída óptica observada. El desacuerdo entre modelos era de apenas 0,064 y 0,112 s. Un acuerdo fuerte entre redes no pudo excluir un error compartido.

Al aplicar el veto retrospectivamente, se retiraron los dos falsos nuevos, cinco aciertos y una cifra imprecisa. El resultado sobre esos 3.264 videos pasó a 302 cifras, 188 aciertos y cinco falsos, frente a 276, 168 y cinco en 60. Este análisis motivó la corrección y se presenta separado de la confirmación. En los 1.536 videos posteriores, el veto evitó un falso nuevo a cambio de retirar cinco aciertos y tres cifras fuera de tolerancia.

En los 1.360 cruces lentos del primer estudio, la ruta inicial perdió 428 casos por referencia o contraste, 300 por falta de confianza, 220 por no localizar el pulpejo, 119 por el rango temporal, 88 por vetos previos, 88 por falta de corroboración de la curva y cuatro por ventana incompleta. El resto correspondió a 82 lecturas heredadas y 31 incorporadas.

## Tercer estudio independiente de la combinación

Tras la confirmación se abrió otra pregunta. ¿Se puede recuperar parte de lo que solo resolvía 61 sin admitir todas sus propuestas? Dos detenciones de desarrollo pasaban el control de reposo y la política de 61. En esas tomas, los dos tiempos discrepaban en 2,00 y 0,88 s. Se fijó una opción complementaria para los rechazos de la ruta corregida. Requiere concordancia inferior a 0,50 s, una curva compatible, respaldo de cruce de 62 y la aprobación del filtro de 61. Los detalles y el cierre previo se conservan en Combinacion.md y tercero.sha256.

Se evaluaron otras 96 manos y 1.152 MP4. Hubo 768 cruces, 480 de ellos lentos, y 384 controles. Los siete nuevos tiempos válidos frente a 60 acertaron por menos de medio segundo. Solo dos de esos aciertos provinieron del complemento, en curvas simples con tiempos de referencia de 6,26 y 7,79 s. Las estimaciones fueron 6,30 y 7,79 s. Los dos falsos que quedaron procedían de 60. No hubo nuevas emisiones falsas ni anticipaciones.

| Lector en el tercer estudio | Cifras sobre 768 cruces | Aciertos totales | Error medio total | Falsos | Cifras sobre 480 lentos | Aciertos lentos | Error medio lento |
|---|---:|---:|---:|---:|---:|---:|---:|
| Capilar 60 | 92 | 61 | 0,427 s | 2 | 27 | 16 | 0,522 s |
| Candidato 61 | 100 | 68 | 0,427 s | 3 | 34 | 22 | 0,514 s |
| 62 corregido | 97 | 66 | 0,419 s | 2 | 32 | 21 | 0,482 s |
| 62 con consenso | 99 | 68 | 0,410 s | 2 | 34 | 23 | 0,454 s |

El consenso igualó la cobertura de 61 en lentos y quedó una cifra por debajo en el conjunto completo. Acertó en el 67,65 % de sus lecturas lentas, frente al 64,71 % de 61 y al 59,26 % de 60. Sobre todos los lentos acertó en 23 de 480, el 4,79 %. La ganancia frente a 60 fue de 1,46 aciertos por 100 cruces lentos, con intervalo descriptivo del 95 % de 0,21 a 3,13. El error medio de 0,454 s corresponde exclusivamente a las 34 lecturas admitidas en ese banco. La muestra no permite afirmar que cada lectura esté dentro de 0,50 s.

En el grupo habitual, el consenso añadió tres aciertos totales frente a 60. En el de variación de cámara añadió cuatro. En el de estrés no añadió ninguno y no midió ninguno de los 80 cruces lentos. Solo produjo dos cifras entre 180 lentos con brillo y giro a la vez. El criterio completo frente a 61 sigue sin cumplirse. El consenso queda como opción del laboratorio. No se suman los estudios para calcular una eficacia única.

Comando opcional para estudiar la combinación con el lector local desde el ZIP extraído, después de preparar el entorno.

```sh
zsh outputs/Capilar-62/Laboratorio-62.command --consenso outputs/Capilar-62/ejemplo-consenso.mp4
```

## Qué mide Capilar

Se estima cuándo se ha recuperado el 90 % del cambio óptico registrado en el pulpejo comprimido. El reloj nace con el primer movimiento de retirada del operador. No se reinicia al aparecer una zona blanca. En el simulador la verdad se calcula con la masa óptica ponderada de trece zonas antes de aplicar iluminación, movimiento, respuesta de cámara y compresión. En un video real esa curva de referencia es desconocida. Un T90 óptico por sí solo no identifica flujo sanguíneo absoluto, volumen de sangre, gravedad ni pronóstico.

El lector de referencia puede emitir durante los primeros diez segundos. La revisión de 62 estudia sus rechazos y respeta sus vetos. Observa 64 instantes desde 0,35 hasta 9,80 s a partir de la retirada detectada. Necesita un pulpejo localizable y una referencia de falange estable. Estima un cruce entre 5,5 y 9,1 s. Una cifra de 7 s puede comunicarse tras observar casi 10 s. La abstención tampoco permite concluir que el relleno superó los 10 s.

La **cobertura** es la fracción de cruces simulados que recibieron una cifra válida, incluidos los rechazos en el denominador. La **precisión** en estas tablas es el porcentaje de esas cifras con error absoluto estrictamente menor de 0,50 s. El error medio y el percentil 90 se calculan solo sobre las cifras válidas. Un cruce inexistente o comunicado prematuramente cuenta como falso positivo y se contabiliza aparte. Todos los resultados se contrastan clip por clip. Una cámara y varias curvas de la misma mano comparten información. Los intervalos descriptivos remuestrean manos completas 10.000 veces.


## De los píxeles a la decisión

1. Se preservan las decisiones y los vetos de 60. Solo para un rechazo elegible se intenta ubicar de nuevo el mismo pulpejo y la falange a través del video. Los recortes de 16 × 12 y 8 × 12 píxeles se registran juntos. Las redes ven los colores. La identidad simulada, las etiquetas, los tiempos verdaderos y las máscaras quedan fuera de sus entradas.
2. El simulador de secuencias sobre GPU produce pares. Varía la recuperación manteniendo la textura, la cámara, el brillo y el movimiento. La luz lineal se transforma mediante sombreado, componente especular, ajustes de cámara y respuesta tonal. Los cuatro efectos de la descomposición dependen del orden elegido. En los MP4 se proyecta una superficie visible con profundidad, normales, giro e inclinación y una deformación local. El modelo no reconstruye la cara oculta.
3. Se entrenan convoluciones espaciales, una ponderación local y convoluciones temporales dilatadas. Se compara el lector temporal con el óptico y el geométrico. Este último estima cuatro campos de 6 × 3 celdas, además de una curva de déficit residual, orientación y una distribución de tiempos con una opción sin cruce. Solo se interpretan mapas de las ramas entrenadas para esos componentes. En la rama óptica parcial quedan salidas sin supervisión directa.
4. El primer ajuste consiguió que la suma de los componentes reconstruyera bien los colores, pero atribuyó demasiado cambio al movimiento. Se reentrenaron tres variantes desde el mismo punto de partida geométrico. Se penalizó el error temporal de cada componente, se añadieron fondos lisos y se usaron, en dos variantes, diferencias respecto de tomas sin señal de la misma mano. Había 4.182 correspondencias entre 4.274 recortes de entrenamiento, incluidas las tomas nulas. Las referencias nulas adicionales solo intervienen en el entrenamiento.
5. Ganó en desarrollo el conjunto de doce modelos con dos vistas especulares. El tiempo se estima por la mediana local alrededor de la ventana más probable de un segundo. Se exige concentración mínima de 0,53, concordancia entre redes y corroboración del déficit residual. El corte se eligió en desarrollo con 2.080 controles disponibles, antes de abrir los tres bancos. El tiempo al 90 % sigue siendo el único objetivo principal. La dispersión entre modelos es un diagnóstico y puede ser baja incluso en un falso.
6. Tras los dos falsos de la réplica se añadió una comprobación más estricta de color de reposo. Se mantiene el T90 original o se retira la hipótesis si el desajuste relativo supera el 7,5 %. Este veto empírico no modifica el cálculo del tiempo ni sustituye la meseta final. Se cerró en un segundo protocolo antes de consultar las manos de confirmación.


## Qué se consiguió separar

Errores medios del cambio de color en niveles digitales por canal en 576 secuencias de diagnóstico. El modelo de referencia para cada pase supone que no hubo cambio. Las cifras resumen las medias de tres variantes en cada etapa.

| Cambio atribuido a | Sin estimar | Primer ajuste 3D | Revisión 3D |
|---|---:|---:|---:|
| Blanqueo residual del tejido | 1,043 | 0,432 | 0,284 |
| Reflejo | 1,697 | 0,467 | 0,335 |
| Movimiento y sombreado | 0,715 | 0,863 | 0,288 |
| Luz y cámara comunes | 0,234 | 0,276 | 0,169 |
| Residuo de la suma | 2,702 | 0,452 | 0,742 |

Mejoró la atribución individual, pero empeoró el residuo de la suma. Además, en 1.136 cruces lentos con seguimiento de la primera prueba, forzar una cifra a la red 3D revisada dio 1,008 s de error medio frente a 0,972 s de la primera red 3D. El conjunto completo dio 0,963 s. El lector temporal solo dio 0,980 s. Forzar todas las cifras no satisface la meta. La ventaja del conjunto resulta pequeña y la selección de casos sigue siendo decisiva.

El reflejo estimado de la revisión mostró una correlación temporal agrupada de 0,80 con el brillo añadido al MP4. La correlación de los ángulos firmados fue de −0,01 y 0,01. La deformación local tuvo correlación 0,60. No es posible presentar los ángulos como mediciones fiables de la orientación del dedo. Los mapas son hipótesis físicas de la red y pueden confundir cambios coincidentes. El ensayo auxiliar de orientación se documenta en Orientacion.json y se mantiene separado del T90.

### Intervención en la cámara

Se generaron cuatro versiones de 192 escenas de otras 24 manos. Entre los 110 cruces visibles en todas las versiones, forzar el tiempo produjo estos resultados.

| Versión | Error medio interno | Aciertos internos | Cifras válidas emitidas por el lector tardío aislado |
|---|---:|---:|---:|
| Escena con los dos efectos | 1,104 s | 42 | 0 |
| Sin reflejo añadido | 0,963 s | 40 | 8 |
| Sin giro y deformación locales | 1,269 s | 28 | 0 |
| Sin ambos efectos | 0,783 s | 53 | 8 |

La última columna usa los 120 cruces por versión y omite la decisión previa de 60. Hubo 72 controles por versión y cero emisiones falsas del lector tardío en ese experimento. Se mantienen movimiento de cámara, posibles dedos vecinos, ruido de origen y compresión. Al quitar el reflejo cambian también la exposición y el comportamiento del códec. Quitar el giro por sí solo empeoró el error forzado. El beneficio de eliminar ambos obstáculos no es la suma de sus efectos. No se puede garantizar estabilidad de las cifras entre tomas cuando la versión original se abstuvo en todas.


## Ejecución y coste

Se ejecutaron tres etapas de tres tareas en paralelo en Google Cloud Run. Cada tarea dispuso de una NVIDIA RTX PRO 6000 Blackwell, 20 vCPU y 80 GiB, sin reintentos automáticos y con límite de 30 minutos. Solo se enviaron programas controlados y recortes de entrenamiento simulados. Las particiones de evaluación, las grabaciones personales y la reserva 2.1.5 quedaron fuera. Tras verificar las huellas de los quince archivos de pesos se retiraron el trabajo, el registro, los objetos, el contenedor de almacenamiento y las dos cuentas de servicio temporales. Se comprobaron los 32 servicios iniciales y la ausencia de roles de servicio añadidos. La vinculación previa de facturación se conservó.

En total se procesaron **8.847.360 presentaciones de secuencias**, equivalentes a 566.231.040 cuadros pequeños. De ellas 6.135.744 se generaron durante el entrenamiento y 2.711.616 fueron muestras repetidas o aumentadas de recortes de MP4. Las doce redes finales y los tres puntos de partida comparten datos. El conjunto de entrenamiento comprimido contiene 4.274 recortes de 420 manos simuladas.

En las iteraciones 9 a 40 de la red geométrica, con lotes de 96 y 358 fondos base, una GPU de Google procesó 8.356 secuencias/s frente a 785 en el M5 Max una vez liberado de la simulación. El factor 10,65 compara ese tramo, con precisión mixta en CUDA y precisión completa en Metal. Con otros procesos de simulación en el Mac se observaron 500 secuencias/s. El tiempo de arranque y aprovisionamiento impide aplicar esa proporción al proceso completo. La construcción duró 516 s y las tres esperas de ejecución sumaron 717 s. La generación de MP4, la validación y la copia de resultados añaden tiempo.

Estimación del entrenamiento en Cloud Run de US$1,90 y de construcción de US$0,05, con un total antes de redondear de aproximadamente US$1,96. Se contabilizaron las tres tareas durante toda la espera del cliente, a US$0,00088522 por tarea y segundo, y la construcción a US$0,006 por minuto. Se usaron las tarifas de [Cloud Run](https://cloud.google.com/run/pricing) y [Cloud Build](https://cloud.google.com/build/pricing). No se verificó la factura ni la aplicación efectiva de créditos. Almacenamiento, tráfico, registros, impuestos y cambio de moneda quedan fuera del cálculo. Los tiempos y huellas están en Gpu.json.

## Control adicional de la orientación

Como la estimación de ángulos se degradó al cambiar de generador, entrenamos además una red auxiliar en el M5 Max con los recortes MP4 de 100 manos de entrenamiento y calibración de escala en 80 manos de desarrollo. Se bloquearon sus pesos antes de la confirmación. Solo estudia cambios de imagen, sin autoridad sobre el T90.

En las 1.352 tomas con seguimiento de la confirmación, el error absoluto del giro horizontal bajó de 0,0432 a 0,0316 rad y el de inclinación de 0,0334 a 0,0263 rad frente a la red geométrica revisada. Una regla que siempre supone giro cero dio 0,0310 y 0,0257 rad. En las 812 tomas con movimiento local programado, la red auxiliar dio 0,0484 y 0,0423 rad frente a 0,0516 y 0,0427 rad al suponer inmovilidad. En las 540 restantes atribuyó cambios angulares espurios. El modelo aún no permite recuperar de manera fiable la orientación tridimensional a partir de esta vista.

La siguiente prueba que más información aportaría sería repetir con una referencia externa de movimiento y dos formas de iluminación de la misma escena, conservando la misma cámara, encuadre y trayectoria de retirada. El objetivo es distinguir el error de seguimiento, la reflectancia y la respuesta automática de cámara. Antes de trasladar un resultado a personas se necesitan grabaciones autorizadas con referencia independiente y una evaluación por participante y dispositivo.


## Revisión técnica

Astra dirigió la implementación y la evaluación. Se consultó a Fable 5.2 con esfuerzo máximo y a Gemini Neon con esfuerzo xhigh. Se incorporaron propuestas de retirar perturbaciones por separado, contrastar el color con una región de referencia y estudiar detenciones muy próximas al 90 %. Los asesores recibieron una descripción técnica y estadísticas simuladas. Sus propuestas no equivalen a evidencia clínica.

## Uso local en el Mac

- Abre **Informe.html** sin conexión. La tabla permite pasar de la confirmación independiente al estudio inicial o a su revisión retrospectiva. Los ejemplos de mapas pertenecen al estudio inicial y muestran qué decisiones retira la comprobación de reposo. Los mapas tienen escalas diferentes y no representan valores fisiológicos.
- **Laboratorio-62.command** permite seleccionar una grabación de investigación o recibirla como argumento. Verifica los pesos y la política, ejecuta el lector de referencia y muestra por separado cualquier hipótesis experimental de 62. El procesamiento local no sube videos. La orientación auxiliar no interviene en el resultado.
- Los archivos **Decisiones.csv**, **Retrospectiva.csv**, **Confirmacion.csv** y **Controles.csv** contienen una fila por toma. Las dos primeras tablas describen exactamente las mismas escenas, con columnas diferentes. No deben sumarse. **Combinacion.csv** contiene el tercer estudio con manos nuevas. Los campos de tiempo de emisión y retirada están expresados desde el inicio del video. El T90 es una duración desde la retirada.
- Al grabar para investigación, deja de 1 a 2 s de reposo con el pulpejo visible, realiza la presión del protocolo y conserva el encuadre al menos 10 s después de soltar. Si el color no ha vuelto a los 5 s, conserva 15 s tras soltar. El límite del archivo completo se mantiene en 40 s. El análisis nuevo no sigue contando más allá de 10 s.

Para usar el ZIP extrae todo su contenido y conserva la carpeta Capilar. Se necesita macOS, Python 3.12, FFmpeg y ffprobe. Si tienes uv puedes preparar las bibliotecas y probar un ejemplo desde la carpeta extraída.

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r outputs/Capilar-62/requisitos.txt
zsh outputs/Capilar-62/Laboratorio-62.command outputs/Capilar-62/ejemplo-01.mp4
```

### Trazabilidad del laboratorio

Los protocolos se conservan en Plan.md y Adenda.md. El directorio de investigación es Research/Separacion62. El ZIP conserva los lectores y pesos verificados de las etapas previas y de esta revisión. Los bancos completos y los archivos temporales de la nube no se distribuyen. Las órdenes de laboratorio dependen de los bancos locales de desarrollo bajo build/r61 y build/r62, de la geometría previa y de los paquetes científicos. No se necesitan para abrir el informe ni para usar el lector.

- `banco62.py`, `frontera62.py`, `intervencion62.py`, `contraste62.py` y `negativos62.py` generan manos separadas. `mundo62.py` se usa dentro del entrenamiento en GPU.
- `trabajo62.py` y `revision62.py` entrenan en CUDA. La compilación de infraestructura y los identificadores de cuentas se mantienen fuera del repositorio. Los pesos son archivos NumPy sin objetos serializados.
- `inferir62.py`, `decision62.py` y `reposo62.py` implementan la lectura. `calibrar62.py` fija la primera política. Los dos cierres se verifican con candado.sha256 y segundo.sha256. El estudio complementario conserva su huella en tercero.sha256 y su código en combinar62.py. `evaluar62.py`, `balance62.py`, `pares62.py` y `confirmar62.py` reconstruyen las tablas. `orientacion62.py` tiene un cierre distinto y no decide cruces.
- `pruebas62.py` y `verificar62.py` comprueban las particiones, las decisiones por video, la conservación de las cifras de 60, los límites temporales y la concordancia de las lecturas añadidas al ejecutar en CPU. `verificar_panel62.cjs` recorre las opciones en un navegador local sin red.
