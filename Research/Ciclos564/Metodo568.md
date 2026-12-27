# Método, límites y reproducción de los ciclos 564–568

[Volver al informe](README.md) · [Plan inicial](Plan.md) · [Criterios de decisión](Decision567.md) · [Controles de cámara](../../iPhone/Directa564.md)

## Separación de las evaluaciones

Se conservaron dos preguntas. En video automático, ¿se puede identificar el tejido, el inicio y el cruce a partir de una toma? En cámara, dada una retirada conocida y un blanco centrado, ¿cuánto del retorno de color sobrevive al registro, la luz y la codificación? El segundo experimento elimina parte del problema. Sus cifras no se añaden a las del primero. La referencia es la trayectoria programada por el simulador. Esta definición óptica no establece cuándo se detendría un observador ni su significado pronóstico.

**Revisión con Fable 5.2 Max.** La revisión metodológica insistió en diferenciar ordenar pares de decidir con una sola toma, exigir una referencia de amplitud, medir la demora hasta tener evidencia y comprobar que cambiar la etiqueta del simulador sin cambiar la trayectoria no deje señales espurias. Se incorporaron la prueba de prefijos, el placebo, la medición de latencia y la verificación del rechazo del control de cada llegada declarada. Las decisiones finales y la interpretación se contrastaron con los resultados guardados.

### Modelo automático

El análisis parte de la [cadena de 558–562](../Ciclos558/Metodo562.md). En cada instante se dispone de 196 entradas. Se conserva la representación anterior de nueve zonas y se añaden trece agrupaciones de 169 posiciones, pesos de calidad y proyecciones de cambio cromático. El anclaje inicial se toma a 0,6 s. Se estima el cambio de la falange y se fija una plantilla espacial entre 1,6 y 2 s. Los componentes que dependen de esa plantilla se activan desde los 2 s. Este banco comienza durante la presión, por lo que no dispone del reposo de la captura directa.

El modelo recibe 39 instantes a 5 Hz. Se añaden diferencias hacia el pasado a 0,2, 0,6 y 1,6 s, más el tiempo transcurrido. Dos convoluciones causales alimentan una GRU de 128 unidades. Las salidas incluyen evidencia de evento, nivel de recuperación, pausa, velocidad, deriva, tiempo, error estimado y 45 intervalos de tiempo. El valor potencial de una recuperación que se detiene sirve para supervisión durante el entrenamiento. Publicar un tiempo para esa detención sigue contando como falso positivo.

| Variante | Diferencia | Error en 192 llegadas lentas | Dentro de 0,5 s |
|---|---|---:|---:|
| 0 | Entradas anteriores con la nueva red temporal | 0,582 s | 92 |
| 1 | Incorpora los componentes nuevos | 0,659 s | 92 |
| 2 | Añade supervisión explícita de pares | 0,650 s | 92 |
| 3 | Aumenta la frecuencia de RGB sin pérdida | 0,687 s | 101 |
| Combinación 568 | Integra estimaciones anteriores y actuales con árboles extraaleatorios | 0,702 s | 94 |

Se usaron cuatro inicializaciones por variante. El ensayo principal mide el método combinado fijado antes del examen. El contraste entre variantes sirve para formular hipótesis. Elegir la mejor variante en esta tabla y publicar la misma tabla como examen independiente introduciría selección retrospectiva.

### Entrenamiento y auditoría

- Se reutilizaron 552 manos de entrenamiento y 64 de selección de época, 4.968 y 576 archivos respectivamente. Los cuatro procesos de entrenamiento corrieron en paralelo en cuatro GPU NVIDIA L4 de Google Cloud Run. Cada una de las 16 redes realizó 5.100 pasos con lotes de 128 ejemplos, 81.600 pasos en conjunto. Los 10.444.800 ejemplos procesados incluyen repeticiones. La carga de entrenamiento usó matrices sintéticas y código. [Matrices](nube/matrices.json) · [Ejecución](nube/Nube.json) · [Pesos y comprobantes](nube/pesos)
- La estimación de cómputo de esta tanda es de unos USD 0,31 incluyendo espera, sujeta a la factura real. Se retiraron dos trabajos, un depósito y una cuenta temporal. La comprobación registró el mismo número de servicios y roles que antes del piloto. [Tarifas de Cloud Run](https://cloud.google.com/run/pricing) · [Retiro verificado](nube/Restauracion.json)
- Para la combinación se usaron 104 manos del examen histórico y 152 de ajuste. Otras 64 y 96 sirvieron para calibrar el margen. Estos conjuntos son desarrollo. Las nuevas series no se usaron para modificar los umbrales. Para cada rama se tomó el máximo de los errores de desarrollo según la puntuación y se añadió 0,015, con un mínimo de 0,66. Las dos puntuaciones de corte fueron 0,82336 y 0,75838. No se interpretan como probabilidades clínicas. [Ajuste](Ajuste567.json)
- Se fijaron las reglas y pesos en [Sello568.json](Sello568.json), commit b70301f4. Se registraron las predicciones antes de abrir las referencias en [Ciego568.json](Ciego568.json), commit 995ca899. Los resultados están en [Examen568.npz](Examen568.npz), commit 58644f86. El reloj de video usa la retirada detectada. Se impide tomar muestras después del límite de observación fijado por la retirada programada, con un tope adicional de 8 s desde la retirada estimada. Solo se decide una vez. Se comprobó geometría con máscaras ajenas al lector.
- La tabla [Tomas568.csv](Tomas568.csv) distingue el tiempo interno de cada lector en las columnas estimate, memory y time568 de las cifras propuestas en pred, predR y pred568. La columna y contiene la referencia para las llegadas. Visible indica si ya ocurrió el cruce. Anatomy identifica compatibilidad geométrica. Un valor ausente en las columnas de salida significa abstención. Los intervalos de error se calcularon con 5.000 remuestreos por mano. El análisis de orden individual usa 10.000 permutaciones dentro de serie y 10.000 remuestreos por mano.

En los 48 pares del reto, conservar la trayectoria y cambiar la rama de generación produjo el mismo resultado en el [control placebo](Placebo567.json). Cuando ambas historias bifurcaron, la mediana de la primera diferencia fue de 1 cuadro en RGB, 4 con CRF 18 y 14,5 con CRF 28 a 30 cuadros/s. Los prefijos recortados antes de codificar fueron idénticos en los 48 pares con ambos niveles de compresión. El primer píxel diferente no garantiza evidencia suficiente para reconocer el fenómeno. [Prefijos](Prefijos567.json)

En los 192 videos lentos principales, el aviso exploratorio exigía tres observaciones sucesivas de evidencia de cruce al menos 0,75 y pausa como máximo 0,25. Llegó tras el cruce en 17, con demora mediana de 1,37 s, se adelantó en 6 y faltó en 169. También apareció en 33 controles. Este aviso no se muestra al usuario ni se usó para buscar un frame favorable.

### Experimentos con el capturador

Los archivos de iPhone registran cambios de 22 × log(R/G), 22 × log(B/G) y 22 × log(G) respecto a la mediana del primer segundo. Se usa BGRA procesado antes de escribir el MOV. Es una señal posterior al procesamiento de la cámara. La retícula sigue textura y puede seguir el dedo equivocado si se encuadra mal. El primer segundo puede ser estable y estar ya bajo presión. La guía exige que esté descubierto.

En el contraste de 13 zonas se comparan 6 ejemplos simples, 32 de estrés y 32 de transferencia. La regla que usa cambios cromáticos se fijó en el commit e4484ed4 antes de revelar los datos de transferencia. Rechazó por dirección de color 13 de sus 16 recuperaciones reales simuladas. En las otras tres faltó cruce óptico. La comparación de 21 zonas se diseñó después de estudiar ese fracaso y se realizó en bancos distintos. [Transferencia](Transferencia568.md) · [Repetición del primer reto](Repeticion564.json) · [Anillo](Anillo568.md) · [Prueba Swift](Nativo568.md)

En la prueba nativa de 72 tomas, el primer segundo incluye 30 cuadros, la oclusión abarca los segundos 2 a 4 y el último cuadro coincide con 8 s tras la retirada. Los ocho perfiles varían dirección cromática, amplitud, forma temporal, traslación y luz. A partir del perfil 4 se añade una mancha móvil. En las 32 llegadas se observan cuatro T90 por perfil. La regla conserva nueve o más zonas interiores, incluido el centro, y al menos seis testigos para corregir. Calcula el contraste inicial por zona y la fracción normalizada de cambio, suaviza con siete cuadros y requiere una subida sostenida con margen hasta el final. El instante estimado puede corresponder a un cruce más tardío si hubo un retroceso pequeño. Ese sesgo se evalúa contra el primer cruce programado.

La geometría de dos radios de [radios568.py](radios568.py) es una simulación adicional. Los cuatro puntos diagonales se desplazan a 172 píxeles por eje. Se estima una superficie cuadrática con ocho medidas. Al lector original se pasa una perturbación auxiliar ortogonal al plano con el mismo error cuadrático medio que el ajuste periférico. Así se mantiene el veto por residuo sin volver a corregir la señal. Un solo radio deja casi indeterminada la variación radial hacia el centro. Dos radios también pueden fallar si el perfil de luz real no pertenece a la familia supuesta.

## Reproducción local sin GPU

Se probaron Python 3.12.16, NumPy 2.5.5, OpenCV 5.1.0, PyTorch 2.15.0, SciPy 1.18.1 y scikit-learn 1.10.0 en el Mac. Los comprobantes de nube incluyen las versiones de PyTorch y CUDA de entrenamiento. Desde la carpeta Research/Ciclos564 del paquete descomprimido, ejecutar en un entorno con esas dependencias

```bash
export PYTHONPATH="../Ciclos558:../Ciclos552:../Ciclos546:../Huella545:../Ciclos540:../Ciclos528:../Ciclos534"
python3 -B -m unittest pruebas564 pruebas568
python3 -B examen568.py repetir
for tarea in evaluar568 auditoria568 sondeo564 transferir568 bancoAnillo568 radios568 nativo568 visor568
do
    python3 -B "$tarea.py"
done
python3 -B anillo568.py muestras/fixture568-limpia.json --retirada-us 4000000
```

La repetición verifica los sellos y vuelve a inferir nueve ejemplos por separado. Las tablas del examen se reconstruyen con las predicciones completas guardadas. Los procedimientos nativos se pueden repetir con Xcode en un Mac Apple Silicon. Desde la misma carpeta

```bash
bash nativo568.sh "$(mktemp -d)/series"
bash ../../iPhone/directa328.sh --solo568
```

La primera instrucción genera nuevamente los 72 archivos con Swift. El resultado del codificador MOV depende del equipo. La captura directa no utiliza el codificador. Para una exportación de iPhone se puede ejecutar `python3 -B anillo568.py /ruta/Senal-Capilar-564.json`. Sin retirada externa solo se informa la disponibilidad de las señales. El archivo exportado puede ser sensible y debe mantenerse local.

En el repositorio completo pasaron las 18 pruebas de Python de pruebas564, pruebas566 y pruebas568. Las cinco de pruebas566 requieren los bancos históricos locales. En el paquete aislado se ejecutan 13 pruebas, se verifican los nueve ejemplos y se comparan las tablas y el visor byte a byte. El paquete incluye el proyecto Xcode con sus recursos. Superó la compilación genérica de iOS sin firma y la compilación de pruebas. En macOS se ejecutaron las pruebas nativas, incluida la regresión de 1.200 cuadros a 1080p. Las advertencias previas de API de AVFoundation permanecen. No se ha probado el lanzamiento en iPhone físico ni en un simulador iOS.

La regeneración integral de los 1.584 archivos de examen, las máscaras, las matrices de desarrollo y el entrenamiento completo requiere el repositorio histórico y los bancos locales. El paquete excluye credenciales, videos personales y capturas intermedias de los bancos de entrenamiento.
