# Capilar 666 · Cuánto color queda al final de una recuperación lenta

**Incluso con la iluminación corregida a la perfección, solo 864 de 5.760 llegadas de 6 a 8 s pasarían el filtro de residuo de 663C.** Entre 7,5 y 8 s pasarían cero de 2.304. Este requisito afecta a la rama que intenta rescatar tomas. Las cifras ya aceptadas siguen otro camino. Solo 23 de las 3.435 abstenciones lentas generales incumplían exclusivamente este requisito en [el estudio anterior](../Ciclos660/Perdidas665.csv).

[Tabla de 56 filas](Calibracion666.csv) · [Código](calibracion666.py) · [Presupuesto de pérdidas](Techo666.csv)

## Auditoría de 73.728 exposiciones generales

Las 3.072 familias de 664 y 665 tienen ocho escenas y tres procesamientos de cámara correlacionados. Se incluyen las abstenciones. Para cada escena se contrasta el color estimado con el mapa del tejido bajo luz fija que conoce el simulador. Se verificaron las semillas, las etiquetas, los mapas y las huellas de la señal original. Al regenerar cada exposición se verificaron también sus 19 características observadas frente a la matriz archivada.

El residuo de 660 es la proyección del color medio de las 13 zonas sobre su dirección inicial, promediada de 8,8 a 10 s. La proyección usa como referencia los tres primeros instantes y regulariza el denominador. Puede ser negativa. Se usa la misma función [profile](../Ciclos660/color660.py) con la señal ideal. Un residuo de 0,02 no equivale necesariamente a un relleno biológico del 98 %.

| Escenario | Tomas | Residuo medio ideal | Estimación 660 | Pasan el corte ideal <0,02 | Pasan con 660 |
|---|---:|---:|---:|---:|---:|
| Llega antes de 6 s | 3.456 | 0,44 % | 3,22 % | 3.282 | 1.752 |
| Llega entre 6 y 8 s | 5.760 | 3,90 % | 6,06 % | 864 | 268 |
| Subgrupo de 7,5 a 8 s | 2.304 | 5,33 % | 7,18 % | 0 | 14 |
| Parcial compensada con luz | 9.216 | 15,73 % | 10,80 % | 0 | 237 |
| Pendiente a los 8 s | 9.216 | 10,10 % | 10,65 % | 0 | 7 |

En las llegadas lentas, 671 pasarían solo con el color ideal y 75 solo con el estimado. En los controles sin cambio tisular, el mapa ideal es cero. Allí el residuo matemático de cero carece de significado como prueba de recuperación. El sesgo medio de +0,11 puntos en las 73.728 exposiciones oculta errores de sentidos opuestos.

| Cámara | Sesgo en llegadas de 6–8 s | Error absoluto medio en 6–8 s | Sesgo en parciales compensadas |
|---|---:|---:|---:|
| Base | +1,83 puntos | 1,95 puntos | −4,31 puntos |
| Ajuste de tono | +1,54 puntos | 1,79 puntos | −4,47 puntos |
| Deriva de luz | +3,10 puntos | 3,21 puntos | −5,99 puntos |

## Qué alcanzaría un lector con acceso al color ideal

Primero se aisló la fecha de cruce que calcula `profile`. Se exige amplitud inicial superior a 0,05, primera proyección ≤0,10 con al menos cuatro de cinco muestras en ese intervalo y fecha mayor de 0 y hasta 8 s. Se comparan tres entradas. El parche observado resta los ocho testigos y centra respecto al reposo. La reconstrucción de 660 fusiona dos estimaciones. La referencia ideal excluye la perturbación óptica. Estos resultados son del cruce aislado. **La decisión de 663C sigue intacta.**

| Entrada del cruce | Fechas / 9.216 llegadas | Error <0,5 s | Error medio al fechar | Cruces en 55.296 controles | Anticipaciones / 9.216 |
|---|---:|---:|---:|---:|---:|
| Parche observado | 8.599 | 5.377 | 0,550 s | 44.697 | 2.364 |
| Fusión 660 | 7.140 | 5.585 | 0,369 s | 6.632 | 203 |
| Mapa ideal | 8.922 | 8.916 | 0,101 s | 12 | 0 |

Las 12 falsas llegadas ideales corresponden a cuatro familias del simulador 596 repetidas en tres cámaras. Se detuvieron entre 89,930 % y 89,973 %. Al promediar el color antes de normalizar, las zonas de mayor contraste inicial pesan más. Esa ponderación puede cambiar qué lado del corte alcanza la señal.

### Experimento exploratorio con dos normalizaciones

El [simulador 590](../Ciclos590/fisica590.py) define el progreso con pesos proporcionales a la amplitud inicial, mientras [596](../Ciclos596/dominio596.py) asigna el mismo peso a cada zona. Se evaluaron ambas definiciones sobre las magnitudes del color ideal con referencia en el instante cero. Se tomó la primera muestra de 0,1 s en que el residuo cayó al 10 % o menos, sin interpolar ni exigir persistencia. Una zona con amplitud inicial nula invalida la lectura. La regla de consenso pide que las dos definiciones crucen en la misma muestra o estén ya por debajo. Se aplica a todas las familias sin identificar el generador.

| Regla ideal, una vez por familia | Aciertos / 3.072 | Error al fechar | Falsos positivos / 18.432 | Anticipaciones / 3.072 |
|---|---:|---:|---:|---:|
| Ponderada | 3.066 | 0,050 s | 17 | 1 |
| Uniforme | 3.064 | 0,051 s | 16 | 4 |
| Consenso | 3.058 | 0,056 s | 0 | 0 |

En el consenso, 1.906 de 1.920 llegadas lentas únicas acertaron, incluidas 754 de 768 entre 7,5 y 8 s. Las 14 faltantes quedaron sin cifra. La referencia exacta y las dos definiciones proceden del simulador. Este ejercicio posterior al examen ilustra el potencial en condiciones ideales. Queda por probar la misma comparación en señales reconstruidas de familias nuevas, con oclusión inicial y ruido. El resultado carece de validación clínica.

## Reproducción

Desde esta carpeta, con el entorno Python del proyecto y las matrices de `build/ciclos660` disponibles, ejecutar lo siguiente.

```bash
source entorno.sh
"$P" -B calibracion666.py
```

El CSV usa fracciones para los residuos, segundos para los tiempos y recuentos por exposición. Las filas «conjunto» suman las tres cámaras. Los resultados ideales son idénticos entre cámaras, por lo que la última tabla usa una sola exposición. En las columnas «aciertos» y «maeTiempo» se consideran únicamente llegadas. Los recuentos de cruces en controles y pendientes se consultan en sus filas respectivas. «soloIdeal» y «solo660» cuentan discordancias bajo el corte de residuo. Las filas de diferentes franjas pueden solaparse.
