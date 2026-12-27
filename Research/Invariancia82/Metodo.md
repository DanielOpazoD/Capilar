# Qué aprende el lector 82

## Entrada por película

El lector recibe un archivo, estima el inicio de la retirada y extrae una observación de reposo y 38 posteriores. La primera ventana se centra a los 0,50 s y la última a los 9,75 s. De las 150 ubicaciones del sistema 80 conserva 13 zonas del pulpejo, una media de ocho ubicaciones del anillo y otra de 15 de la falange. Las coordenadas proceden del seguimiento de la misma película. Los índices de simulación, la duración verdadera y el resto de películas de la mano quedan fuera de la entrada. Una oclusión o un fallo de seguimiento puede impedir obtener el perfil.

La señal por zona incluye RGB relativo al reposo, diferencias frente a ambas referencias, verde y contrastes con rojo y azul, diferencias a 0,25 y 1 s, contraste inicial, cambio del logaritmo de la razón verde/rojo, calidad y radio. Son 21 canales. La combinación de referencias usa 70 % de falange y 30 % de anillo en el cálculo de los contrastes. Solo se usan observaciones de color. No se midió directamente el flujo de sangre.

## Dos redes por modelo

Se procesan los canales de cada zona con dos capas densas de 36 y 24 unidades, ponderación aprendida y media uniforme. Se concatena el tiempo. El clasificador usa una GRU bidireccional con 48 unidades por dirección, seguida de una salida de fase por ventana y una decisión global de cruce. El reloj cuenta con su propio codificador y una GRU unidireccional de 48 unidades. Cada puntuación temporal usa el estado local y otro de hasta dos ventanas posteriores. Cada rama tiene parámetros independientes. La prueba de gradientes comprueba que optimizar una no cambia los parámetros de la otra.

La fecha se obtiene de la distribución sobre las 38 ventanas. Normalizar todas las fechas, clasificar el video y seguir el dedo utiliza información retrospectiva. Por eso no se interpreta el reloj como alarma en tiempo real. La suma de las probabilidades internas tampoco es un intervalo clínico calibrado.

## Diseño de entrenamiento

Las cuatro familias cruzan pérdida de invariancia activada o desactivada con aprendizaje general o especializado. Las tres inicializaciones se repiten entre familias. Todos los lectores entrenan con los mismos tipos de pares. La diferencia experimental de invariancia consiste en penalizar adicionalmente la distancia entre distribuciones temporales acumuladas y el desacuerdo de los clasificadores sobre dos positivos de una mano. Se comparan probabilidades y fechas por separado. Las negativas emparejadas enseñan al clasificador a distinguir una recuperación de una detención. La salida temporal solo recibe pérdida por cruces observados. En el especialista, el peso de tiempo vale 1,78 a partir de 4 s y 0,18 por debajo. El clasificador sigue viendo ambos grupos.

Los lotes contienen ocho manos con diez perfiles cada una. Se repiten manos y perturbaciones durante el entrenamiento. Cada mano comparte transformaciones de color y duración de observación truncada. El 20 % esperado de las selecciones procede de las 40 manos nuevas. Las demás proceden de 720 manos históricas. En estas últimas se añaden cuatro perturbaciones a seis perfiles existentes. Dos añaden cambios tras el cruce y dos contaminan la detención. Algunas de las seis señales originales ya tenían rebote, limitación que impide tratarlas como parejas perfectas de ausencia y presencia. Las 100 manos históricas de selección de paso reciben el mismo diseño de perturbaciones con otra semilla.

## Decisión en un video aislado

El reloj combina distribuciones generales y especializadas con un peso continuo, máximo de 0,68 para las especializadas. Dentro de cada grupo el modelo con pérdida de invariancia recibe peso 0,68. Estos pesos de diseño son exploratorios. Una regresión logística y árboles ajustados con datos históricos evalúan la probabilidad de cruce, la concordancia y el error de los relojes. Se incorporan las lecturas internas previas y el contraste entre el ajuste físico de recuperación y el de detención. Las entradas no incluyen etiquetas del simulador.

Las lecturas ya admitidas por 81 se conservan. La revisión de su fecha requiere proximidad de reloj y concordancia de retirada. Ampliar la cobertura exige superar la mayor puntuación de los controles elegibles de desarrollo en 0,50 unidades. Los 5 criterios de puntuación, 7 relojes y 3 pesos de revisión producen 105 combinaciones. La utilidad de desarrollo penaliza errores y da mayor peso a los casos de 6 s o más y a los pares largos que aciertan con y sin rebote. El examen nuevo comprueba si la selección se generaliza. El aumento de cobertura por sí solo no basta, porque el lector conserva por diseño las admisiones anteriores.

## Límites

El T90 es el de la curva simulada del tejido. No se estima a partir del máximo observado tras el rebote. El seguimiento, la localización de la zona comprimida, la referencia óptica y los movimientos del operador pueden sesgar la estimación en video real. Un resultado de cero falsos en simulación no garantiza su ausencia con otras cámaras, manos o iluminaciones. Las distribuciones reales de rebote y de alteraciones ópticas no se conocen.
