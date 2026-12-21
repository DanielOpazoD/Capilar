# Capilar 195 · Rango temporal y suficiencia de la señal

[Redes y entrenamiento](../train195.py) · [Composición de los datos](../Banco195.json) · [Huellas de las matrices](matrices.json) · [Pesos seleccionados](Entrenamiento.json) · [Auditoría de cómputo](Nube.json)

## Qué se compara

Cuatro grupos de dos redes comparten arquitectura, criterios de selección y dos semillas. Se varía el rango de T90 de las parejas nuevas y la penalización del sesgo temporal. Cada grupo conserva los casos históricos con su variedad de tiempos.

| Pesos | T90 de las recuperaciones adicionales | Penalización del sesgo |
|---|---|---|
| 0 y 1 | 6 a menos de 8 s | Desactivada |
| 2 y 3 | 4 a menos de 9 s | Desactivada |
| 4 y 5 | 6 a menos de 8 s | Activa |
| 6 y 7 | 4 a menos de 9 s | Activa |

Se cotejaron 5.709 perfiles históricos con las matrices del ciclo 189 y 576 perfiles nuevos de 144 manos con sus cuartetos originales. Cada cuarteto tiene dos duraciones, cada una con recuperación y detención. No se perdió ninguna de esas tomas. El ensamblado conserva los 6.285 perfiles. Cada red utiliza 5.997 de ellos como población de muestreo, con 288 pertenecientes al rango nuevo asignado. Se verificaron los tiempos, los índices de pareja y la separación por mano entre los perfiles nuevos y las campañas de desarrollo anteriores relevantes.

Un lote incluye 48 perfiles elegidos al azar del histórico, 12 parejas históricas y 12 parejas nuevas del rango asignado. Cada pareja contiene una recuperación y su detención asociada. En el entrenamiento de las ramas penalizadas se calcula el residuo temporal medio para intervalos que se solapan, moderando el peso de tomas con mayor varianza y limitando la contribución de errores extremos.

Las matrices de entrada contienen 38 ventanas de 92 variables. El extractor utiliza 14 referencias y 52 variables de las 13 zonas. El control de inversión de los 26 componentes de gradiente verifica que la rama de gradientes queda desconectada en este ensayo. La salida principal describe 38 intervalos de T90 y una clase sin cruce. El análisis es retrospectivo.

Cada red añade dos salidas que predicen la probabilidad de un cruce con error absoluto menor de 0,50 s o de 1 s. Se emplea la media temporal condicionada al cruce para definir estos objetivos. Los gradientes de estas dos salidas no modifican el extractor compartido. Sus entradas incluyen características de la secuencia y de la distribución, sin tiempo real, rango de entrenamiento, identificador de mano ni índice de pareja. Ambas predicciones se aprenden por separado y podrían violar el orden esperado.

## Alcance de las pruebas internas

La campaña 143 contiene 1.915 perfiles de 240 manos simuladas, con 862 cruces y 1.053 controles. Se utilizó para seleccionar los pesos de menor pérdida de cruce y tiempo. Las cifras del [análisis de sensibilidad](Sondas.json) caracterizan el desarrollo. La prueba de generalización corresponde a campañas nuevas.

* Se compara cada pareja de semillas por su distribución media. La puntuación de probabilidad ordenada (RPS) resume las diferencias cuadráticas entre la distribución acumulada y el desenlace acumulado de referencia. Se incluye la clase sin cruce. Una puntuación menor indica menor error.
* Para analizar el sesgo temporal se incluyen todas las recuperaciones, incluso aquellas que el lector rechazaría. Se usa la mediana de la distribución condicionada a que ocurra un cruce, con interpolación uniforme dentro de cada intervalo de 0,25 s. El sesgo es la estimación menos la referencia. Se informa también la pendiente de las estimaciones sobre los tiempos de referencia, con término independiente. Una pendiente inferior a uno sugiere una reducción de la amplitud temporal en el grupo.
* El intervalo central del 90 % se calcula sobre esa misma distribución condicionada. Se comprueba la fracción de recuperaciones cuyo T90 está dentro de sus límites. Esta magnitud es distinta de la cobertura de emisión del lector.
* El reto lento de 143 agrupa 384 recuperaciones de 96 manos en el intervalo de 6 a menos de 8 s. Se repite el diagnóstico por contraste base y aumentado, con 192 recuperaciones por nivel. El multiplicador de contraste se lee solo después de la extracción de los perfiles y queda fuera de las entradas de la red. Las medidas de una misma mano comparten condiciones.
* Se comprueba cada cabeza de suficiencia individual con el objetivo que vio en entrenamiento. Para cada red se comparan tres puntuaciones para el mismo desenlace. Se estudia la salida de suficiencia, la probabilidad bruta de cruce y la masa temporal conjunta que cae dentro del margen alrededor de la media condicionada. El Brier es el error cuadrático medio de probabilidad. El error de calibración esperado (ECE) agrega diez tramos fijos, ponderados por su número de casos.

## Reproducir la auditoría

Desde esta carpeta, el primer comando verifica los registros, los pesos y el coste calculado con Python 3.12 y las aserciones habilitadas. Los demás requieren NumPy, PyTorch y los insumos locales del repositorio completo. Los errores de redondeo pueden cambiar en otros equipos.

```sh
python3.12 -B auditar.py
python3.12 -B comprobar.py --banco ../../../build/ciclos192/banco195.npz
python3.12 -B sondas.py ../../../build/ciclos192/banco195.npz ../../../build/ciclos186/z143.npz ../../../build/ciclos138/estres/reto.json
```

La [imagen de trabajo](Dockerfile) usa el [programa de entrenamiento](entrenar195.py), train195.py y banco195.npz en una carpeta de lectura. Dos trabajos tienen GRUPO 0 y 1. Cada uno contiene dos tareas, con el índice CLOUD_RUN_TASK_INDEX. Se requieren las variables PILOTO_SALIDA para el contenedor y PILOTO_PROYECTO para el proyecto. Se verifica la huella del banco antes de entrenar. Los trabajadores solo pueden crear objetos bajo el prefijo de resultados. La transferencia de datos de estudio se limita a matrices sintéticas y programas, sin imágenes ni identificadores personales.
