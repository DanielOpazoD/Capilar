# ¿Se puede recuperar un punto sin perder el cambio de color?

[Protocolo de seguimiento](Protocolo.md) · [Control de oclusión](Desafio.md) · [Resultados de perturbación](Respuesta.json) · [Seguimiento sintético](Control.json)

El primer método registra cada imagen contra la inicial. En esta variante, cuando falla ese registro, se intenta conectar con el último cuadro aceptado, a un máximo de 100 ms. Los puntos deben superar la misma prueba de ida y vuelta. Si la cadena se corta, solo se puede volver a la referencia original. La ventana de 250 ms necesita todos sus cuadros. Varios enlaces cortos sucesivos pueden acumular deriva.

## Qué se observó

En 18 videos dorsales se obtuvieron 954 ventanas de 954, una más que con la referencia inicial. Al añadir desplazamiento conocido, el error medio del cambio centro–anillo fue de 0,14302 con las zonas fijas y 0,00189 al volver a estimar el movimiento. El 90 % de los errores de desplazamiento quedó dentro de un píxel. Una pequeña modulación central artificial de verde tuvo ganancia 1,005 y error absoluto medio 0,00241 en unidades logarítmicas. El ancla para esa modulación se estimó sobre la toma original. Esta prueba no demuestra que el centro real se identificara correctamente ni que se preserve una respuesta fisiológica.

## Prueba tras ocultar la referencia

Se realizaron 96 secuencias con 24 texturas sintéticas. Los resultados cuentan cuadros correlacionados de un mismo video. Se consideró que una localización era incorrecta si se alejaba más del 5 % del diámetro respecto a la posición programada.

| Escenario | Cuadros visibles | Ubicados con el inicio | Ubicados con enlaces | Posiciones incorrectas con enlaces |
|---|---:|---:|---:|---:|
| Sin interrupciones | 5.808 | 3.623 | 5.808 | 0 |
| Con interrupción de medio segundo | 5.520 | 3.363 | 4.850 | 0 |

Los dos métodos rechazaron los 288 cuadros ocultos. En las secuencias con interrupción, el segundo perdió 670 cuadros visibles y recuperó la posición final en 38 de 48 secuencias. Un enlace no resuelve todos los problemas de reaparición. Sin interrupción, el percentil 90 del error de posición entre cuadros aceptados fue de 0,37 % del diámetro con registro directo y 1,04 % con enlaces. Los conjuntos de cuadros disponibles difieren.

Este anexo se desarrolló después del cierre. No cambia las admisiones del lector 262. No usa las ventanas de la toma personal como evidencia de generalización. No se distribuyen perfiles ni imágenes personales.

## Repetición

Con NumPy, ejecutar `python3 continuidad/revisar.py` para verificar las trazas públicas y los conteos del control. Para volver a generar las secuencias de textura se requiere OpenCV y se usa `python3 continuidad/control.py` en una copia de trabajo. Para la prueba de video se requiere el repositorio completo y su catálogo de desarrollo. Desde la carpeta de la ronda, cargar `entorno.sh`, agregar `../Ciclos240/tejido`, `../Ciclos228/tejido`, `../Ciclos228` y `../Ciclos156` al PYTHONPATH y ejecutar `python3 continuidad/puente.py --publico continuidad/Trayectorias.npz`. El modo `--local` acepta una toma individual con la geometría compatible y solo imprime resúmenes.
