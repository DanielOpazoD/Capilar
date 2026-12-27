# Ronda 29 · Estimación temporal del T90 lento

Comparar el nuevo estimador con las versiones 28D y 27 antes de considerar cambios en las aplicaciones. El T90 se mide desde la retirada del operador. El análisis retrospectivo usará los siete exámenes de la ronda 28 para localizar el sesgo. La reserva 2.1.5 queda excluida. No se cambiarán la referencia del 90 %, el seguimiento, los vetos ni la admisión. Toda modificación del conjunto de identificadores admitidos, incluso en controles, invalida la comparación.

## Diseño

Cada grupo cruza duraciones de recuperación con dos iluminaciones. Se mantienen geometría, forma temporal, cámara, pigmentación, trayectoria, exposición simulada de la fuente y reloj del destello. Se generan en cada variante el ruido del sensor y la compresión a partir de una nueva secuencia. La exposición automática del sensor puede responder al cambio de color. La identidad del video es opaca. No se permite decidir por duración verdadera, metadatos ni agrupación al inferir. El lector sólo puede usar las observaciones reconstruidas de cada archivo y las predicciones anteriores.

* Ritmos. 360 escenas de 6 variantes, tres duraciones de cuatro, rotando la omitida. Entrenamiento con pares de distinta duración y pares de distinta luz. Se admiten también registros de desarrollo de las rondas anteriores.
* Orientar. 132 escenas de 10 variantes. Elegir modelo e hiperparámetros, con particiones por escena para aprender combinaciones.
* Intervalo. 84 escenas de 10 variantes. Exclusivo para estimar incertidumbre tras fijar el predictor temporal.
* Lentos. 240 escenas de 10 variantes. Cuatro recuperaciones de 0,84 a menos de 3,15 s, de 3,15 a menos de 6 s, de 6 a menos de 7,55 s y de 7,55 a 9,2 s. Sin foco y con foco, más dos controles sin recuperación por escena. El tercer tramo reproduce el problema de 28. El cuarto estudia la extrapolación respecto del desarrollo anterior.
* Cámaras. 144 escenas con la misma estructura, mezcla de colores y compresión diferentes. Dos curvas de recuperación inéditas, una de cola larga y otra de dos fases. Se conserva exactamente el déficit de 0,1 en el T90 de ambas.
* Habitual. 180 escenas nuevas con el generador de la ronda 27, cuatro señales y tres controles por escena. No se fuerza la distribución del examen principal.

## Contraste

El criterio principal es el cambio en aciertos con error absoluto estrictamente menor que 0,50 s sobre las señales de 6 a menos de 7,55 s del banco lentos. Informar también error absoluto medio y sesgo con signo sobre lecturas emparejadas, percentil 90, pérdidas y ganancias, cobertura y falsos positivos. Informar los otros tramos, la diferencia de tiempos entre recuperaciones de una misma escena, controles y resultados completos de todos los bancos. Comparar con 27, 28D y una referencia sencilla. Usar intervalos emparejados del 95 % con 10.000 remuestreos de escenas completas. Calcular errores por duración real y por fuente. No mezclar evaluaciones retrospectivas con las nuevas.

Las predicciones de referencia se pueden generar sin abrir etiquetas de rendimiento. Congelar el nuevo modelo antes de comparar con la verdad de cualquier examen. Si hay una nueva iteración tras ese punto, usar otros exámenes para confirmarla. Las tasas en simulaciones no son estimaciones de rendimiento clínico.

## Control inverso añadido durante el entrenamiento

A propuesta de la revisión independiente de Fable 5.2, antes de puntuar exámenes se añade una cuarta prueba de 120 escenas. Para el mismo pulpejo se cruzan tres duraciones reales con dos velocidades del contexto. El foco y la trayectoria del dedo examinado evolucionan a 0,70 o 1,35 veces su velocidad. El T90, la retirada y la frecuencia de adquisición no cambian entre ambas velocidades. El tramo superior alcanza los 10 s. Hay dos controles sin relleno por familia. Medir el cambio de lectura dentro de cada par y la pendiente de respuesta al cambio de T90 con iluminación fija, sobre las parejas admitidas por ambos lectores. El criterio principal de la ronda se conserva.

## Comprobación suplementaria después de los cuatro exámenes

La segunda revisión de Fable advirtió que una mezcla fija de dos exponenciales deja predecir el T90 a partir de una tasa prefijada. Con los pesos de 0c3ae0c congelados, generar 120 familias nuevas de ocho videos, cada una con fracción rápida uniforme entre 0,35 y 0,76 y tasa rápida adimensional entre 3,35 y 6,90. Recalcular la tasa lenta para llegar al 90 % exactamente en el tiempo de referencia. Usar los tres tramos superiores del banco Lentos con dos luces y dos controles. Informar esta prueba por separado, incluida la comparación con una corrección lineal de 28D. Mantener intactos los cuatro exámenes y el criterio principal.

## Intervención suplementaria sobre el inicio

Conservar el modelo fijo. En 144 escenas nuevas generar dos T90 lentos, uno de 6 a menos de 7,55 s y otro de 7,55 a 9,2 s. En la primera pareja, variar la curva completa como en Lentos. En la segunda pareja, igualar la fracción de color recuperado en los tres primeros segundos y deformar suavemente el tiempo posterior para conservar ambos T90. Confirmar que se mantiene el sentido del tiempo y el 90 % en la referencia. Mantener la misma luz en los cuatro videos con ruido independiente, alternar escenas con y sin foco y añadir dos controles por escena. Medir la pendiente de cambio frente al tiempo real sobre cuartetos completos y el contraste entre pendientes con 10.000 remuestreos emparejados. Es un diagnóstico exploratorio independiente de la selección del modelo.

## Intervención de cámara tras la revisión de los cuartetos

En una muestra adicional con los mismos pesos, estudiar 48 escenas de dedo inmóvil. Cruzar tres T90 (6, 7,5 y 9 s) e inicio común hasta el tercer segundo con ruido de sensor activado o desactivado y con luz fija, deriva global y deriva local. Añadir un control por condición. La exposición es fija y el sensor mantiene cuantificación y conversión de color. Compartir deliberadamente la secuencia de ruido sólo dentro de cada trío y verificar la igualdad de todos los fotogramas iniciales decodificados. Medir las pendientes de los tríos completos y las de las escenas admitidas en todas las condiciones. No incorporar al examen principal.
