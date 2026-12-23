# Piloto 391 · Protocolo de transferencia de contraste

Se ajusta en las 40 manos de estrés de 378 ya usadas en 385 y se verifica por separado en las 100 de estrés de 384, una por semilla, sin seleccionar según el resultado. Estas manos pertenecen al desarrollo histórico de Capilar. No se consulta el banco de 390. Ambas ramas de una mano viajan juntas y comparten seguimiento conocido y condiciones de luz. Cada película se ensaya antes del códec y con H.264 a CRF 17 y 28. El estimador solo recibe una rama. La medición comienza medio segundo después de la retirada y termina a los 9,75 s, sobre la malla temporal de 385.

## Hipótesis y métricas

El residuo de la compresión podría durar más que el intervalo entre ventanas. Se contrasta conservar una sola muestra de color por segundo con estimar la trayectoria completa desde el MP4. El criterio principal es el error óptico absoluto individual de 8 a 9,75 s ante CRF 28 frente al ajuste de 385. También se comprueba si el vídeo aporta algo frente a interpolar únicamente el perfil auxiliar a igual frecuencia. Se informan el error en toda la curva, la separación tardía del par, el signo de esa diferencia y los empates. El remuestreo conserva las dos ramas y ambos códecs por mano. Ningún resultado autoriza a declarar una mejora del T90.

Comparadores fijos

- Contraste leído directamente del MP4 y corrector lineal 385 por nivel de compresión.
- Señal auxiliar medida antes de codificar, un entero de 16 bits a pasos de 1/64 de punto logarítmico. Muestreo a 1, 2 o 4 Hz, iniciado en 0,5 s. Interpolación lineal con extensión constante si falta la última muestra.
- Fusión de esa señal con el MP4 corregido mediante la covarianza regularizada del error histórico. Se ajusta con las muestras de 378 a las que el corrector correspondiente no tuvo acceso, separadas por mano. A 4 Hz se puede leer directamente la señal en cada ventana.
- Sensibilidad a un desfase de una ventana en la señal auxiliar de 1 Hz. La última muestra disponible se conserva si falta la siguiente.

Se añade como comparador exploratorio un ajuste sin acceso al CRF, a los tiempos ni a la señal de captura. Se entrena conjuntamente en los dos CRF del primer grupo, con las entradas de 385 y variación temporal de tres escalas espaciales en ventanas adyacentes y separadas un segundo. Se compara en las mismas manos y no se selecciona un ganador para aplicarlo en 394.

## Control temporal

Para cada par se identifica la primera ventana en que el contraste de ambas fuentes RGB difiere en más de 10⁻⁸ puntos. Se cuenta en cuántas manos aparece una diferencia superior a 1/64 de punto en alguna ventana previa y en cuántas se observa al menos un segundo antes. Es una prueba exploratoria del uso de información futura por el codificador, los filtros y la interpolación. El primer cambio óptico resoluble en esta malla no es la fecha biológica de divergencia.
