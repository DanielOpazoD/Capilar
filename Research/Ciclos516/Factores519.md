# Capilar 519 · Medir el efecto de la reconstrucción

La red estima cuánto cambiarían las tres componentes logarítmicas locales, relativas a referencias, si la toma se hubiera registrado sin compresión con pérdidas. El entrenamiento de los brazos 2 y 3 incluye este objetivo junto con el de estimar el cruce. Se aprende una corrección aditiva y se conserva cada entrada donde sea visible.

La auditoría usa la versión RGB exclusivamente después de inferir con CRF18 o CRF28. El error es la distancia absoluta al contraste del RGB de referencia, en escala logarítmica recortada a ±0,16. Primero promedia las predicciones y luego mide el error en celdas y ventanas visibles en las dos versiones. Se informa por separado el resultado con el mismo origen estimado. Incluso allí, los movimientos de la malla pueden cambiar un parche entre versiones. Esta comparación mide el proceso completo de localización y registro además de la compresión. RGB sin pérdidas conserva los artefactos de iluminación y movimiento simulados.

La posible mejora de contraste, la separación de los pares y el resultado final de una toma son preguntas distintas. Una menor distancia al RGB de referencia puede coexistir con una decisión peor. El análisis factorial de los cuatro brazos registra las tres preguntas por separado.
