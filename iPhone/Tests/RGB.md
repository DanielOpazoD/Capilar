# Controles del motor y del video

El experimento inicial se conserva en los commits 7c57bb9 y d3f7926 de la rama de iPhone. La referencia es la versión de Mac 2.1.16 en 815fa6f. En los cinco MP4 originales se pidió la misma presentación, la misma cifra e intervalo a centésimas y diferencia interna inferior a 5 ms. **Falló la equivalencia numérica entre equipos**. La tabla indica el cruce interno aunque la aplicación solo muestre un rango.

| Original sintético | Mac local 26.6 | Mac virtual 15 | Mac virtual 26 | Presentación esperada |
|---|---:|---:|---:|---|
| Ejemplo | 1,382753 | 1,387059 | 1,387059 | Cifra |
| Pulpejo | 1,777330 | 1,788021 | 1,788021 | Intervalo |
| Lento | 6,571712 | 6,581106 | 6,808791 | Intervalo |
| Destello | 2,062267 | 2,067813 | 2,067813 | **Falso positivo**, dos avisos |
| Patron | — | — | — | Rechazo |

Los tiempos se expresan en segundos. En las cuatro lecturas coincidió el instante de retirada. En la escena lenta se repiten colores y se reduce la resolución por el límite de píxeles. El primer registro de la prueba anterior mostraba la huella de un búfer vacío en ese caso. Desde la segunda fase se recuperan también los cuadros de esa ruta. La discrepancia de hasta 0,237 s en ese ejemplo impide suponer que la decodificación y el reescalado son equivalentes en dos equipos.

## Prueba adicional con los mismos píxeles

Tras observar esas diferencias se incorporó otra prueba para localizar la causa. Se usa exclusivamente en los objetivos de prueba. Las imágenes de referencia nunca intervienen en un resultado mostrado al usuario.

Cada archivo de la carpeta RGB contiene la concatenación sin cabecera de los canales R, G y B de 8 bits, por filas y por fotograma, comprimida sin pérdida con LZFSE. Las dimensiones, cantidades y huellas SHA-256 del contenido descomprimido figuran en Parity.swift. En el Mac local con Apple Silicon y macOS 26.6 se extrajeron del mismo lector de Capilar que procesa la toma.

1. Ejecutar Reader.read con preparingPulp activo sobre el MP4 sintético. Usar clip.palm.frames cuando exista.
2. Para el lote sin caché usar Footage.decode con from igual a cero, el tiempo del último cuadro más 0,02 s y palmar activo. Es la misma ruta que Pulp.run.
3. Concatenar PixelFrame.bytes y comprimir con NSData.compressed usando LZFSE. No hay conversión adicional. Comprobar el SHA-256 de los bytes sin comprimir antes de utilizarlos.
4. Al probar se conservan los tiempos de la pista original. Se reconstruye la caché de imágenes y se ejecutan los mismos modelos, segmentación, seguimiento, color y decisión sobre esos píxeles.

Ejemplo, Lento y Destello proceden de las escenas simuladas original/0088, largas/0013 y cierre/0554 de la ronda 17. La copia reposo/0088 de la primera prueba usaba el perfil High 4:4:4 Predictive de H.264 y el simulador no pudo descodificarla. El archivo original/0088 usa H.264 High. Sus 527 cuadros dan la misma huella RGB y la misma lectura en el Mac local. Pulpejo y Patron proceden de Resources. Ninguna imagen proviene de una persona. Los ejemplos se eligieron para comprobar conductas concretas. No se debe estimar rendimiento poblacional con ellos.

## Interpretación

En los simuladores de iPhone, el control Destello de la versión 9ec42b6 produjo un cruce falso de 2,056 s al leer el MP4. El doble aviso del motor del Mac no se reprodujo, aunque sí apareció al usar los mismos píxeles. La regla de presentación móvil se añadió a raíz de ese fallo. Este ejemplo es una regresión conocida y no una validación independiente.

La prueba RGB exige siempre la decisión, los tiempos y los avisos previstos. Las pruebas de MP4 comprueban la retirada y la categoría del motor, informan por separado de las diferencias en los avisos y en los tiempos y exigen que el iPhone bloquee el destello sin ofrecer cifra, intervalo ni CSV. Se mantiene una cifra para Ejemplo, dos intervalos y el rechazo de Patron. El comando local por defecto falla si difiere la cifra o su intervalo. Las comparaciones en máquinas virtuales registran las discrepancias de decodificación ya conocidas de forma separada. No se han modificado los umbrales del motor. Un resultado correcto sobre los píxeles guardados no establece equivalencia del video completo ni precisión clínica.
