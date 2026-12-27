# Capilar 391 · Qué se gana al guardar algo de color antes de comprimir

[Protocolo](Protocolo391.md) · [Resultados](Color391.json) · [Perfiles y parámetros](Perfiles391.json) · [Análisis](color391.py) · [Pruebas](pruebas391.py)

## Qué se comparó

En las mismas películas se probaron dos estrategias. La primera intenta restaurar el contraste del MP4 a partir del propio video. La segunda guarda una serie pequeña antes de comprimir y comprueba si el MP4 ayuda a reconstruir el color entre muestras.

El corrector aprendió en las 40 manos del piloto 385 procedentes del banco histórico de 378. Se usaron las 100 manos de estrés de 384 para medir la transferencia. Cada una aporta una recuperación y una detención con luz descendente, a igualdad de geometría y de movimiento. Cincuenta recuperaciones duran de 6 a menos de 8 s y cincuenta al menos 8 s. De cada uno de los 200 flujos RGB se generaron dos MP4 idénticos en origen, a CRF 17 y 28 de H.264. El segundo comprime más. Las huellas del flujo y la película de partida se contrastaron con el registro de 384. Las manos de esta prueba se habían usado en otras evaluaciones de Capilar, pero no para ajustar estos correctores. Se excluyó el banco de 390.

La unidad es un **punto logarítmico de contraste**. En una malla de 17 × 17 muestras alrededor del centro nominal del tejido, se promedia cada canal con pesos gaussianos y se calcula 100 × ln[(canal + 0,5)/(reposo + 0,5)]. Se combinan 74 % del verde y 26 % del azul, y se resta el rojo. Los primeros 15 cuadros son el reposo. Se usan 38 ventanas de 0,25 s de 0,5 a 9,75 s después de la retirada. La referencia es el RGB del simulador justo antes de codificar, con iluminación, ruido y movimiento presentes. La medición usa el centro nominal y la traslación conocida del simulador, sin resolver toda la deformación del pulpejo. Desconocemos cuánto costaría localizar ese mismo tejido en una toma del iPhone.

## Seis maneras de conservar o reconstruir la señal

1. Medir el contraste del MP4 decodificado.
2. Corregirlo mediante el modelo 385 con 13 predictores, entrenado por separado para cada CRF.
3. Corregirlo sin conocer el CRF mediante un modelo de 49 predictores entrenado con ambas calidades. Incluye pendientes y segundas diferencias de tres escalas espaciales a 0,25 y 1 s.
4. Guardar muestras del contraste antes de codificar a 1 o 2 Hz. Interpolar linealmente entre ellas y extender la última si es necesario.
5. Combinar esas muestras con el corrector 385. Se estima el segundo momento temporal de los errores en cuatro particiones de diez manos, cada una excluida del ajuste de su propio corrector. Se contraen los términos fuera de la diagonal un 10 %. Las discrepancias conocidas se propagan a los tiempos intermedios por regresión lineal. La prueba de desfase desplaza 0,25 s la señal auxiliar a 1 Hz hacia muestras posteriores, sin indicárselo al corrector.
6. Conservar las 38 muestras a 4 Hz como límite del diseño. Se está guardando el propio objetivo óptico y solo se mide el redondeo. No representa una predicción.

El perfil usa enteros de 16 bits con signo en pasos de 1/64 de punto. A 1, 2 y 4 Hz se necesitan respectivamente 20, 38 o 76 bytes para esta única región. Sumarían 260, 494 o 988 bytes para 13 regiones. Son cifras de carga útil sin tiempos, metadatos, visibilidad o seguimiento. Aun sin imagen, un perfil de color puede ser sensible.

**El dato decisivo es la sincronización.** A CRF 28, fusionar una muestra de captura por segundo con el MP4 corregido redujo el error tardío de 1,206 a 0,551 puntos, un 54,3 %. Alinear esas mismas muestras con un desfase de 250 ms lo elevó a 1,342. Al usar únicamente el perfil se preservó mejor la diferencia entre las dos ramas. Ambas compartían la misma luz. Esa diferencia no está disponible al examinar un solo video.

## Resultados en 100 manos históricas de transferencia

Error medio respecto del RGB que entró al codificador. El tramo tardío es de 8 a 9,75 s. El error de separación compara la diferencia entre ambas trayectorias con la diferencia original en esas ocho ventanas. La última columna cuenta manos cuyo contraste tardío medio de la detención es mayor, menor o igual que el de la recuperación. Se busca que sea mayor.

| CRF | Método | Curva completa | Tramo tardío | Separación tardía | Mayor/menor/igual |
|---|---|---:|---:|---:|---:|
| — | Fuente RGB | 0,000 | 0,000 | 0,000 | 100/0/0 |
| — | Perfil a 1 Hz | 1,115 | 1,354 | 0,081 | 100/0/0 |
| — | Perfil a 2 Hz | 0,423 | 0,586 | 0,043 | 100/0/0 |
| — | Perfil a 4 Hz | 0,004 | 0,004 | 0,005 | 100/0/0 |
| 17 | MP4 | 0,624 | 0,540 | 0,315 | 97/3/0 |
| 17 | Corrector sin CRF | 0,512 | 0,515 | 0,197 | 100/0/0 |
| 17 | Corrector 385 | 0,477 | 0,483 | 0,249 | 100/0/0 |
| 17 | Fusión a 1 Hz | 0,227 | 0,249 | 0,147 | 100/0/0 |
| 17 | Fusión a 2 Hz | 0,124 | 0,143 | 0,089 | 100/0/0 |
| 17 | Fusión a 1 Hz desfasada | 1,263 | 1,222 | 0,186 | 100/0/0 |
| 28 | MP4 | 1,541 | 1,419 | 0,663 | 88/11/1 |
| 28 | Corrector sin CRF | 1,099 | 1,155 | 0,489 | 91/8/1 |
| 28 | Corrector 385 | 1,103 | 1,206 | 0,457 | 90/9/1 |
| 28 | Fusión a 1 Hz | 0,463 | 0,551 | 0,237 | 99/1/0 |
| 28 | Fusión a 2 Hz | 0,227 | 0,282 | 0,135 | 99/1/0 |
| 28 | Fusión a 1 Hz desfasada | 1,382 | 1,342 | 0,276 | 100/0/0 |

Diferencia de error medio tardío entre la fusión a 1 Hz y cada comparador. Valores negativos favorecen la fusión. Los intervalos percentiles del 95 % se obtuvieron con 10.000 remuestreos por mano, estratificados alrededor de 8 s, manteniendo sus variantes juntas.

| CRF | Comparador | Diferencia | Intervalo | Manos con menor error |
|---|---|---:|---:|---:|
| 17 | Corrector 385 | -0,234 | -0,286 a -0,187 | 94 |
| 17 | Perfil a 1 Hz | -1,105 | -1,341 a -0,885 | 83 |
| 28 | Corrector 385 | -0,654 | -0,773 a -0,544 | 92 |
| 28 | Perfil a 1 Hz | -0,803 | -1,019 a -0,597 | 69 |

## Cuándo aparece la diferencia

Se cuentan manos con diferencias mayores de 1/64 de punto entre las ramas cuando el parche RGB aún era indistinguible en esta malla. La primera columna de cada par examina cualquier ventana previa y la segunda exige una antelación de un segundo o más.

| Método | CRF 17 | CRF 28 |
|---|---:|---:|
| MP4 | 0 / 0 | 0 / 0 |
| Corrector 385 | 9 / 0 | 6 / 0 |
| Corrector sin CRF | 92 / 5 | 83 / 7 |
| Fusión a 1 Hz | 96 / 96 | 94 / 93 |
| Fusión a 2 Hz | 98 / 97 | 94 / 94 |
| Fusión a 1 Hz desfasada | 99 / 99 | 99 / 98 |
| Perfil a 1 Hz | 65 / 0 | 65 / 0 |
| Perfil a 2 Hz | 16 / 0 | 16 / 0 |
| Perfil a 4 Hz | 0 / 0 | 0 / 0 |

**Una mejora retrospectiva puede introducir evidencia prematura.** La fusión a 1 Hz usa muestras posteriores. En 93 de 100 pares a CRF 28 diferenció ambas películas al menos un segundo antes de que el contraste del parche RGB empezara a diferir. Estas pequeñas discrepancias de color no son falsos positivos de T90. Sí impiden interpretar ese filtro como una lectura disponible en ese instante.

## Comprobación exploratoria posterior a la primera lectura

Al observar ese problema se agregó otra versión. En cada ventana usa el MP4 directo hasta esa ventana y el error de las muestras auxiliares ya disponibles. La matriz de segundos momentos de este error se aprende en las mismas 40 manos de 378. No se usa el corrector de 385 porque incluye diferencias temporales con una ventana futura. Se conservaron todos los resultados del primer análisis. Esta variante requiere confirmación en manos distintas.

| CRF | Frecuencia | Curva completa | Tramo tardío | Separación tardía | Mayor/menor/igual | Diferencia prematura |
|---|---|---:|---:|---:|---:|---:|
| 17 | 1 Hz | 0,294 | 0,292 | 0,214 | 98/2/0 | 0/100 |
| 17 | 2 Hz | 0,178 | 0,182 | 0,139 | 100/0/0 | 0/100 |
| 28 | 1 Hz | 0,672 | 0,649 | 0,397 | 96/4/0 | 0/100 |
| 28 | 2 Hz | 0,378 | 0,394 | 0,238 | 97/3/0 | 0/100 |

La causalidad se refiere a ventanas de entrada completas, de 250 ms, disponibles tras decodificar. No se ensayó la latencia interna del codificador. El archivo MP4 ya puede haber perdido información. A CRF 28 un par dio exactamente el mismo contraste tardío medio al medir el MP4, aunque en las 100 manos había diferencias en algún píxel decodificado.

Para una adquisición experimental priorizaría guardar las 38 muestras de cada zona antes de codificar, con reloj de cámara, controles de identidad y referencias de luz. El ahorro de 56 bytes por zona de bajar de 4 a 1 Hz difícilmente compensa este riesgo de desfase. Esto supone disponer de la referencia de reposo y sincronizar la retirada, dos problemas que aquí se dan por resueltos. No se ha demostrado ninguna mejora de precisión, cobertura o falsas alarmas del **T90** con estos datos. Tampoco se han usado imágenes reales de iPhone en este ensayo.

Se superaron 11 pruebas en Python. Las 600 combinaciones de perfil y frecuencia dieron los mismos bytes en Python y Swift compilado en macOS. El componente Swift se mantuvo separado de la app.

## Reproducción

En una copia del paquete, Python 3.12 y NumPy bastan para rehacer el análisis sobre las curvas. La última orden requiere además el compilador Swift.

```bash
python3 -B color391.py
python3 -B pruebas391.py
python3 -B paridad391.py
```

Para regenerar las curvas desde cero, se requiere el repositorio completo, los entornos históricos y los metadatos de 378 y 384. Desde Research/Ciclos390, con las aserciones habilitadas, ejecutar antes de las tres órdenes anteriores

```bash
bash ../Ciclos384/captura385.sh
bash captura391.sh
source ./entorno.sh
"$P" -B color391.py --export
```

La simulación temporal queda en build/ciclos390/codec391. Se validan las huellas del material regenerado frente a la ejecución histórica. Si el codificador o el simulador producen bytes distintos, se interrumpe el proceso. [Captura](captura391.py) · [Perfil Swift](Perfil391.swift) · [Verificación cruzada](paridad391.py)
