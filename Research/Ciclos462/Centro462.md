# Capilar 462 · Localización retrospectiva del punto de compresión

El objetivo espacial es el centro del atlas de presión del simulador, medido en píxeles de una imagen de 144 × 256. El seguimiento de 459 recuperaba la trayectoria del punto elegido en reposo, incluso cuando ese punto estaba desplazado respecto a la presión. El centro de 462 se obtiene de toda la toma y puede utilizarse en la comparación de color de 463. El reloj de retirada se mantiene.

## Cómo reunir las observaciones

1. El extractor 342 proporciona un centro de referencia y una serie de centros según el lector 67. La función `centro462.extract` decodifica BGR en la ventana de reposo inicial de 0,35 s y en 19 instantes cada 0,5 s desde 0,5 a 9,5 s después de la retirada estimada. Esta operación es retrospectiva y necesita la ventana completa.
2. En cada instante se registran los mismos 13 puntos internos del tejido y 42 auxiliares de 459 mediante textura del rojo y flujo óptico bidireccional. La transformación local se aproxima con una matriz afín de dos dimensiones alrededor del centro seguido. Se exige validez del centro, apoyo de al menos 7 puntos internos y determinante entre 0,5 y 2.
3. Se expresa cada diferencia entre el centro de 67 y el centro seguido en coordenadas de reposo mediante la matriz inversa. Se exige un mínimo de cuatro instantes útiles. La mediana por coordenadas produce una diferencia común `u`. La corrección `u / (1 + (‖u‖ / 5)²)` limita el desplazamiento a 2,5 px y atenúa las diferencias extremas. Este límite también impide corregir una selección inicial muy alejada o sobre otro dedo.
4. Se proyecta una sola corrección a todos los instantes mediante las matrices locales. Esto evita que los desplazamientos estimados por color en cada instante seleccionen regiones nuevas sin continuidad. No hay supervisión por tiempo, intensidad real, identidad del dedo ni códec en esta etapa.

El campo `anchor` guarda el centro de reposo corregido. `correction` mide el ajuste en píxeles y `scatter` la mediana de las distancias de las correcciones a su mediana espacial. `support` mide la fracción de instantes admitidos. `motion` y `drift` son los percentiles 90 de desplazamiento del centro corregido y de su discrepancia con 67. `score` combina confianza de registro, discrepancia temporal, dispersión y cobertura. No es una probabilidad calibrada de que el dedo sea el correcto. La salida `track` permite reproducir la comparación anterior y `rest` incorpora el análisis de 463. Las tomas sin apoyo suficiente devuelven score nulo.

## Evaluación espacial separada del T90

[Resultados geométricos](Geometria462.json). La prueba evalúa una toma RGB con recuperación completa por mano. Cada trayectoria se regenera con la misma semilla y el instante de muestreo del lector. Se invierten deformaciones y se aplican movimiento de cámara y del tejido según el simulador. Se comprueban las huellas de la secuencia y la igualdad de los píxeles rojos regenerados con los extraídos de los videos. La geometría solo se utiliza para evaluar el algoritmo ya fijado. Las manos de desarrollo 454 permitieron proponer el ajuste y las de desarrollo 466 sirvieron para verificar su aplicación.

| Muestra | Instantes comunes | Error medio 67 | Error medio 459 | Error medio 462 | Mediana 462 |
|---|---:|---:|---:|---:|---:|
| Desarrollo 454 | 301 / 304 | 3,75 | 3,19 | 2,30 | 1,76 |
| Desarrollo 466 | 149 / 152 | 2,16 | 2,25 | 1,88 | 1,55 |
| Examen 466 | 444 / 456 | 2,28 | 2,79 | 2,16 | 2,02 |
| Réplica 466 | 431 / 456 | 2,10 | 2,79 | 2,18 | 2,32 |
| Examen y réplica | 875 / 912 | 2,19 | 2,79 | 2,17 | 2,23 |

En las dos particiones independientes se pudo localizar el punto en 47 de 48 manos. En una, el extractor rechazó el reposo oculto antes del registro. En las 47 restantes se rechazaron otros 18 instantes. El error medio al centro programado en **reposo** bajó de 2,80 a 2,18 px y el percentil 90 de 5,09 a 3,16 px. Durante la recuperación el ajuste evita arrastrar parte del error inicial de 459, pero la mejora frente a los centros dinámicos de 67 es incierta.

- Frente a 67, el centro 462 mejoró el error medio de 29 manos y lo empeoró en 18. El cambio medio por mano fue −0,03 px, con intervalo de remuestreo del 95 % entre −0,20 y +0,15 px. El sentido del cambio se invirtió en réplica.
- El percentil 90 del error pasó de 3,43 a 3,20 px frente a 67, pero la mediana empeoró de 2,13 a 2,23 px. Los errores por encima de 2 px aumentaron de 491 a 503 en los 875 instantes comunes.
- Dos manos tuvieron error medio superior a 4 px con 462, frente a doce con 459 y ninguna con 67. Mantendría ambos puntos de vista para medir discrepancias y explorar la elección del centro. Un registro estable todavía puede seguir una ubicación incorrecta.
- De 47 manos evaluables, 46 tuvieron score de al menos 0,45. El grupo de puntuación baja es insuficiente para acreditar que el score detecte una localización errónea.

El resultado espacial evalúa solo los instantes con correspondencias útiles. La tabla no penaliza los rechazos. Los fotogramas de la misma mano están relacionados, por lo que el cálculo de incertidumbre usa 10.000 remuestreos de las medias por mano. El archivo JSON también informa por separado la calidad de localización por encima y por debajo de un score de 0,45, umbral heredado de la comprobación espacial en 460. Estos errores en píxeles no miden la tasa de falsos positivos temporales. Queda pendiente evaluar referencias manuales independientes en videos reales y probar la localización con oclusiones incompletas o sin reposo visible.

## Reproducción

Desde Research/Ciclos462 con los entornos del repositorio, bancos 460, 460 extra y 466 ya generados, y la referencia geométrica de 454 producida por [verdad459.sh](../Ciclos456/verdad459.sh). La primera fase calcula centros y guarda píxeles en caché local. La segunda incorpora la comparación de reposo. Las dos últimas pruebas comparan la extracción sobre MP4 y la geometría programada.

```bash
source ./entorno.sh
"$P" -B mapas462.py cache 460 desarrollo extra examen replica
"$P" -B mapas462.py map 460 desarrollo extra examen replica
"$P" -B mapas462.py cache 466 desarrollo examen replica
"$P" -B mapas462.py map 466 desarrollo examen replica
bash verdad462.sh desarrollo examen replica
"$P" -B -m unittest pruebas462
"$P" -B evaluar462.py
```

Los archivos de trabajo y los mapas por toma se escriben en `build/ciclos462`. El registro individual usa `centro462.predict(path, capture=None)`. Los ensayos de geometría no participan en ese cálculo.
