# Entrenamiento en Google Cloud Run

Las 16 redes comparten una entrada de 38 ventanas de un cuarto de segundo y 56 variables por instante. Las primeras 26 describen déficit, color, cambios temporales, diferencias entre centro y periferia, iluminación y predicciones anteriores. Otras diez son resúmenes de la película. Las 20 de 378 combinan las referencias externas y de la falange con las trece regiones seguidas. La normalización usa solo entrenamiento.

Las redes tienen cinco bloques temporales de convolución con compuertas, dilataciones 1, 2, 4, 8 y 1, conexiones residuales y atención temporal. Las tres salidas principales estiman el déficit de color, la presencia de cruce frente a detención y ausencia, y el tiempo condicional a que haya cruce. Una salida auxiliar aprende a reconocer la curva de dos componentes del simulador. En los grupos especializados combina los logits de dos salidas aprendidas. No recibe la familia de la curva en la inferencia. La activación puede responder a artefactos de las familias del simulador. No se debe interpretar como diagnóstico fisiológico.

Se cotejaron 6.944 intentos históricos. Para el aprendizaje supervisado se necesitan curva programada, perfil válido y huella de película única. Quedaron 5.404 perfiles para entrenamiento, 418 para selección de época y 408 para calibración. Se comprobó que no se compartieran manos. En el entrenamiento hay 1.545 pares. Se exigió la misma mano, familia y luz, con curva de detención compatible con el truncamiento de la curva de recuperación y archivos distintos. La igualdad de escena se basa en el diseño simulado. El índice del compañero es una etiqueta de entrenamiento y jamás entra en la red.

Los lotes de 160 incluyen 40 pares y 80 muestras aleatorias con reposición en los cuatro grupos. La penalización adicional de ordenación pide que el margen entre cruce y alternativas sea mayor para la recuperación que para su control. La pérdida común integra clasificación, error de la distribución acumulada, lado de 8 s, déficit y avance tardío. Da peso adicional a las recuperaciones lentas y detenciones. Se evalúa cada 100 pasos con la misma función de selección para todas las redes, sin la penalización de ordenación ni la de familia. Se conservan los mejores pesos. La misma semilla se repite para cada uno de los cuatro grupos.

| Índices | Reloj | Pérdida de ordenación |
|---|---|---|
| 0–3 | Común | Sin penalización adicional |
| 4–7 | Especializado | Sin penalización adicional |
| 8–11 | Común | Sí |
| 12–15 | Especializado | Sí |

El programa [entrenar384.py](entrenar384.py) distribuye cuatro tareas entre dos regiones. Cada una entrena cuatro variantes de 2.400 pasos. Se verifica la identidad de las matrices, del programa y de cada archivo de pesos. Las tareas recibieron dos programas y tensores simulados. La cuenta temporal solo necesitó leer el contenedor de datos del experimento y crear objetos en la ruta de resultados. El archivo Nube.json registra la imagen utilizada, el solapamiento entre trabajadores y el inventario posterior. El coste orientativo aplica la tarifa de referencia usada en 378, 0,0002907 USD por segundo y tarea, a dos cálculos de duración. Se excluyen comisiones, red, almacenamiento, impuestos y créditos. No es una factura.

Para reproducir el entrenamiento local se puede invocar prepare de entrenar384 con el directorio de las matrices y llamar a train de train384 para cada índice. La plataforma, las librerías y las implementaciones de los operadores pueden cambiar los pesos. Para verificar el ensayo realizado deben usarse las matrices de parámetros incluidas en pesos. Los JSON individuales conservan los pasos y la evolución de la pérdida.
