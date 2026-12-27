# Capilar 168 · Ensayo de captura para el lector 172

Se prepararon las cinco [tomas sintéticas de Capilar 162](../../Ciclos162/captura/README.md). Cada archivo contiene dos observaciones del mismo cuadro a resolución del atlas. Una procede del búfer anterior a la codificación ensayada y otra de la decodificación del MOV H.264. Las tomas de origen son simulaciones reutilizadas. Este ensayo no usa personas, no requiere un teléfono y no estima rendimiento clínico.

## Entradas comprobadas

El [preparador](preparar172.py) reutiliza el [importador de 162](../../Ciclos162/captura/importar162.py). Se comprobaron las dos secuencias RGB8 de 144 × 256 píxeles en cada toma. Al volver a abrir los videos sin pérdidas en OpenCV se exigió igualdad de los píxeles y una diferencia de hasta 2 µs respecto a los tiempos relativos de cada rama.

| Toma | Cuadros por rama | Error RGB medio antes del redondeo | Desfase máximo |
| --- | ---: | ---: | ---: |
| ejemplo | 527 | 0,597 | 0 µs |
| Destello | 421 | 0,637 | 0 µs |
| Lento | 938 | 0,605 | 0 µs |
| completa | 504 | 0,826 | 0 µs |
| brusca | 504 | 0,826 | 0 µs |
| **Total** | **2894** | | |

No se observaron omisiones, descartes ni saltos temporales en estos archivos. El error RGB se expresa en niveles de 8 bits y compara las medias de área antes de redondear. No mide el error del T90. [Preparacion.json](Preparacion.json) contiene el recuento y las huellas de integridad de cada entrada y de los tres archivos de video de cada toma.

## Comparación con el lector sellado

El [informe de las diez lecturas](Resultados172.md) y el [registro de resultados](Resultados172.json) se generaron con el lector 172. Dos ejecuciones completas reprodujeron las decisiones y tiempos de cada rama.

* `Directo.mov` se entrega a `Reader.analyze` con `direct=True`.
* `Decodificado.mov` se entrega con `direct=False`. Se conserva `Original.mov` para verificar el paquete, sin usarlo como una tercera entrada.

El [adaptador](comparar172.py) verifica las huellas antes y después de la inferencia y ejecuta diez lecturas. Solo calcula MOV menos directo cuando hay dos cifras puntuales por debajo de 8 s. Entre 8 y 10 s conserva el intervalo. Registra el inicio de la retirada y el instante de anuncio, 9,9 s después del inicio estimado. Una excepción de ejecución interrumpe el ensayo y no cuenta como abstención.

El contraste combina los cambios de imagen y el comportamiento de cada modo del lector. Por sí solo no aísla el efecto causal del códec. Se identifican por nombre los controles confirmados, si los hay. Destello y brusca son controles históricos. Completa y brusca corresponden a una misma mano simulada, 7300019. Se conserva como referencia puntual el T90 de 6,380552 s de la recuperación completa. No se usan las antiguas estimaciones del motor como verdad de referencia de las otras tomas.

## Reproducir

Desde la raíz de Capilar, con Python 3.12, FFmpeg, FFprobe y las dependencias del lector, ejecutar la preparación y las [ocho pruebas del adaptador](pruebas172.py).

```bash
P="$PWD/build/r63/verificar/.venv/bin/python"
cd Research/Ciclos168
source ./entorno.sh
"$P" -B captura/preparar172.py
"$P" -B captura/pruebas172.py
```

Las entradas locales están en `build/ciclos162/iphone`. El preparador crea las secuencias en `build/ciclos168/iphone` y reutiliza las que coinciden con su registro. Una discrepancia aborta el proceso sin sobrescribir la toma.

Para repetir la inferencia con el lector 172, sus pesos y su sello, ejecutar `"$P" -B captura/comparar172.py` en el mismo entorno. La ejecución completa escribe `Resultados172.json` y `Resultados172.md`. Las pruebas de contrato emplean respuestas controladas y no producen resultados del modelo.
