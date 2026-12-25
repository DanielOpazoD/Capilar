# Elección cerrada antes del examen

La decisión de referencia se vuelve a ejecutar con las mismas entradas de 8 segundos. No hay ruta heredada automática. En el nuevo generador, la regla de 574 aceptó sombras de forma repetida. La red sola también aceptó sombras y el ajuste físico por sí solo fue insuficiente.

| Banco de desarrollo | Llegadas | Aciertos 574 | FP 574 | Aciertos a 8 s | Aciertos con confirmación | FP / anticipaciones del combinado |
|---|---:|---:|---:|---:|---:|---:|
| Calibración | 640 | 24 | 13 | 95 | 177 | 0 / 0 |
| Desarrollo con perturbaciones | 320 | 5 | 3 | 3 | 12 | 0 / 0 |

Se exploraron cortes en ambos bancos. Estas filas son optimistas. Los resultados de examen, adverso, nativo y el desafío suplementario de movimiento quedan fuera del diseño de los cortes. El desafío se evalúa con la misma regla, sin excepciones.

[Decisión](decision579.py) combina la media de los ocho relojes de cada ventana y el perfil físico. Pesos respectivos de 85 y 15 % con la ventana corta, 65 y 35 % con la larga. Un bosque de 96 árboles para cada ventana aprendió en las mismas familias de entrenamiento la fiabilidad del perfil. El índice agregado pondera el respaldo de la red y el bosque, el desacuerdo de tiempos y la dispersión entre réplicas. Puede superar uno. No es una probabilidad. El respaldo exigido es 0,94, o 0,91 y 0,88 respectivamente si el gradiente es fuerte, estable y se reproduce entre bloques alternos. Los demás criterios se aplican siempre. Hay un solo intento por ventana. No buscar el mejor instante.

La unidad de evaluación es una toma. El remuestreo es por familia, conservando variantes y controles. Primario por banco, aciertos estrictamente dentro de 0,5 s sobre todas las llegadas. Errores y sesgo solo donde hay cifra. Separar controles, llegadas posteriores al horizonte y abstenciones. La regla de no promoción en [Plan.md](Plan.md) incluye falsos nuevos por identidad de toma, aun si el balance total es mejor. La falta de ventaja en el capturador Swift también impide promoción. El experimento no activa mediciones en personas.
