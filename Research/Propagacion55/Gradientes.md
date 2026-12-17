# ¿Sigue la señal al tejido o al reflejo?

**Al invertir solo el reflejo, el sentido detectado cambió con la luz en 34 de las 36 manos comparables que tenían una onda programada.** La recuperación y su T90 seguían siendo los mismos. La secuencia entre vecinos es sensible al movimiento de la luz. Su dirección no identifica por sí sola dónde comienza o termina el relleno. El visor incluye dos tomas sincronizadas de este experimento y permite mover el tiempo en ambas.

## Una onda frente a una recuperación simultánea

Se programó un cambio simultáneo o distribuido en trece franjas con demoras totales de 0,30, 0,75 o 1,50 s. El déficit medio ponderado de la huella y su cruce del 90 % son iguales en cada pareja. La cámara, el ruido y la luz se repiten. La transformación óptica y la compresión pueden cambiar los valores RGB medios observados. Se comparan la magnitud de la secuencia retardada entre vecinos de 54 y la inclinación de un plano ajustado a las demoras de 25 zonas. Ninguno recibe la dirección verdadera al calcular los vectores.

Se pudieron construir mapas de 487 de las 864 tomas. De 288 parejas positivas, solo hubo mapas disponibles para ambos miembros de 159 parejas, procedentes de 90 manos. Exigir seguimiento durante todo el corte selecciona los casos más estables. Los mapas son una prueba posterior separada de la emisión de una cifra.

| ¿En cuál de las dos tomas es mayor la señal? | Secuencia entre vecinos | Plano de demoras |
|---|---:|---:|
| Onda frente a simultánea, sin reflejo | 56/86 (65,1 %) | 52/86 (60,5 %) |
| Onda frente a simultánea, con reflejo | 37/73 (50,7 %) | 28/73 (38,4 %) |
| Total | 93/159 (58,5 %) | 80/159 (50,3 %) |

El intervalo del 95 % para la secuencia entre vecinos fue de 54,7–74,4 % sin reflejo y 39,7–63,0 % con reflejo. Al separar por demora programada acertó 34/59, 27/51 y 32/49. No hay una tendencia clara en las tres demoras. Al comparar la causa de abstención «huella inestable» en los 288 pares hubo 16 casos en que solo falló la onda y 11 en que solo falló la uniforme. Es evidencia insuficiente para permitir una cifra tras perder estabilidad.

## Cuando no hubo cruce

En 71 pares comparables con la misma luz móvil y con recuperación frente a ausencia de cambio del tejido, la excursión global de color fue mayor en la recuperación en 68. La secuencia de vecinos lo hizo en solo 14. Frente a una onda detenida antes del 90 %, la excursión acertó 58/71 y la secuencia 35/71. La excursión depende de la intensidad del cambio programado y no basta para autorizar el cruce. Estas cifras son ordenaciones entre dos tomas conocidas, no probabilidades de éxito al interpretar una sola.

## Invertir solo la luz

El [protocolo adicional](Direccion.md) fijó otras 64 manos, ocho tomas por mano y la variación de intensidad de una fuente. En una misma mano se invirtió la trayectoria de la fuente sin invertir la progresión tisular. En las otras condiciones la fuente recorrió el eje perpendicular o se mantuvo en un punto. Hubo 327 mapas en 512 videos.

| Cambio en el sentido detectado al invertir el reflejo | Recuperación simultánea | Onda programada |
|---|---:|---:|
| Pares completos | 38/64 | 36/64 |
| La secuencia cambió con la luz | 37/38 | 34/36 |
| La secuencia cambió en sentido contrario | 0/38 | 0/36 |
| El plano cambió con la luz | 34/38 | 30/36 |

La diferencia media de la proyección de la secuencia en el eje de prueba al invertir la luz fue de 0,297 unidades del indicador en la simultánea (intervalo 0,254–0,336) y 0,292 con onda (0,252–0,329). La orientación programada solo interviene al evaluar la proyección. La diferencia persiste sin una onda tisular. En pares onda frente a simultánea cuya excursión observada de color difería menos del 5 %, la secuencia ordenó correctamente 16 de 33. La muestra es pequeña y los pares de una misma mano pueden estar correlacionados.

**Efecto en el T90 comunicado.** Se volvió a ejecutar el lector completo en los 512 videos. Entre 128 pares de luz paralela frente a opuesta, 96 quedaron sin cifra en ambas tomas, diez solo dieron una y 22 dieron ambas. En estos últimos, la mediana de la diferencia absoluta entre las dos cifras fue de 0,623 s en 54 y 0,622 s en 55. En ambos lectores, 12 de 22 cambiaron al menos medio segundo. Estas diferencias miden sensibilidad a la iluminación sobre casos seleccionados, no el error contra el T90. El problema de la iluminación persiste.

## Decisión de investigación

Conservar el mapa como ayuda para estudiar casos y como componente secundario del modelo sellado. La mejora atribuible a su geometría no quedó demostrada. Un cambio local puede deberse al color del tejido, al brillo que atraviesa la imagen o a errores de seguimiento. El siguiente objetivo sería medir si una zona sigue recuperada después de pasar el reflejo y comprobarlo contra dos zonas de referencia independientes. Si cada referencia sugiere un final incompatible, conviene estudiar una abstención específica por iluminación sin cambiar el corte del 90 %.

Resultados completos en [Gradientes.json](datos/Gradientes.json), [Direccion.json](datos/Direccion.json) e [Inversion.json](datos/Inversion.json). Sin validación clínica.
