# Capilar 496 · Qué cambia cuando hay menos rellenos alrededor de ocho segundos

[Diseño y referencia](Auditoria496.json) · [Colisiones de imagen](Colisiones496.json) · [Evolución espacial](HuellaBanco496.json) · [Generador](banco496.py)

El banco cambia la frecuencia de los tiempos de recuperación entre grupos independientes, manteniendo equilibradas las dos mitades del intervalo de interés. Permite preguntar si un lector sigue el color del tejido o tiende a responder cerca de ocho segundos porque esa duración aparece mucho en el simulador. Esta auditoría se limita a la distribución de referencias y a la información que sobrevive en los videos sintéticos. No usa las predicciones de los candidatos.

## Distribución de los tiempos

El tiempo parte del comienzo de la retirada del operador. La referencia es el primer cuadro en que la recuperación ponderada de 13 zonas del tejido alcanza el 90 %. Se conservan 301 muestras a 30 cuadros por segundo entre la retirada y los 10 s inclusive. Los dos extremos 7,5 y 8,5 s pertenecen a la banda central y el valor 8 s pertenece a la mitad superior. Las columnas de tiempo cuentan manos independientes.

| Grupo | Semillas | 2 a <6 s | 6 a <7,5 s | 7,5 a <8 s | 8 a 8,5 s | >8,5 a 9,5 s | En la banda | Archivos |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Desarrollo | 31045001–31045016 | 2 | 2 | 4 | 4 | 4 | 8/16 | 144 |
| Examen | 31046001–31046032 | 2 | 2 | 12 | 12 | 4 | 24/32 | 288 |
| Réplica | 31047001–31047032 | 8 | 4 | 4 | 4 | 12 | 8/32 | 288 |
| Confirmación | 31048001–31048032 | 4 | 4 | 8 | 8 | 8 | 16/32 | 288 |

Examen y réplica forman la prueba principal de 64 manos. El examen contiene una mano justo a 8,5 s y la réplica una a 7,5 s. La confirmación, identificada como `extra`, contiene en la banda una mano por cuadro del 232 al 247, de 7,733 a 8,233 s, incluido un T90 exacto de 8 s. La proporción central es la misma que en la prueba principal combinada, con mayor concentración cerca de ocho segundos. La prueba principal contiene 96 archivos activos de banda, 96 activos fuera y 384 controles. La confirmación independiente añade 48, 48 y 192 respectivamente.

Los cortes en cuadros por estrato se fijan en `RANGES[tag][cell]`. El mismo índice de estrato puede corresponder a tiempos distintos en grupos diferentes. El campo `band` mantiene la misma definición en todos ellos. Las semillas, el grupo, los tiempos, los estratos y las etiquetas de desenlace están destinados a la evaluación.

## Qué se podría acertar usando solo el tiempo

La proximidad a ocho segundos puede inflar los aciertos incluso sin mirar el video. La tabla calcula, directamente con las referencias, cuántas manos activas quedarían dentro de la tolerancia si se respondiera siempre 8 s. El criterio es estricto. Un error exactamente igual a 0,5 s queda fuera.

| Grupo | Error <0,5 s | Error <0,25 s | Error absoluto medio en activas | Error absoluto medio dentro de la banda |
|---|---:|---:|---:|---:|
| Desarrollo | 7/16 | 4/16 | 0,933 s | 0,254 s |
| Examen | 23/32 | 12/32 | 0,660 s | 0,253 s |
| Réplica | 7/32 | 4/32 | 1,649 s | 0,267 s |
| Confirmación | 16/32 | 15/32 | 0,979 s | 0,133 s |

Una respuesta constante pasaría del 71,9 % de las activas del examen al 21,9 % de las de réplica por el cambio de distribución. También daría una cifra en todos los controles si se aplicara indiscriminadamente. En confirmación, incluso con tolerancia de 0,25 s, quedaría dentro del margen en 15 de las 16 manos de la banda. Para interpretar el desempeño conviene presentar por separado los resultados por grupo, las abstenciones, el error en las activas que sí se midieron y las cifras en controles. También importa comprobar si el lector ordena correctamente los tiempos a ambos lados de los ocho segundos.

## Escenas y controles

Cada mano genera una versión que alcanza el 90 %, una que se detiene al 89 o al 89,5 % y otra sin blanqueamiento del objetivo. Se guardan tres codificaciones por cada una. Los nueve archivos de una misma mano comparten anatomía y condiciones y no son observaciones independientes. Las curvas interrumpidas conservan el curso de su pareja activa hasta el tope, con tolerancia de 10⁻⁹. En las escenas sin blanqueamiento la fracción de recuperación es indefinida.

Cada estrato tiene el mismo número de detenciones al 89 y al 89,5 %. Por bloques de ocho manos se equilibran dos familias de curvas (Hill y biexponencial), iluminación estable o en descenso, contraste de 1,1 o 2,65 y dos valores de movimiento de cámara (arm90 de 0 o 2). La traslación adicional y el cambio de color independiente del vecino se activan, cada uno, en seis manos por bloque y pueden correlacionarse con otros factores. El cambio del vecino se conserva también en controles. El guante y la disposición de dos o tres dedos proceden de la semilla del simulador. No se incluyen reflejos especulares intensos.

| Condición en la banda | Examen | Réplica | Confirmación |
|---|---:|---:|---:|
| Guante del operador | 12/24 | 4/8 | 4/16 |
| Cambio de color en el vecino | 18/24 | 7/8 | 12/16 |
| Traslación adicional | 17/24 | 6/8 | 13/16 |
| Guante, vecino y traslación simultáneos | 6/24 | 4/8 | 3/16 |
| Tres dedos visibles | 9/24 | 3/8 | 2/16 |
| Objetivo en la posición 2 | 4/24 | 2/8 | 1/16 |

Las frecuencias de guante y de escenas de tres dedos dentro de la banda son menores en confirmación. La réplica aporta solo ocho manos de banda. Las diferencias entre grupos también pueden depender de la anatomía y de las perturbaciones observadas. No se debe atribuir todo cambio a la distribución de tiempos.

En la banda de la prueba principal, las curvas activas llegan al 88,5 % en promedio 0,590 s antes de su T90. En confirmación el adelanto medio es 0,592 s. En ambos grupos, ese criterio trasladaría todos los cruces de banda a antes de 8 s y haría que todas sus detenciones cruzaran el nivel. En el otro extremo, esperar al 95 % antes de los 10 s dejaría sin confirmar todas las activas de la banda. El criterio de referencia se mantiene en el 90 %.

## Qué información desaparece en la codificación

Cada terna recibe exactamente la misma entrada RGB. Se comprobaron los 162.117 cuadros originales al decodificar las 336 películas sin pérdida. Se generaron 1.008 archivos con 1.004 huellas SHA distintas. Las cuatro coincidencias corresponden a parejas de recuperación activa y detenida de la misma mano con CRF 28 y datos RGB de origen distintos.

| Grupo | Mano | T90 de la activa | Tope del control | En banda |
|---|---:|---:|---:|---|
| Examen | 31046002 | 8,067 s | 89 % | Sí |
| Examen | 31046013 | 9,267 s | 89 % | Fuera |
| Confirmación | 31048007 | 9,333 s | 89,5 % | Fuera |
| Confirmación | 31048028 | 7,800 s | 89,5 % | Sí |

Ambos miembros de cada pareja permanecen en el recuento. Un lector determinista que solo vea el MP4 no puede emitir una cifra en la activa y abstenerse en su pareja idéntica. Si las detenciones deben mantenerse sin falsos positivos, la cobertura de activas de banda queda acotada por 95/96 en la prueba principal y 47/48 en confirmación. Son límites superiores derivados de los duplicados, sin suponer que las restantes sean medibles.

### Archivos distintos con los mismos píxeles

El control por SHA por sí solo pasa por alto otra pareja. En la mano 31048001 de confirmación se comparó la recuperación de 9,467 s y su detención al 89 %, en CRF 28. Ambos archivos pesan 20.733 bytes y difieren en 15 bytes de un único paquete de 23. La comparación de todos los cuadros con OpenCV y una segunda decodificación con FFmpeg dieron imágenes idénticas. En ambas versiones coinciden los tiempos de presentación y decodificación de los 436 cuadros y las huellas de los datos sin comprimir en YUV420p y BGR24. La resolución es 180 × 320 y la cadencia de 30 cuadros por segundo.

Por tanto, en confirmación hay tres parejas indistinguibles por píxeles, aunque solo dos lo sean por archivo. Un lector determinista que reciba los píxeles y tiempos, y deba abstenerse en todos los controles, podría medir como máximo 93/96 activas de confirmación. La pareja adicional está fuera de la banda. Se conservan los controles idénticos para comprobar que una diferencia del contenedor o el nombre del archivo no cambie el resultado.

### Cuándo empieza a haber información visual

En cada pareja se busca el primer cuadro con algún píxel BGR diferente. Ninguna pareja divergió antes que las dos curvas de tejido. En RGB sin pérdida y en CRF 18 todas mostraban alguna diferencia al T90. La tabla cuenta las parejas de CRF 28 aún idénticas desde el inicio hasta cada instante inclusive.

| Grupo y rango | Parejas | Al T90 | A +0,5 s | Al final a 10 s |
|---|---:|---:|---:|---:|
| Examen, todas | 32 | 13 | 6 | 2 |
| Réplica, todas | 32 | 10 | 2 | 0 |
| Confirmación, todas | 32 | 11 | 5 | 3 |
| Examen, solo banda | 24 | 10 | 4 | 1 |
| Réplica, solo banda | 8 | 3 | 1 | 0 |
| Confirmación, solo banda | 16 | 6 | 3 | 1 |

Las cinco parejas de la banda principal y las tres de la banda de confirmación aún indistinguibles medio segundo después del T90 tenían arm90 de 0. Al T90 eran 11/16 con arm90 de 0 y 2/16 con arm90 de 2 en la banda principal. En confirmación eran 5/8 y 1/8. Esta asociación, observada también en los bancos anteriores, podría depender de cómo el códec trata las zonas en movimiento. Para aislar el efecto habría que repetir cada mano variando exclusivamente ese parámetro. El hallazgo no justifica mover el teléfono al grabar.

## Cuánta señal sobrevive en la misma zona

La auditoría compara los desenlaces activo y detenido, primero en RGB sin pérdida y después en H.264 YUV 4:2:0 a CRF 18 y 28. Conoce el momento verdadero del cruce y ambas películas. Es un diagnóstico del banco que queda fuera del lector. Estas comparaciones incluyen transformación de color, submuestreo y compresión.

1. En cada cuadro se resta el verde de la película detenida al de la activa. Las coordenadas donde la diferencia RGB sin pérdida es distinta de cero forman la referencia de ese cuadro. La referencia se reconstruye si el dedo se desplaza.
2. En cada codificación se comprueba el signo de la diferencia en esas mismas coordenadas. El acuerdo neto se obtiene restando signos invertidos a signos coincidentes y dividiendo por el número de píxeles RGB de referencia. Un cambio borrado permanece en el denominador. Cuando no hay píxeles RGB diferentes, el acuerdo queda indefinido.
3. Se desplaza circularmente el mapa codificado un tercio del ancho a cada lado y se repite la comparación contra las mismas coordenadas RGB. Se resta la media de ambos acuerdos desplazados al acuerdo original para estimar la ventaja local. Un cambio idéntico en toda la imagen tiene ventaja local cero.
4. Se cuenta una ventana favorable si en cada uno de sus cinco cuadros consecutivos son positivos tanto el acuerdo neto como la ventaja local. La ventana termina en el instante consultado. El informe separa las ventanas favorables en ese momento de las que en algún momento anterior lo fueron.

En todas las manos de evaluación se comparan los cinco cuadros terminados en el T90 y los cinco terminados medio segundo después. Fuera de la banda se conserva una secuencia de 20 cuadros desde cuatro cuadros antes del T90 hasta 15 después. En la banda se extiende la observación a 50 cuadros, hasta 45 cuadros después del T90. Los dos límites respetan el final a los 10 s, incluso en cruces de 9,5 y 8,5 s. Los controles espaciales desplazados pueden caer sobre el fondo u otros dedos. Esta prueba de coordenadas y signos no demuestra por sí sola que el lector identifique la anatomía o determine correctamente el tiempo.

### Ventanas con signo favorable y ventaja local

| Grupo completo | Manos | CRF 18 al T90 | CRF 18 a +0,5 s | CRF 28 al T90 | CRF 28 a +0,5 s |
|---|---:|---:|---:|---:|---:|
| Examen | 32 | 12 | 23 | 6 | 15 |
| Réplica | 32 | 12 | 25 | 6 | 14 |
| Confirmación | 32 | 6 | 26 | 3 | 12 |

Aunque la frecuencia de tiempos centrales cae de 75 % en examen a 25 % en réplica, en CRF 28 ambos tienen seis ventanas favorables al T90. Medio segundo después tienen 15 y 14. La disponibilidad de esta señal concreta es parecida en los dos grupos. Eso no permite suponer que la dificultad sea idéntica en todos los demás aspectos.

| Prueba principal por tiempo | Manos | CRF 18 al T90 | CRF 18 a +0,5 s | CRF 28 al T90 | CRF 28 a +0,5 s |
|---|---:|---:|---:|---:|---:|
| Menos de 7,5 s | 16 | 3 | 14 | 0 | 7 |
| 7,5 a 8,5 s | 32 | 13 | 22 | 5 | 14 |
| Más de 8,5 s | 16 | 8 | 12 | 7 | 8 |

En la banda se puede observar la evolución durante un segundo y medio sin recortar ninguna trayectoria. La última columna cuenta las manos con alguna ventana favorable hasta ese horizonte. Las demás cuentan la ventana que termina exactamente en el momento indicado.

| Banda y formato | Manos | Al T90 | +0,5 s | +1 s | +1,5 s | Alguna hasta +1,5 s |
|---|---:|---:|---:|---:|---:|---:|
| Principal, CRF 18 | 32 | 13 | 22 | 22 | 29 | 32 |
| Principal, CRF 28 | 32 | 5 | 14 | 13 | 24 | 28 |
| Confirmación, CRF 18 | 16 | 4 | 13 | 15 | 15 | 16 |
| Confirmación, CRF 28 | 16 | 0 | 6 | 8 | 12 | 13 |

En la banda principal con CRF 28, un segundo después del cruce se habían visto ventanas favorables en 25/32 manos, pero solo 13/32 tenían una en ese momento preciso. El apoyo de la imagen es intermitente. Esto respalda separar el instante estimado del cruce del momento en que se lo confirma y exigir una regla de confirmación fijada de antemano. Estas cantidades describen la información visual al comparar versiones controladas de la misma escena. No son la cobertura ni la precisión de Capilar.

## Integridad y reproducción

La extracción óptica inicial produjo perfiles válidos en los 144 archivos de desarrollo y en los 288 de cada uno de los tres grupos restantes. Las 1.008 entradas incluyen las parejas indistinguibles. La validez de un perfil solo indica que se completó la extracción. El lector todavía debe decidir si hay información suficiente para emitir un tiempo.

Se verificó la separación de semillas, claves de películas, huellas de archivo y entradas de simulación frente a los bancos de 460, 466, 472, 478, 484 y 490, incluyendo las ampliaciones hasta 31044032. Se revisaron también los metadatos de 454, la evaluación de 448 y las tablas históricas disponibles. Las referencias de tiempo y los identificadores de pareja se utilizan para evaluar los videos. Estas comprobaciones son técnicas y requieren contraste con grabaciones reales.

Las siguientes órdenes parten de Research/Ciclos492 con los entornos y modelos anteriores, FFmpeg y los metadatos históricos disponibles. La generación, captura y preparación de perfiles aceptan una o varias etiquetas, por ejemplo `bash simular496.sh profiles replica extra`. Si se omiten, se procesan desarrollo, examen, replica y extra en ese orden.

```bash
source ./entorno.sh
CAP_RENDER=10 bash simular496.sh render
CAP_CPU=9 CAP_COLOR=2 bash simular496.sh capture
bash simular496.sh profiles
"$P" -B auditar496.py
"$P" -B colisiones496.py
"$P" -B -m unittest pruebasBanco496
```

La comparación de colisiones y la medición de signo espacial comparten una sola decodificación de cada pareja. El comando `colisiones496.py` genera tanto `Colisiones496.json` como `HuellaBanco496.json`. El módulo `huellaBanco496.py` permite repetir el segundo cálculo de manera independiente. Se comprobó la coincidencia de las dos rutas en la mano 31045001 de la banda y en 31045006, cuyo T90 de 9,5 s deja exactamente medio segundo de observación.

La ejecución inicial solapó etapas y adelantó las fotos de réplica y confirmación. La caché se ubica en build/ciclos492/banco. Cambiar el simulador requiere una caché nueva y cambiar el códec puede alterar las huellas de los videos.

### Hilos de decodificación

En este equipo, incluso limitando OpenCV y PyTorch a un hilo por tarea, FFmpeg iniciaba cada decodificador con 16 hilos. Para reducir la competencia entre procesos se fijó `OPENCV_FFMPEG_THREADS=1` en el lanzador de captura y perfiles y en la extracción anticipada de fotos de confirmación. Se conservaron los procesos ya iniciados. El ajuste se aplicó a partir de los perfiles de examen, la captura de réplica y las fotos de confirmación, sin alterar la generación ni los lectores.

Se verificó la igualdad de los cuadros BGR decodificados con uno y con 16 hilos en los tres formatos de la recuperación activa 31045001. Coincidieron los 442 cuadros de cada formato, 1.326 comparaciones en total. Esta comprobación de contenido se limita a esa muestra. La carga concurrente del equipo cambió durante la ejecución y no permite atribuir causalmente al ajuste las diferencias de tiempo entre particiones.
