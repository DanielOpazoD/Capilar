# Réplica 582 · 492 escenas sintéticas de 1080p

Esta réplica comprueba la transferencia a otros perfiles del [banco 580](Nativo.md). El diseño se fijó antes de consultar las predicciones. Cambian las semillas, las posiciones de textura, la cinética y la iluminación. Se conservan el simulador de parches, el capturador Swift y el lector numérico. Los 48 perfiles nuevos son las unidades de comparación. Los ensayos de un mismo perfil están emparejados y comparten el tiempo, la textura y las perturbaciones de base.

## Composición

| Condición | Escenas | Referencia para los primeros 8 s |
|---|---:|---|
| Llegada, llegada con luz neutra y llegada con testigos contaminados | 144 | T90 de la media de 13 zonas |
| Sin recuperación, detención, detención con deriva, sombra, reflejo aditivo y giro | 288 | Sin cruce |
| Copia óptica exacta de una llegada | 12 | Sin cruce del tejido |
| Recuperación pendiente | 48 | Cruce programado entre 8,12 y 9,577 s |

Los perfiles 58200 a 58247 se distribuyen en cuatro franjas. Se asignaron 8 perfiles a 1,25–3 s, 16 a 3–6 s, 12 a 6–7,5 s y 12 a 7,5–8 s. Hay 72 llegadas de al menos 6 s y 36 de ellas corresponden a la última franja. Cada combinación de cámara casi fija o móvil e iluminación ambiente o auxiliar contiene 123 escenas. Cada una incluye tres perfiles por intensidad de desfase espacial (0, 0,17, 0,34 y 0,51) y tres pares con copia.

Una copia reproduce exactamente las observaciones de una llegada. Solo cambia la causa asignada en el diseño, un filtro local sobre tejido inmóvil. Los pares comprueban el límite de lo observable. Cualquier decisión determinista sobre la misma señal será idéntica en ambos miembros. Conviene informar las copias por separado y mantenerlas en el recuento total. Las 48 pendientes son controles para un anuncio a 8 s. Si se evalúa una llegada durante la cola, el tiempo de esas escenas se recupera del campo `d` en el plan original.

## Cambios fijados antes de generar

El [plan Swift](Banco582.swift) permuta los identificadores de archivo y reparte los tiempos con una fluctuación dentro de cada estrato. El [script de réplica](nativo582.sh) verifica la plantilla 580 y modifica una copia temporal. Usa una cuadrícula de 8 × 6 desplazamientos con una fase horizontal nueva de cuatro píxeles. El primer exponente cinético se genera entre 0,67 y 1,89 y el segundo se calcula como 2,05 − 0,37 veces el primero. Se conserva el cruce programado de la media. La fracción de luz ambiente bajo iluminación auxiliar varía entre 0,61 y 0,85. Se amplía la oscilación del brillo, se desplaza el reflejo y se modifica el barrido de la sombra local.

Cada señal conserva 421 cuadros a 30 Hz. El reposo y la oclusión duran dos segundos cada uno. La retirada se anota en el cuadro de 4 000 000 µs. La primera ventana termina 8 s después de la retirada y la segunda añade 2 s. Se usa el [lector causal 580](nativo580.py), que respeta la fecha de cada muestra inercial y conserva el prefijo original incluso al añadir la cola.

## Reproducción en Mac con Apple Silicon

Desde `Research/Ciclos576` con Swift, los archivos de `iPhone` del proyecto y Python 3.12 con NumPy, ejecutar en una carpeta de salida nueva. Se puede indicar el intérprete con `CAPILAR_PYTHON`.

```bash
bash nativo582.sh ../../build/ciclos576
```

El script evita sobrescribir series y matrices existentes. Guarda las señales de captura y el plan en `replica/`. El archivo `cuadros_x.npz` contiene únicamente las matrices `x` de 492 × 81 × 60 y `largo` de 492 × 101 × 60. Las referencias y los motivos de rechazo se exportan aparte en `cuadros_y.json`. Las ventanas inválidas conservan su fila con valores NaN. El exportador comprueba que cada prefijo completo coincide exactamente con la sección correspondiente de la ventana larga y que las doce copias son idénticas byte a byte.

## Control de la extracción

En la ejecución original, 482 de las 492 escenas proporcionaron matrices completas a 8 y 10 s. El perfil 58233 perdió color o textura en la misma zona en sus diez condiciones. Sus tres llegadas, seis controles y una pendiente permanecen en el denominador. Los 482 prefijos válidos se conservaron exactamente. Tanto los archivos de señal como los prefijos válidos contienen los doce pares idénticos programados, sin otros duplicados. Esta comprobación mide la disponibilidad de entradas para el modelo. La precisión y la cobertura de sus decisiones requieren una evaluación aparte.

Estas pruebas caracterizan el simulador y la extracción de señales en Mac. Comparten supuestos y código con el banco 580. Quedan por evaluar la captura real del iPhone, la detección autónoma de la retirada y la concordancia clínica.
