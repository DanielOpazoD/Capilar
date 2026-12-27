# Cómo la luz puede imitar el final del relleno

La prueba de estrés mide la sensibilidad de 663C a la forma de simular la luz. El lector quedó congelado. Se usaron 512 familias nuevas de los generadores [590](../Ciclos590/fisica590.py) y [596](../Ciclos596/dominio596.py). Cada pareja contiene una llegada y una recuperación interrumpida antes del 90 % que una luz local puede enmascarar. Se conoce la verdad de cada escena antes de aplicar la iluminación. Son simulaciones adversarias. La frecuencia de errores aquí carece de interpretación como riesgo clínico.

## Resultado

En las 512 llegadas originales, 663C emitió 286 cifras. De ellas, 282 tuvieron un error absoluto menor de 0,5 s. Se cambió el espectro de la compensación local sin tocar la recuperación parcial del control.

| Desviación de la compensación exacta | Falsos positivos en 512 controles | Falsos positivos en los 320 pares con llegada de 6 a 8 s | Falsos positivos en los 128 pares con llegada de 7,5 a 8 s |
|---|---:|---:|---:|
| Doble, λ = 2 | 7 | 4 | 2 |
| Original, λ = 1 | 28 | 15 | 3 |
| Un cuarto, λ = 0,25 | 176 | 101 | 26 |
| Compensación exacta, λ = 0 | 286 | 154 | 43 |

A λ = 0,25, 172 de las 176 alarmas se sitúan a menos de 0,5 s del T90 de **la otra escena**. El control nunca llega al 90 %. La proximidad temporal puede ocultar un error de identificación del fenómeno. En la [tabla por motor](Estres666.csv), los controles se estratifican por el T90 de su pareja. Las ventanas temporales se solapan y los cuatro niveles comparten las mismas familias.

## Construcción de la intervención

En los dos simuladores, la compensación en la mixta se construye con la diferencia D entre los cambios tisulares de la llegada L y de la recuperación interrumpida M en log RGB. La amplitud de ese campo se multiplica por una ganancia g. Cada canal tiene su propio valor aleatorio, constante durante la toma. El experimento sustituye g por gλ y conserva el resto de los sorteos, el ruido, el movimiento y las referencias espaciales.

```text
D = L − M
gλ = 1 + λ (g − 1)
Mixta iluminada   = M + D gλ = L + λ D (g − 1)
Llegada iluminada = L + D gλ
```

A λ = 1 se reproduce la mixta original. A λ = 0 se obtiene exactamente la misma señal de entrada que en la llegada original. Las dos igualdades se verificaron byte a byte en las 512 familias sobre color, textura y posición en float32, incluida la ausencia de giroscopio. La propia red procesó las dos tomas por separado. Un lector determinista con esas entradas debe producir la misma respuesta en ese extremo, incluso con etiquetas opuestas.

Se probó también la identidad inversa. Al sumar a L únicamente el residuo λ D (g − 1), se obtiene la mixta. En esta comprobación auxiliar la operación se aplica multiplicando la intensidad difusa antes del sensor tras la exponenciación. Se admite una diferencia absoluta de hasta 10⁻⁸ por redondeo respecto a sumar en log RGB. Esta tolerancia se limita a la comprobación inversa.

**Control positivo con la misma luz completa.** Se aplicó también a L la iluminación D gλ que recibió M, antes del sensor y manteniendo el T90 programado. 663C se abstuvo en las 512 llegadas para cada λ. Es una situación extrema de sobrecompensación. A λ = 0 la proyección ideal del color al segundo 10 sobre el contraste de partida sobrepasa el reposo en 510 de 512 familias. La mediana del residuo proyectado fue −11,34 %. Esta intervención representa una luz construida con las dos curvas, no una estimación de la iluminación cotidiana.

El resultado señala una dependencia de la distribución espectral y un límite de identificabilidad cuando las entradas coinciden. Por sí solo no demuestra que se haya memorizado la etiqueta. Para probar transferencia conviene reservar un mecanismo de iluminación independiente de la trayectoria, distribuirlo entre ambas clases y emplear una referencia física independiente en adquisiciones reales.

## Reproducción

Las semillas van de 14.600.000 a 14.600.255 en 590 y de 14.600.256 a 14.600.511 en 596. En cada motor hay 32 familias por franja original de T90. Los límites son 1, 3, 5, 6, 6,5, 7, 7,5, 7,8 y 8 s. El modo de variación de cada generador se activa con probabilidad 0,33. Se ensaya la cámara base. 4.608 inferencias individuales en CPU cubren una llegada original, cuatro mixtas y cuatro llegadas con la misma luz por familia.

Desde Research/Ciclos666 con el entorno Python de investigación de Capilar se ejecuta lo siguiente.

```bash
source entorno.sh
"$P" -Bu compensacion666.py --workers 6
"$P" -B -m unittest pruebas_compensacion666
cmp "$B/Estres666.csv" Estres666.csv
```

El detalle local en build/ciclos666/Pares666.csv contiene una fila por familia y λ. Una fecha ausente se escribe como nan. La generación ocurre en memoria y conserva los archivos y las funciones originales. Los mapas de tejido del simulador se emplean únicamente para construir y auditar la intervención.
