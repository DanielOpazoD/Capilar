# Banco de Capilar 660 y referencia 657P

Se reutiliza el [simulador 630](../Ciclos630/Banco630.md) y se congela [el lector 657P](../Ciclos653/decision657.py). La unidad de separación entre ajuste, selección y confirmación es la familia. Los exámenes anteriores de 658 y 659 pasan a desarrollo. Las secuencias están simuladas y tienen el lugar de compresión y el momento de la retirada identificados. No demuestran la localización del dedo en videos de pacientes.

| Uso | Réplicas | Semillas iniciales | Familias | Secuencias |
|---|---|---|---:|---:|
| Desarrollo | e658 y f658 | 12.650.000 y 12.750.000 | 4.096 | 98.304 |
| Calibración en desarrollo | g659 y h659 | 12.850.000 y 12.950.000 | 4.096 | 98.304 |
| Selección | e664 y f664 | 13.650.000 y 13.750.000 | 4.096 | 98.304 |
| Confirmación | g665 y h665 | 13.850.000 y 13.950.000 | 4.096 | 98.304 |

Cada réplica contiene 2.048 semillas consecutivas. Hay 768 familias de origen general, 1.024 de otra iluminación y 256 con copias observacionalmente idénticas. Por cada familia hay una llegada al 90 % en los primeros 8 s, seis controles y una recuperación pendiente a los 8 s. Las tres condiciones de cámara comparten las ocho historias y los instantes de cada familia. En cada fila de la tabla hay 1.536 familias generales y 4.608 oportunidades de medir el T90 de sus llegadas. El cálculo de las observaciones individuales no usa las otras historias, la cámara asignada, las etiquetas ni la semilla.

## Reproducir las señales

En el entorno de investigación del proyecto, desde `Research/Ciclos660`, ejecutar las órdenes pertinentes. Para desarrollo se necesitan los archivos de características y etiquetas de la ronda anterior en `build/ciclos653`. Para verificar también los tiempos de desarrollo se utilizan las cachés de la comprobación individual de esa ronda. Para las cuatro réplicas nuevas basta el código y los modelos almacenados en el repositorio.

```bash
source entorno.sh
"$P" -B -m unittest pruebas_banco660
"$P" -Bu banco660.py e658 f658 g659 h659 --workers 9
"$P" -Bu verificar_dev660.py
"$P" -Bu banco660.py e664 f664 g665 h665 --fase datos --workers 10
export CAPILAR_610=mps CAPILAR_616=mps CAPILAR_624=mps CAPILAR_631=mps
export CAPILAR_638=mps CAPILAR_645=mps CAPILAR_654=mps
"$P" -Bu banco660.py e664 f664 g665 h665 --fase cache --workers 10
```

Los valores MPS corresponden al cálculo en Apple Silicon. Las variables de dispositivo se pueden omitir para ejecutar en CPU. Los procesos de banco generan sus archivos en `build/ciclos660`. Se conserva la etapa histórica 607, que puede reutilizar sus resultados intermedios. Para reconstruir cada archivo desde cero se requiere un destino limpio. La fase `check` vuelve a verificar las entradas nuevas sin calcular predicciones.

## Trazabilidad y límites

- Se comprueba que la reserva para el entrenamiento 661, desde 13.100.000 hasta 13.199.999 inclusive, quede fuera de las réplicas. El registro también comprueba solapamientos con las particiones de 630 y sucesoras.
- Se verifican las dimensiones, el orden por familia, la igualdad observacional de las copias y la reproducción de las intervenciones de cámara. En desarrollo, la configuración de cámara y las etiquetas regeneradas deben coincidir byte por byte con las históricas.
- `blocks(bank)` entrega únicamente el color, la textura y la posición de la cámara. `cached(bank)` devuelve las ocho entradas en el orden esperado por 657P, incluyendo las 49 características espaciales de 647 y las 94 de 655–656. Las salidas de ablación de 645 y 654 se excluyen. `rows(bank)` lee por separado las etiquetas para el evaluador. El nombre del banco concatena la réplica y la exposición, por ejemplo `e664deriva`.
- En cada banco de examen se conserva la predicción de referencia en `_657P.npy` en el mismo orden que las observaciones. Un valor ausente indica abstención. La preparación de las cachés nunca puntúa el rendimiento de los candidatos.
- En las 196.608 observaciones de desarrollo las entradas de 657P coincidieron elemento a elemento con las lecturas de la caché histórica. En 204 observaciones prefijadas, las primeras 17 de cada banco, se verificaron de nuevo las características ópticas y espaciales, cuatro salidas de 654 en CPU y la fecha de 657P calculada desde la caché. Estas comprobaciones establecen reproducibilidad de la preparación.
