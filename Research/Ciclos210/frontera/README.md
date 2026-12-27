# Capilar 210 · Cuánta señal de la recuperación conserva el video

Se utiliza una misma secuencia de color para comparar la compresión de la cámara. Cada toma se dibuja una sola vez. FFmpeg recibe sus cuadros RGB24 por una única entrada y genera las tres salidas H.264 en paralelo. Las tres comparten reloj, ruido, movimiento, textura, iluminación y escena. La única opción que cambia entre los codificadores es el factor de calidad constante (CRF). Una cuarta salida calcula la suma SHA-256 del flujo RGB original por copia de paquetes, antes de comprimir.

| Serie | CRF | Uso |
|---|---:|---|
| frontera | Nativo del simulador | Repetir el diseño de la serie 204 con manos nuevas |
| fina | 17 | Menos pérdida al codificar |
| fuerte | 35 | Mayor pérdida al codificar |

La comparación directa de compresión se hace entre fina y fuerte, mano por mano. En las escenas cuyo CRF nativo es 17, la toma nativa y la fina deben ser idénticas byte por byte. Se verifica esta igualdad al generar los manifiestos y al auditar los MP4.

Las tomas suman 4.134,8 s por serie. El tamaño de archivo agregado fue de 144,477 MB en la nativa, 366,395 MB en la fina y 4,372 MB en la fuerte. Dividiendo el tamaño en bits por la duración se obtienen 279,53, 708,9 y 8,46 kb/s respectivamente, incluido el contenedor. La compresión fuerte es una prueba extrema en escenas pequeñas, de baja variación.

## Población y reloj de referencia

Se usaron 64 manos sintéticas con semillas 11600001–11600064, cuatro tomas por mano y tres codificaciones por toma. Las 768 películas representan 256 trayectorias, agrupadas en 64 manos con semillas independientes. Se conservan las dos cámaras, los contrastes de 1 y 3,25 a exposición fija y las cuatro condiciones del [banco 204](../../Ciclos204/frontera/README.md). Son imagen sin perturbación añadida, foco móvil, movimiento de cámara y ambos. Hay una mano por cuartil de duración en cada combinación, con tiempos entre 1 y 8 s. Todas las películas terminan diez segundos después de iniciada la retirada, a 30 cuadros por segundo.

La posición 0 contiene la recuperación libre. Su T90 se fija en el instante en que el déficit medio de las 13 zonas, ponderado por la masa del tejido, alcanza 0,10. En las posiciones 1, 2 y 3 la recuperación se congela al 85 %, 88,5 % y 89,8 %. Los tres controles tienen T90 nulo. El campo `ceiling` expresa el déficit residual. La posición 0 usa el cero para desactivar la detención.

## Procedimiento de auditoría

[Generador](frontera210.py) · [Comprobación de campo y píxeles](auditar210.py) · [Verificador independiente del lector](verificar210.py)

La auditoría reconstruye la evolución de las 13 zonas en cada toma. Exige el mismo campo hasta la separación física, la detención exacta de cada control con tolerancia de 10⁻⁸ y el cruce de la curva libre en el instante continuo predeterminado. Verifica los tres manifiestos, las sumas de los archivos y la identidad de los datos de cada toma salvo CRF y suma del MP4. Recorre todos los cuadros decodificados de las 768 películas y coteja los seis pares de cada mano en cada codificación. Ningún píxel de una pareja debe cambiar antes de divergir el campo latente del tejido.

La observabilidad se evalúa usando exclusivamente cuadros disponibles hasta el tiempo exacto T90 más cada margen de espera. Cuando el historial de todos los píxeles de una recuperación hasta ese momento es idéntico al de algún control, un lector determinista limitado a esos píxeles debe dar la misma respuesta en ambos. Un cambio aislado de un píxel puede deberse a la codificación y no garantiza que la recuperación pueda medirse de forma fiable. Los porcentajes de registro describen la etapa de extracción. El rendimiento del modelo debe medirse por separado.

[Detalle de las 64 escenas](Escenas.json) · [Resumen de integridad](Integridad.json)

## ¿En qué momento se ve alguna diferencia?

Cada celda cuenta las manos cuyo historial de píxeles hasta el instante indicado coincide con el de al menos un control de la misma mano. El denominador es siempre 64 y se incluyen las tomas que el rastreador pueda rechazar. Los plazos se calculan con el T90 programado solo para esta auditoría.

| Espera desde el T90 | Nativa | Fina | Fuerte |
|---|---:|---:|---:|
| 0 s | 38 | 22 | 60 |
| 0,125 s | 9 | 0 | 31 |
| 0,25 s | 4 | 0 | 20 |
| 0,5 s | 3 | 0 | 11 |
| 1 s | 2 | 0 | 8 |
| 2 s | 0 | 0 | 6 |
| Al terminar el video | 0 | 0 | 4 |

En el instante del cruce, 22 manos tenían un control idéntico tanto en fina como en fuerte. Otras 38 solo permanecían indistinguibles bajo la compresión fuerte. Las cuatro restantes ya se diferenciaban de sus tres controles en ambas codificaciones. Con 125 ms adicionales, la codificación fina conservaba alguna diferencia en todas las manos. En la fuerte había todavía 31 manos indistinguibles de al menos un control. Incluso unos segundos después, la codificación puede ocultar un cruce real del simulador.

Los 256 flujos RGB tuvieron sumas distintas. Se analizaron 1.152 pares, sin cambios de píxel anteriores a la separación física de su trayectoria. El error máximo del déficit al T90 programado fue inferior a 5,6 × 10⁻¹⁴. La demora entre el instante continuo y el primer cuadro que alcanzó el umbral fue de hasta 33,29 ms.

En 14 manos el CRF nativo fue 17. Sus 56 MP4 coinciden con los de la serie fina. En la serie fuerte hay 243 sumas SHA-256 distintas para las 256 tomas. La recuperación y el control del 89,8 % producen archivos idénticos en tres manos. En dos de ellas también coinciden los controles del 85 % y el 88,5 %. En otra mano, 11600005, dos MP4 con distinta suma producen exactamente los mismos píxeles decodificados. Las cuatro escenas carecían de perturbaciones añadidas. Se mantienen todas las trayectorias y se contabilizan por mano. Separar los archivos por su suma SHA-256 o por metadatos podría atribuir al lector información ajena al video visible.

## Disponibilidad para el lector

| Serie | Perfiles utilizables | Rechazo por geometría | Sin seguimiento | Manos completas |
|---|---:|---:|---:|---:|
| [Nativa](Registro-frontera.json) | 248/256 | 8 | 0 | 62 |
| [Fina](Registro-fina.json) | 252/256 | 4 | 0 | 63 |
| [Fuerte](Registro-fuerte.json) | 228/256 | 8 | 20 | 57 |

Las pérdidas afectan en todos los casos a las cuatro tomas de la mano. Hay 57 manos completas comunes a las tres series. Para comparar lectores conviene conservar el denominador de 64 e informar también las diferencias en esas 57 manos.

Las cuatro recuperaciones indistinguibles hasta el final de la serie fuerte sí pasaron el registro en las tres codificaciones. Si se exige ese registro y el lector determinista usa exclusivamente los píxeles decodificados, en fuerte quedan como máximo 53 de 64 cruces distinguibles con cero falsos positivos. Esta cota combina siete pérdidas de seguimiento o geometría y cuatro igualdades de píxeles. No indica cuántos T90 acertará el lector.

## Reproducción

Desde `Research/Ciclos210/frontera`, en una copia de Capilar con los pesos y recursos del simulador local y FFmpeg disponibles.

```sh
. ./entorno.sh
WORKERS=4 "$P" -B frontera210.py
"$P" -B auditar210.py pixeles
for grupo in frontera fina fuerte
do
    "$P" -B auditar210.py "$grupo"
done
python3 -B verificar210.py
```

La última orden solo necesita Python estándar y los archivos de resultados publicados. Cada grupo tiene `Manifiesto.json`, `reto/clips/*.mp4` y `registro/*.npz` en `build/ciclos210/<grupo>`. El manifiesto comparte `key`, `seed`, `slot` y `rgbSHA` entre variantes. La clave `sha` corresponde al MP4 de cada variante. Para emparejar codificaciones se utiliza `key`. Para emparejar controles y recuperación se agrupa por `seed` y se ordena por `slot`. La extracción aplica `preparar_extra.process` del ciclo 192. Para las 56 copias finas que coinciden en clave, metadatos, SHA y contenido completo con el video nativo, se reutiliza el perfil correspondiente mediante [compartir210.py](compartir210.py). La rutina de extracción vuelve a verificar el SHA al encontrar un perfil ya calculado. La auditoría de los perfiles comprueba el vínculo de cada registro con el archivo, dimensiones, valores finitos y motivo de rechazo, sin leer decisiones.

La ejecución puede aprovechar trabajadores adicionales de CPU tras publicarse los manifiestos. Se utilizaron cuatro trabajadores principales y dos particiones opcionales de [apoyo210.py](apoyo210.py) con las opciones `0 --workers 2` y `1 --workers 3` que recorren fuerte y luego fina desde el final. Una vez listo cada perfil se coloca en su destino sin sobrescribir un archivo existente. Con cuatro trabajadores principales también se puede completar todo el banco sin lanzar los procesos de apoyo.

Este ensayo mide la pérdida de información dentro de un simulador y de una configuración de H.264. El CRF no representa por sí mismo una cámara o teléfono específico. Las detenciones rígidas facilitan aislar la frontera física. La generalización a grabaciones reales requiere evaluación independiente.
