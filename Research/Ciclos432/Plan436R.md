# Confirmación exploratoria 436R

El candidato 436 perdió tres aciertos lentos frente a 430 en el examen inicial. Una alerta de posible pérdida retiró una cifra correcta y dos correcciones llevaron el error por encima del margen. Se abre una prueba secundaria separada. El primer informe se conserva con su candidato y su veredicto. Los datos de 436 inspiraron la regla revisada y quedan excluidos de su comprobación.

## Decisión antes de la segunda lectura

Se conserva la decisión de 430 cuando dio una respuesta. Una alerta de compresión puede impedir una corrección o una lectura adicional. Por sí sola ya no retira una cifra. El reloj especializado modifica tiempos desde 6,6 s si coincide a menos de 0,15 s con una regresión robusta del error residual. La corrección sigue limitada al 75 % de ±0,55 s y se prohíbe cambiar de lado.

La regresión usa 36 variables en los bancos 400, 418, 424 y 430. Se ajusta solo con recuperaciones anteriores a 8 s. La referencia es el tiempo condicional de 430. Se limita el residuo objetivo a ±1,5 s. Se ajusta una pérdida seudo-Huber mediante doce iteraciones de mínimos cuadrados ponderados y penalización cuadrática de 100. No se interpreta su salida como un tiempo confirmado.

Para recuperar abstenciones se aumenta la exigencia de acierto conjunto a más de 0,40. Se permite apoyo espacial superior a 0,60 si la referencia compartida de 423 supera 0,50 y superior a 0,75 en otro caso. La alerta tardía de 435, entrenada dando doble peso a prolongados, puede llegar hasta menos de 0,45 mientras la de 432 sigue por debajo de 0,25. El resto de condiciones se conserva. La relajación puede aumentar los errores de lado y da especial importancia a medirlos en cada toma.

## Qué se juzga

Se generan 960 videos de 48 manos adicionales, con las mismas condiciones y tiempos programados que antes y semillas nuevas. Se comparan 430, 436 y la revisión 436R en las mismas tomas. Se vuelve a aplicar la regla de promoción frente a las referencias históricas y se comprueba además el cambio de seguridad frente a 436. El criterio primario de mejora sigue siendo más cifras y más aciertos de 6 a menos de 8 s, menor error medio y ninguna alarma nueva por archivo. Ni siquiera un resultado favorable anularía el primer examen. No se elige otro lector a posteriori.

En Confirmacion436R.csv, primario corresponde a 436 y final a 436R. La columna input guarda los argumentos del decisor sin etiquetas. Se reproduce cada decisión desde esos datos y se remuestrean manos completas por banda y serie.
