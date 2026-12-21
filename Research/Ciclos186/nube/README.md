# Capilar 189 · Entrenamiento retrospectivo en Google Cloud

[Diseño de la red](../train189.py) · [Control de entradas](matrices.json) · [Ficha de cada red](Entrenamiento.json) · [Pruebas de sensibilidad](Sondas.json) · [Ejecución y cierre](Nube.json)

## Cómo se aisló cada cambio

Los cuatro grupos tienen la misma arquitectura y utilizan las mismas dos semillas. El diseño es acumulativo. Cada comparación entre grupos vecinos evalúa lo que cambia al añadir un componente sobre los anteriores. No separa todas sus interacciones posibles.

| Pesos | Componente incorporado |
|---|---|
| 0 y 1 | Distribución de T90 y clase de ausencia de cruce. |
| 2 y 3 | Pérdida auxiliar que favorece una mayor puntuación para la recuperación que para su detención asociada. |
| 4 y 5 | Una GRU unidireccional aprende a pronosticar cómo se vería el color un segundo después en controles. El clasificador recibe los errores de pronóstico por zona sin transmitir gradientes al pronosticador. |
| 6 y 7 | Se incorporan posición, gradientes locales, contrastes entre vecinos, diferencia al centro y momentos espaciales orientados. |

Todas las redes usan lotes de 96 secuencias. El muestreo reúne 24 recuperaciones con sus 24 controles y añade 48 secuencias aleatorias. El emparejamiento interviene en el muestreo de todas las ramas. La pérdida adicional se activa a partir del segundo grupo. Los índices de pareja solo intervienen en el entrenamiento y la comprobación. Cada inferencia toma un único perfil.

La matriz sintética se cotejó con el perfil de cada campaña antes del envío. Se verificaron las dimensiones, la ausencia de valores no finitos, la identidad de la mano dentro de cada pareja, el desenlace opuesto, la corrección de índices al concatenar matrices y la separación entre conjuntos. Se usaron 5.709 perfiles de 716 manos de las campañas 125, 131 y 137, con 1.432 parejas. La selección de pesos utilizó 1.915 perfiles de 240 manos de la campaña 143, con 480 parejas. Las filas del 143 participaron en esa selección. Las cifras que siguen son diagnósticos del desarrollo y carecen de validez como examen independiente.

Los datos transferidos fueron las matrices de perfiles y etiquetas sintéticas, con dos archivos Python. La imagen se construyó a partir del [Dockerfile](Dockerfile). El entrenamiento no necesitó las películas ni identificadores personales. Los resultados se guardaron en un contenedor privado de almacenamiento con permisos de creación limitados a la carpeta de resultados para el trabajador. Las redes se cargan como matrices NumPy sin permitir objetos serializados con pickle.

## Cómo repetir las comprobaciones

Desde esta carpeta, con las aserciones activadas, la [auditoría](auditar.py) comprueba los registros locales, los archivos de pesos y los costos sin credenciales ni servicios externos.

```sh
python3.12 -B auditar.py
```

En el repositorio completo, con NumPy y PyTorch, estos dos comandos permiten repetir la verificación de pérdidas y las pruebas de sensibilidad. Se requieren los archivos locales de desarrollo. El redondeo puede variar entre equipos.

```sh
python3.12 -B comprobar.py --banco ../../../build/ciclos186/banco189.npz
python3.12 -B sondas.py ../../../build/ciclos186/banco189.npz ../../../build/ciclos186/z143.npz
```

Para reconstruir el entrenamiento se usa el [programa](entrenar189.py) en una carpeta de lectura con train189.py y banco189.npz. Dos trabajos de Cloud Run tienen GRUPO 0 y 1, respectivamente, con dos tareas por trabajo. Cada tarea entrena dos modelos secuenciales. La ejecución usa PILOTO_SALIDA para el nombre del contenedor y PILOTO_PROYECTO para el proyecto, además de CLOUD_RUN_TASK_INDEX. El programa exige CUDA y verifica la huella de las matrices antes de entrenar.

## Qué sugieren las pruebas internas

Las pérdidas al aplicar los pesos en CPU difirieron de las obtenidas en GPU como máximo en 0,00001782. Cada red tiene 224.599 parámetros. La pérdida de verificación alcanzó su mínimo registrado entre los pasos 900 y 1.300, según el modelo. La inversión del orden de presentación del lote conservó las predicciones dentro de la tolerancia fijada. [Comprobación en CPU](CPU.json).

La tabla resume la [sensibilidad](Sondas.json) de la predicción media de cada par de semillas. Un RPS más bajo indica menor error de la distribución temporal acumulada. Se contrasta la puntuación de cruce entre las dos tomas de una misma pareja. El recuento de controles con más del 90 % de probabilidad bruta sirve para estudiar el exceso de confianza en la red antes de aplicar los filtros del lector.

| Pesos | RPS original | RPS con sectores desplazados | RPS con cola inmóvil | Parejas ordenadas de 480 | Controles con >90 % de 1.053 |
|---|---:|---:|---:|---:|---:|
| 0 y 1 | 0,05864 | 0,05864 | 0,10587 | 456 | 4 |
| 2 y 3 | 0,05711 | 0,05711 | 0,10697 | 458 | 18 |
| 4 y 5 | 0,05981 | 0,06112 | 0,11011 | 451 | 12 |
| 6 y 7 | 0,06100 | 0,06340 | 0,11042 | 456 | 10 |

El ensayo desplaza tres sectores las ocho trayectorias externas completas y mantiene la posición del centro y de las cuatro regiones internas. Este procedimiento perturba la representación. No equivale a girar físicamente un dedo. La respuesta de las redes 4 y 5 muestra que el pronosticador ya diferencia las posiciones mediante sus entradas y salidas por zona. Cambiar de signo las dos componentes de cada gradiente solo modificó las redes 6 y 7, en los 1.915 perfiles de ambas. Su RPS subió a 0,06164 al invertirlas. Tener sensibilidad al gradiente y mejorar la precisión en otras manos son dos hipótesis distintas.

Congelar todos los descriptores posteriores a 6,5 s en su valor de ese instante produjo una pérdida apreciable en los cuatro grupos. La prueba conserva las etiquetas originales para medir dependencia de la información tardía, por lo que su resultado debe interpretarse como perturbación artificial de la entrada. También se incluyen ensayos de inversión temporal de referencias y de la secuencia completa.

### Pronóstico a un segundo

En 480 parejas de 144 manos se comparó el pronóstico medio de los pesos 4 a 7 con mantener constante la observación. Se midió el error absoluto de la diferencia verde menos rojo corregida por las referencias, promediado sobre 13 regiones y 22 tiempos objetivo de 4,5 a 9,75 s. Los valores se expresan en unidades del descriptor de color. El promedio por mano usa solo las tomas emparejadas de esa mano.

| Condición | Mantener el color | Pronosticar | Tomas que mejoran | Manos que mejoran |
|---|---:|---:|---:|---:|
| Detención | 0,20866 | 0,16385 | 399/480 | 124/144 |
| Recuperación | 0,22131 | 0,17087 | 416/480 | 125/144 |

Los cuatro pronosticadores predijeron mejor el color en ambos desenlaces al combinarlos. Esta mejora compartida puede reflejar propiedades comunes de la señal, como ruido o iluminación. Por sí sola no identifica una detención. Al limitar las entradas de esos módulos a 13, 21, 29 o 34 ventanas la discrepancia máxima con la predicción de ese prefijo dentro de la serie completa fue menor de 0,000001. La prueba abarca la GRU de pronóstico. La preparación de los descriptores y el clasificador bidireccional continúan siendo retrospectivos.

## Recursos y cierre

Las cuatro tareas L4 completaron 24.000 pasos en total, con 2.304.000 presentaciones de perfiles contando repeticiones. Se registró solapamiento de los cuatro intervalos de entrenamiento durante 16,17 s. No se midió la ocupación de los núcleos de cada GPU. Los trabajos tenían un límite de 900 s por tarea y cero reintentos. La compilación duró 429,46 s.

En el [registro de ejecución](Nube.json), la estimación de cómputo por duración del servicio y compilación fue 0,1786 USD. Incluyendo toda la espera del cliente para los dos trabajos fue 0,3113 USD. Con el supuesto de precios y el saldo histórico del ciclo anterior, el acumulado calculado alcanza 23,1776 USD sobre 100 USD. Almacenamiento, transferencia, impuestos, conversión y posibles ajustes de facturación quedan fuera del cálculo.

Se verificó la retirada de ambos trabajos, dos contenedores privados de almacenamiento, dos cuentas temporales de servicio y un repositorio de imágenes. El listado de servicios habilitados y las vinculaciones del proyecto para cuentas de servicio coincidieron con el inventario inicial al concluir.
