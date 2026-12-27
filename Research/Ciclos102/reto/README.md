# Reto factorial y referencia material de Capilar 102–107

El reto utiliza 96 manos sintéticas inéditas, semillas 4 700 001 a 4 700 096. Hay 768 MP4 a 30 Hz. En cada mano se cruzan dos desenlaces (alcanzar el 90 % o detenerse antes) con cuatro condiciones de captura (limpia, foco móvil, movimiento global de la cámara y ambos). Las posiciones pares de 0 a 6 son cruces y las impares siguientes son sus controles. Se mantienen los mismos parámetros ópticos en los dos miembros de cada pareja, y la trayectoria de perfusión se mantiene al cambiar la intervención. La semilla es la unidad de comparación. No deben tratarse las ocho películas como ocho manos independientes.

Se usan los procedimientos físicos de [Ciclos90/reto](../../Ciclos90/reto/README.md) con otra asignación de semillas y tiempos. Hay 24 manos en cada intervalo de T90 (1,30 a menos de 4, 4 a menos de 6, 6 a menos de 8, 8 a 9,50 s), y seis por cada combinación de banda, familia de cámara y nivel de contraste. En el grupo aumentado, el multiplicador tisular está asociado al tercio de cada intervalo. Se recomienda comparar dentro de la misma mano. Los vídeos del reto proceden de la misma familia de simuladores que el banco de entrenamiento simétrico, de modo que esta evaluación solo examina transferencia a manos y trayectorias nuevas dentro de esa familia.

La auditoría del simulador reconstruye las curvas antes de codificar, decodifica íntegramente los MP4 y exige que los prefijos sean idénticos hasta la primera diferencia permitida por cada intervención. Calcula cambios de intensidad en las posiciones programadas del foco y el cociente de error de alineación con y sin la geometría programada. Es posible que una curva detenida y una recuperación compartan los mismos fotogramas incluso tras separarse sus estados latentes. El recuento se informa en `intervencion.json`. No se eliminan pares por este motivo.

## Desafío complementario de deriva

Se usan otras 48 manos y 192 videos de recuperación completa y detención larga. La misma deriva cromática local se aplica en ambos estados, conservando el tejido y la cámara. El [diseño previo](Deriva.md) especifica el estímulo, los intervalos, el emparejamiento y sus límites.

## Objetivo de color

La cantidad de interés es cómo cambiaría la reflectancia difusa de una región del mismo pulpejo bajo iluminación y respuesta de cámara fijas. Es una magnitud definida por el simulador. No es una medida directa de perfusión, concentración de hemoglobina, saturación ni flujo sanguíneo. Tampoco se exige que los niveles RGB de referencia coincidan con los de los MP4 limpios.

El simulador original conserva un atlas de material del dedo, la reflectancia de reposo y tres coeficientes RGB de respuesta por píxel. Con ellos se reconstruye un valor fisiológico sintético para cada tiempo y cada zona sin renderizar una película nueva. Se usa la misma escena por semilla y se verifican clave, posición, amplitud, inicio, parámetros de contraste y etiqueta contra el manifiesto. La reproducción necesita el código y la biblioteca local de piel del simulador. El manifiesto por sí solo no contiene coeficientes ópticos suficientes.

1. Se recuperan las curvas locales de déficit mediante `banco72.fields` a 30 Hz. La ley temporal y el reloj son los de la escena original, incluidas las detenciones, las pausas y los rebotes. El déficit global `d` es el promedio ponderado del déficit simulado. En esta convención el umbral de recuperación de 90 % corresponde a un déficit de 0,10.
2. `banco68.atlas` obtiene la reflectancia de reposo de cada píxel del material objetivo restando el componente especular fijo. Agrupa los tres coeficientes cúbicos por el grupo de demora asignado a cada píxel. La agrupación permite aplicar el polinomio por zona y grupo sin volver a evaluar cada píxel de cada fotograma.
3. A cada instante se interpola linealmente el déficit de cada grupo. Si `u` es el déficit local multiplicado por la amplitud de la simulación, la señal lineal por píxel es `atten69 × [reposoDifuso + tissue81 × (a × u + b × u² + c × u³)]`. Los tres vectores son los coeficientes del simulador. Se conserva la atenuación fija de la escena. Se omiten brillo especular, sombras móviles, oclusión, deformación, pulso, ganancia de exposición, balance automático, ruido y códec. Mantener constantes esas variables define la referencia contrafactual.
4. Se promedian los valores lineales sobre cada región material y se aplica a todos el mismo convenio `255 × clip(valor, 0, 1)^(1/2,2)`. El orden de canales es RGB. Puede haber saturación. El promedio material y la conversión de gamma no son intercambiables. La referencia de reposo usa la misma operación con déficit cero. La curva de color no define el T90 objetivo, que sigue procediendo de la curva de déficit.

## Identidad espacial y temporal

Las 13 primeras coordenadas de `atlas80.GRID` están en el orden del atlas de `banco67.material`. El índice 0 es el centro. Los índices 1–4 están a radio 0,78, en ángulos de 0, 90, 180 y 270 grados. Los índices 5–12 están a radio 1,49, de 0 a 315 grados en pasos de 45. Los ejes son coordenadas UV estandarizadas del material. La ponderación de cada zona combina el peso de la compresión con una gaussiana proporcional a `exp(−distancia² / 0,30)` y se normaliza sobre el tejido. **Los 13 grupos de demora temporal son distintos de las 13 regiones espaciales.** Una zona puede mezclar varias demoras y varios píxeles. Identificar una zona con un grupo de demora produciría otra referencia.

La correspondencia es nominal. Los puntos 0–12 observados por `atlas80` proceden del rastreador y se corrigen por registro de textura. Su muestreo tiene ventanas de imagen, desenfoque, compresión, movimiento y posibles errores de identidad. Las 114 posiciones adicionales, el anillo y la falange quedan fuera de esta referencia. El atlas no asegura que el rastreador encuentre el mismo tejido en todas las tomas.

Hay 38 instantes entre 0,50 y 9,75 s, a intervalos de 0,25 s. Se evalúan los centros nominales de ventana. Los perfiles observados pueden integrar varios fotogramas y el primer intervalo puede ser asimétrico. La muestra de reposo se entrega aparte. Se conservan dos relojes.

| Campo NPZ | Dimensión por vídeo | Definición |
|---|---|---|
| `keys` | Una cadena | Identificador de la fila del manifiesto |
| `rest` | 13 × 3 | Color de reposo del simulador en escala de 0 a 255 |
| `canonical` | 38 | Déficit relativo al inicio verdadero simulado de la retirada |
| `rgbCanonical` | 38 × 13 × 3 | Color ideal en el mismo reloj físico |
| `valid` | Un booleano | Disponibilidad del origen del perfil extraído |
| `d` | 38 | Déficit en el reloj del perfil, como en `latente83.py` |
| `rgb` | 38 × 13 × 3 | Color ideal en el mismo reloj del perfil |

`rest`, `canonical` y `rgbCanonical` se calculan sin ver las imágenes, el seguimiento ni las estimaciones del lector. Para `rgb` y `d` se traslada la rejilla en `inicioDelPerfil − inicioSimulado`, usando exclusivamente la marca temporal de segmentación de la captura. Si no existe perfil, esos dos campos se ponen a cero, `valid` vale falso y la fila se excluye de la supervisión alineada. Se evita confundir ese cero de almacenamiento con una recuperación total. No se usa la predicción de T90. Los identificadores, orígenes verdaderos y objetivos son solo para supervisión y auditoría.

## Reproducción

Desde esta carpeta, con las dependencias del simulador y los sellos de disponibilidad de 102–107. P indica la ruta absoluta a Python del entorno de investigación. Los comandos admiten reanudación a partir de los manifiestos ya publicados. La primera orden utiliza tres trabajadores y la segunda dos. No se deben lanzar dos generadores para un mismo reto a la vez.

```sh
. ./entorno.sh
"$P" -Bu generar102.py --workers 3
"$P" -Bu deriva102.py
"$P" -B cierreDeriva102.py
"$P" -Bu luz102.py --workers 2 --wait
"$P" -B probar_color102.py
"$P" -B reconstruir102.py --wait
"$P" -B reconstruirDeriva102.py
```

La raíz local es `build/ciclos102`. Los dos desafíos se publican en las carpetas `estres` y `deriva`, con un manifiesto por mano, un consolidado denominado `reto.json`, las películas bajo `reto/clips` y un sello de disponibilidad. Los informes de intervención y los datos de cámara y apariencia son para auditoría. El lector de video utiliza únicamente las observaciones extraídas.

El módulo de luz escribe los archivos de referencia en `luz`. Para los seis lotes principales se comparan las claves y el déficit con el cálculo previo del generador. En los dos desafíos el objetivo de déficit y el de color se calculan juntos. Se comprueba que las variantes ópticas de cada estado tengan exactamente las mismas trayectorias físicas de color y déficit canónico. El [control de integración](verificar.json) compara la ecuación agrupada con el cálculo directo sobre píxeles en una muestra de desarrollo de los lotes 102 y 103.

En los seis lotes y el desafío factorial, [reconstruir102.py](reconstruir102.py) instala una barrera que rechaza el acceso a películas, perfiles, datos del lector y decisiones. El [informe de reproducibilidad](reproducibilidad.json) resume la igualdad de claves, reposo y trayectorias canónicas. Para deriva se aplica la misma función de reconstrucción dentro del [programa de cierre](cierreDeriva102.py) antes de generar las tablas alineadas. Una [comprobación adicional](reproducibilidadDeriva.json) repite la reconstrucción de deriva en un proceso independiente con la barrera de archivos activada. Las huellas de los desafíos quedan en [Sello.json](Sello.json) y [SelloDeriva.json](SelloDeriva.json).

## Comprobaciones de escena

| Prueba | Manos | Con guante | Videos | Perfiles disponibles |
|---|---:|---:|---:|---:|
| Foco y movimiento | 96 | 55 | 768 | 768 |
| Deriva simétrica | 48 | 25 | 192 | 188 |

En el primer desafío se hicieron 384 comparaciones por eje. Los 384 contrastes de luz mostraron un aumento local de intensidad y las 384 correcciones geométricas programadas redujeron el error de alineación. No aparecieron diferencias anteriores a la intervención programada. En el segundo desafío cada uno de los 96 pares con y sin deriva, y de los 96 con recuperación y detención, mostró alguna diferencia en los fotogramas decodificados después del prefijo protegido. La existencia de píxeles distintos no acredita que el lector pueda saber su causa. Las cuatro ausencias de perfil se mantuvieron en los recuentos del desafío.

En ocho manos de desarrollo de los lotes 102 y 103, la [integración directa](verificar.json) contrastó 28.080 valores de canal. La máxima diferencia de color fue de 0,00000806 niveles de 255 y la máxima discrepancia de posición de 0,00000621 píxeles, ambas redondeadas hacia arriba. En los ocho bancos, las claves, el reposo, el déficit canónico y el RGB canónico se reconstruyeron sin discrepancias al impedir el acceso a video y perfiles. Esta comprobación acredita reproducibilidad numérica bajo los supuestos del simulador.
