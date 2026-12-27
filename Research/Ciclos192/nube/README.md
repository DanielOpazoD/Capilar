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

## Resultados de desarrollo en 143

Las ocho redes tienen 226.864 parámetros cada una. Los pesos con menor pérdida de verificación se guardaron entre los pasos 1.100 y 1.800. Al repetir el cálculo en CPU con un hilo, la diferencia máxima de pérdida fue de 0,0000156. La [comprobación local](CPU.json) incluye la sensibilidad a invertir la secuencia y la estabilidad ante un cambio de orden del lote.

En la tabla, el RPS incluye los 1.915 perfiles. Las demás columnas corresponden a las 384 recuperaciones del reto de 6 a menos de 8 s. Los sesgos de ambos extremos se miden en las primeras y últimas 48 tomas por duración, cada grupo de 12 manos.

| Grupo | RPS | Pendiente | Sesgo de 6 a <6,25 s | Sesgo de 7,75 a <8 s | Error absoluto medio | Aciertos <0,50 s | T90 dentro del intervalo del 90 % |
|---|---:|---:|---:|---:|---:|---:|---:|
| Estrecho | 0,05772 | 0,461 | +0,539 s | −0,357 s | 0,392 s | 261 | 364 |
| Amplio | 0,05707 | 0,615 | +0,311 s | −0,304 s | 0,398 s | 268 | 368 |
| Estrecho con penalización | 0,05942 | 0,539 | +0,521 s | −0,258 s | 0,403 s | 269 | 371 |
| Amplio con penalización | 0,05819 | 0,745 | +0,096 s | −0,193 s | 0,460 s | 255 | 353 |
| Promedio de las ocho redes | 0,05611 | 0,586 | +0,378 s | −0,272 s | 0,377 s | 281 | 373 |

Ampliar el rango elevó la pendiente dentro de cada régimen de penalización. La rama amplia penalizada redujo el sesgo en ambos extremos y a la vez produjo el mayor error medio en las 384 recuperaciones. El efecto dependió del contraste. Por ejemplo, su pendiente fue de 0,643 a contraste base y 0,847 con contraste aumentado. El error absoluto medio respectivo fue de 0,562 y 0,358 s. La dependencia del rango de entrenamiento coexiste con diferencias asociadas a la calidad óptica. El diseño cambia tanto la dispersión como el centro del rango y el contraste se compara entre manos distintas. Por ello estos datos no identifican una causa única.

### Qué estima mejor la suficiencia

Se muestran los promedios de las métricas individuales de las ocho redes en todos los perfiles, incluidos los controles. Para ambos errores, se usa como objetivo la existencia de un cruce con una fecha dentro del margen. En Brier y ECE, los valores más bajos son mejores.

| Puntuación | Brier <0,50 s | ECE <0,50 s | Brier <1 s | ECE <1 s |
|---|---:|---:|---:|---:|
| Probabilidad bruta de cruce | 0,18356 | 0,21340 | 0,13801 | 0,11273 |
| Cabeza de suficiencia | 0,11290 | 0,03846 | 0,11654 | 0,04305 |
| Masa temporal dentro del margen | 0,10885 | 0,03170 | 0,11283 | 0,03174 |

La masa dentro del margen aporta un comparador simple frente a la salida aprendida. Estos valores caracterizan el entrenamiento y requieren confirmación en otras manos.

En un [análisis posterior de coherencia](Coherencia.json) se invirtió el orden esperado de las dos probabilidades en 52 de los 1.915 promedios de las ocho redes. La probabilidad de un acierto a medio segundo fue mayor que la del acierto a un segundo por más de un punto porcentual en tres casos. La máxima inversión fue de 1,72 puntos. Sustituir las dos probabilidades de cada inversión por su promedio redujo el Brier conjunto en menos de una millonésima. Se conserva la salida original. Para repetir el análisis se incluye [coherencia.py](coherencia.py), con el banco local como argumento posicional.

## Cómputo

Los cuatro procesos L4 completaron 25.600 pasos de entrenamiento, con 2.457.600 presentaciones de perfiles contando las repeticiones. Los cuatro intervalos de entrenamiento se solaparon durante 58,97 s. Este cálculo no indica la ocupación de los núcleos de cada GPU. La compilación duró 542,11 s. Cada tarea tuvo un límite de 900 s y cero reintentos.

El cálculo de cómputo por duración del servicio y compilación fue de 0,1715 USD. Incluida la espera del cliente en cada región se estiman 0,3287 USD. El acumulado desde el ciclo 77 se estima en 23,5063 USD sobre un presupuesto de 100 USD. Se mantienen los supuestos de precios previos, sin almacenamiento, transferencia, impuestos, conversión ni ajustes de facturación.

Se confirmó la retirada de los dos trabajos de Cloud Run, dos contenedores privados de almacenamiento, dos cuentas temporales y el repositorio de imágenes. El inventario final de servicios habilitados y vinculaciones de cuentas de servicio en el proyecto coincidió con el previo.
