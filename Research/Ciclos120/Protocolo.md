# Capilar 120–124 · Plan previo

La pregunta de confirmación es si es posible emitir **más tiempos válidos desde 6 s y más aciertos en ese grupo**, sin falsos positivos adicionales frente a 82B y 85. Una recuperación debe alcanzar el 90 % simulado. Se cuenta desde el comienzo de la retirada. No se cambia esta definición ante una detención cercana al límite.

1. **120** medir cuánto se confunde el color residual por zona con la recuperación global y auditar la señal de referencia histórica.
2. **121** probar estimadores espaciales simples y el reloj de la zona central frente al conjunto. Separar sesgo, dispersión y pérdida de señal en recuperaciones lentas.
3. **122** entrenar doce redes en cuatro familias con y sin memoria de color por zona, con y sin especialización tardía. Predecir el cambio RGB limpio frente al reposo, escala de error y una distribución temporal con alternativa de ausencia de cruce. Comparar con el 116.
4. **123** aprender con bancos históricos cuándo medir y estimar la fecha. Contrastar detectores con y sin información zonal, medir errores de un segundo y estudiar los vetos en las dos detenciones conocidas.
5. **124** congelar un solo candidato y evaluarlo una vez en tres bancos de manos nuevas. Probar además la lectura individual del MP4 y publicar resultados negativos.

## Separación

Se usan los mismos 6.968 perfiles sintéticos de aprendizaje y 480 de selección de época que en 116. Para calibración local y elección de política sólo se autorizan bancos históricos hasta el 119. Los antiguos exámenes son desarrollo. La reserva 2.1.5 y los videos reales quedan fuera. El examen 125 incluye 960 videos de 96 manos, la deriva 192 de 48 y la combinación de luz y movimiento 768 de 96. El generador se comparte. Ni las etiquetas ni el video gemelo están disponibles en inferencia.

## Decisión

El tiempo de decisión de las nuevas aperturas es 9,9 s después del inicio estimado. Los tiempos son retrospectivos. No se extrapola el T90 si el lector considera que el cruce aún no ocurrió. Todo anuncio en un control o previo al cruce cuenta como falso. Se exige **cero falsos nuevos por identidad** frente a ambos lectores en cada uno de los tres bancos. Se informa por separado el 117, que no fue promovido.

En 125 se exige superar al 85 en número de cifras válidas y aciertos estrictos de menos de 0,50 s tanto en conjunto como desde 6 s, sin disminuir la precisión entre válidas, aumentar el error absoluto medio o el número de errores de al menos un segundo en ambos grupos. También se exige conservar los pares con y sin rebote acertados. Los casos sin perfil forman parte del denominador. Se publicarán cifras por banda temporal y por condición, con remuestreo por mano. Un resultado positivo sólo permitiría promover el lector de investigación para una nueva réplica. No implica validación clínica.
