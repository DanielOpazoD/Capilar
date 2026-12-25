# Capilar 588 · Cámara de 1080p con dos fuentes ópticas simuladas

Se generaron **328 tomas de 32 perfiles independientes**, con semillas distintas de 580 y 582. Los 224 registros RGB únicos atraviesan el capturador Swift de la app. Los otros 104 casos comparten toda la captura pasiva de su pareja. Para cada caso, las dos fuentes auxiliares se simulan por parche a partir de los parámetros de escena y las mediciones pasivas. Esto permite evaluar la capacidad de distinguir causas cuando la imagen habitual coincide.

La captura pasiva y las dos sondas tienen niveles de realismo diferentes. Solo la primera pasa por la cadena de imagen de 1080p. Las subexposiciones auxiliares son mediciones virtuales de la media de cada parche. La sincronización, los niveles de ruido y la posibilidad de disponer de dos iluminadores independientes en un teléfono siguen sin comprobarse.

## Plan fijado antes de la evaluación

| Condición | Tomas | Trayectoria de referencia |
|---|---:|---|
| Llegada, llegada con oscilación de luz neutra y llegada con tres testigos contaminados | 96 | Cruce del 90 % dentro de 8 s |
| Detención, giro sin recuperación y cambio aditivo | 96 | Sin cruce |
| Sombra A y sombra B | 64 | Sin cruce. En la imagen pasiva reproducen exactamente la llegada. Una de las fuentes auxiliares recibe gran parte del cambio y la otra muy poco |
| Mixta | 32 | El tejido se detiene entre el 87,8 y el 89,95 %. La imagen pasiva reproduce la llegada y las fuentes reciben fracciones distintas del cambio restante |
| Copia común | 8 | Una modulación óptica imita la llegada en todas las señales observables. Cualquier cifra común a la pareja implica un error de atribución |
| Pendiente | 32 | Cruce entre 8,05 y 9,693 s, fuera del horizonte |

Hay ocho perfiles por franja, de 1,05 a 3 s, de 3 a 6 s, de 6 a 7,5 s y de 7,5 a 8 s. De las 96 llegadas, 48 duran al menos 6 s y 24 duran al menos 7,5 s. Se equilibran los cuatro cruces entre cámara quieta o móvil y luz continua presente o ausente, con 82 tomas por combinación. Hay cuatro amplitudes del desfase entre zonas. Las ocho copias comunes usan solo dos de ellas, 0 y 0,36. El perfil, la duración y la causa se mantienen fuera de las entradas del lector.

## Construcción del banco

1. [Plan Swift](Banco588.swift) y [script de compilación](cuadros588.sh). El script cambia únicamente una copia temporal de [Banco580.swift](../Ciclos576/Banco580.swift). Usa semillas 58 810 000 y siguientes para variar geometría, textura, amplitud, respuesta angular, forma de la curva y distribución de la luz. El cambio de color se programa en 13 zonas del pulpejo y 8 testigos. Cada registro pasivo tiene 421 cuadros a 30 Hz, dos segundos de reposo, dos de oclusión y diez desde la retirada, anotada en el cuadro de 4 000 000 µs. El avance medio de las 13 zonas cruza el 90 % en el instante programado para las llegadas.
2. [Lectura de cámara](../Ciclos576/nativo580.py). Se conservan las exigencias del capturador, incluida la continuidad de la zona y el cierre causal del giroscopio en ambas ventanas. La salida pasiva consta de 81 muestras para la decisión a ocho segundos y 101 con extensión. Cuando hay datos válidos, los primeros 81 instantes son idénticos en ambas matrices.
3. [Iluminación y cámara auxiliar](cuadros588.py). La función `render` reconstruye los cambios relativos rojo y verde de la cámara y les asigna reflectancias basales sintéticas. Añade dos aportes calculados por zona con orientaciones opuestas, respuesta espectral propia, desfase local y ruido. Se simulan ocho lecturas simétricas por instante con los códigos 01011010 y 00111100. El orden difiere del banco de aprendizaje. La ganancia cambia con el tiempo y dentro de cada bloque. Las medias de los parches se cuantifican en pasos de 1/729.
4. La función `decode` separa los incrementos mediante contrastes ortogonales que eliminan una constante y una deriva lineal aditiva. Usa veinte muestras de reposo, de −4 a −2,1 s. Para cada luz calcula la diferencia logarítmica entre verde y rojo respecto del reposo y resta la mediana de los ocho testigos a la media de las trece zonas. También extrae la media de los logaritmos de rojo y verde. Incluye indicadores de saturación y de incremento insuficiente. Esta operación no recibe la duración, la causa ni los parámetros del simulador.

## Integridad de las entradas

Se conservaron las **328 tomas**. Hubo 318 entradas completas. El perfil 58830 perdió color o textura en una zona y sus diez tomas se mantienen con matrices pasivas inválidas, luces en cero y calidad cero. Incluyen tres llegadas de 7,677 s, seis controles y una pendiente.

Se comprobó que todos los gemelos previstos coincidían en señal pasiva. Solo las ocho copias comunes repitieron sus dos señales de luz y brillo entre gemelos válidos. En una comprobación sin ruido las luces recuperaron independientemente los cambios de log G/R de 0,025 y 0,031, pese a una deriva lineal y una ganancia común. Al saturar las muestras posteriores a 8 s se invalidó la cola y el prefijo quedó intacto.

## Reproducción

En macOS con Apple Silicon, Xcode, Python 3.12 y NumPy, ejecutar desde esta carpeta en un destino nuevo. Si procede, definir antes `CAPILAR_PYTHON` con el intérprete deseado.

```bash
bash cuadros588.sh ../../build/ciclos584
```

La carpeta `camara588` conserva las 224 señales pasivas, el plan y los parámetros ópticos del generador. El archivo `cuadros_y.json` tiene un identificador único por toma y el campo `archivo` apunta al registro pasivo compartido cuando corresponde. El archivo `cuadros_x.npz` incluye cuatro matrices.

| Clave | Dimensión | Contenido |
|---|---|---|
| `x` | 328 × 81 × 60 | Medición pasiva hasta 8 s |
| `largo` | 328 × 101 × 60 | Medición pasiva hasta 10 s |
| `luz` | 328 × 101 × 12 | Contraste log G/R, dispersión de testigos, ruido del reposo y calidad. En cada bloque se ordenan pasiva, A y B |
| `brillo` | 328 × 101 × 4 | Cambios logarítmicos de intensidad A y B corregidos por los testigos, seguidos de los cambios de los propios testigos A y B |
