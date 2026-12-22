# Capilar 248 · ¿Sigue visible el mismo centro del pulpejo?

**Ver el dedo en cuatro cuadrantes permite confundir la piel del operador con el centro examinado.** Comprobar la textura del núcleo evitó esas lecturas en la prueba estricta. Al intentar recuperar puntos sin flujo propio, volvieron a aparecer una falsa admisión central y una lectura contaminada en el borde. Ninguna variante pasa todos los criterios. Se conservan en investigación, fuera del lector de T90.

[Protocolo previo](Protocolo.md) · [Resultados](Resultados.json) · [Registro nativo](cuadrantes248.py) · [Prueba posterior con cuadros vecinos](puente248.py)

## Qué cambió

* El mapa de 241 seguía 25 regiones. Su control posterior pedía una región fiable en cada cuadrante. Los cuatro lados pueden quedar visibles aunque el operador tape solo el centro.
* La versión estricta usa los puntos válidos de 241. Ajusta posición, giro, escala y deformación local con regresión robusta. Alinea parches del cuadro original contra la referencia a una resolución adaptada al radio, de 7 a 49 muestras por lado, y compara el relieve en azul y verde. Debe haber correlación local superior a 0,60 en 16 puntos, dos por cuadrante y seis en las nueve regiones centrales. Exige además correlación superior a 0,76 en el punto central y mediana superior a 0,71 en el núcleo. Se usaron 12 parejas para el piloto de diseño.
* La versión con rescate permite recuperar un punto que perdió el flujo solo cuando hay suficiente verde utilizable y la correlación de textura en la posición prevista supera 0,82. Mide el color actual en esa zona. En ambas versiones se combinan las medianas de los cuatro cuadrantes y el núcleo, con solapamiento entre ellos. El núcleo aporta un control adicional de visibilidad.
* El registro sigue dependiendo de un centro y un eje iniciales. El mapa no prueba por sí solo que el lugar de compresión se haya identificado bien.

## Fotografías distintas y límites de independencia

Se reconstruyeron las 70 fotos palmares de desarrollo de 11K Hands preparadas en Fidelidad64 y se comprobó su coincidencia píxel a píxel. Se usaron solo entradas de entrenamiento. El orden transversal de las marcas del índice al meñique y sus articulaciones permitió encontrar 48 parejas compatibles con manos opuestas. Se eligió otra foto de la misma persona con sentido contrario, dando preferencia al mismo dedo anatómico. Coincidió el dedo en 6 de las 12 parejas de diseño y en 24 de las otras 36.

La lateralidad se infiere de marcas automáticas. Una foto espejada o una mala detección pueden inducir error. Las personas ya habían aparecido en el historial del proyecto. Los resultados describen transferencia interna a imágenes distintas y movimientos nuevos. No hay validación en personas inéditas ni verificación clínica.

## Transferencia en 36 parejas

Cada condición se repite en ocho poses por persona. Se conocen las posiciones verdaderas tras el giro y la deformación. El tejido de base y el del operador proceden de fotos. El movimiento, los cambios de luz, la variación de color y las cubiertas se simulan. Las poses están correlacionadas. Se mantienen las abstenciones en los denominadores.

| Medida | Mapa 241 | Cuadrantes | Estricta 248 | Con rescate |
|---|---:|---:|---:|---:|
| Aciertos conjuntos en 864 poses limpias | 835 | 757 | 635 | 835 |
| Lecturas erróneas con piel sobre el centro, de 288 | 150 | 140 | 0 | 1 |
| Lecturas erróneas con guante sobre el centro, de 288 | 64 | 61 | 0 | 0 |
| Lecturas erróneas con media región cubierta, de 576 | 3 | 0 | 0 | 0 |
| Lecturas tras sustitución o guante completo, de 864 | 0 | 0 | 0 | 0 |
| Poses con borde contaminado, de 576 | 53 | 20 | 0 | 1 |
| Aciertos de verde con reflejo, de 288 | 7 | 3 | 0 | 0 |
| Aciertos de verde/azul con reflejo, de 288 | 112 | 91 | 38 | 53 |

Un acierto exige simultáneamente menos de 1 px de error mediano de posición y menos de 0,015 de error absoluto en el cambio de log verde frente al estímulo conocido. Las poses limpias incluyen cambios de 0, 0,04 y 0,12. El reflejo se añade sobre 0,04. Para la variante verde/azul se conserva la misma verdad de verde. Los controles de sustitución incluyen otra persona y la probable mano opuesta del mismo individuo.

La versión estricta rechazó todas las poses con borde tapado y conservó solo 635/835 de los aciertos originales, por debajo del 95 % exigido. Con rescate, una lectura sobre el centro oculto incluyó cuatro zonas contaminadas y otra sobre el borde incluyó una zona contaminada. En el ensayo con reflejo, el registro con rescate admitió 104 poses de 288. Ninguna cumplió el criterio de color con el verde directo. La continuidad geométrica no garantiza estabilidad óptica.

## Videos de desarrollo

En 18 archivos dorsales se compararon seis cuadros por archivo con sus copias giradas y desplazadas. Los archivos pueden compartir personas. La superficie dorsal no aporta una verdad palmar de recuperación. Las máscaras añadidas se sitúan respecto del centro del recorte, sin conocer la trayectoria real del tejido.

| Señal | Mapa 241 | Cuadrantes | Estricta 248 | Con rescate |
|---|---:|---:|---:|---:|
| Pares legibles, de 108 | 100 | 99 | 89 | 89 |
| Pares estables en verde | 92 | 92 | 89 | 89 |
| Pares estables en verde/azul | 100 | 99 | 89 | 89 |
| Cambio absoluto medio del verde en los 89 pares comunes | 0,00254 | 0,00254 | 0,00244 | 0,00238 |
| Lecturas con centro cubierto, de 216 | 166 | 166 | 0 | 0 |

Los dos controles nativos mejoran la estabilidad media del verde en los pares comunes y pierden lecturas. El criterio de estabilidad exige una diferencia inferior a 0,015. Para verde/azul, la diferencia absoluta media en esos mismos pares sube de 0,00188 a 0,00275 en la versión estricta y 0,00269 con rescate. Ningún resultado temporal se desprende de estos controles de registro.

## Exploración posterior separada

La prueba de cuadros vecinos se planteó tras constatar que la versión estricta perdía continuidad. El registro directo contra la referencia original se mantiene. Si falla la comprobación estricta, se permite comparar el relieve con un cuadro adyacente admitido, exigiendo todavía apoyo del flujo contra el ancla original, continuidad del núcleo y los cuatro cuadrantes. Ante un fallo se rompe el enlace. No se arrastra el color de un cuadro a otro.

En las secuencias dorsales, la regla de cuadrantes admitió 100 de 108 cuadros sin la perturbación, la estricta 90 y la comparación entre vecinos 92. Se introdujeron dos máscaras centrales y dos entradas laterales progresivas en los últimos cuatro cuadros de cada secuencia. Ninguna de las versiones estricta o con vecinos admitió esas 288 perturbaciones. Son casos dependientes y una comprobación posterior sin nueva cohorte. No se han repetido en esta rama todos los retos de la prueba sellada.

El visor privado muestra qué zonas conservan textura y permite comparar criterios cuadro a cuadro. Se omiten los primeros 0,42 segundos por posible oclusión y se toma como referencia el primer cuadro desde 0,58 segundos después de la retirada. La exploración entre vecinos recorre la secuencia en ambas direcciones desde ese ancla. Perder la coincidencia no demuestra que un operador esté tapando el dedo. Este visor no estima el tiempo de recuperación.

## Verificar el material distribuido

Desde esta carpeta ejecutar `python3 -B auditar248.py` con NumPy. Verifica el sello y reproduce las tablas a partir de matrices sin imágenes. Los ejes de scores son pareja, pose, condición, método e indicador. Los indicadores son admisión, zonas usadas, zonas contaminadas, error mediano de ubicación, diferencia frente a la señal de verde y diferencia frente a la misma señal usando verde/azul. Los valores ausentes reflejan abstención. video_accept guarda las decisiones por archivo, instante, variante y método. video_delta contiene diferencias ópticas. secuencias_records conserva las decisiones posteriores por archivo, instante, condición y método.

Para repetir las nueve pruebas unitarias y regenerar la evaluación hace falta el repositorio de investigación, OpenCV y las fuentes locales de entrenamiento palmar y video de desarrollo. Estos comandos reproducen el cálculo en una copia de trabajo desde la raíz del repositorio.

```sh
P="$PWD/build/r63/verificar/.venv/bin/python"
W="$PWD/build/ciclos246/tejido"
mkdir -p "$W"
cd Research/Ciclos246
. ./entorno.sh
cd tejido
export PYTHONPATH="$PWD:$PWD/../../Ciclos240/tejido:$PWD/../../Ciclos228/tejido:$PWD/../../Fidelidad64:$PYTHONPATH"
"$P" -B -W error pruebas248.py
for lote in piloto prueba video
do
  "$P" -B -W error medir248.py "$lote" "$W/$lote.npz"
done
"$P" -B -W error secuencias248.py "$W/secuencias.npz"
"$P" -B -W error auditar248.py --exportar "$W"
```

Para una toma compatible, `privado248.py entrada.mov salida.html` genera una revisión local con permisos privados. La salida contiene medidas de la toma y una ruta relativa al archivo local. Mantenerla fuera de los paquetes de distribución. `node comprobar248.cjs salida.html` comprueba la interacción con Playwright Core y Chrome sin conexión.
