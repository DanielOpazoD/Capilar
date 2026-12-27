# Bancos sintéticos de los ciclos 84 a 89

Cinco exámenes independientes por semilla para desarrollo adaptativo y una confirmación final. El código de esta carpeta genera las observaciones y comprueba su integridad. No compara modelos, no elige políticas y no asigna méritos al lector. Cada ciclo puede orientar el siguiente. La evidencia de los cinco exámenes es exploratoria si se usa así. La confirmación debe evaluarse una sola vez con la regla elegida y sellada antes de abrir sus resultados.

## Diseño fijado antes de la extracción

| Ciclo | Semillas prueba | Semillas testigo | Manos | MP4 |
|---|---|---|---:|---:|
| 84 | 3884001–3884024 | 3884101–3884124 | 48 | 480 |
| 85 | 3885001–3885024 | 3885101–3885124 | 48 | 480 |
| 86 | 3886001–3886024 | 3886101–3886124 | 48 | 480 |
| 87 | 3887001–3887024 | 3887101–3887124 | 48 | 480 |
| 88 | 3888001–3888024 | 3888101–3888124 | 48 | 480 |
| 89 | 3889001–3889048 | 3889101–3889148 | 96 | 960 |

Se conserva el [simulador de 82](../../Invariancia82/simulador/README.md), incluidos la cinética, la óptica y el orden de los diez índices. La mitad de cada brazo usa cada una de las dos cámaras. Cada mano tiene una recuperación entre 1,25 y menos de 4 s y otra en una de las tres bandas largas, de 4 a menos de 6, de 6 a menos de 8 y de 8 a menos de 9,5 s. Por brazo y cámara hay cuatro manos de cada banda larga en los ciclos 84 a 88 y ocho en 89.

- El brazo prueba usa factores de contraste tisular 2, 3,25 y 4,5 con igual frecuencia por cámara. Las exposiciones de 84 a 88 son 0,88, 1,16, 1,48 y 1,80 con tres manos por nivel y cámara. El generador heredado asigna las exposiciones por bloques de tres. Al ampliar 89 a 24 manos por cámara, los tres primeros niveles se repiten seis veces cada uno y los niveles 1,80 y 2,10 se repiten tres veces cada uno. Esta última exposición solo aparece en confirmación dentro de esta serie.
- El brazo testigo conserva los factores de contraste y exposición originales, ambos iguales a 1. Las manos de prueba y testigo son distintas. El contraste entre brazos combina cambios del tejido, exposición y composición de la muestra.
- Para cada mano hay dos pares de recuperaciones con y sin rebote, dos detenciones limpias, un nulo, una recuperación aún activa al terminar la ventana y dos versiones de la detención larga con cambios ópticos. Los efectos añadidos específicamente en los índices 8 y 9 de este diseño se aplican a detenciones. Por sí solo no permite medir cuántas recuperaciones completas se rechazarían con esas perturbaciones. El [desafío simétrico de 83](../../Optica83/simulador/README.md) prueba esa cuestión en otro banco.

| Índice heredado `index82` | Película | Referencia emparejada |
|---:|---|---:|
| 0 | Recuperación corta | — |
| 1 | Detenida corta | 0 |
| 2 | Recuperación larga | — |
| 3 | Detenida larga | 2 |
| 4 | Sin blanqueamiento | — |
| 5 | Activa al finalizar | — |
| 6 | Recuperación corta con rebote posterior al cruce | 0 |
| 7 | Recuperación larga con rebote posterior al cruce | 2 |
| 8 | Detenida larga con brillo | 3 |
| 9 | Detenida larga con cambio cromático local | 3 |

La unidad independiente para remuestreo y partición es la mano. Diez películas de una mano representan dos tiempos fijados, no diez eventos independientes. Los metadatos de cámara, índice, coordenadas, clase y tiempo se destinan a controles y evaluación. El lector debe recibir exclusivamente las observaciones correspondientes.

## Archivos y orden de publicación

La raíz de trabajo es `build/ciclos84`. La tabla completa de semillas se publica antes de generar los MP4 en `sets.json`. En cada carpeta de ciclo se crean las siguientes salidas.

1. `<brazo>/clips/<clave>.mp4` y `<brazo>/<semilla>.json` conservan el contrato anterior. El manifiesto de la mano se publica tras comprobar los SHA-256 de los diez archivos y verificar los seis pares sobre píxeles decodificados. Un cambio óptico debe preservar el prefijo previo al pulso. El rebote debe preservar el prefijo hasta el T90 y una detención hasta la bifurcación de la señal.
2. `raw/<clave>.npz` se calcula mediante `capturar82.process`. Se conservan observaciones completas, reloj de retirada estimado, evento del comparador heredado y huella del MP4. Un perfil ausente utiliza el formato vacío del extractor y sigue contando en el banco. La verificación comprueba integridad, dimensiones y finitud, sin abrir resultados de los modelos en competencia.
3. `prueba.json` y `testigo.json` consolidan las manos por orden de semilla y, dentro de cada una, por índice.
4. `referencia.npz` conserva `keys` y `d` en orden prueba seguido de testigo. Se reutiliza [la reconstrucción anterior](../../Optica83/simulador/latente83.py). El déficit tisular simulado de 30 Hz se interpola linealmente en 38 tiempos de 0,50 a 9,75 s desde la retirada estimada. Los perfiles ausentes llevan ceros y deben excluirse mediante la máscara de observaciones. Un nulo válido también tiene déficit cero, lo que impide usar esa señal aislada para inferir que hubo cruce. El archivo de referencia queda reservado para evaluar la reconstrucción.
5. `ready.json` se publica por reemplazo atómico al terminar y verificar todos los archivos `raw` del ciclo. Certifica los recuentos y SHA-256 de los dos manifiestos consolidados y la referencia. La disponibilidad de los insumos y el sello de la política del lector se verifican por separado.

## Reproducción

Con las dependencias locales de 83, desde esta carpeta y en un solo proceso coordinador, ejecutar los siguientes comandos.

```sh
. ./entorno.sh
python -B sets84.py
python -B integridad84.py --diseño
python -Bu banco84.py
python -Bu integridad84.py
```

El coordinador comparte siete trabajadores, procesa un ciclo a la vez y puede reanudarse desde los archivos ya publicados. En reanudación se vuelven a validar los archivos previos. La comprobación final coteja los MP4 contra los SHA-256 registrados, la identidad de los pares y las huellas y semillas disponibles de las rondas anteriores. Utiliza los manifiestos numéricos que acompañan a las carpetas de películas en `build/r74` a `build/r83`. La ausencia de coincidencias no certifica diversidad fisiológica o clínica.

## Resultado de la generación local

Los [controles de integridad](Integridad.json) confirmaron 336 semillas nuevas y 3.360 archivos MP4 distintos sin coincidencias con las 4.074 semillas y 26.188 huellas históricas disponibles al finalizar. De las 336 manos, 177 tenían operador con guante. Se conservaron los 2.016 prefijos exigidos y cada variante divergió de su pareja en algún píxel posterior. No se exige que esa diferencia sea perceptible a simple vista. Los seis bancos se completaron en 1.691 s con siete trabajadores. Este tiempo incluye renderizado, extracción y comprobación previa a cada publicación. La carga de otras tareas del equipo varió entre ciclos. Las tres pruebas rápidas se pueden repetir con `python -B controles84.py -v` después de completar los bancos.
