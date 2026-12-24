# Capilar 480–481 · ¿Dónde está el tejido comprimido?

En las 128 manos simuladas de evaluación, el centro aplicado quedó en promedio a **1,55 píxeles** del centro de referencia en reposo, frente a 2,53 con Capilar 462. Al seguir esa región entre 7,5 y 8,5 s después de iniciarse la retirada, la distancia bajó de **2,45 a 1,24 píxeles** en los 382 instantes RGB comparables. El intervalo de remuestreo del 95 % para la reducción media por mano va de 0,97 a 1,44 px. Esta evaluación mide posición. La precisión del tiempo de relleno y los falsos positivos se evalúan por separado.

[Abrir cuatro escenas con marcas interactivas](Trayectoria480.html) · [Resultados por grupo](Anatomia481.json)

## Cómo se siguió el dedo

**480.** Se fija el reposo a partir de los primeros 0,35 s. La cámara y el conjunto visible de dedos se alinean con el canal rojo mediante flujo óptico, descarte de correspondencias incompatibles y una transformación de rotación, escala y traslación. Hay doce observaciones alrededor del instante estimado de retirada, de −0,26 a +0,60 s. Cada una guarda si se pudo registrar. Bajo el operador, la posición es una proyección del entorno visible. La trayectoria de un tejido totalmente cubierto queda indeterminada si se mueve por separado.

**481.** La diferencia entre reposo y contacto estabilizado identifica la oclusión. La forma de su componente dominante, el borde del encuadre y el orden en que se descubren los píxeles orientan el eje de retirada. El extremo interior da un candidato geométrico. El contraste cromático inicial entre el pulpejo y su periferia corrige el centro. Se conservan por separado dirección, área de superposición aparente, blanqueo y concordancia geométrica. La imagen plana no permite reconstruir la fuerza ni la superficie física sometida a presión.

La propuesta se contrasta con el centro retrospectivo 462. La función `recentrar481.direct` exige una puntuación geométrica de al menos 0,40, blanqueo superior a 3 unidades de logaritmo cromático, distancia a la punta de hasta 20 px y superposición de al menos 65 px². La puntuación expresa concordancia espacial y carece de calibración probabilística. `realign` descarta un salto de más de 24 px, exige margen en el encuadre y comprueba el seguimiento durante toda la secuencia. Si el desplazamiento es pequeño traslada la malla local. Cuando supera 3 px vuelve a registrar todos los parches. Una corrección descartada conserva la estimación anterior, incluidos sus posibles errores.

## Resultados geométricos

La referencia es el centro material del pulpejo definido por el simulador, proyectado en una imagen de 144 × 256. Se regeneró la escena y se comprobó la huella digital del flujo de imágenes RGB original. La propiedad de cada píxel procede de una segunda reconstrucción de la geometría. El lector solo recibe el archivo de vídeo, el origen estimado y el centro de 462. Los resultados siguientes conservan las tres versiones de cada recuperación, RGB y dos compresiones. Para las tasas por vídeo, una estimación ausente cuenta como fallo.

| Banco | Manos | Vídeos con centro / total | Error medio 462 → 481, px | A ≤5 px antes → después |
|---|---:|---:|---:|---:|
| 478 histórico | 72 | 212/216 | 2,32 → 1,43 | 199 → 211 |
| 484 desarrollo | 16 | 47/48 | 2,47 → 1,64 | 45 → 46 |
| 484 examen | 32 | 96/96 | 2,52 → 1,67 | 92 → 95 |
| 484 réplica | 32 | 96/96 | 2,29 → 1,36 | 91 → 96 |
| 484 extra | 32 | 96/96 | 2,42 → 1,49 | 91 → 95 |
| 484 repetición | 32 | 96/96 | 2,89 → 1,69 | 78 → 92 |
| **484 sin desarrollo, total** | 128 | 384/384 | 2,53 → 1,55 | 352 → 378 |

El promedio usa los vídeos con estimación en ambos métodos. La fila total reúne examen, réplica, extra y repetición. Esas cuatro series también aportan controles con detención por debajo del umbral y controles sin blanqueo en el objetivo.

### Localización en movimiento a los 7,5, 8 y 8,5 segundos

Para cada mano se usó únicamente el vídeo RGB sin pérdida con recuperación programada. La referencia de cada cuadro se reconstruyó transportando el punto material a través de la deformación del tejido y del movimiento de cámara. La ventana corresponde a instantes desde la retirada, independientemente de cuándo se produzca el cruce del 90 %.

| Serie 484 | Cuadros comparables / posibles | Error medio 462 → 481, px | Percentil 95 antes → después, px |
|---|---:|---:|---:|
| Examen y réplica | 190/192 | 2,34 → 1,21 | 5,07 → 2,53 |
| Extra | 96/96 | 2,29 → 1,21 | 4,31 → 2,86 |
| Repetición | 96/96 | 2,85 → 1,34 | 7,12 → 3,22 |
| Total | 382/384 | 2,45 → 1,24 | 5,66 → 2,90 |

De 0,5 a 9,5 s se pudieron seguir 2373 de 2432 cuadros con 462 y 2366 con 481. En los 2365 comunes, el error medio pasó de 2,43 a 1,25 px. Este cálculo emparejado evita atribuir una mejora al descarte de cuadros difíciles.

### Cuándo la huella se confundió de dedo

En los 384 controles nulos de las cuatro series de evaluación, la propuesta inicial apuntó a otro dedo en 24 vídeos. De ellos, 20 superaron incluso la comprobación inicial de contacto. El control de distancia con el centro previo impidió adoptar esos 20 desplazamientos. En total, 2 controles nulos recibieron un desplazamiento de centro. Ningún resultado de localización autoriza por sí solo un tiempo de relleno.

Al incluir desarrollo e históricos, el punto aplicado conservó 7 errores de dedo del método anterior. Todos ocurrieron en controles nulos. Dos proceden de 478, tres del desarrollo de 484 y dos de la repetición de 484. Estos últimos corresponden a las manos 31040013 con CRF 18 y 31040018 con CRF 28. El recuento de cambios nuevos al vecino fue 0 entre las propuestas que se aplicaron. Conservar una referencia previa equivocada sigue siendo un problema pendiente.

## Qué demostró cada parte

* En examen y réplica, la punta geométrica quedó a ≤20 px del punto comprimido en 106 de 192 recuperaciones con 474 y en 175 de 192 con 480–481. El nuevo método entregó 183 propuestas y acertó el sentido horizontal de retirada en 162. El error mediano de la superficie aparente fue el 2,36 % del disco evaluado. Se compara área proyectada sobre el dedo correcto en el mismo disco, sin convertirla a presión.
* En esas 192 recuperaciones, la comprobación de contacto se cumplió 175 veces y el registro aplicó 159 correcciones. La ganancia media por mano fue de 0,89 px con intervalo de remuestreo del 95 % entre 0,60 y 1,19 px. Una ventana de 12 px alrededor del centro captó el 53,22 % de la masa óptica simulada, frente al 52,21 % inicial. Un centro mejor deja todavía parte de la señal fuera del disco.
* En examen y réplica, la distancia bajó de 2,49 a 1,70 px con guante, de 2,42 a 1,45 px con movimiento añadido y de 2,60 a 1,58 px en presencia de señal en otro dedo. Los subgrupos se superponen. El RGB sin pérdida pasó de 2,33 a 1,23 px y la compresión más intensa de 2,54 a 1,96 px.
* En el incidente histórico 31028052 del banco 472, el centro anterior estaba a 46,94 px del objetivo en el control nulo RGB. La discrepancia entre la huella y ese centro impidió proponer un cambio en las tres codificaciones del control. En las seis versiones con blanqueo, la propuesta quedó a menos de 3 px del objetivo. El caso ya era conocido y se conserva como prueba de regresión.

## Límites y reproducibilidad

El punto material de referencia es una definición del simulador. El contraste visible, la profundidad de la perfusión y la fuerza aplicada podrían relacionarse de otro modo en piel real. La reconstrucción es retrospectiva. La estimación de 462 y la comprobación de estabilidad de 481 utilizan imágenes posteriores al instante que se está auditando. Hará falta otro ensayo para atribuir rendimiento a una lectura en vivo.

El desarrollo geométrico utilizó material histórico 478 y el incidente 472. Los lectores se congelaron antes de probar 484. Los intervalos proceden de 3.000 remuestreos de manos con semilla 481. Primero se promedian las diferencias emparejadas de cada mano. Así las versiones comprimidas de la misma escena permanecen juntas. Los intervalos describen incertidumbre entre simulaciones bajo este diseño. No se usaron predicciones temporales para seleccionar los casos ni para ajustar el lector. El visor se seleccionó por distancia, después de la evaluación.

Tras generar los bancos y las cachés de superficie correspondientes, ejecutar en `Research/Ciclos480` con las aserciones habilitadas.

```sh
source ./entorno.sh
"$P" -B lote480.py 478 examen replica extra
"$P" -B lote480.py 484 desarrollo examen replica extra repeticion
for geometry in 0 1; do
    CAP_GEOMETRIA=$geometry bash verdad480.sh 478 examen replica extra
    CAP_GEOMETRIA=$geometry bash verdad480.sh 484 desarrollo examen replica extra repeticion
done
"$P" -B pruebas480.py
"$P" -B auditar480.py
"$P" -B visor480.py
```

La geometría de control procede de 216 manos, 72 de 478 y 144 de 484. El error máximo de inversión del campo de deformación del simulador fue menor de 0,006 px nativos. En una mano histórica sin origen capturado se conservó la geometría de reposo y se excluyó la trayectoria del recuento emparejado. Los cachés locales no se publican. El control 472 se omite automáticamente cuando falta su banco.

Huellas SHA-256 de los archivos congelados antes de procesar las imágenes de 484.

```text
08711f953563ec1f934d62b0c3d725e4721d54ca1a67dc4e97c5e626c105fd4b  trayectoria480.py
eeddcceec3af18670c6e03b55efc4c109742f7a1eb64bb52857379670dbe9932  huella481.py
800ae613ec0a9bd03f4812dfb804c1eb9507619a1e518755ffbd8cef2b829023  lote480.py
```
