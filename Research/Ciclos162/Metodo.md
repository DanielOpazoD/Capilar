# Qué pretende medir Capilar 166

[Protocolo previo](Protocolo.md) · [Consulta a Gemini Neon](r162/Consulta.md) · [Respuesta](r162/Neon.md) · [Cómo repetir las pruebas](Reproducir.md)

El objetivo es estimar el intervalo entre el primer movimiento sostenido de retirada del operador y el cruce del 90 % de recuperación del pulpejo. El simulador proporciona una referencia de ese intervalo. En el lector solo entran los píxeles y sus tiempos. No se presupone que un cambio de color pruebe perfusión ni que la región estimada sea anatómicamente correcta. El lector comunica 8–10 s a partir de 8 s y conserva internamente el tiempo para su auditoría. Una abstención no afirma un relleno prolongado.

## 162 · Capturar una toma y contrastar dos rutas

El [modo opcional del iPhone](captura/README.md) conserva un resumen espacial de los búferes BGRA anteriores a H.264, el MOV y el resumen del MOV decodificado. Los resúmenes se calculan con la misma integración de área en una cuadrícula de 144 × 256. Conservan sumas de 16 bits para evitar un redondeo prematuro. El adaptador local lleva los datos a la representación de ocho bits que admite el lector. Se conservan las marcas de tiempo de presentación. La captura directa ya pasó por el procesamiento de la cámara y por la reducción espacial.

El ensayo de códecs del examen usa 96 manos del reto lento. Se eligieron de antemano dos videos por mano, recuperación y detención, rotando cuatro condiciones. Se renderizan las mismas imágenes en RGB sin pérdidas y se confirma la igualdad con cada píxel original. La otra entrada es el MP4 de la prueba. El identificador histórico interno crf27 designa esa copia. El [control de codificación](formatos162.py) extrae el CRF de la cabecera del codificador y comprueba el manifiesto. El valor varía entre manos. No se transforma en una comparación contra un único CRF.

La comparación principal usa el mismo lector en ambas copias. Como análisis adicional se fuerza la ruta directa al fechar el T90, excluyendo la rama restauradora del 164. El número de versiones de un mismo video nunca incrementa la muestra independiente.

## 163 · Verificar la identidad espacial

Se reutiliza el seguimiento anterior para proponer el pulpejo. A 0,5, 1,5, 4,5 y 9 s desde la retirada estimada, el [control anatómico](anatomia163.py) toma el centro y los ejes transversal y longitudinal de la zona. Examina tres perfiles paralelos para cada lado, conserva el lado más débil y descarta los límites del encuadre como prueba de borde. Requiere anchura compatible en los cuatro momentos.

En una cuadrícula local de 13 × 13 se calcula el detalle de intensidad y su correlación con el primer momento. Si no hay textura suficientemente marcada se requieren bordes en los cuatro momentos. Si la hay se admiten tres, con un veto por discordancia. La escala baja de las imágenes y el suavizado pueden ocultar pliegues. El control es un filtro geométrico, todavía sin una referencia anatómica de tejido real. La comparación [P3 y P22](r163/Publicos.json) reutiliza dos errores conocidos de recorte en material del [repositorio de pCRT](https://github.com/Photobiomedical-Instrumentation-Group/pCRT_OthersMethods). Es una prueba de regresión sin capacidad para estimar generalización.

El lector combina 127 puntos interiores en 13 regiones y conserva 23 puntos de referencia. Los descartes geométricos se registran aparte de la falta de trayectoria. Se informa cuántas recuperaciones y controles habrían recibido una cifra si se omitiera este control.

## 164 · Restauración condicionada y señal de deriva

Se conserva [el banco del 157](r164/Banco.json) para cambiar la red frente a los mismos ejemplos. Contiene 6.968 perfiles de entrenamiento, 480 de verificación interna y 564 parejas con 188 objetivos únicos. Sus repeticiones no son pacientes adicionales. Se mantienen dos variantes de referencia de luz, con y sin corrección de componente común, cruzadas con dos rutas de restauración y tres inicializaciones.

La [red](r164/red164.py) estima 38 ventanas cada 250 ms desde 0,5 hasta 9,75 s. Su rama de calidad recibe los promedios acumulados del desacuerdo espacial, temporal y cromático entre zonas. Aprende a discriminar la versión degradada y el control de identidad. La corrección es acotada y su gradiente está separado de la clasificación del cruce. El índice de calidad no representa una probabilidad clínica. Los errores de reconstrucción se calculan en los tres canales de densidad óptica por región, respecto de la trayectoria RGB independiente. Incorporan la diferencia de seguimiento entre codificaciones.

Además del ruido común, las sombras y las perturbaciones de referencias anteriores, una parte de cada lote recibe una deriva localizada sobre la vecindad de una zona. Se conserva la etiqueta fisiológica original. El simulador no cubre toda la respuesta del procesador de imagen de un teléfono.

## 165 · Verificar después y fechar hacia atrás

Dos salidas adicionales de la red estiman con los datos actuales si el cruce ya había sucedido hace 0,5 o 1 s. Sus objetivos se desplazan dos o cuatro ventanas hacia el pasado. El [lector retrospectivo](reloj165.py) alinea las respuestas con los tiempos que describen. En el extremo derecho solo usa las confirmaciones que ya existen. No rellena esas ventanas con un futuro inventado.

Primero se decide si hay evidencia persistente. La [puerta de admisión](evidencia165.py) contrasta desacuerdos entre ramas, variabilidad de la evidencia y correcciones posteriores. Considera nuevas admisiones y también contradicciones con una decisión del 160. Solo usa las familias sin restauración de la red 164. Se evalúan cinco puntuaciones y tres conjuntos de elegibilidad, con dos posibilidades de veto. El umbral supera la mayor puntuación de los controles históricos elegibles en 0,12 desviaciones de la puntuación de positivos. Se prioriza el menor número de falsos tanto al ajustar como al apartar grupos y después la cobertura global y lenta. No hay garantía de conservar la seguridad en manos nuevas.

Con la decisión ya tomada, se calcula la fecha base del 154 y se comparan correcciones regularizadas de hasta 0,35 s. Incluyen velocidades, revisiones, diferencias entre relojes e indicadores de movimiento. Se contempla una protección contra adelantos en tiempos largos cuando los dos relojes simples discrepan. Los modelos de fecha se ajustan por grupos completos de manos, reutilizando solo la réplica del reloj previo que dejó fuera a cada grupo en desarrollo. El [informe de selección](r165/Desarrollo.json) es descriptivo de desarrollo. El conjunto confirmado para ajustar la fecha se seleccionó con el histórico completo, no es validación externa.

## 166 · Separar evidencia, fecha y evaluación

Se preserva un [sello de las reglas y pesos](r167/Sello.json). Durante la evaluación se guarda el vector de confirmaciones antes de usar los relojes para fechar las nuevas salidas. Los comparadores usan las mismas tomas. La regla de anuncio se mantiene a 9,9 s desde la retirada estimada. Las salidas retrospectivas no son una medición en tiempo real medio segundo después del T90. Se contabilizan los anuncios prematuros por separado.

La prueba de [manos nuevas](simulador/README.md) aporta tres bancos. La unidad de remuestreo es la mano con todas sus condiciones. Los intervalos son descriptivos, de 10.000 réplicas, sin corrección por comparaciones múltiples. La [prueba de signos](r167/Cambios.json) compara el cambio neto de aciertos por mano descartando empates. Las réplicas RGB, la captación de laboratorio y la regresión de los tres controles de 161 se presentan aparte. La reserva 2.1.5 no se consultó.

Los contrastes de luz modifican los descriptores después de seguir el tejido y conservan la decisión auxiliar de 136. Miden sensibilidad residual. Las comparaciones de relojes mantienen constantes las admisiones y aíslan el efecto sobre la fecha. El reloj sin restauración 164 sigue heredando los componentes previos. La comparación inmediata frente a la posterior no separa el efecto de cambiar el entrenamiento completo. El control de P3 y P22 no incluye pulpejos reales positivos, y los videos sintéticos siguen compartiendo un generador. No existe validación clínica ni una comparación nueva contra observadores humanos.

## Qué se investigó después de abrir el examen

El [desglose de admisiones](r167/Herencia.json) reconstruye con los márgenes ya guardados qué cifras necesitaban la regla de 160 y qué cifras sostenía el criterio nuevo por sí solo. Se comprueba la decisión de cada video y se mantienen fijas las fechas. La exclusión retrospectiva del primer grupo no constituye una nueva validación. Se conservaron intactos el lector, el sello y sus resultados.

La [estabilidad](r167/Estabilidad.json) cuenta en cuántas de las cuatro condiciones de captura se acertó por mano. El [análisis del falso de cámara](incidente167.py) decodifica ambos MP4 de la pareja a 30 Hz y compara todos los píxeles hasta la primera diferencia. El caso de la [pareja idéntica](reto/Colisiones.md) es otra mano y quedó sin cifra en ambos desenlaces. Son ejemplos diagnósticos seleccionados después de observar el problema.
