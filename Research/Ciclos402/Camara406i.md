# Capilar 406i · Qué parte del cambio tardío conserva el MOV

El registro de cámara de la app ya permite comparar directamente cada toma con su propia versión en H.264. En este ensayo se usó la ruta Swift real en el Mac, con un patrón sintético de textura inmóvil. **Falta una captura emparejada procedente de un iPhone físico.** La grabación personal disponible se comprobó localmente. Era un MOV aislado y su duración tampoco cubría los intervalos de interés. Se descartó del análisis. No se incluyó ninguna imagen ni serie personal en este informe.

## Comparación principal

[Protocolo exploratorio](Protocolo406i.md) · [Resultados](Fantoma406i.json) · [Comparador](comparar406i.py)

El fantoma varía solo el canal verde en un campo de textura y luz fijas. La imagen de reposo precede a una compresión sin oclusión. La retirada comienza en el segundo 2 y se conservan 10 s posteriores. Hay cuatro tiempos posibles de cruce, 7, 7,9, 8 y 8,5 s, con una o dos velocidades y amplitudes de 6 y 18 niveles. Cada recuperación tiene su propia detención al 89,9 %. Los 32 estímulos se codifican dos veces a 1080 × 1920 y 30 cuadros/s. Son 16 recuperaciones y 16 detenciones distintas, repetidas con objetivos de 2 y 12 Mbit/s. Son objetivos del codificador, no tasas efectivas medidas.

Se emparejaron 23.040 cuadros con desfase máximo de 0 ms en 64 pasadas. Se exigió que la serie directa y el seguimiento de sus 13 zonas se conservaran en ambos ajustes de compresión. La diferencia incluye las conversiones de color, la codificación y la decodificación. El experimento excluye el sensor, los cambios de luz, la deformación y la anatomía reales.

El perfil temporal 340 registra los cambios RGB en ventanas de aproximadamente 250 ms. Primero se calcula el cambio de R menos G por zona y después la mediana entre las zonas del mismo bloque. Cada bloque contribuye una vez, independientemente del número de ventanas solapadas que contenga. Se excluyen bloques cuyos extremos pudieran quedar fuera del intervalo al considerar duración, desfase e incertidumbre. En este ensayo cumplen tres bloques de cada intervalo.

| Intervalo desde la retirada | Diferencia absoluta media de los cambios | Cambios directos ≥0,01 en magnitud | De ellos, reducidos a ≤10 % en MOV | De ellos, con signo invertido en MOV |
|---|---:|---:|---:|---:|
| 7 a 8,5 s | 0,090 niveles | 164 de 192 | 96 | 2 |
| 8,5 a 9,9 s | 0,041 niveles | 96 de 192 | 56 | 16 |

Las dos últimas columnas se pueden solapar. En el segundo intervalo, las recuperaciones continúan cambiando por construcción y todas las detenciones permanecen en el límite. Se preguntó si la mediana de tres bloques superaba o igualaba 0,01 niveles de avance. En la señal directa lo hizo en 32 de 32 pasadas con recuperación y en ninguna de las 32 detenciones. En el MOV no lo hizo en ninguna de las 64. La mediana en las recuperaciones bajó de 0,046 niveles a 0,001. El MOV ordenó por encima a la recuperación en 18 parejas, empató en ocho e invirtió seis. Ambos ajustes de escritura dieron los mismos recuentos agregados.

## Control de fase

[Protocolo de fase](ProtocoloFase406i.md) · [Resultados de fase](Fase406i.json)

Al examinar los bloques tardíos en orden, los 32 MOV de recuperación superaron el criterio en el primer bloque y ninguno en los dos siguientes. Para comprobar cuánto dependía del reloj se repitieron los 64 MOV prolongando la compresión ocho cuadros. La retirada pasó del cuadro 60 al 68, con el mismo cambio directo de R menos G en los 300 cuadros posteriores, verificado para las 13 zonas. El conjunto de ambas pasadas comprende 128 películas y 46.592 pares de cuadros. La segunda pasada reutiliza los mismos estímulos.

La tabla muestra los recuentos con avance de al menos 0,01 niveles por 250 ms. Cada celda da primero las recuperaciones y luego las detenciones, con 32 pasadas de cada tipo.

| Medida temporal entre 8,5 y 9,9 s | Directa, ambas fases por separado | MOV, retirada a 2 s | MOV, retirada a 2,267 s |
|---|---:|---:|---:|
| Mediana de tres cambios | 32 / 0 | 0 / 0 | 0 / 0 |
| Media de tres cambios | 32 / 0 | 30 / 6 | 0 / 0 |
| Cambio a 1,2 s, expresado por 250 ms | 32 / 0 | 20 / 6 | 32 / 8 |

El cambio largo usa dos grupos de seis cuadros de las señales completas de las 13 zonas fijas del fantoma. El archivo 340 únicamente contiene los cambios cortos. El cambio largo es una prueba de diseño adicional. También produjo señales en las detenciones.

El desplazamiento movió los bloques aceptados del conjunto 44, 45 y 46 al 45, 46 y 47. Los nuevos MOV registraron 2, 4 y 0 recuperaciones con avance en esos tres bloques. En los 64 archivos de la segunda pasada, ffprobe identificó fotogramas clave cada segundo entre los segundos 0 y 12. En esa pasada los tres bloques terminan antes del fotograma clave del segundo 12. En la primera, el bloque 44 recogía la transición del segundo 11. La primera serie de MOV temporales se eliminó al terminar cada captura y no se verificó su posición exacta de fotogramas clave.

La comparación apoya que la posición de la retirada dentro de la grabación afecta a la señal conservada por este método. Al desplazarla también cambian la duración de la compresión, la historia del codificador y los bloques seleccionados. El experimento no permite atribuir todo el cambio a los fotogramas clave. En un simulador conviene variar el inicio de la recuperación respecto del reloj del códec, comprobar los tiempos reales y separar la señal directa del color almacenado. El experimento no demuestra que el MOV haya perdido toda información, ni que un avance débil confirme el T90 en tejido real.

## Qué guardar en el iPhone

1. En **Prueba de cámara · Laboratorio** elegir **Directa 334**. Mantener el teléfono vertical, la yema descubierta sobre las 13 zonas y la cámara inmóvil. Pulsar **Comparar captura directa** y conservar uno o dos segundos de reposo antes de la maniobra. Marcar el inicio de la retirada respecto del primer cuadro mediante una referencia de tiempo independiente. Conservar al menos diez segundos posteriores a la retirada, de ser posible quince. El máximo total son cuarenta segundos.
2. Tras detener la toma, revisar el seguimiento y la cámara. Si hay datos suficientes, activar **Exportar calibración 340 en lugar del resumen**, pulsar **Guardar calibración 340…** y guardar en **En mi iPhone**. Tratarlo como información sensible. La app ya emparejó las zonas entre sus dos vías y descarta el MOV temporal. El resumen 334 por sí solo carece de la serie. La calibración 340 tampoco incluye los tiempos individuales ni detecta la retirada. Conservar la incertidumbre real de la marca y declararla en segundos. Si se desconoce, evitar atribuir los bloques a una fase concreta.
3. Cuando se necesite conservar el MOV, la opción alternativa **Pulpejo 162 → Fijar luz y grabar par → Guardar copia del par…** guarda un archivo .cap162 con imagen directa reducida, película y reproducción reducida de esa misma toma. Requiere autorización y un espacio privado. El comparador verifica la integridad, pista, dimensiones y tiempos de la película con el importador 162. Se comparan 13 zonas fijas de 5 × 5 celdas sobre un campo reducido de 144 × 256. Esta vía carece del seguimiento por textura de Directa 334. No combinar archivos de maniobras distintas.

## Ejecución local

La calibración 340 solo requiere NumPy y Python 3.12. Los argumentos de tiempo siguientes son un ejemplo de uso con el fantoma. La retirada y su margen se expresan en segundos desde el primer cuadro y se deben sustituir por los de cada grabación.

```bash
python3 -B comparar406i.py Calibracion-Capilar-340.json --retirada 2.0 --margen 0.03334
python3 -B pruebas406i.py
```

El comparador informa la cobertura, los bloques y los cambios de cada vía. Para resumir un bloque exige al menos siete zonas válidas incluida la zona 7. Si faltan bloques, señala cobertura incompleta. No rellena huecos. Una comparación incompleta, una cámara inestable o una retirada incierta requieren revisar la grabación. La vía .cap162 necesita el repositorio completo, OpenCV y ffprobe. Con un MOV suelto, ffprobe solo comprueba si hay suficiente duración. La herramienta nunca calcula el T90, deriva una categoría clínica ni cambia el lector de Capilar.

Para repetir desde el repositorio en macOS con Swift, NumPy y ffprobe, usar una copia de trabajo separada y ejecutar desde Research/Ciclos402. Los guiones guardan los perfiles sintéticos en build/ciclos402, y el control de fase conserva también sus MOV sintéticos. Los códecs y versiones de sistema pueden producir resultados distintos.

```bash
source ./entorno.sh
bash ensayo406i.sh
"$P" -B analizar406i.py
bash fase406i.sh
"$P" -B fase406i.py
"$P" -B pruebas406i.py
```
