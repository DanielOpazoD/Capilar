# Examen independiente 245

Se conservan las familias y los parámetros del examen 239. Cambian las 240 manos simuladas y las semillas de la cámara, del movimiento y de la respuesta del tejido. Cada mano genera varias versiones emparejadas de la misma escena. Para estimar incertidumbre la unidad independiente es la mano.

| Grupo | Semillas | Manos | Recuperaciones | Controles |
|---|---|---:|---:|---:|
| Principal 173 | 15100001–15100048 y 15100101–15100148 | 96 | 384 | 576 |
| Deriva | 15200001–15200048 | 48 | 96 | 96 |
| Reto lento 6 a menos de 8 s | 15300001–15300096 | 96 | 384 | 384 |
| Total | | 240 | 864 | 1.056 |

La matriz de cada grupo conserva los 24 campos históricos. Los MP4 sin seguimiento válido se conservan en el manifiesto para incluirlos en el denominador de cobertura. Esta carpeta prepara entradas y comprueba su integridad. Los resultados del candidato se calculan por separado.

## Reproducción local

En esta carpeta, con el entorno Python 3.12 de Capilar y los bancos anteriores montados, ejecutar `nice -n 4 bash repetir.sh`. La generación usa 7 procesos para el grupo principal, 2 para la deriva de color y 5 para el reto lento. Dos procesos adicionales calculan el seguimiento de bordes a medida que llegan los videos. El resultado local ocupa la carpeta `build/ciclos240/banco`. Las tres matrices `previo173.npz`, `previoderiva.npz` y `previoestres.npz` quedan en `build/ciclos240`.

Se reutilizan los módulos históricos de `Research/Ciclos234/banco` en procesos aislados. La importación usa el generador del 245 con sus propias semillas, rutas y manifiestos. Tanto la preparación de perfiles como la reconstrucción de las referencias latentes usan esa configuración. El exportador compara los tipos, dimensiones, orden de filas y normalización de las 24 matrices con el contrato del 239. Comprueba también la correspondencia de las claves, recompone el atlas desde los archivos crudos en lotes de 17 frente a 48 del generador y exige igualdad exacta. Este paso no consulta el lector candidato.

## Separación de las rondas

Antes de iniciar una reproducción, `auditar245.py --diseno` coteja las semillas frente a los bancos previos, incluido el 239 y su examen adicional. El historial contiene 11.954 semillas, 90.333 claves y 90.993 huellas de archivos distintos. Algunas claves del historial cuentan con varias compresiones. Además, dos videos emparejados pueden haberse comprimido hasta ser idénticos. Por ello se comprueba la separación de las tres colecciones en forma independiente.

La extensión del 239 contiene 576 claves y 575 MP4 diferentes. Se verifican las huellas de los 576 originales contra los manifiestos por mano y la lista histórica. Dos registros de la mano 14500025 corresponden a archivos idénticos byte a byte en las posiciones 0 y 1. Se conservan ambas claves y una sola huella. Las predicciones históricas de esa lista no se utilizan en la auditoría.

Una vez preparados los videos, `auditar245.py` verifica nuevamente la separación de semillas, claves y archivos. Comprueba la identidad de las escenas emparejadas, los manifiestos, la reconstrucción de las 13 zonas a iluminación fija y la alineación de los tres grupos con las curvas observadas. La auditoría conserva los pares internos indistinguibles y verifica que sus entradas de imagen sean iguales. Los recortes del 239 quedan fuera del nuevo banco.

## Identidad de la imagen de entrada

`escenas245.py` decodifica desde el MP4 la primera imagen de cada secuencia de los exámenes 239, Extra 239 y 245. La reduce a 48 × 80 píxeles con el mismo algoritmo del rastreador y coteja la huella de esos píxeles. Exige coincidencia exacta entre versiones de la misma mano y separación entre manos distintas de los tres grupos. Este control detectaría una primera imagen reutilizada aunque se modificaran los nombres o metadatos del contenedor. No detecta semejanzas parciales ni garantiza independencia entre simuladores de la misma familia.

Además, contrasta la resolución vertical, el origen del primer fotograma y la frecuencia declarada de 30 fps. A partir del número de cuadros indicado en el contenedor comprueba que el último corresponde a 10 s después de iniciarse la retirada programada. Estos 10 s describen el tiempo de grabación tras la retirada.

Se incluyen ocho pruebas unitarias. Cuatro proceden del 239 y comprueban la validez de los campos de entrada y del contraste por región. Las restantes verifican la identidad dentro de una mano y detectan el intercambio de imágenes entre manos, el cambio de imagen inicial dentro de una misma familia y el desplazamiento del reloj en un fotograma.

## Resultado de integridad del 245

| Grupo | Videos | Perfiles disponibles | Sin perfil |
|---|---:|---:|---:|
| Principal | 960 | 950 | 10 |
| Deriva | 192 | 184 | 8 |
| Reto lento | 768 | 768 | 0 |
| Total | 1.920 | 1.902 | 18 |

Los perfiles disponibles indican qué videos superaron la etapa de extracción. La cobertura de T90 se debe calcular sobre todas las recuperaciones, conservando en el denominador las que no tienen perfil.

Los 1.920 videos del 245 contienen 1.919 secuencias de bytes diferentes. En la mano 15300012, la recuperación y la detención de las posiciones 0 y 1 produjeron MP4 idénticos. Ambas claves se conservan. El auditor comprobó la igualdad exacta en los 23 campos numéricos de entrada. Una regla determinista que use esos datos tendrá que dar la misma respuesta en ambos casos.

No se encontraron coincidencias con el historial en semillas, claves ni huellas de archivo. Al decodificar el primer fotograma de los 4.416 videos del 239, su extensión y el 245 se encontraron 544 imágenes iniciales diferentes, una por cada mano simulada. Estas comprobaciones documentan separación técnica dentro del mismo simulador. La generalización a pacientes y cámaras reales queda pendiente.
