# Capilar 653–659 · El color del pulpejo bajo luz constante

[Explorar las 13 zonas](Luz659.html) · [Comparar lectores y familias](Capilar659.html) · [Totales](Totales659.csv) · [Resultados por cámara](Balance659.csv)

**657P pasa a ser el lector de investigación de Directa 570 para el iPhone sin accesorios.** Fue el único candidato que superó las dos etapas. 588B se mantiene para equipos con dos luces moduladas. La aplicación instalada en el teléfono permanece igual. Todos los resultados proceden de simulaciones. Falta evaluar la transferencia a grabaciones humanas independientes.

## Cuánto mejora la lectura

Se compararon las mismas 8.192 familias nuevas, con tres exposiciones correlacionadas de cada una. El grupo general incluye 3.072 familias. Cada una aporta una llegada al 90 % en los primeros 8 s, seis controles y un caso pendiente a los 8 s. Los datos abarcan 196.608 secuencias. Una exposición representa una oportunidad de lectura. La cobertura divide las cifras emitidas en llegadas por todas las llegadas. Cada acierto tiene un error absoluto inferior a 0,5 s.

| Indicador | General 648S | General 657P | Total 648S | Total 657P |
|---|---:|---:|---:|---:|
| Exposiciones con llegada | 9.216 | 9.216 | 24.576 | 24.576 |
| Lecturas | 4.187 | 4.204 | 7.597 | 7.635 |
| Cobertura | 45,43 % | 45,62 % | 30,91 % | 31,07 % |
| Aciertos | 4.115 | 4.131 | 7.483 | 7.520 |
| Aciertos entre las llegadas fechadas | 98,28 % | 98,26 % | 98,50 % | 98,49 % |
| Error absoluto medio en lecturas comunes | 0,10563 s | 0,10503 s | 0,10031 s | 0,09983 s |
| Falsos positivos | 716 / 55.296 | 716 / 55.296 | 944 / 147.456 | 944 / 147.456 |
| Anticipaciones | 57 / 9.216 | 57 / 9.216 | 117 / 24.576 | 117 / 24.576 |

Las 17 nuevas mediciones generales acertaron. Entre las anteriores se corrigieron cuatro errores y cinco aciertos pasaron a error, de ahí la ganancia neta de 16 aciertos. No se retiró ninguna cifra. El error medio común mejoró en aproximadamente seis diezmilésimas de segundo. La diferencia tiene poca magnitud. La cobertura general entre 6 y 8 s pasó del 39,24 % al 39,34 %. Entre 7,5 y 8 s se mantuvo en el 27,82 % y se añadió un acierto. En todas las fuentes, 37 de 38 lecturas nuevas quedaron dentro del margen. En la otra se informaron 6,99 s para un T90 de 7,57 s.

Las [familias de selección](Familias658.csv) y [confirmación](Familias659.csv) permiten separar una exposición nueva de una familia nueva. De las 1.118 familias generales sin cifra en ninguna de las tres exposiciones anteriores, cuatro obtuvieron al menos un acierto. La mayoría de las nuevas lecturas mejoraron otras exposiciones de familias que ya tenían alguna lectura. La cobertura por exposición sigue siendo menor con luz cambiante, un 18,39 % frente a un 57,06 % en cámara base y un 61,39 % con ajuste de tono.

**La identidad de las falsas alarmas se mantuvo.** De las 716 generales, 578 fueron recuperaciones parciales compensadas por iluminación local, 116 sombras y 22 giros. En la simulación parcial el tejido queda por debajo del 90 %. Una coincidencia de tiempos con la llegada de otra escena no demuestra que el tejido hubiera llegado. El modelo informa un tiempo o se abstiene. Las abstenciones tampoco prueban una prolongación.

## Qué cambió en la reconstrucción

- **653–654.** La red recibe un único registro con 13 zonas del pulpejo y ocho testigos. Estima el cambio relativo de rojo/verde, azul/verde y verde respecto del reposo, manteniendo fija la iluminación del tejido. La salida es una estimación en unidades de 22 × Δlog y carece de color RGB absoluto. Se usaron dos pares de redes de arquitectura idéntica. En cada par se mantuvieron las familias y la inicialización. Una red aprendió el promedio, la otra también los detalles regionales, la consistencia entre iluminaciones y el error sobre el eje inicial del tejido.
- **655–656.** Se compara la dirección de la señal al descubrir el pulpejo con la que conserva al final. Se estiman fondos planos y curvos, el contraste entre núcleo y borde, la variación perpendicular y el ruido de reposo. [Descripción de las proyecciones](Fisica655.md). Se ajustaron tres conjuntos de árboles y un comparador lineal con 24.837 exposiciones utilizables, 8.752 llegadas y 11.901 contrastes emparejados. La lectura funciona con un único registro.
- **657P.** Corrige hasta 0,16 s una cifra anterior cuando la señal residual estimada es baja. Para aceptar una toma antes sin cifra exige coincidencia de varios relojes, evidencia contra una recuperación parcial y un cambio perpendicular pequeño respecto al ruido basal. Se mantiene el tiempo desde el comienzo de la retirada hasta el T90. La ventana posterior de 10 s permite comprobar cruces de hasta 8 s. Se requiere que el sitio y la retirada estén identificados. El análisis es retrospectivo.

La [auditoría de color](Color659.csv) cubre todo el grupo general, incluidas las abstenciones. Además del contraste con la señal observada y las redes de control, se hizo una [comparación secundaria con la reconstrucción anterior 609](Historico659.csv) después de la selección. El error por zona promedia las diferencias absolutas en los tres canales y en los 101 instantes. Los controles con supervisión exclusiva del promedio carecen de un objetivo individual por zona. Para estos controles la comparación útil es la del promedio.

| Escenario | Error por zona 609 | Error por zona 654 | Cambio |
|---|---:|---:|---:|
| Llegada real simulada | 0,04527 | 0,03741 | −17,4 % |
| Llegada con deriva de luz | 0,06470 | 0,04017 | −37,9 % |
| Llegada en cámara base | 0,03290 | 0,03572 | +8,6 % |
| Recuperación parcial enmascarada | 0,04768 | 0,05751 | +20,6 % |
| Solo sombra | 0,04459 | 0,08132 | +82,4 % |
| Las ocho variantes juntas | 0,02703 | 0,04887 | +80,8 % |

En llegadas, el error del color medio fue 0,03130 con supervisión del promedio y 0,02860 con la regional. Bajo sombra fue 0,06469 y 0,07123. El error del detalle espacial de las llegadas aumentó frente a 609, de 0,01425 a 0,02212. La ventaja se concentra en el color medio con iluminación cambiante. Se conserva 609 como reconstrucción habitual. La red 654 aporta una segunda estimación y señales para el reloj. Una próxima prueba útil es conservar la geometría cromática de 609 y estimar si conviene corregir su promedio con 654, incluyendo controles de sombra y reflejo en el entrenamiento. Tendrá que evaluarse con familias nuevas.

## Cómo se tomó la decisión

Se [fijó el protocolo](Plan653.md) antes de las pruebas. La [selección](Decision658.json) dejó 657C en primer lugar y 657P en segundo. En [confirmación](Decision659.json) 657C añadió cuatro falsos positivos de tres familias con recuperaciones parciales. [657P fue el único en superar ambos exámenes](Adopcion659.json). Se conservaron las reglas y el orden de la primera etapa. El cambio del balance general U2 fue de +0,195 puntos en selección y +0,130 en confirmación. Los intervalos descriptivos del 95 % mediante remuestreo por familia fueron [−0,022, +0,456] y [−0,109, +0,369]. Ambos incluyen cero. La ganancia observada puede no repetirse en familias nuevas.

El [extractor Swift](MetricasSwift658.json) procesó 1.176 variantes de imágenes simuladas. Hubo 35 rechazos de entrada. Los aciertos pasaron de 153 a 154 sobre 288 llegadas y persistieron 24 falsos positivos en 792 controles. No hubo anticipaciones.

Se releyeron individualmente en CPU todas las tomas que recibieron alguna cifra en los lotes comparados y una muestra de abstenciones. Fueron [6.961 en selección](Comprobacion658.json) y [6.692 en confirmación](Comprobacion659.json). Se mantuvieron el orden y los vetos. En una llegada ambos lectores pasaron de dar una cifra a abstenerse. En otra, solo 648S cambió de categoría de acierto al variar menos de un milisegundo cerca del límite de error. [Diferencias exactas](Transiciones659.json). No se verificaron individualmente todas las abstenciones.

Cuatro NVIDIA L4 de Google Cloud realizaron 15.000 pasos cada una con 16.384 familias distintas y 7.680.000 presentaciones repetidas. Solo se transfirieron programas y datos de simulación. El coste de cómputo de esta ronda se estima en US$0,62 con espera, pendiente de facturación definitiva. [Registro del ciclo](nube/Nube.json) · [Cierre de recursos y restauración](nube/Restauracion.json).

## Uso y reproducción

Ejemplo con una entrada sintética distribuida en el repositorio, desde esta carpeta y con el entorno Python de Capilar. El CSV contiene 13 sitios por 101 instantes y debe tener un nombre nuevo. El selector mantiene la exportación de 609 mediante `--guardar-color`. La generación del CSV no implica que se haya confirmado un cruce.

```bash
python3 -B ../ModeloActual/actual.py ../Ciclos590/ejemplos/par-identico.json \
  --retirada-us 4000000 --guardar-luz-constante luz.csv
bash reproducir659.sh --pruebas
```

Para repetir los exámenes con los pesos incluidos, usar `bash reproducir659.sh` en macOS con las dependencias de investigación y Swift. El proceso genera archivos de trabajo en `build/ciclos653` y puede necesitar más de 25 GB de espacio libre. La opción `--desarrollo` requiere las características de la ronda anterior. [Detalles de la comparación óptica](Optica659.md).
