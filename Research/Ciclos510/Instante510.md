# Capilar 510 · Guardar la fecha antes de confirmar el cruce

La pregunta es si los últimos cambios indican que un cruce ya previsto ocurrió de verdad. [El estimador óptico](instante510.py) conserva hipótesis a los 5,5, 6,5, 7,5 y 8 s de la retirada estimada. La última queda fija. Los datos posteriores sirven para corroborarla o para recomendar cautela. Una proyección por sí sola nunca autoriza un resultado.

## Procedimiento

1. Tomar el déficit local de color respecto al reposo y, si existe, la señal de oclusión en las mismas muestras. Normalizar cada una por su valor al comienzo visible. De esta manera un factor común aplicado a toda la serie por el extractor histórico se cancela, salvo redondeo. Dar 60 % al primer registro y 40 % al segundo cuando están disponibles ambos. No interpolar huecos.
2. Comparar cada prefijo con 3.800 trayectorias de déficit. Hay 100 tiempos y 38 combinaciones de forma y latencia. Se modelan descensos de Hill, exponenciales estiradas y sumas de dos exponenciales. El déficit verdadero de cada plantilla es 0,10 en su tiempo característico. Se aplica una corrección óptica suave según el contraste inicial. La malla interna va desde 1,2 hasta 11,1 s para evitar truncar el ajuste cerca del límite. No se lee más allá de 9,5 s.
3. Ponderar las plantillas según el error robusto acumulado, con menos peso para discrepancias aisladas. Guardar tiempo medio, desviación y masa a partir de ocho segundos en cada prefijo con soporte. Para guardar a los 8 s hacen falta nueve observaciones y al menos dos de las tres más recientes. La hipótesis queda condicionada a una recuperación continua.
4. Contrastar la predicción congelada con un escenario de detención próximo al 89,5 %. Comparar la última observación y la anterior disponible entre 8,5 y 9,5 s contra ambos escenarios. Comprobar persistencia, caída del déficit, rebote, ruido, separación entre registros, dispersión entre formas y deriva entre prefijos. Se necesita la muestra de 9,5 s para corroborar.

La salida `curve` guarda las hipótesis en segundos desde la retirada. `time` y `late` proceden del prefijo de 8 s. `width` mide dispersión entre plantillas, `shift` el mayor desplazamiento respecto a los dos prefijos anteriores disponibles y `support` el número de muestras terminales presentes. `event` resume el contraste de continuidad y `confirmed` el respaldo óptico auxiliar. Los índices no son probabilidades calibradas. Si falta el instante, `time` es nulo y `late` toma el valor neutro 0,5.

## Diagnóstico retrospectivo

Los tres archivos históricos sirvieron para desarrollar el estimador. Cada fila resume recuperaciones de 7 a 8,5 s, inclusive. El error absoluto medio se refiere a la hipótesis temporal interna en segundos y el AUC a la discriminación entre ambos lados de 8 s. Las tres codificaciones de una mano son observaciones correlacionadas.

| Archivo | Recuperaciones | Con hipótesis | Error medio | AUC | Corroboradas | Error medio corroboradas | AUC corroboradas |
|---|---:|---:|---:|---:|---:|---:|---:|
| 496 | 153 | 125 | 0,717 | 0,635 | 54 | 0,308 | 0,764 |
| 502 | 123 | 93 | 0,881 | 0,689 | 32 | 0,422 | 0,737 |
| 508 | 108 | 96 | 0,868 | 0,775 | 36 | 0,337 | 0,899 |
| Total | 384 | 314 | 0,812 | 0,698 | 122 | 0,347 | 0,799 |
| Solo abstenciones de 496 | 279 | 225 | 0,924 | 0,642 | 64 | 0,324 | 0,830 |

El menor error del subconjunto corroborado refleja selección de casos más fáciles. En ninguno se corrigió el tiempo al observar la cola. El componente óptico aislado también corroboró por error 19 de los 1.248 controles de los tres archivos. Por eso hace falta contrastar la llegada y el lado con otras señales antes de abrir una abstención.

La compresión condiciona la viabilidad de este procedimiento. Entre las 314 hipótesis, el error medio fue de 0,351 s en RGB sin pérdida, 0,635 s en CRF 18 y 1,572 s en CRF 28. Quedaron corroboradas 87/111, 35/110 y 0/93, respectivamente. El archivo y la codificación solo intervienen en esta auditoría.

## Límites y reproducción

El método es retrospectivo. Que un prefijo sea invariante ante cambios posteriores en las series entregadas no garantiza que el extractor de imágenes y el seguimiento completos tengan esa propiedad. Los dos registros pueden compartir errores de cámara y de anatomía. Una recuperación con pausas o una latencia diferente de la familia estudiada puede invalidar la extrapolación. Los ensayos históricos son sintéticos y carecen de validación clínica.

Para repetir las pruebas, ejecutar estos comandos en esta carpeta con Python y NumPy.

```bash
python3 -B -m unittest pruebasInstante510
python3 -B pruebasInstante510.py --historia
```

El segundo comando requiere los archivos históricos de 496, 502 y 508. Las [ocho pruebas](pruebasInstante510.py) cubren curvas analíticas, detenciones, prefijos sin cola, huecos, factores comunes de normalización, cambios posteriores, datos inválidos y separación de etiquetas.
