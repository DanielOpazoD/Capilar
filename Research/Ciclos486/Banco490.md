# Capilar 490 · ¿Cuándo se vuelve distinguible el desenlace en el tejido?

[Diseño y tiempos de referencia](Auditoria490.json) · [Colisiones](Colisiones490.json) · [Análisis espacial y temporal](HuellaBanco490.json) · [Generador](banco490.py)

El banco compara dos películas de una misma mano con idéntico comienzo. En una el tejido llega al 90 % y en otra se detiene justo antes. También genera una tercera película sin blanqueamiento del dedo objetivo. La pregunta de esta auditoría es cuánta información conserva la imagen para distinguir los desenlaces, especialmente entre 7,5 y 8,5 s. Las etiquetas proceden del simulador. El análisis requiere conocer las dos versiones y queda separado del lector que interpreta un único video.

## Diseño de la prueba

| Grupo | Semillas | Manos | <7,5 s | 7,5 a <8 s | 8 a 8,5 s | >8,5 s | Activas | Controles | Archivos |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Desarrollo | 31041001–31041016 | 16 | 2 | 6 | 6 | 2 | 48 | 96 | 144 |
| Examen | 31042001–31042032 | 32 | 4 | 12 | 12 | 4 | 96 | 192 | 288 |
| Réplica | 31043001–31043032 | 32 | 4 | 12 | 12 | 4 | 96 | 192 | 288 |
| Confirmación independiente | 31044001–31044032 | 32 | 4 | 12 | 12 | 4 | 96 | 192 | 288 |

Las cuatro columnas de tiempo cuentan manos. Las tres últimas cuentan archivos. Cada mano tiene tres desenlaces y tres codificaciones de cada uno. Se utiliza la mano como unidad independiente. En esta auditoría de imágenes, el bloque principal reúne examen y réplica, con 64 manos, 144 archivos de recuperación en la banda, 48 fuera y 384 controles. El bloque adicional corresponde a las 32 manos de confirmación y se identifica con la clave `extra`. La comparación principal de los lectores 486 a 490 agrega las tres series reservadas. Para la revisión posterior 490R se excluye el examen y se usan réplica y confirmación.

El origen es el comienzo programado de la retirada del operador. Se observan 301 muestras a 30 cuadros por segundo entre 0 y 10 s, incluidos ambos extremos. El T90 es el tiempo hasta el primer cuadro en que la recuperación ponderada de 13 zonas llega al 90 %. El criterio de 8 s pertenece a la mitad superior y ambos extremos de la banda se incluyen. En la prueba principal dos manos cruzan exactamente a 7,5 s, dos a 8 s y una a 8,5 s. La confirmación contiene una mano por cada uno de esos tres tiempos exactos.

Se mantiene el diseño del [banco 484](../Ciclos480/Banco484.md) con nuevas semillas y una nueva asignación aleatoria. Los ocho estratos abarcan los cuadros 60–224, 225–229, 230–234, 235–239, 240–244, 245–249, 250–255 y 256–285. Cada estrato incluye ocho manos de prueba principal y cuatro de confirmación. Se comprueba que cada tiempo programado coincide con su primer cruce efectivo.

En cada bloque de ocho manos se equilibran la forma de la recuperación (Hill o biexponencial), la iluminación (estable o en descenso), el contraste (1,1 o 2,65) y el movimiento de cámara (arm90 de 0 o 2). Se activan la traslación adicional y un cambio de color en un dedo vecino en seis manos de cada bloque para cada perturbación. Las combinaciones de estas dos condiciones pueden correlacionarse con los otros factores. El vecino conserva sus cambios también en los controles. La anatomía y el guante dependen de la semilla. Este banco cubre escenas de dos y tres dedos y excluye reflejos especulares intensos.

La mitad de las curvas interrumpidas se detiene al 89 % y la otra mitad al 89,5 %. Se comprueba que la trayectoria activa truncada en el tope reproduce la interrupción con tolerancia de 10⁻⁹. Los controles sin blanqueamiento carecen de fracción de recuperación definida. El generador registra también el primer cruce de cada nivel entre 60 y 95 % en pasos de 0,5 puntos, dejando ausentes los cruces que no ocurren en la ventana.

## Cuánto influye definir el final

Los 64 tiempos de la prueba principal van de 2,400 a 9,433 s. En las 48 manos de la banda, el siguiente recuento considera cada mano una vez, sin multiplicarla por el número de codificaciones. La diferencia se calcula solo para cruces que ocurren dentro de la ventana.

| Nivel | Activas que lo alcanzan | Cruces ≥8 s | Diferencia media frente al T90 | Detenciones que lo alcanzan |
|---|---:|---:|---:|---:|
| 88,5 % | 48 | 0 | −0,580 s | 48 |
| 89 % | 48 | 4 | −0,392 s | 48 |
| 89,5 % | 48 | 14 | −0,192 s | 22 |
| 90 % | 48 | 24 | 0 s | 0 |
| 90,5 % | 48 | 36 | +0,241 s | 0 |
| 91 % | 48 | 44 | +0,480 s | 0 |
| 92,5 % | 48 | 48 | +1,312 s | 0 |
| 95 % | 0 | 0 | Sin cruce | 0 |

Cambiar el nivel a 88,5 % haría que las 24 manos con T90 de al menos 8 s en esta banda cruzaran antes del límite de 8 s y que todos los controles interrumpidos cruzaran ese nivel. Exigir un cruce al 95 % para confirmar el T90 descartaría las 48 activas. Conviene distinguir dos tiempos. Uno es el instante del cruce del 90 % que se desea informar. El otro es el momento posterior en que la evidencia visual permite confirmarlo.

## Anatomía y perturbaciones

| Condición | Todas las manos principales | Banda principal | Banda de confirmación |
|---|---:|---:|---:|
| Guante del operador | 36/64 | 26/48 | 11/24 |
| Cambio de color del vecino | 48/64 | 34/48 | 18/24 |
| Traslación adicional | 48/64 | 36/48 | 18/24 |
| Guante y vecino | 24/64 | 16/48 | 11/24 |
| Guante, vecino y traslación | 17/64 | 11/48 | 9/24 |
| Tres dedos en la escena | 16/64 | 12/48 | 4/24 |

El objetivo ocupa la posición 0, 1 o 2 en 25, 21 y 2 manos de la banda principal y en 9, 12 y 3 de la banda de confirmación. La posición 2 sigue poco representada. En la banda principal 26 detenciones llegan al 89 % y 22 al 89,5 %. En confirmación son 8 y 16. Los dos grupos completos de evaluación y el de confirmación equilibran los topes, pero al filtrar por banda se pierde ese equilibrio.

## Qué permiten distinguir los archivos

Los formatos son RGB sin pérdida y H.264 YUV 4:2:0 con CRF 18 y 28. En cada terna los codificadores reciben los mismos cuadros. Se verificó la igualdad de los datos al decodificar 162.840 cuadros del formato RGB, incluidos 92.871 de examen y réplica. La comparación con los otros dos formatos incluye la transformación de color y el submuestreo.

| Grupo | Archivos | Huellas SHA distintas | Parejas de archivos idénticos |
|---|---:|---:|---:|
| Desarrollo | 144 | 143 | 1 |
| Examen | 288 | 286 | 2 |
| Réplica | 288 | 286 | 2 |
| Confirmación | 288 | 287 | 1 |

Todas las coincidencias de archivo son entre recuperación activa y detenida de la misma mano a CRF 28. Las fuentes RGB de ambas versiones son distintas. Se conservan ambas etiquetas y los dos miembros de cada pareja en los denominadores.

| Grupo | Mano | T90 de la activa | Tope de la detenida |
|---|---:|---:|---:|
| Desarrollo | 31041014 | 7,967 s | 89,5 % |
| Examen | 31042018 | 8,267 s | 89 % |
| Examen | 31042022 | 9,433 s | 89 % |
| Réplica | 31043006 | 7,567 s | 89 % |
| Réplica | 31043015 | 9,333 s | 89,5 % |
| Confirmación | 31044010 | 9,100 s | 89 % |

Si la única entrada son los bytes del video y se exige cero falsos positivos en estas detenciones, un lector determinista debe abstenerse también en las activas idénticas. En la banda principal esto fija un máximo de 46/48 activas medibles con CRF 28 y 142/144 entre los tres formatos. La coincidencia de confirmación queda por encima de 8,5 s. Que dos archivos sean distintos tampoco garantiza que contengan evidencia suficiente para medir el T90.

### En qué momento se distinguen las parejas

Se comparan los cuadros BGR decodificados de cada pareja activa y detenida. `firstFrame` indica el primer cuadro con algún píxel diferente y `tissueFirst` marca la primera diferencia del tejido programado. Ninguna pareja de los dos grupos de evaluación divergió antes de la diferencia programada. Los recuentos siguientes consideran imágenes idénticas desde el inicio hasta cada instante inclusive.

| Prueba y formato en la banda | Parejas | Al T90 | +0,5 s | +1 s | Final a 10 s |
|---|---:|---:|---:|---:|---:|
| Principal, RGB | 48 | 0 | 0 | 0 | 0 |
| Principal, CRF 18 | 48 | 1 | 0 | 0 | 0 |
| Principal, CRF 28 | 48 | 20 | 8 | 4 | 2 |
| Confirmación, RGB | 24 | 0 | 0 | 0 | 0 |
| Confirmación, CRF 18 | 24 | 0 | 0 | 0 | 0 |
| Confirmación, CRF 28 | 24 | 7 | 4 | 2 | 0 |

En CRF 18 la pareja 31042027 se distinguió un cuadro después de su T90 de 8,067 s. En CRF 28 la pareja de confirmación 31044018 tardó 49 cuadros adicionales, unos 1,63 s después de un T90 de 7,8 s. Una espera fija de 1,5 s habría sido insuficiente para distinguir esa pareja.

En la banda con CRF 28, la prueba principal tuvo 17/24 parejas idénticas al T90 con arm90 de 0 y 3/24 con arm90 de 2. En confirmación fueron 5/12 y 2/12. Todas las parejas aún idénticas medio segundo después tenían arm90 de 0. Se repite la asociación observada en 484, pero no se comparó cada mano consigo misma variando únicamente ese parámetro. La cuantización de las zonas en movimiento podría influir y estos datos no justifican mover el teléfono al grabar.

La medida `sustainedFrame` busca el tercer cuadro consecutivo con al menos 25 píxeles cuyo verde difiere en dos o más niveles de ocho bits. Los píxeles pueden ubicarse en cualquier parte de la imagen y variar entre cuadros. Hasta el T90 en la banda principal esta condición se cumple en 0/48 parejas RGB, 47/48 con CRF 18 y 25/48 con CRF 28. La codificación puede amplificar las diferencias de origen. Su magnitud por sí sola no permite atribuirlas al tejido.

## ¿Se mantiene el cambio en el mismo lugar y con el mismo signo?

El [análisis de secuencia](huellaBanco490.py) usa 50 cuadros consecutivos por mano de la banda, desde cuatro cuadros antes del T90 hasta 45 después. En una recuperación de 8,5 s, el último cuadro coincide con el horizonte de 10 s. La misma observación se hace por separado en examen y réplica agrupados y en la confirmación independiente.

1. En cada cuadro se resta el verde de la película detenida al de la activa. Las coordenadas donde la diferencia RGB sin pérdida es distinta de cero definen la referencia de ese cuadro. La referencia se recalcula cuando el dedo se desplaza.
2. En esas coordenadas se compara el signo de la diferencia en CRF 18 o 28. El acuerdo neto es la cantidad de signos correctos menos los invertidos, dividida por los píxeles de referencia. Si el códec borra un cambio, la coordenada sigue contando en el denominador. Si no había píxeles de referencia, el acuerdo se deja indefinido.
3. Se desplaza circularmente el mapa codificado un tercio del ancho de la imagen, redondeando hacia abajo, una vez a la derecha y otra a la izquierda. Se compara siempre con las mismas coordenadas RGB. La ventaja local es el acuerdo neto original menos la media de esos dos acuerdos desplazados. Con un cambio idéntico en toda la imagen, la ventaja local vale cero aunque el signo acierte en todas partes.
4. Se cuenta una ventana favorable si en cada uno de sus cinco cuadros consecutivos son positivos tanto el acuerdo neto como la ventaja local. Se cuentan por separado las manos donde ocurrió alguna vez y las que conservan esta condición en los cinco cuadros que terminan justo en el instante consultado.

Se trata de un diagnóstico exploratorio de la codificación. Los píxeles de referencia pueden cambiar de cuadro a cuadro, y los desplazamientos de control pueden alcanzar otros dedos o el fondo. El procedimiento evalúa si se conservan coordenadas y signos de la diferencia en cada imagen. Por sí solo no acredita que el lector siga bien el tejido, que mida el T90 o que el cambio sea perceptible por una persona.

### Evidencia en ventanas de cinco cuadros

Cada celda cuenta manos en las que la ventana que termina en ese momento es favorable. Los horizontes adicionales se miden desde el T90 conocido del simulador.

| Prueba y formato | Al T90 | +0,5 s | +1 s | +1,5 s | Alguna ventana favorable hasta +1,5 s |
|---|---:|---:|---:|---:|---:|
| Principal, CRF 18 | 12/48 | 33/48 | 39/48 | 45/48 | 48/48 |
| Principal, CRF 28 | 6/48 | 25/48 | 30/48 | 41/48 | 46/48 |
| Confirmación, CRF 18 | 7/24 | 16/24 | 20/24 | 22/24 | 24/24 |
| Confirmación, CRF 28 | 3/24 | 10/24 | 13/24 | 18/24 | 21/24 |

Un segundo y medio después del T90, la ventana de CRF 28 es favorable en 21/24 manos por debajo de 8 s y 20/24 a partir de 8 s en la prueba principal. En confirmación las cifras son 10/12 y 8/12. La disponibilidad de evidencia tardía mejora en ambas mitades. Los tamaños de esos subgrupos limitan la comparación.

Al T90 el acuerdo neto mediano en CRF 28 fue cero en los dos grupos. Un segundo y medio después alcanzó 29,0 % y 20,5 % respectivamente. Estas cifras miden coincidencia de signo en las coordenadas de referencia y su máximo es 100 %. El tamaño de la referencia también crece. En la prueba principal la mediana de píxeles verdes distintos en RGB pasa de 214,5 a 961,5 en ese tiempo.

| Mediana de la ventaja local | Al T90 | +0,5 s | +1 s | +1,5 s |
|---|---:|---:|---:|---:|
| Principal, CRF 18 | 0,113 | 0,211 | 0,272 | 0,310 |
| Principal, CRF 28 | 0,000 | 0,139 | 0,178 | 0,299 |
| Confirmación, CRF 18 | 0,055 | 0,217 | 0,252 | 0,322 |
| Confirmación, CRF 28 | 0,000 | 0,148 | 0,128 | 0,207 |

La ventaja local es una diferencia de acuerdos con rango posible de −2 a 2. En confirmación con CRF 28 la mediana baja entre medio segundo y un segundo, aunque después sube. En la prueba principal con CRF 28 hubo 40 manos con alguna ventana favorable hasta un segundo después del T90, pero solo 30 con una ventana favorable justo en ese instante. Hay evidencia intermitente. Elegir el primer momento favorable y seleccionar retrospectivamente el mejor momento son criterios distintos y ambos pueden exagerar la fiabilidad de la señal.

El resultado respalda probar una confirmación posterior que conserve el tiempo estimado del cruce original, con ventanas y reglas definidas antes de examinar el resultado. El acceso a ambas películas y al tiempo verdadero hace que estas cuentas sean un diagnóstico del banco. No establecen cuántas manos podrá medir un algoritmo a partir de un video aislado.

### Cómo cambia la dificultad entre bancos

Con la [misma medida instantánea de 484](../Ciclos480/HuellaBanco484.json), a CRF 28 hubo más signos correctos que invertidos al T90 en 25/48 manos de la banda de 484 y 17/48 en la de 490. Un segundo después fueron 39/48 en ambos bancos. A CRF 18 el recuento al T90 cambió en sentido contrario, de 32/48 a 39/48. Son diferencias entre las imágenes generadas. Para atribuir un cambio de rendimiento a un lector conviene compararlo con su referencia en exactamente las mismas películas.

La extracción óptica inicial produjo perfiles válidos para las 144 tomas de desarrollo y las 288 de cada una de las otras tres particiones. Esas 1.008 entradas disponibles incluyen todas las parejas idénticas. El lector todavía debe decidir en cuáles puede informar un tiempo con suficiente seguridad.

## Integridad y reproducción

El generador conserva la separación de semillas, identificadores de video, contenido de los archivos y secuencias RGB de los bancos anteriores. La verificación incluyó las 144 manos de 484 con sus dos ampliaciones hasta 31040032 y los bancos de 460, 466, 472 y 478. Se contrastaron además la evaluación de 448, los metadatos de 454 y los registros históricos de evaluación y confirmación disponibles. Las etiquetas verdaderas y las parejas solo intervienen en la evaluación. Los resultados de la auditoría pertenecen a escenas sintéticas y requieren contraste con videos reales.

Las órdenes siguientes parten de Research/Ciclos486 y requieren los entornos, modelos y metadatos históricos y FFmpeg instalados. Las tres primeras etapas aceptan una o varias etiquetas, por ejemplo `bash simular490.sh profiles extra`. Sin etiquetas procesan desarrollo, examen, replica y extra en ese orden.

```bash
source ./entorno.sh
CAP_RENDER=11 bash simular490.sh render
CAP_CPU=9 CAP_COLOR=2 bash simular490.sh capture
bash simular490.sh profiles
"$P" -B auditar490.py
"$P" -B colisiones490.py
"$P" -B huellaBanco490.py
"$P" -B -m unittest pruebasBanco490
```

Para comprobar que una partición se puede repetir de forma independiente, se regeneró desde cero en un directorio temporal la primera mano de cada grupo, en orden inverso. Coincidieron los 36 archivos por SHA y los cuatro metadatos byte a byte.

Los datos generados se almacenan en build/ciclos486/banco. La primera ejecución solapó etapas y adelantó la extracción de fotos de réplica y confirmación con el mismo código. Para modificar el diseño se debe usar una caché nueva. Cambiar el entorno del códec puede alterar las huellas y el número de parejas indistinguibles.
