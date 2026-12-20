# Del video a una cifra de T90

Un video puede apoyar dos afirmaciones distintas. La primera es que el pulpejo alcanzó el 90 % de recuperación óptica. La segunda es que podemos fechar esa primera llegada con menos de medio segundo de error. Acertar una no garantiza la otra. El T90 aquí describe una trayectoria del simulador. No se observa directamente el flujo sanguíneo.

## Qué aprende cada red

1. El lector previo estima el inicio de la retirada y el área de interés. Se registra el aspecto de reposo y se siguen localmente 150 puntos. El centro contiene 13 zonas. Otros 114 puntos muestrean el tejido próximo, ocho el anillo y 15 la falange. Se conserva el seguimiento retrospectivo.
2. La serie contiene 38 ventanas de 0,25 s centradas de 0,50 a 9,75 s desde la retirada estimada. La primera ventana efectiva arranca a 0,46 s. Las características incluyen razones de color en luz lineal, luminancia, contraste rojo y verde, calidad local, referencias externas y distribución espacial. Se excluyen 37 canales del lector histórico de la red causal. La política final todavía puede contrastar sus resultados con los relojes anteriores.
3. Cada red recibe 141 canales por ventana. Los filtros temporales solo miran hacia atrás. Cada prefijo estima si el cruce ya ocurrió, el déficit de recuperación, el cambio RGB respecto del reposo en las 13 zonas, una fecha y un indicador de error. La simulación proporciona las etiquetas. El criterio de cruce usa el centro de la ventana. Para el visor se considera que esa estimación está disponible al final de la ventana.
4. El conjunto usa cuatro familias de tres redes cada una. El intervalo que muestra el gráfico va del percentil 10 al 90 de sus votos. Mide desacuerdo entre modelos que comparten datos. No tiene cobertura estadística garantizada. El lector puede consultar todas las ventanas para la decisión final y también puede abstenerse.

## Dos comprobaciones de dependencia temporal

En la primera se sustituye el futuro de un perfil por ventanas de otra toma en cada uno de los 37 cortes interiores. Se comparan todos los canales de salida anteriores al corte. Se prueban cuatro perfiles por lote y todas las redes del ciclo, con tolerancia de 0,0001. Esta prueba detecta, por ejemplo, una convolución que se extiende hacia el futuro.

En la segunda se comparan dos MP4 que comparten sus fotogramas iniciales. Se procesan por separado, incluida la búsqueda de la retirada y la localización del tejido. Se revisan los datos de cada ventana que termina antes del primer fotograma que cambia. Esta comprobación queda limitada a las perturbaciones ensayadas. La selección de puntos visibles puede depender del resto del video aunque los filtros de la nueva red sean causales.

## Cómo interpretar las cifras

- El [protocolo](Protocolo.md) define el criterio de pase. La cobertura corresponde a las emisiones válidas divididas por todos los videos positivos, incluso los que no generaron perfil. Un control sin cruce debe quedar sin cifra.
- El error medio absoluto entre emisiones válidas depende del conjunto que el lector acepta. Por eso se informan también los aciertos sobre todos los positivos, los errores en tomas compartidas y los cambios de decisión. Las cifras se calculan sin redondear antes de aplicar el criterio estricto de medio segundo.
- Un voto superior a 0,5 es solo un diagnóstico intermedio. Para cada lector se informa por separado la puntuación de Brier, media del error cuadrático del voto respecto al estado binario de cruce. El panel muestra la estimación de la red del ciclo elegido. Puede diferir de la decisión de un reloj heredado.
- Con el mismo color observado pueden ser compatibles una modificación de la iluminación y una modificación de la reflectancia. La separación difusa depende de supuestos de supervisión sintética. La cámara, el compresor y la diversidad anatómica del generador limitan la extrapolación. El procesamiento inicial requiere un perfil largo y reposo visible. Esta prueba no valida el uso en vivo ni la lectura de videos truncados.

## Reproducción

Para verificar los resultados del paquete con Python estándar desde su carpeta, ejecutar lo siguiente.

```sh
python3 -B verificar.py
python3 -B auditoria/pruebas.py
python3 -B sombra.py
python3 -B nube/auditar.py
```

Para ejecutar la inferencia se necesita el repositorio completo, sus modelos históricos y el entorno de investigación de Python con PyTorch y NumPy. Desde Research/Ciclos102 se usó lo siguiente en la estación de trabajo.

```sh
. ./entorno.sh
export P="$PWD/../../build/r63/verificar/.venv/bin/python"
"$P" -B pruebas102.py
"$P" -B lector102.py --ciclo 102 --color prefijos.csv r107/muestra0-0.mp4
```

La interfaz de línea de comandos conserva el 85 por defecto. La opción de color requiere un modelo experimental y una ruta nueva. Si hay un perfil, exporta las 494 combinaciones de zona y ventana aun cuando el lector se abstenga. Los MP4 del panel son ejemplos elegidos tras puntuar cada lote.

El paquete incluye los pesos, las políticas y las tablas de resultados. Regenerar los bancos requiere también las tomas históricas y los datos intermedios del simulador del repositorio de investigación. El entrenamiento usa las series 84 a 87, el banco simétrico histórico y las series 89 a 95. La serie 88 selecciona la época. Los lotes históricos 96 a 100 calibran las reglas en 2.368 perfiles. La mano 4305038 del examen anterior se revisa por separado. No se incluyen datos personales.

## Relectura numérica

La relectura inicial de una muestra está en RelecturaEstable.json. Para la repetición completa, tras consolidar el tamaño del lote en lector102.py, se ejecutó `"$P" -B relectura102.py --completa`. Esta orden requiere los MP4 completos conservados localmente. El resultado registra por video los cambios de presencia o ausencia de cifra y la máxima diferencia de fechas entre los tres lectores de la auditoría. El lector 85 aparece como referencia y como elección conservada. No se infiere independencia entre ambas columnas.
