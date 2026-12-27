# 411 · ¿La misma mano podría haberse detenido antes de llegar al 90 %?

El componente [rival411.py](rival411.py) contrasta la llegada con la detención y la ausencia de evento. Procesa una película por vez. El identificador de la mano, el tiempo del simulador, los relojes históricos y las decisiones de otros lectores quedan fuera de sus entradas. Comparte datos ópticos con ellos, por lo que sus errores pueden coincidir.

## Aprendizaje

Se reutilizaron las matrices simuladas y las divisiones por mano de [402](../Ciclos402/nube/matrices.json). Fueron 6.944 perfiles de 876 manos para entrenamiento, 660 de 76 manos para elegir la época con menor pérdida de clasificación y 420 de 70 manos para calibración logística. La calibración contiene 210 recuperaciones y 210 controles. La puntuación representa una probabilidad ajustada a esa mezcla experimental. Cambiar la mezcla, la cámara o la duración puede cambiar su interpretación.

Para cada película se calculan 172 variables en ocho bloques entre 0,5 y 9,75 s. Se siguen trece regiones con tres representaciones del color. Se comparan la progresión tardía de cada zona, su mediana y dispersión, el desacuerdo central y periférico, la estabilidad de las referencias y el cambio fuera del eje cromático esperado. Se ajustaron en CPU seis redes de 48 unidades ocultas con activación tangente hiperbólica. Dos usan clasificación binaria. Cuatro añaden una pérdida que favorece la llegada sobre la detención de su misma escena, con 2.060 parejas históricas que comparten la cinética inicial. Se promedian las seis salidas antes de aplicar la calibración.

El módulo produce un único valor por video con `score(x)`, para matrices NumPy de forma N × 38 × 124. El cero reservado a la ausencia de señal en las trece zonas impide convertir un perfil vacío en evidencia de recuperación. Se debe comprobar aparte la validez del seguimiento.

## Diagnóstico abierto, con pesos ya fijados

Ninguno de los dos bancos de la tabla participó en el ajuste de pesos ni en la calibración de esta rama. Cada banco contiene 384 recuperaciones, sus 384 detenciones y 192 ausencias de evento. Las métricas de orden comparan los dos archivos de una misma escena y cuentan medio punto por empate. El error de Brier evalúa la clasificación de archivos individuales, incluyendo los casos sin evento.

| Medida | Banco 400 | Banco 406 |
|---|---:|---:|
| Orden correcto con las seis redes | 86,07 % | 90,36 % |
| Orden correcto con las dos de clasificación | 85,29 % | 89,32 % |
| Orden correcto con las cuatro con contraste | 86,59 % | 90,10 % |
| Parejas con diferencia mayor de 0,05 | 268/384 | 293/384 |
| Empates de puntuación | 7 | 8 |
| Error de Brier | 0,170 | 0,165 |

Las dos familias tienen semillas y tamaños diferentes. La comparación entre ellas es descriptiva. Las ocho parejas de 406 con archivos idénticos produjeron empates.

## Efecto de exigir una puntuación mínima a decisiones ya tomadas

Cada columna usa las salidas del lector del mismo número que el banco. Las celdas dan primero las respuestas útiles y luego las falsas alarmas. Este ejercicio solo retira respuestas existentes. No cambia el tiempo estimado ni abre nuevas mediciones.

| Puntuación mínima | 400 sobre 400 | 406 sobre 406 |
|---|---:|---:|
| Sin filtro | 40 / 10 | 26 / 3 |
| 0,50 | 40 / 10 | 26 / 3 |
| 0,70 | 33 / 8 | 22 / 3 |
| 0,80 | 24 / 8 | 19 / 1 |
| 0,90 | 8 / 4 | 7 / 1 |

El umbral 0,80, aplicado solo a 406, todavía dejaría pasar 23 de 384 detenciones. Al combinarlo con las respuestas heredadas queda una falsa alarma con puntuación 0,966. Una recuperación puede obtener mayor puntuación que su control emparejado y ambos pueden puntuar alto. Se aconseja conservar la competencia con la detención en la revisión de respuestas heredadas y de rescates, y medir cuánto añade frente al resto de condiciones en un examen independiente. No es validación clínica.

## Reproducción

Las pruebas portátiles requieren NumPy, [los pesos](Pesos411.npz) y ambos módulos. El diagnóstico requiere el repositorio con el entorno de esta serie y los perfiles históricos ya preparados.

```bash
python3 -B -m unittest pruebas411
source ./entorno.sh
"$P" -B rival411.py --diagnostico
```

Con una copia de trabajo separada, `"$P" -B rival411.py` reproduce el ajuste con PyTorch y SciPy. La ejecución sin argumentos escribe Pesos411.npz. Se debe conservar el archivo sellado de la evaluación.
