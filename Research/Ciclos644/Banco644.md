# Banco 644 y referencia 641S

Se reutiliza el [simulador de 630](../Ciclos630/Banco630.md). Cada familia tiene una llegada antes del límite de 8 s o justo en él, seis controles y una recuperación pendiente a los 8 s. La observación continúa hasta 10 s. Se supone que se conocen el sitio de compresión y el comienzo de la retirada.

| Uso | Serie | Primera semilla | Familias | Secuencias con tres exposiciones |
|---|---|---:|---:|---:|
| Desarrollo | e642 | 10.000.000 | 2.048 | 49.152 |
| Desarrollo | f642 | 10.100.000 | 2.048 | 49.152 |
| Desarrollo | g643 | 10.200.000 | 2.048 | 49.152 |
| Desarrollo | h643 | 10.300.000 | 2.048 | 49.152 |
| Selección | e649 | 10.900.000 | 2.048 | 49.152 |
| Selección | f649 | 11.000.000 | 2.048 | 49.152 |
| Confirmación | g650 | 11.100.000 | 2.048 | 49.152 |
| Confirmación | h650 | 11.200.000 | 2.048 | 49.152 |

Las exposiciones `base`, `tono` y `deriva` conservan la misma escena, su clase y la referencia temporal. La familia es la unidad para estimar incertidumbre. Cada etapa de selección o confirmación reúne 4.096 familias y 98.304 observaciones. En cada serie hay 256 parejas por exposición en las que un control y la llegada producen señales idénticas. Reciben la misma respuesta, con una tolerancia numérica de 0,0002 s.

La referencia es el lector de investigación 641S. Las réplicas que se usaron para elegirlo se reutilizan aquí exclusivamente para desarrollo. Los resultados nuevos describen las señales del simulador y su variación óptica. Quedan por comprobar la selección automática del tejido y la transferencia a videos reales.

## Reproducción

Desde `Research/Ciclos644`, con Python, NumPy, SciPy y PyTorch. Para reproducir el cálculo de esta ejecución se usa MPS. Si se omiten las variables de dispositivo se usa CPU.

```bash
source entorno.sh
export CAPILAR_610=mps CAPILAR_616=mps CAPILAR_624=mps CAPILAR_631=mps CAPILAR_638=mps
"$P" -B -m unittest pruebas_banco644
"$P" -Bu banco644.py e642 f642 g643 h643
"$P" -Bu banco644.py e649 f649 g650 h650 --fase datos
"$P" -Bu banco644.py e649 f649 g650 h650 --fase cache --workers 6
```

- En desarrollo se requieren las etiquetas y las características históricas de `build/ciclos637`. Antes de publicar los bloques `raw*.npz` en `build/ciclos644` se exige igualdad byte por byte de la configuración óptica y las etiquetas regeneradas, además de comprobar las dimensiones de todas las cachés.
- Las cuatro réplicas nuevas se construyen completas en `build/ciclos644`. La fase `check` comprueba sus observaciones sin generar predicciones. La fase `cache` reproduce los lectores congelados sin calcular precisión, cobertura ni otras métricas. Cada proceso limita PyTorch a un hilo después de importar los módulos históricos. Para repetir el cálculo desde cero se usa un destino limpio porque 607 puede reutilizar archivos intermedios.
- El nombre del banco es la serie seguida de la exposición, por ejemplo `e642deriva`. El iterador `blocks(bank, size=192)` entrega z, q y pos sin consultar etiquetas. Las funciones `rows(bank)` y `cached(bank)` leen por separado las etiquetas y las características de `_ref625.npz`, `_625.npz`, `_631.npz` y `_638.npz` en ese orden. En las réplicas nuevas el vector `_641S.npy` conserva el orden de las observaciones. NaN indica abstención.

## Verificaciones de desarrollo en el Mac

Se recorrieron las 196.608 señales regeneradas. Al repetir el primer lote de 192 señales de cada una de las 12 series, las variables de 624, 631 y 638 coincidieron exactamente en MPS con las cachés originales. Se contrastaron también 130 decisiones individuales de 641S en CPU con las derivadas de las cachés. Se tomaron las primeras ocho observaciones y hasta tres lecturas numéricas posteriores del primer lote de cada serie. Coincidieron las abstenciones y todos los tiempos dentro de 0,0002 s. Estas pruebas evalúan reproducibilidad, sin estimar exactitud de la medición.
