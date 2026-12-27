# Segunda decisión · 581 y 582

Se abrieron examen, adverso, nativo y movimiento **después** de 399eba6d. En los dos bancos de series 580 cometió cuatro falsos positivos nuevos, tres sombras y un caso mixto. En cuadros sintéticos de 1080p recuperó siete llegadas y en el desafío de movimiento no emitió ninguna cifra. Ambos comportamientos pueden deberse en parte a la representación de los datos.

La huella irregular S de 581 permitió eliminar las tres sombras observadas. También habría perdido las siete llegadas de cuadros. Allí la variación entre zonas era suave. Se conserva como comparación, con un corte de 1,5 sobre la ventana en que emitió 580.

En 582 se compara el gradiente con una recuperación de fase común y con 24 desplazamientos sinusoidales locales de luz en dos ejes. La diferencia es la longitud de la ventana por el logaritmo de la razón de errores cuadráticos. La alternativa de luz puede cambiar de frecuencia y orientación. Si el ajuste de fase tiene suficiente ventaja (>2) se admite una huella suave. Si hay detalle irregular (S > 1,65), basta con que la explicación luminosa no domine (diferencia > −7). Vetos separados por ruido y cambio persistente de textura en bloques de 1 s. El rango de frecuencias e hipótesis no cubre todas las geometrías de luz.

La primera decisión requiere los controles de 579 y los nuevos. Con 2 s más se evalúa de nuevo si no hubo cifra. Se exige concordancia entre dos ajustes que ponderan de modo distinto la línea de base (diferencia <0,30 s), índice >0,90 y las demás condiciones de [decision582.py](decision582.py). Sin cambio de origen, límite de 8 s ni correcciones posteriores de cifras emitidas.

Resultados retrospectivos de 582, usados para diseñar esta regla. En examen hubo 143 aciertos y en adverso 29, sin falsos positivos ni anticipaciones. En nativo quedaron cuatro aciertos y en movimiento ninguno. Se usaron las referencias de esos cuatro bancos. Esos resultados no son una segunda evaluación independiente.

## Réplica antes de abrir resultados

Usar sin ajustes en replica, dificil, giros, cuadros y relieve. Comparar 574, 580 y 582, con los mismos criterios de Plan.md. En relieve incluir las sombras ópticamente indistinguibles en el recuento principal. Una cifra en ellas basta para impedir promoción. En giros informar cobertura nula aunque el lector evite todas las alarmas. Las réplicas independientes de semillas no constituyen un nuevo simulador físico. El objetivo es averiguar qué se transfiere y qué depende de cómo se generan los datos.
