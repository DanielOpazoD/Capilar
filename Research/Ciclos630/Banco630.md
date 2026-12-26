# Banco 630 de iluminación y respuesta de cámara

Se mide el primer cruce del 90 % de recuperación tisular programada tras la retirada. La serie comienza con 20 observaciones en reposo, omite la compresión y observa 101 instantes desde 0 hasta 10 s a 10 Hz. Solo se permite emitir un tiempo en (0, 8] s. Los tiempos de cruce posteriores se guardan para detectar anticipaciones. Si la curva continúa bajo el umbral al final de la observación, se desconoce la fecha del cruce.

Los datos representan señales de 13 parches centrales y ocho periféricos con la geometría de Directa 570. Son simulaciones de sus observaciones, sin imágenes del usuario, pacientes ni reserva 2.1.5. No comprueban la elección del dedo ni el comienzo de la retirada, ya definidos al simular.

## Separación por familia

| Partición | Primera semilla | Familias | Llegadas | Controles | Pendientes | Secuencias en tres condiciones |
|---|---:|---:|---:|---:|---:|---:|
| Desarrollo d630 | 8.600.000 | 1.024 | 1.024 | 6.144 | 1.024 | 24.576 |
| Examen e630 | 8.700.000 | 1.536 | 1.536 | 9.216 | 1.536 | 36.864 |
| Réplica f630 | 8.800.000 | 1.536 | 1.536 | 9.216 | 1.536 | 36.864 |

Las tres condiciones repiten las mismas ocho escenas de cada familia. Los denominadores de llegadas, controles y pendientes de la tabla corresponden a cada condición por separado. Las 73.728 secuencias de examen representan 3.072 familias, con 24.576 escenas distintas por diseño. Las réplicas comparten generadores y diseño. Su independencia por semilla no acredita transferencia a cámaras físicas.

Cada octavo de las llegadas ocupa uno de los intervalos de 1 a 3, 3 a 5, 5 a 6, 6 a 6,5, 6,5 a 7, 7 a 7,5, 7,5 a 7,8 y 7,8 a menos de 8 segundos. En cada tramo de cada réplica hay 192 llegadas. Para evitar asociar un tipo de óptica con una duración, se permutan dentro de cada tramo y bloque de 64 familias tres familias generales, cuatro de otras luces y una de copias.

Cada familia contiene una llegada, una detención antes del 90 %, una sombra, un reflejo o copia, una señal extensa, un giro, una recuperación parcial disimulada por luz y una pendiente. En el grupo de copias, la llegada y el control de origen óptico producen entradas idénticas en las tres condiciones. El estimador tiene que responder lo mismo ante ambas. En cada examen hay 192 de estas parejas por condición. La mezcla fuerza situaciones de ambigüedad y de recuperación lenta. Los porcentajes de los exámenes no estiman prevalencia.

## Tres versiones de la misma escena

- **base** usa las señales de los generadores históricos a través de datos602.generate.
- **tono** aplica a la base el controlador causal local de 618. La zona, la intensidad y la constante temporal de la adaptación se mantienen dentro de la familia. La memoria se reinicia tras la oclusión.
- **deriva** añade a la base un cambio de iluminación independiente de la clase y del T90. No se superpone la adaptación de tono. La modulación tiene amplitud de 0,10 a 0,88 unidades en el plano cromático de 22 × log(R/G) y 22 × log(B/G). La dirección se elige en un arco cálido-frío o en cualquier dirección del plano, incluido el mismo sentido de cambio en ambos cocientes. También se perturba 22 × log(G) con una amplitud relativa de hasta 0,35. El campo favorece el centro, el borde, un lado o todas las regiones por igual en amplitud. Un retardo que cambia con la posición deja desplazarse el frente de luz. La rampa empieza entre 0,05 y 2,5 s y dura entre 1,1 y 5,5 s. Puede persistir o revertirse a partir de 5,6 a 7,9 s.

La deriva modifica medias de parches después de la captura. Se supone una ganancia uniforme dentro de cada parche, sin recorte, que mantiene la textura relativa. Tanto el ajuste de tono como la deriva conservan los valores basales, el primer instante tras la retirada, la textura y los ángulos. Esta prueba no reproduce el procesador de un fabricante ni calibra los espectros frente a un iPhone. Las dos réplicas no son una prueba Swift ni una evaluación de videos MOV.

## Interfaces

Los nombres combinan la partición y la condición, por ejemplo d630base. Los archivos se guardan en `build/ciclos630`. Las referencias `<nombre>.json` contienen el identificador, la familia, el tipo de escena, el tiempo de referencia, el tiempo tardío durante la observación si se conoce y el origen. El archivo `<partición>_camara.json` conserva por familia el diseño de la deriva para auditoría. El iterador de inferencia `banco630.blocks(nombre, size=192)` entrega únicamente z, q y pos en los bloques de la condición seleccionada. Un giroscopio ausente se identifica por una toma entera de ángulos NaN.

La referencia 629 se obtiene con los lectores anteriores sin ajustar pesos ni umbrales. Los archivos `*_ref625.npz`, `*_625.npz` y `*_629.npy` se almacenan con el orden de las observaciones. Cada NaN en la última matriz representa una abstención. Para volver a calcular desde cero se usa un directorio de trabajo limpio. Desde Research/Ciclos630 se puede ejecutar lo siguiente con el intérprete provisto de NumPy, SciPy y PyTorch.

```bash
source entorno.sh
"$P" -B -m unittest pruebas_banco630
"$P" -Bu banco630.py d630
"$P" -Bu banco630.py e630 f630
"$P" -Bu banco630.py --fase check
```

En el Mac de esta ejecución se utilizaron `CAPILAR_610=mps`, `CAPILAR_616=mps` y `CAPILAR_624=mps`. Pueden existir pequeñas diferencias numéricas al cambiar de dispositivo. La opción `--fase datos` prepara solo las señales y referencias temporales. Tras esta preparación, `--fase cache` comprueba las entradas y calcula el lector congelado.
