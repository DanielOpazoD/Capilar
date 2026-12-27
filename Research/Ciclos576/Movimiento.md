# Capilar 580 · ¿Qué aporta el giro si la cámara se mueve igual en ambos casos?

Una cámara puede girar justo al retirar el dedo tanto si hay recuperación como si solo varía la iluminación. En esta prueba cada familia tiene una única trayectoria angular, con el mismo ruido, los mismos dos ejes y la misma disponibilidad del sensor en sus ocho tomas. El modelo necesita relacionar el movimiento con la imagen para distinguir las causas. El tamaño del giro por sí solo carece de poder discriminante dentro de la familia.

Se diseñó el [generador](movimiento580.py) sin consultar predicciones. Solo comparte la geometría de muestreo y el [cálculo de observables](observacion576.py) con el banco principal. Los valores elegidos definen una prueba de estrés sintética. No proceden de una calibración de cámara ni permiten inferir rendimiento clínico.

## Qué cambia respecto del [banco 576](banco576.py)

En 576 el par llegada y giro tiene el mismo color y textura, con un giro adicional en el segundo caso. Aquí se genera primero el movimiento y se recalcula la luz en las 13 zonas centrales y los ocho testigos periféricos. La componente local depende de ambos ejes, su interacción y una curvatura que cambia con la posición. El giro axial simulado tiene una escala de 0,44 a 1,16 grados. La orientación registrada se expresa en los ejes del dispositivo, con rotación aleatoria y ruido.

| Variante | Qué comparten la llegada y el giro sin recuperación | Qué se intenta averiguar |
|---|---|---|
| `misma_respuesta` | Trayectoria y ley óptica, incluida la ganancia | Si se reconoce la contribución adicional del tejido. En este grupo la amplitud puede ayudar. |
| `amplitud_equiparada` | Trayectoria y amplitud central ideal en el instante de soltar | Si el lector aprovecha la relación previa entre ángulo y color. El control tiene mayor ganancia angular durante toda la toma. |

En la segunda variante, para un giro axial unitario y sin desviación lateral, la ganancia extra del control equivale al déficit inicial del tejido. Con vibración y ruido la igualdad es aproximada. Si el giro sigue exactamente el curso del relleno, la forma temporal por sí sola aporta poca información y cobran importancia el reposo previo y los cambios en la distribución espacial. La ganancia varía entre las dos tomas de esta variante, de modo que las diferencias entre ambas variantes no aíslan un único efecto.

## Diseño cerrado antes de evaluar

Las semillas 5 802 000 a 5 802 239 forman 240 familias y 1.920 series. Se cruzan dos variantes, tres movimientos, cinco condiciones de observación y ocho tramos de T90. Hay una familia por combinación. Todos los casos implican movimiento al soltar y tienen `reposo=false`.

- Cada trayectoria, `sincrona`, `independiente` o `rebote`, aporta 80 familias. El giro sigue la curva de recuperación, tiene un tiempo propio o cambia de sentido al amortiguarse.
- Cada condición aporta 48 familias. En `completa` se observan ambos ejes. En `un_eje` el giro axial previo se reduce al 2,5 % y en `poco_giro_previo` ambos ejes se reducen al 3,5 % durante el reposo. En `sin_pose` faltan ambos ejes durante toda la toma. En `sin_textura` se retira la textura después de generar todas las perturbaciones.
- Los límites de los tramos son 1, 3, 5, 6, 6,5, 7, 7,5, 7,8 y 7,99 s. Cada tramo contiene 30 llegadas. La distribución da más peso a tiempos cercanos a 8 s.

El déficit de color del tejido combina dos decaimientos. Sus parámetros garantizan que el promedio espacial sin iluminación ni ruido alcanza el 10 % residual en el T90 asignado. Los cambios espaciales mantienen ese promedio y cada zona progresa de forma monótona. El tiempo cero está dado. Esta prueba no evalúa la detección de la retirada, el seguimiento anatómico ni la oclusión por otros dedos.

## Cómo interpretar los errores

Cada familia incluye una llegada antes de 8 s, seis controles sin cruce y una llegada posterior. Los seis controles son una recuperación que se aplana antes del 90 %, sombra, luz aditiva, iluminación extendida a los testigos, giro y recuperación parcial combinada con luz. El caso `pendiente` cruza entre 8,01 y 9,99 s. Informar un T90 dentro de 8 s en ese caso es anticipar la llegada. Conviene informarlo separado de los 1.440 controles sin cruce. Solo `llega` tiene `verdad` numérica.

**Hay un límite exacto de identificabilidad.** El generador comprueba que en las 48 familias sin textura la llegada, la luz aditiva y la recuperación mixta producen 60 canales idénticos en todos los instantes. Un lector determinista que solo ve esos canales emite la misma decisión para los tres. Exigir cero falsos positivos en este banco limita la cobertura puntual a un máximo teórico de 192 de 240 llegadas, el 80 %. Esta cifra es una propiedad de la construcción. No constituye una estimación para usuarios de iPhone.

Para distinguir seguridad de abstención, conviene contar en cuántas familias se recupera una llegada a menos de 0,5 s del T90 y se rechaza su giro emparejado. La unidad independiente es la familia. Las ocho filas comparten ruido, las dos ventanas se solapan y cada cruce de condiciones tiene solo una réplica. Si se usa este estudio para ajustar un modelo, hará falta un banco nuevo para contrastarlo.

## Reproducción

Desde la raíz de Capilar, con NumPy disponible, ejecutar `python3 -B Research/Ciclos576/movimiento580.py`. El script comprueba la identidad de la pose entre casos, el cruce, la monotonía y los controles indistinguibles. Escribe en `build/ciclos576/` las señales `movimiento_x.npz` con ventanas de 81 y 101 instantes a 10 Hz y por separado las referencias `movimiento_y.json`. Los campos adicionales `variante`, `trayectoria` y `sensor` se reservan para el análisis posterior.
