# Capilar 508 · Movimiento y recuperación entre 7 y 8,5 segundos

[Diseño](banco508.py) · [Referencias](Auditoria508.json) · [Coincidencias por codificación](Colisiones508.json) · [Pruebas](pruebasBanco508.py)

Cada mano sintética genera una recuperación completa, otra detenida al 89 o 89,5 % y una sin blanqueamiento del objetivo. Cada desenlace produce tres películas desde los mismos cuadros RGB, una sin pérdida y dos en H.264 YUV 4:2:0 a CRF 18 y 28. Se conservan 301 muestras a 30 cuadros por segundo desde la retirada del operador hasta los 10 s. El T90 sigue siendo el primer cuadro con recuperación ponderada del 90 % en el pulpejo.

| Serie | Semillas | <7 s | 7 a <8 s | 8 a 8,5 s | >8,5 s | Archivos |
|---|---|---:|---:|---:|---:|---:|
| Desarrollo | 31053001–31053008 | 1 | 3 | 3 | 1 | 72 |
| Examen | 31054001–31054016 | 2 | 6 | 6 | 2 | 144 |
| Réplica | 31055001–31055016 | 2 | 6 | 6 | 2 | 144 |
| Extra | 31056001–31056016 | 2 | 6 | 6 | 2 | 144 |
| Evaluación sin desarrollo | | **6** | **18** | **18** | **6** | **432** |

La evaluación cuenta 48 manos independientes, 144 recuperaciones y 288 controles. En cada serie se sortearon duraciones dentro de ocho estratos. Los límites de los estratos varían entre series. Dos manos cruzan exactamente a los 8 s y una a los 8,5 s. Las nueve películas de una misma mano deben permanecer juntas al calcular la incertidumbre.

El diseño asigna doce manos a cada combinación de movimiento de cámara (`arm90` de 0 o 2) y traslación adicional (ausente o presente). Las columnas de ambos movimientos y su interacción son ortogonales a las de familia de curva, iluminación, contraste y cambio de color en el vecino. La comparación sigue siendo entre manos distintas. Los subconjuntos temporales pueden tener desequilibrios y el diseño excluye reflejos intensos.

## El movimiento adelanta algunas diferencias de imagen

Para cada pareja completa y detenida de la misma mano se comprueba hasta cuándo coinciden todos los píxeles decodificados. Se calcula además si el cambio de verde entre ambas películas conserva el signo de la referencia RGB en sus mismas coordenadas. Una ventana favorable exige cinco cuadros consecutivos con más signos concordantes que invertidos y con mayor acuerdo que al desplazar circularmente el mapa un tercio de la imagen a izquierda y derecha, en promedio.

| Movimiento de cámara | Traslación | Parejas idénticas al T90 en CRF 28 | Idénticas 0,5 s después | Ventana local favorable 0,5 s después |
|---|---|---:|---:|---:|
| 0 | Ausente | 6/12 | 3/12 | 8/12 |
| 0 | Presente | 6/12 | 3/12 | 4/12 |
| 2 | Ausente | 1/12 | 0/12 | 3/12 |
| 2 | Presente | 1/12 | 0/12 | 3/12 |
| **Total** | | **14/48** | **6/48** | **18/48** |

Con el parámetro de cámara en 2, la diferencia apareció antes en más películas. Sin embargo, a medio segundo del T90 la ventana local fue favorable en 6/24 frente a 12/24 con el parámetro en 0. Conviene exigir que el cambio ocurra en el tejido esperado antes de interpretarlo como recuperación. Conocer la pareja detenida y el instante real solo es posible en esta auditoría.

En las 18 manos con T90 de 8 a 8,5 s, CRF 28 conservó 4 parejas idénticas hasta el cruce y ninguna a medio segundo. En ese segundo momento 10/18 tuvieron una ventana favorable. Con CRF 18, las 18 parejas diferían al T90 y 13/18 tuvieron ventana favorable a medio segundo. En las 18 manos de 7 a menos de 8 s hubo 6 coincidencias al T90 y 3 a medio segundo con CRF 28.

Se comprobaron 432 archivos distintos en evaluación. Ninguna pareja produjo una diferencia antes de separarse las trayectorias programadas. Al cuadro 297 (9,9 s desde la retirada programada), las 144 parejas ya diferían. Esta auditoría describe el banco sintético y no estima el rendimiento del lector en videos reales.

## Reproducción

Desde esta carpeta con los entornos históricos y los bancos locales instalados.

```bash
source entorno.sh
CAP_RENDER=10 bash simular508.sh render
"$P" -B auditar508.py
CAP_CPU=9 CAP_COLOR=4 bash simular508.sh capture
bash simular508.sh profiles
"$P" -B -m unittest pruebasBanco508
```
