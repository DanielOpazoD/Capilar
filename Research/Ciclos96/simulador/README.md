# Bancos sintéticos de los ciclos 96 a 101

Cinco exámenes independientes por semilla para desarrollo adaptativo y una confirmación final. El código de esta carpeta genera las observaciones y comprueba su integridad. No compara modelos, no elige políticas y no asigna méritos al lector. Cada ciclo puede orientar el siguiente. La evidencia de los cinco exámenes es exploratoria si se usa así. La confirmación debe evaluarse una sola vez con la regla elegida y sellada antes de abrir sus resultados.

## Diseño fijado antes de la extracción

| Ciclo | Semillas prueba | Semillas testigo | Manos | MP4 |
|---|---|---|---:|---:|
| 96 | 4300001–4300024 | 4300101–4300124 | 48 | 480 |
| 97 | 4301001–4301024 | 4301101–4301124 | 48 | 480 |
| 98 | 4302001–4302024 | 4302101–4302124 | 48 | 480 |
| 99 | 4303001–4303024 | 4303101–4303124 | 48 | 480 |
| 100 | 4304001–4304024 | 4304101–4304124 | 48 | 480 |
| 101 | 4305001–4305048 | 4305101–4305148 | 96 | 960 |

Se excluyeron las semillas 4400001–4400096 del reto y 4500001–4500192 de entrenamiento. Esos dos conjuntos quedan fuera del cómputo de los seis bancos.

Se conservan el [simulador de 82](../../Invariancia82/simulador/README.md), la cinética, la óptica y el orden de los diez índices. La mitad de cada brazo usa cada una de las dos cámaras. Cada mano tiene una recuperación entre 1,25 y menos de 4 s y otra en una de las tres bandas largas, de 4 a menos de 6, de 6 a menos de 8 y de 8 a menos de 9,5 s. Por brazo y cámara hay cuatro manos de cada banda larga en los ciclos 96 a 100 y ocho en 101.

- El brazo prueba usa factores de contraste tisular 2, 3,25 y 4,5 con igual frecuencia por cámara. Las exposiciones de 96 a 100 son 0,88, 1,16, 1,48 y 1,80 con tres manos por nivel y cámara. El generador heredado asigna las exposiciones por bloques de tres. Al ampliar 101 a 24 manos por cámara, los tres primeros niveles se repiten seis veces cada uno y los niveles 1,80 y 2,10 se repiten tres veces cada uno. Esta última exposición solo aparece en confirmación dentro de esta serie.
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

La raíz de trabajo es `build/ciclos96`. La tabla completa de semillas se publica antes de generar los MP4 en `sets.json`. En cada carpeta de ciclo se crean las siguientes salidas.

1. `<brazo>/clips/<clave>.mp4` y `<brazo>/<semilla>.json` conservan el contrato anterior. El manifiesto de la mano se publica tras comprobar los SHA-256 de los diez archivos y verificar los seis pares sobre píxeles decodificados. Un cambio óptico debe preservar el prefijo previo al pulso. El rebote debe preservar el prefijo hasta el T90 y una detención hasta la bifurcación de la señal.
2. `raw/<clave>.npz` se calcula mediante `capturar82.process`. Se conservan observaciones completas, reloj de retirada estimado, evento del comparador heredado y huella del MP4. Un perfil ausente utiliza el formato vacío del extractor y sigue contando en el banco. La verificación comprueba integridad, dimensiones y finitud, sin abrir resultados de los modelos en competencia.
3. `prueba.json` y `testigo.json` consolidan las manos por orden de semilla y, dentro de cada una, por índice.
4. `referencia.npz` conserva `keys` y `d` en orden prueba seguido de testigo. Se reutiliza [la reconstrucción anterior](../../Optica83/simulador/latente83.py). El déficit tisular simulado de 30 Hz se interpola linealmente en 38 tiempos de 0,50 a 9,75 s desde la retirada estimada. Los perfiles ausentes llevan ceros y deben excluirse mediante la máscara de observaciones. Un nulo válido también tiene déficit cero, lo que impide usar esa señal aislada para inferir que hubo cruce. El archivo de referencia queda reservado para evaluar la reconstrucción.
5. `ready.json` se publica por reemplazo atómico al terminar y verificar todos los archivos `raw` del ciclo. Certifica los recuentos y SHA-256 de los dos manifiestos consolidados y la referencia. La disponibilidad de los insumos y el sello de la política del lector se verifican por separado.

## Reproducción

Con las dependencias locales de 83, desde esta carpeta y en un solo proceso coordinador, ejecutar los siguientes comandos.

```sh
. ./entorno.sh
python -B sets96.py
python -B integridad96.py --diseño
python -Bu banco96.py
python -Bu integridad96.py
python -B controles96.py -v
```

El coordinador comparte ocho trabajadores, procesa un ciclo a la vez y puede reanudarse desde los archivos ya publicados. En reanudación se vuelven a validar los archivos previos. La comprobación final coteja los MP4 contra los SHA-256 registrados, la identidad de los pares y las huellas y semillas disponibles de las rondas anteriores. Utiliza los manifiestos numéricos que acompañan a las carpetas de películas en `build/r74` a `build/r83` y los veinticuatro manifiestos de los dos brazos de `build/ciclos84/84` a `build/ciclos84/89` y de `build/ciclos90/90` a `build/ciclos90/95` tras cotejarlos con los SHA-256 históricos. También se leen los manifiestos de generación de los dos desafíos de 90, `estres` y `simetrico`. La ausencia de coincidencias no certifica diversidad fisiológica o clínica.

## Resultados de la generación local

La [auditoría](Integridad.json) registró 336 manos y 3.360 MP4 distintos por clave y SHA-256, sin coincidencias con las 4.890 semillas ni con las 34.060 huellas históricas cotejadas. El operador usó guante en 175 de las 336 manos. En los 2.016 pares se preservó el prefijo establecido y se encontró alguna diferencia posterior en píxeles decodificados. Que el archivo sea distinto no indica si un lector puede reconocer ese cambio. Se completaron las cuatro pruebas automáticas.

Los ocho trabajadores tardaron en conjunto 1.931 s desde el inicio de la cola hasta el último sello de disponibilidad. Se incluyen el renderizado, la extracción y las comprobaciones previas a la publicación. La carga de otras aplicaciones del equipo varió durante la ejecución.
