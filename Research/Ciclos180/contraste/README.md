# Contraste pareado · 48 manos inéditas

[Manifiesto del ensayo](Manifiesto.json) · [Generador](generar_contraste.py) · [Pruebas de integridad](comprobar_contraste.py)

**Pregunta.** ¿Cuánto cambia una medición de T90 al amplificar únicamente el contraste del tejido en la misma toma simulada?

Cada mano tiene cuatro videos de 30 fotogramas por segundo. El tiempo de referencia se encuentra entre 6 s y menos de 8 s desde la retirada. El control comparte la recuperación inicial y se detiene antes del 90 %. La exposición base se mantiene en 1,0 para todos los videos. Los valores 1,0 y 3,25 son multiplicadores del simulador. Se desconoce su equivalencia con la captura de un teléfono real.

| Toma | Multiplicador del cambio de color | Desenlace |
|---|---:|---|
| 0 | 1,00 | Cruce |
| 1 | 1,00 | Detención |
| 2 | 3,25 | Cruce |
| 3 | 3,25 | Detención |

Se usan las semillas 9100001 a 9100048. La asignación cubre dos familias de cámara y cuatro condiciones de imagen. Las condiciones son base, perturbación luminosa, movimiento y ambas perturbaciones. En cada una de las ocho combinaciones se genera una mano por cada tercio de segundo del intervalo de 6 a menos de 8 s. Los seis estratos conservan una variación temporal aleatoria interna. No se eligen ni descartan casos según las salidas de los lectores.

## Qué cambia y qué se conserva

La serie parte de las escenas del reto 90 y la capa de contraste del simulador 81. Se preservan la mano, el sitio de presión, los guantes, la geometría, los tiempos, el movimiento, las perturbaciones luminosas, la exposición, la semilla de ruido y la configuración de compresión. Se aplica el factor de contraste al cambio del color del tejido antes de componer la imagen. La cuantización, la saturación, el seguimiento y la compresión pueden responder a ese cambio. Su efecto forma parte del ensayo. El código comprueba en cada par que la única diferencia de configuración, aparte de la clave del archivo, sea el multiplicador solicitado.

La comparación primaria empareja las tomas 0 y 2 para cobertura y aciertos sobre todas las manos. Las tomas 1 y 3 permiten comparar los controles. Para estimar el cambio de error de reloj entre mediciones, conviene informar también el subconjunto con cifra en ambas variantes. Retener en el denominador las pérdidas de seguimiento y las abstenciones. La unidad independiente es la mano. Los 192 videos corresponden a 48 manos, 96 recuperaciones y 96 detenciones.

## Comprobaciones de la generación

Se recuperaron los 192 perfiles. Hubo 31 manos con guante y 17 sin él. Los 96 pares de contraste conservaron exactamente las trayectorias latentes de las 13 zonas y el déficit global. No hubo coincidencias con las 8.922 semillas, 67.757 claves ni 67.749 huellas históricas cotejadas hasta el 179.

Se obtuvieron 191 MP4 únicos. En la mano 9100042, sin perturbación adicional y con contraste de partida, la recuperación a los 7,987 s y su detención brusca generaron archivos idénticos. Con factor 3,25 se distinguieron sus bytes. Esto solo demuestra que existe una diferencia entre los archivos amplificados. Hay que comprobar por separado si los lectores logran reconocerla. Las cuatro películas se conservan.

## Archivos locales

El directorio de trabajo es `build/ciclos180/contraste` desde la raíz de Capilar. En `Manifiesto.json`, `key` identifica el archivo, `seed` la mano y `slot` la toma. `T` se expresa en segundos y vale null en las detenciones. `start` es el inicio real de la retirada en la referencia sintética. `target` registra la duración programada de la recuperación emparejada. `multiplicador` coincide con `tissue81`. `contrastPair` identifica la otra versión del contraste y `paired82` el otro desenlace. Estos metadatos se reservan para la auditoría y la puntuación posterior.

* `reto/clips/{key}.mp4` contiene los videos.
* `raw/{key}.npz` incluye la huella del video, el inicio de retirada estimado durante el registro y la matriz `x` de 39 × 150 × 4. El primer instante corresponde al reposo, y los 38 siguientes a las ventanas posteriores. En caso de registro ausente, el inicio se marca como −1 y la matriz queda vacía.
* `reto/{seed}.json` documenta los cuatro videos de una mano antes de extraer el perfil.
* `Manifiesto.json` reúne las referencias y la disponibilidad de perfil sin predicciones de T90.

## Reproducción

Para verificar la estructura del manifiesto basta Python 3.12 con las aserciones activas. Se ejecuta desde esta carpeta.

```sh
python3.12 -B comprobar_contraste.py
```

La generación y las comprobaciones completas requieren el repositorio de Capilar, el entorno del simulador y los históricos hasta el 179. El generador ocupa como máximo tres trabajadores simultáneos. Reutiliza las manos ya disponibles y exige que coincidan sus huellas. Para regenerar los videos desde cero, usar un directorio de trabajo limpio en una copia de investigación.

```sh
. ./entorno.sh
"$P" -B generar_contraste.py
"$P" -B comprobar_contraste.py --archivos --curvas
```

La opción `--archivos` comprueba los MP4, los perfiles y las coincidencias con los archivos históricos hasta el ciclo 179. La opción `--curvas` reconstruye las 13 trayectorias latentes por toma y verifica su igualdad exacta al cambiar de contraste, el T90 de las recuperaciones y la ausencia de cruce en las detenciones. Los resultados del lector quedan fuera del manifiesto. Uso exclusivo de investigación.
