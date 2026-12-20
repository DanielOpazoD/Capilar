# Cómo leer y reproducir Capilar 120–124

La pregunta es si una fecha suficientemente precisa se puede distinguir de una detención sin asignar tiempos a nuevos controles. El [plan](Protocolo.md) fija comparadores y decisión. Los informes describen el funcionamiento ante simulaciones. Un porcentaje simulado de color recuperado no es una medición directa del flujo sanguíneo. No hay una nueva referencia humana independiente.

## Separación de los datos

| Uso | Series | Qué se permite |
|---|---|---|
| Entrenamiento GPU | 84–95 salvo 88, más el banco simétrico según el manifiesto | 6.968 perfiles de 718 manos |
| Selección de época | 88 | 480 perfiles de otras 48 manos |
| Ajuste local | 96–107 | 6.672 perfiles en doce particiones por banco |
| Calibración | 109, 110, 111, 113 y dos retos de la serie 108 | 3.319 perfiles |
| Elección final entre reglas | Los anteriores y los tres bancos de 114–119 | 1.904 perfiles adicionales |
| Confirmación y dos retos | 125, deriva y estrés | 240 manos nuevas, 1.920 MP4 con 1.907 perfiles extraídos |

Una mano agrupa varias versiones. La unidad de remuestreo es la mano. Los lectores previos se desarrollaron con información histórica. Las comparaciones retrospectivas sirven para proponer y elegir. El [sello](r125/Sello.json) identifica la versión local de los programas, la política y los doce pesos cerrados para la confirmación. Los módulos heredados provienen del repositorio de Capilar. No hay identificación de persona, semilla, tipo de cámara o tiempo objetivo entre las entradas al modelo de decisión.

## Experimentos de color

En [120](r120/README.md) y [121](r121/README.md) se compara la señal verdadera del simulador con el color de las imágenes y el de modelos anteriores. La referencia de color en cada zona es el RGB que simula el generador bajo iluminación constante menos su reposo previo. El operador empieza a retirar el dedo en el origen temporal. El lector toma 38 ventanas de 0,25 s centradas de 0,50 a 9,75 s desde la retirada estimada. Las primeras décimas faltan en estos perfiles. Los valores de reposo intervienen en la definición del residuo. No se recorta la recuperación fisiológica simulada al intervalo visible de la gráfica.

En [122](r122/red122.py) la red compara 13 zonas con sus vecinas, el halo y la falange. Una mezcla por canal pondera las referencias de luz. Se enmascaran señales con registro débil y se entrenan pronósticos de continuación y detención. Se perturba una referencia o se atenúa un canal en parte del entrenamiento. Se utiliza el mismo banco binario del 116 y la misma composición de lotes. No se suben las pruebas a la GPU.

| Familia | Reconstrucción RGB por región | Ponderación adicional |
|---|---|---|
| 0 | Observación local y vecindario | Ninguna |
| 1 | Añade memoria temporal | Ninguna |
| 2 | Observación local y vecindario | Tardíos y detenciones próximas |
| 3 | Añade memoria temporal | Tardíos y detenciones próximas |

Las cuatro familias comparten una red temporal para el reloj. Sólo la reconstrucción del color alterna memoria. Las tres réplicas por familia utilizan semillas emparejadas. La distribución de 39 clases reserva 38 para las fechas y una para la ausencia de cruce observable. Si la masa se concentra en la última clase, la fecha condicional por sí sola carece de valor. El peso del entrenamiento cambia entre familias. Una puntuación de la red no tiene por qué ser una probabilidad calibrada.

## Qué significa la incertidumbre

La [escala estimada](incertidumbre122.py) combina el promedio de las escalas al cuadrado con la variación entre redes. Las escalas se aprenden con un error absoluto por canal. El panel expresa esa escala en niveles de color. La incertidumbre temporal y la de color son distintas.

La calibración usa los bancos 109, 110, 111 y 113. Para cada mano se calcula el peor error dividido por la escala en todas sus tomas con perfil, instantes, zonas y canales. Se toma el estadístico de orden superior correspondiente al 90 % con la corrección de tamaño finito. El mismo cálculo se repite para la media espacial del error y para el déficit global. La banda de déficit usa una escala de 0,01 más la desviación entre redes. Ninguna operación divide la incertidumbre por la raíz de trece. [Factores fijados](r122/Bandas.json) · [Pruebas de cobertura](r125/Color.json).

Esta banda conjunta es una prueba descriptiva de incertidumbre, no un intervalo clínico de T90 ni una puerta de aceptación. El número de variantes, los movimientos y la iluminación cambian entre bancos. No hay garantía de cobertura para una mano concreta. La cobertura de una banda se refiere a que contenga el objetivo y se distingue de la cobertura del lector, que se refiere a informar una cifra en una recuperación.

## Comparar y decidir

Las [observaciones de Gemini Neon](r120/Neon.md) motivaron medir el error común por trayectoria. La [segunda revisión](r123/Neon.md) pidió separar el beneficio espacial del temporal. En [123](fusion123.py) se confrontan los relojes solos, el promedio espacial, el orden de zonas permutado en cada instante, el último instante repetido y las trece zonas ordenadas. Son controles sobre las entradas de la combinación final. Los relojes que se reutilizan ya procesan imágenes con estructura espacial. Por tanto esta comparación sólo aísla el valor incremental de aportar los mapas explícitos.

Se ajustan por separado dos regresiones logísticas y dos regresiones robustas. Se aprende si hubo cruce, si el reloj inicial estima bien la fecha y cuánto conviene corregirla en general y en los casos estimados largos. No se proporciona la duración verdadera para elegir el reloj en inferencia. Se ajusta sin uno de los doce bancos de desarrollo cada vez y se obtienen predicciones para el banco omitido. En confirmación se promedian los doce ajustes.

En [124](elegir124.py) se comparan 162 reglas de desarrollo. Las propuestas adicionales se ordenan por evidencia de cruce, precisión y acuerdo temporal. Se impone por banda estimada un margen adicional sobre la puntuación más alta de los controles elegibles de ajuste y calibración. El margen no garantiza ausencia de falsos futuros. Los lectores que discrepan reciben un veto adicional. El máximo ajuste sobre una fecha previa es 0,38 s. Las opciones se ordenan primero por número de falsos nuevos y luego por una función de utilidad que pondera doble los lentos, penaliza errores grandes y considera aciertos, cobertura y error medio. Los tres exámenes nuevos quedan fuera de la elección. [Reglas comparadas](r124/Seleccion.json).

## Reproducción

Desde la carpeta del informe con Python 3.12, sin conectarse a Google Cloud, se pueden recalcular los indicadores y comprobar la coherencia de los registros.

```sh
python3.12 -B verificar125.py
python3.12 -B comprobar_relectura.py
python3.12 -B auditoria/pruebas.py
python3.12 -B nube/auditar.py
python3.12 -B tablas125.py
python3.12 -B detalle125.py
```

El lector de video requiere el repositorio completo y el entorno científico de las series anteriores. Ejemplo local desde Research/Ciclos120 con el intérprete instalado en el proyecto.

```sh
. ./entorno.sh
../../build/r63/verificar/.venv/bin/python -B lector124.py r125/125-0-0.mp4
```

El ZIP incluye el laboratorio sin conexión, ejemplos simulados, pesos de la nueva etapa, tablas y registros. El lector depende además de los pesos heredados de Capilar y la reproducción de los entrenamientos requiere los bancos originales. [Generación del banco](simulador/README.md) · [Pruebas ópticas](reto/README.md) · [Ejecución y coste](nube/README.md).
