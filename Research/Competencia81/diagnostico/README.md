# Capilar 81 · ¿Aportan información los dos pronósticos?

El análisis es descriptivo y no modifica la regla de admisión. Se comparan versiones de la misma escena simulada. En una el tejido recupera el 90 % del contraste y en la otra se detiene. El simulador proporciona el primer cuadro donde divergen las señales latentes de las dos versiones. Esta posición se usa exclusivamente para evaluar.

## Cómo reproducir

Desde Research/Competencia81, con el intérprete del proyecto activado, ejecutar

```sh
. ./entorno.sh
python -B diagnostico/competir.py --prueba-local
python -B diagnostico/competir.py
```

El primer comando de Python solo usa la mano 3650001 de ajuste y pesos aleatorios. El segundo necesita las redes congeladas y los perfiles extraídos de prueba y testigo. Escribe Comparacion.json y Pares.csv en este directorio.

## Qué representa cada medición

- Las familias son el modelo sin predicción auxiliar (`base`), con predicción sin entregar los errores al juez (`auxiliar`), con errores de competencia (`competencia`) y con competencia más aumento adicional de contraste en entrenamiento (`amplitud`). Cada una promedia tres inicializaciones. `ambas` agrupa las seis redes de las dos últimas familias. Las salidas de pronóstico de la familia base no se entrenaron, por lo que se omiten sus métricas de pronóstico.
- En cada región, las dos cabezas A y B predicen tres contrastes de color para 0,25, 0,75 y 1,50 s más tarde. El error se registra al vencimiento. Se usa la pérdida robusta de entrenamiento, raíz cuadrada de 1 más el error al cuadrado tras dividir por 2,5, menos 1. Una pérdida baja indica mayor proximidad al color observado. Se excluyen las celdas iniciales sin pronóstico vencido en cada horizonte.
- `persistence` mantiene constante el último contraste. `neutral` promedia a partes iguales las predicciones A y B antes de calcular la pérdida. Es la comparación directa con persistencia sin conocer la clase. `matched` usa la cabeza A en el cruce y la B en la detención, seleccionadas con la verdad del simulador. Es una referencia diagnóstica, imposible de elegir de antemano con certeza. Se promedia el error por red. En la cifra agregada, los horizontes más breves aportan más ventanas vencidas.
- La ventaja de A es el error de B menos el error de A. Se desea una ventaja positiva en los cruces y negativa en las detenciones. `before` y `after` comparan la ventaja media en el cruce menos la ventaja media en la detención para cada pareja, antes y después de la divergencia. La posición del cuadro se convierte a segundos desde el inicio del archivo. Se incluyen solo ventanas de observación completas a un mismo lado de esa posición en ambos videos, incluso si la retirada estimada difiere. Un pronóstico emitido antes de la divergencia se computa después si su observación de destino está enteramente después. Cuando no hay observaciones disponibles, el campo se deja vacío.
- `concordance` resume la fracción de diferencias positivas con medio punto por empate dentro de ±0,000001. `postCI` es un intervalo percentil del 95 % de la concordancia posterior, con 10.000 remuestreos por mano completa. Se busca una concordancia posterior más alta que la previa. En `afterStop` un valor negativo medio favorece a B. Las ventanas y los horizontes correlacionados no son observaciones independientes. Las ventajas acumuladas no son probabilidades.
- `gatePrefix` y `gateFinal` describen la diferencia entre las probabilidades internas de cruce en los dos videos con el prefijo común de ventanas y con la secuencia completa. `brier` compara la probabilidad final con la clase del simulador en todos los perfiles disponibles, incluidos nulos y activos. Se compara `competencia` con `auxiliar` para aislar el acceso del juez a los errores en el diseño de entrenamiento. No son cifras de T90 emitidas.
- `identicalPrefix` exige inicio estimado idéntico y coincidencia exacta de los tensores compactos desde el reposo hasta la última ventana anterior a la bifurcación. Una diferencia puede reflejar compresión, seguimiento retrospectivo o variación en el inicio estimado. `maxSuffixDifference` mide el máximo cambio en salidas visibles al perturbar solo el sufijo de seis perfiles con cuatro cortes y las doce redes. Se comprueban también las puntuaciones temporales tras aplicar el corte. Esta prueba se limita al procesamiento de los perfiles. No certifica causalidad desde el MP4.
- Un perfil faltante excluye a su pareja de estas métricas emparejadas. Los denominadores se declaran explícitamente. La evaluación de cobertura del lector debe mantener todas las películas en su denominador.

Una ventaja alta frente a las detenciones emparejadas sigue siendo compatible con aprendizaje de rasgos exclusivos del simulador. Por sí sola no implica precisión temporal ni ausencia de falsos positivos en grabaciones humanas.
