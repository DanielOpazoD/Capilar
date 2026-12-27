# Qué cambia en los cinco ciclos

[Informe](README.md) · [Protocolo fijado antes de la prueba](Protocolo.md) · [Cómo reproducir](Reproducir.md)

El fenómeno de referencia es el retorno del color del tejido comprimido. El simulador proporciona un instante de retirada y una trayectoria de déficit por zona. El T90 de referencia ocurre cuando el déficit agregado alcanza la décima parte de la amplitud inicial. La cámara solo registra valores de color. Los tiempos latentes del generador, las máscaras verdaderas, el tipo de cámara, el identificador de mano y la etiqueta de control no forman parte de las entradas del lector.

Se separan dos preguntas. ¿En qué instante ocurrió el cruce si lo hubo? ¿Hay evidencia suficiente para anunciar que sí ocurrió? Un modelo podría reconstruir bien la fecha al forzarlo a elegir un instante y dar una cifra en muchos controles. Por eso el examen separa el reloj interno, el anuncio y la abstención.

## 198 · Mantener el tejido en las mismas coordenadas

El [registro por ventanas](registro/README.md) busca la retirada del operador con cambios locales y exige confirmación. El origen del reloj se conserva en el comienzo estimado de la retirada. A partir de la primera vista del tejido se alinean los cierres siguientes directamente con esa vista. Se comparó esta técnica con acumular el desplazamiento cuadro a cuadro.

Se calculan 38 ventanas con cierres de 0,625 a 9,875 s. El registro devuelve 127 muestras de tejido y 23 de referencia, además del reposo. Si la geometría se pierde durante tres cierres sucesivos se puede rechazar toda la toma. Las señales anteriores quedan fijas. La aceptación del archivo sigue dependiendo de su trayectoria completa. La aplicación en tiempo real requeriría validar el estado de calidad en cada corte y latencias de captura e inferencia.

## 199 · Aislar una señal débil

Se comparan cuatro configuraciones de la [red](train201.py) en parejas de réplicas. Todas reciben las mismas 92 variables por ventana. Estas incluyen color y calidad de 13 zonas del atlas, dos momentos espaciales por zona y estadísticas de dos referencias. Los componentes de color se calculan como cambios de logdensidad respecto del reposo. Los modelos descuentan el cambio cromático común estimado por las referencias. También comparan zonas centrales y periféricas.

En la condición adaptativa, cada zona añade medias de tres y siete ventanas, desviación respecto del conjunto, ruido local y discrepancia de escalas normalizada. La red aprende el peso relativo de cada zona. Esta parte usa contexto a ambos lados de la ventana. Por lo tanto corresponde al análisis retrospectivo. El contraste entre condiciones estima el efecto conjunto de los promedios y la ponderación aprendida.

## 200 · Aprender la forma de cada trayectoria

El modelo retrospectivo usa una red recurrente bidireccional de dos capas. El codificador tiene 72 unidades por dirección. Las representaciones del comienzo, la zona media y la parte tardía informan una probabilidad de cruce y, según la variante, una o cuatro distribuciones de tiempo. Los pesos de combinación varían según la película. No se asigna una interpretación fisiológica a cada componente.

Como contraste, [Gemini Neon](Neon.md) propuso estimar en cada ventana la probabilidad de cruzar en ella dado que el cruce no ocurrió antes. Implementamos esta vía en [hazard200.py](hazard200.py). La función es compartida por todas las ventanas y no recibe un índice de tiempo. Utiliza cambio relativo de color, tendencia, curvatura, dispersión y calidad. El máximo observado y las diferencias con ventanas previas solo se actualizan con información disponible hasta cada cierre. El historial puede contener pistas indirectas sobre el tiempo transcurrido.

Si el riesgo en el intervalo j es hⱼ, la masa de primer cruce es hⱼ multiplicada por el producto de 1 − hᵢ de los intervalos anteriores. El producto restante al terminar es la probabilidad asignada a que aún no haya ocurrido el cruce. La pérdida excluye ventanas posteriores al evento. Los controles aportan observaciones sin cruce hasta el final.

Para tomar una decisión experimental se exigió una supervivencia inferior a la cuarta parte de la mínima encontrada en los controles de desarrollo. Se calcula la mediana temporal hasta ese corte, sin mirar la masa posterior. El [límite](Causal.json) se calibró con los perfiles históricos. Se examina por separado al cambiar la geometría. La probabilidad de haber cruzado y el porcentaje de color recuperado son magnitudes diferentes.

## 201 · Combinar hipótesis y entrenar la confianza

Los cuatro grupos cruzan integración adaptativa sí o no y una o cuatro distribuciones de tiempo. Para cada réplica se usó un generador de índices independiente del que inicializa las capas. Así las diferencias de arquitectura no alteran los lotes. Los lotes de 96 ejemplos contienen 48 históricos, 12 parejas históricas y 12 parejas nuevas de recuperación y detención. Las parejas comparten las condiciones del simulador. Se penaliza que el control reciba una puntuación de cruce similar o superior a la recuperación. En inferencia el lector solo ve una de las películas.

Se predice por separado una confianza de acierto en menos de 1 s y otra en menos de 0,50 s. Se construyen con probabilidades condicionales anidadas para asegurar el orden entre ellas y la de cruce, salvo redondeo numérico. La calibración auxiliar usa el error de la media temporal condicionada. Las tablas de fecha de las redes emplean su mediana y el lector integrado usa su propio reloj corregido.

Los pesos de las ocho redes se seleccionan en 143. La vía sin índice de tiempo se entrenó localmente en CPU sobre los mismos perfiles. [Auditoría de las GPU](nube/README.md).

## 202 · Exigir concordancia y permitir el rechazo

El [integrador](fusion202.py) conserva como ancla la fecha del 190 cuando este entregaba una cifra y, para nuevas candidatas, usa la mediana de la mezcla de distribuciones previa, 195 y 201 con pesos de 40 %, 30 % y 30 %. Ajusta el residuo mediante regresión robusta regularizada y limita la corrección a 0,32 s antes de atenuarla por desacuerdo. Los relojes comparten imágenes y parte de la representación. No se tratan como votos estadísticamente independientes.

Tres estimadores examinan presencia de cruce, error inferior a medio segundo y error inferior a un segundo. Un veto puede retirar una cifra heredada si parece probable un error grande. Las candidatas adicionales necesitan evidencia óptica y acuerdo entre generaciones. La [selección](ajustar202.py) elimina los ajustes con falsos positivos en desarrollo y penaliza especialmente errores de un segundo o más. La cifra de utilidad es un criterio técnico de selección sin interpretación clínica. Las estimaciones de desarrollo usan exclusión por campaña para entrenar los coeficientes, pero los umbrales se eligen en esas mismas campañas.

La decisión de promoción se basa en [el examen independiente](Resultado.json). El remuestreo utiliza pesos de Dirichlet por mano en cada uno de los tres escenarios, conservando las películas correlacionadas. Sus intervalos representan variabilidad dentro de estos escenarios sintéticos. No representan la incertidumbre de la práctica clínica.
