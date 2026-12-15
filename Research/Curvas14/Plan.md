# Plan de evaluación de curvas de recuperación

Se usa el cruce observado al 90 % desde la retirada. Se conserva como referencia de software Capilar 2.1.13, revisión 64ae69a. Las 64 bases pareadas del análisis de duración y las series anteriores de Sesgo13 se consideran desarrollo. No se emplean las respuestas del observador, grabaciones privadas ni la reserva 2.1.5.

## Pregunta

¿Puede una segunda familia de curvas explicar el desacuerdo del cruce con el ajuste exponencial sin elegir por cercanía al cruce? ¿Se distinguen los errores grandes de exposición a partir del control óptico y los canales del pulpejo? Se ensayarán mecanismos después de todos los vetos existentes. Ningún rechazo se convierte en lectura. No se modifica el valor observado, su intervalo, el pulpejo ni el inicio. Se evaluará por separado cualquier retirada de una cifra dudosa.

## Diseño

Cada serie nueva contiene 480 recuperaciones completas. Hay 48 en cada tramo de un segundo desde 0,5 hasta 10 s, con el primer tramo de 0,5 a menos de 1 s. Cada tramo tiene 16 exponenciales, 16 mixtas y 16 de potencia. En cada forma y tramo hay cuatro combinaciones de guante y dedos vecinos, con cuatro semillas únicas cada una. Se combinan luz fija, variación del balance de blancos o exposición, y tres calidades de codificación. Se varía el tiempo posterior a la retirada entre 16 y 26 s con independencia del T90. Hay además 80 cortes previos al T90 y 240 controles, la mitad con luz localizada coloreada. Se genera un solo archivo por semilla. En réplica y cierre se amplía el rango de potencia de la cola.

Las etiquetas son exclusivas del evaluador. El motor recibe las rutas sin información de duración, control ni forma. Se congela la decisión antes de analizar la prueba. Si una regla falla, se comunica y se trata esa serie como desarrollo para las iteraciones siguientes. La réplica y el cierre, si se usan, se abren sucesivamente con la propuesta congelada. No se reutiliza la última comprobación para retocar umbrales y declarar éxito.

## Criterios

1. El margen técnico es el mayor entre 0,15 s y el 5 % del T90 de referencia desde el primer cuadro de retirada. Tanto la cifra visible como la interna deben estar dentro. Se cuentan altas, bajas, cifras en margen por recuperación y error absoluto medio de las cifras visibles por serie.
2. Se exige que no haya ningún error nuevo, ninguna pérdida de cifra en margen, ninguna cifra en cortes ni falsos positivos añadidos, ni siquiera intervalos. Se controla por archivo. El beneficio requiere más cifras en margen, sin aumento del error absoluto medio visible en las series de confirmación. Para adoptar una vía de ampliación en el resultado principal se piden al menos diez altas correctas en dos series nuevas combinadas y alguna en cada una. En caso contrario conservarla en evaluación separada. La protección frente a errores se evalúa por separado y debe retirar errores sin retirar cifras en margen.
3. Informar el tamaño de cada grupo y las abstenciones. El tamaño mínimo es operativo. Incluso diez aciertos seguidos no establecen seguridad. No hay validación clínica ni inferencia de prevalencia.

## Regla congelada antes de examinar los resultados de las dos series

La comparación se hace en paralelo, sin cambiar la salida anterior. Solo hay propuesta de alta si el único impedimento es la discrepancia del cruce con el ajuste libre y se conservan identidad fiable, meseta estable, sectores regulares, ausencia de alertas de brillo, control vecino consistente y la proyección original. La forma y el contraste del generador son inaccesibles al cálculo.

- Comparar una exponencial estirada, cinco potencias y tres mezclas. Los nueve modelos estiman escala, forma o peso, amplitud y asíntota. Predecir cada muestra reteniendo bloques de 0,24 s en tres grupos. Reajustar también con el primer 75 % de la traza y predecir el resto. Se comparten la señal, su normalización y el reloj. Esta prueba interna no sustituye a una evaluación en escenas nuevas.
- Se exige una reducción del 25 % del error de predicción respecto de la exponencial. Si el ajuste de referencia no converge, no hay propuesta. Incluir todo modelo reproducible con error hasta un 10 % superior al mínimo más 0,00015 de amplitud normalizada. En todos se exige error cuadrático medio en raíz de hasta 0,01 en bloques y en la cola, asíntota a menos del 2,5 % de amplitud del cero final y recuperación oculta estimada de hasta el 5 %. El T90 del modelo completo debe estar a medio margen del cruce. Las cuatro repeticiones deben quedar a un margen. No se escoge la familia por cercanía al cruce.
- Exigir además variación óptica de hasta 1,5 %, diferencia con el reposo de hasta 3 %, peor desviación de hasta 0,06 y separación de hasta medio margen. El verde debe estar a un margen y no puede haber conflicto local extremo. En una propuesta de alta se conserva el T90 observado con su banda original.
- Evaluar por separado la propuesta de bajar a intervalo una cifra cuyo control vecino varíe más del 1,5 % y cuyo verde cruce más de medio margen antes, con luminosidad o proyección inicial más de un margen antes. Son señales relacionadas. Los parámetros se definieron en desarrollo a partir de tres errores, sin abrir las dos series nuevas.
