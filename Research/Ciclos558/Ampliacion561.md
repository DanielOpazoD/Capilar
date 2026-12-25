# Cambio de diseño tras la primera tanda en desarrollo

En 152 manos de ajuste, sin abrir ensayo, réplica ni detención suave, quedaron 65 ejemplos lentos con seguimiento compatible. En ellos el reloj de 556, forzado, se adelantaba una mediana de 1,57 s. La mediana del error firmado de los cuatro grupos nuevos por separado estuvo entre −1,08 y −0,92 s. En tres de los cuatro grupos la diferencia de las medianas del índice de cruce entre llegadas y sus detenciones fue menor de 0,05 en valor absoluto. Aun así el error del tiempo mejoró. En ausencia de blanqueamiento restar el fondo siempre dejó más variación que restar la falange.

## Segunda tanda y límites

- Separar el pronóstico de duración del permiso de dar una cifra. En entrenamiento, antes de que el pulpejo se detenga o prosiga, los dos gemelos pueden compartir el mismo pronóstico. Entrenar el pronóstico también antes de cruzar y con las detenciones, bajo la hipótesis explícita de continuación. La decisión de cruce exige evidencia observable en el propio video.
- Usar más datos de desarrollo con tiempos equilibrados y formas de detención variadas. Siete lotes b0–b6 de 64 manos. b0–b4 para ajustar las redes, b5 para elegir la época y b6 para comprobar el margen de seguridad, sin ajustar los pesos de las redes en b6. Sin intercambio con las 104 manos de examen. Entrenar con los nuevos datos de desarrollo y comparar con el primer grupo de redes. Los controles nulos suministran una referencia contrafactual durante el entrenamiento.
- Contrastar velocidades y cambios de los mismos puntos en tres escalas temporales. Medir la dispersión del cambio y la concordancia espacial, mantener el canal de la falange y poner a prueba las dos referencias de fondo. Comparar el avance del tejido con la posibilidad de una detención por dos métodos, ajuste de curvas y aprendizaje.
- Calibrar una sola regla fija y entregar todos los resultados en los mismos tres bancos ya establecidos. La lectura a 8 s decide la prueba. Las lecturas a 6 y 7 s se mantienen como análisis separados. No añadir una cifra por seguir intentando en cada cuadro. Preservar las reglas de publicación y seguimiento de Plan.md.

Los experimentos suplementarios nunca convierten el tiempo de pronóstico de un control en una referencia de cruce. Se contabiliza como falso positivo cualquier cifra en esos controles.
