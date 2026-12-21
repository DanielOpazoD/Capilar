# Criterios de la serie 198–202 antes del examen 203

La unidad es una película. T90 se cuenta desde el comienzo de la retirada del operador hasta recuperar el 90 % del color del tejido comprimido. La versión retrospectiva necesita una ventana de 9,9 s tras la retirada estimada. La salida individual se agrupa desde 8 s. Los análisis conservan la fecha sin agrupar. Un anuncio en un control o antes del cruce real cuenta como falso positivo. Un error de fecha con anuncio posterior se mide en segundos. El acierto requiere error absoluto <0,50 s y un error ≥1 s cuenta como grande.

## Decisión principal

El 178 es la referencia de investigación. Se comparan también 182, 190, 196 y su configuración sin las seis curvas nuevas. Para aceptar el 202 se exige lo siguiente.

* Cero falsos en el examen principal, en transferencia y en la regresión del 185. Examinar además cualquier falso nuevo al repetir el 197.
* En toda la muestra principal, superar al 178 en cifras, aciertos y proporción de aciertos entre cifras válidas. Igualar o mejorar cobertura, aciertos y precisión de 190 y 196. No aumentar los errores grandes ni el error medio frente a 178, 190 y 196.
* En el reto lento, igualar o mejorar los aciertos y errores grandes del 178 y 190. El 30 % de cobertura general es una meta adicional. Informar cambios pareados por mano con remuestreo bayesiano estratificado, incluyendo las pérdidas de seguimiento en el denominador.
* Se publicará el resultado de la política completa aunque otra variante sea mejor. El examen se abre tras congelar los scripts, los pesos y la política. No se utilizará para reajustar las decisiones. Sin cambios de producto ni validación clínica.

## Experimentos

1. El registro de 198 se evalúa con sustitución de imágenes futuras y una muestra histórica de 197. En transferencia se aplicará a cada película por separado. Se comprobará si el riesgo por paso aporta una salida sin usar las ventanas futuras de color, con el mismo límite calibrado en desarrollo. Es un experimento aparte. La fusión principal conserva componentes retrospectivos. Las etiquetas de calibración corresponden al registro histórico y no garantizan seguridad al cambiar la geometría.
2. Diseño 2 × 2. Comparar el efecto de integrar adaptativamente las 13 zonas y el de aprender cuatro distribuciones de primer cruce por toma. Dos réplicas por combinación con el mismo orden de muestras por réplica. Para las redes, informar el error de fecha condicionado al cruce en todo perfil positivo y el error cuadrático de probabilidad de cruce en todos los perfiles. Informar por separado el sesgo cerca de 6 y de 8 s. La confianza de acertar en 0,50 s debe ser menor o igual a la de acertar en 1 s y esta a la de cruzar, con tolerancia numérica de 0,000002.
3. El comparador propuesto por Gemini Neon comparte la estimación de riesgo de primer cruce entre ventanas. No usa el índice temporal. Se limita la confianza con la supervivencia mínima de los controles de desarrollo. [Pregunta](Consulta.md) y [respuesta](Neon.md). No se presupone que una pendiente pequeña permita distinguir por sí sola 89 y 90 %.
4. Entrenamiento en 125, 131, 137 y 192, selección en 143. Fusión en 149, 155, 161 y 167, excluyendo campañas completas por turnos. Los componentes históricos ya han usado esas campañas. La evaluación de desarrollo es orientativa. No se ajustan umbrales en exámenes anteriores, transferencia ni reserva 2.1.5.
5. Examen principal con 240 manos y 1.920 videos. Transferencia con otras 48 manos y 192 videos de dos familias de curvas reservadas, lognormal y Gompertz, al mismo T90 por mano entre 4 y 9 s. Los controles de detención se emparejan dentro de cada familia. Además de cambiar la forma, los videos comparten elementos del simulador con el entrenamiento. El examen evalúa transferencia sintética.
