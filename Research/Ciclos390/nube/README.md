# 393 · Qué aprende la red de falsos finales

Las 16 redes examinan cada grabación por separado. En cada una de 38 ventanas se predice si la recuperación ha cruzado el 90 % y se estima el déficit de color restante. Una película que se detiene en 89,9 % tiene 38 respuestas negativas para el cruce. Se añaden pérdidas para la parte final y para asegurar que la probabilidad de cruce acumulada concuerde con la predicción temporal directa. El modelo conserva las clases de ausencia, detención y cruce, la distribución de tiempo condicionada al cruce, los dos relojes de 384 y la pérdida de ordenación de pares. No recibe el compañero, el nombre ni el tipo de luz como entrada.

En la rama ordinal se suma al reloj de cada tiempo candidato una puntuación de cambio de estado. Es proporcional a la suma de los logits posteriores a ese instante, con medio peso en la ventana del cambio. Un adelanto superior a 0,45 s recibe además una penalización proporcional al exceso durante el entrenamiento. El contraste ordinal combina estos dos cambios. No separa el efecto individual de cada uno.

| Redes | Canales de 392 | Reloj ordinal | Clave de resultados |
|---|---|---|---|
| 0–3 | Enmascarados | No | normal |
| 4–7 | Activos | No | doble |
| 8–11 | Enmascarados | Sí | pares |
| 12–15 | Activos | Sí | ambos |

Los nombres de columnas mantienen la compatibilidad de 388. En esta ronda los cuatro grupos usan entrenamiento por pares y dos relojes. La referencia externa no se retira de los primeros 56 canales que ya contenían combinaciones anteriores. Se contrasta únicamente añadir las 16 variables nuevas. Se usan las mismas cuatro semillas en los cuatro grupos. Cada modelo utiliza cinco bloques de convolución temporal con dilataciones 1, 2, 4, 8 y 1, conexiones residuales, compuertas y dos mecanismos de atención para resumir la secuencia.

Se descartaron del aprendizaje las huellas repetidas, los perfiles inválidos y las muestras sin trayectoria. Quedaron 6.230 perfiles de 858 manos con 1.783 pares. El conjunto de selección contiene 420 perfiles de 70 manos. Otros 420 de 70 manos distintas determinan dos temperaturas, 1,7 para la clasificación y 1,3 para el tiempo. El indicador auxiliar de cruce por ventana se usa como puntuación interna sin calibración adicional. Ninguna de estas cantidades es una probabilidad clínica.

En Google Cloud Run se ejecutaron dos trabajos con dos tareas cada uno en us-east4 y us-central1, cada una con una NVIDIA L4. Los cuatro trabajadores coincidieron durante unos 131 s. Hubo 3.000 pasos por red y 160 presentaciones por paso, con reposición. Los 7.680.000 ejemplos procesados incluyen repeticiones. Los pesos se eligieron por la pérdida de selección cada 100 pasos. Las matrices, el código y los pesos conservan las huellas de la ejecución.

La cuenta de servicio temporal tuvo acceso de lectura al contenedor privado de este ensayo y de creación en su prefijo de salida. Se transfirieron dos programas y una matriz NumPy de simulaciones. No se cargaron grabaciones reales. Se eliminaron los dos trabajos, el contenedor y la cuenta, y se comprobó el retorno al inventario previo. [Registro](Nube.json). Para la estimación de coste se mantuvo la hipótesis de 384 de 0,0002907 USD por segundo y tarea, con y sin espera. No se verificaron precios actuales, cargos adicionales, impuestos, saldo o créditos aplicados.

La función prepare en [entrenar393.py](entrenar393.py) carga banco393.npz. La función train en [train393.py](../train393.py) reproduce un índice a la vez. El archivo matrices.json permite verificar la entrada. Un nuevo entrenamiento puede variar según plataforma y versiones. Para reproducir las métricas se usan los pesos NumPy que acompañan a este informe.
