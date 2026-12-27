# Capilar 80 · Óptica, tejido y cámara

**La cámara de estrés se acerca al verde medio de la toma humana. El cambio de verde sigue siendo demasiado pequeño y los pliegues son más contrastados.** El nuevo banco amplía las condiciones de grabación que se pueden ensayar. No demuestra una mejora uniforme del realismo ni valida tiempos clínicos.

## Qué se preparó

Se fijaron las primeras ocho manos de cada familia de cámara, semillas 3630001–3630008 y 3631001–3631008. Se usaron las dos primeras películas por mano, un cruce y su gemelo detenido, con 7 manos con guante y 9 sin guante. Para cada una de las 32 películas se generaron tres versiones digitales. Las 96 variantes son observaciones relacionadas de **16 manos**. Los cruces simulados abarcan 1,85–5,45 s. La prueba no permite concluir sobre rellenos de 6 s o más.

| Brazo | Intervención sobre el mismo MP4 sintético |
|---|---|
| `codec` | Decodificación y recodificación H.264 con libx264, CRF 23, BT.709, YUV 4:2:0 y sin anticipación. La conversión de color forma parte del control. |
| `normal` | Textura, luz y procesamiento adaptativo con compresión gradual de luces altas. Intensidad de iluminación y ruido moderados. |
| `estres` | Los mismos patrones con mayor intensidad, dominante cálida, oscilación de luz y de temperatura de color, recorte por canal, más ruido y mayor nitidez. |

En 79 la ganancia se aplicaba de forma uniforme dentro de cada cuadro. Ahora se calcula una textura adicional con crestas, granulado y un pliegue secundario curvado en coordenadas del tejido del atlas 65. El pliegue original se conserva. La textura sigue la deformación inversa, la reproyección local de la superficie, la rotación y la traslación de la mano. La silueta dilatada del operador oculta la textura durante el contacto. Una sombra amplia recorre la imagen con fase independiente del tiempo de retirada. El movimiento y la luz externa se comparten entre gemelos.

Se aproxima la intensidad lineal con potencia 2,2 a resolución nativa. Se aplican iluminación espacial y respuesta RGB antes de recortar o comprimir las altas luces. La exposición y el balance de blancos incorporan lo observado hasta el cuadro anterior. Una curva de contraste, un filtro temporal que solo mezcla pixeles parecidos, el realce local y el ruido de luminancia preceden a la misma recodificación de control. En cada pareja se comparte la realización del ruido. Los controles adaptativos pueden divergir una vez que las escenas difieren.

La entrada ya fue comprimida por el simulador. Esta es una prueba adicional de procesamiento de imagen. No recupera altas luces del origen, no simula un sensor RAW ni reproduce el procesamiento de un modelo de teléfono concreto. Los brazos modifican varias causas a la vez. Para localizar la causa de un fallo habrá que aislar luz, textura y procesamiento en experimentos separados.

## Comparación con la única toma humana

Se utilizaron exclusivamente los valores agregados de [Realismo 78](../Observacion78/Realismo.md). No se entrenó con la toma ni se usó su tiempo como referencia. Se conservó el método de 78, con un círculo de radio 0,22 diámetros centrado a 0,58 diámetros de la punta, escala de 18 píxeles por diámetro y 11 instantes entre 0,50 y 1,50 s desde la retirada. El registro del contorno se estima en cada versión. Las 16 manos aportaron geometría utilizable. Los valores simulados son medianas por mano usando únicamente el positivo. Se generaron las cámaras de 79 sobre **esas mismas películas** y se comprobó que su control de códec era idéntico al de 80.

| Medida | Toma | Original | Códec | Gradual 79 | Cálida 79 | Normal 80 | Estrés 80 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rojo, escala 0–255 | 252,3 | 169,3 | 165,6 | 249,1 | 251,6 | 199,9 | 251,1 |
| Verde | 150,9 | 115,1 | 113,1 | 164,5 | 164,5 | 132,1 | 150,0 |
| Azul | 115,9 | 88,4 | 85,5 | 109,6 | 109,8 | 100,5 | 105,9 |
| Fracción con rojo ≥250 | 91,7 % | 0 % | 0 % | 43,8 % | 94,8 % | 0 % | 74,0 % |
| Textura en verde | 1,18 % | 1,37 % | 1,38 % | 1,37 % | 1,32 % | 1,49 % | 1,52 % |
| Contraste del pliegue candidato | 1,19 % | 2,71 % | 2,63 % | 2,33 % | 2,33 % | 2,83 % | 2,63 % |
| Cambio de verde | −24,41 | −1,97 | −2,03 | −1,64 | −1,41 | −2,32 | −1,29 |

La distancia absoluta mediana de cada mano al verde del ejemplo baja de 19,96 en cálida 79 a 11,37 en estrés 80. Se reduce en 11 de 16 manos. En cambio, para el rojo solo disminuye en 4 de 16. La distancia de la variación verde al ejemplo permanece en torno a 23 niveles. Una toma de una persona no establece la distribución real ni permite decidir cuánto corresponde a luz, velocidad de recuperación, fuerza de compresión, pigmentación o procesamiento del teléfono. El indicador rojo ≥250 describe la salida digital. La conversión de color también lo afecta.

La siguiente comparación útil sería variar por separado la amplitud óptica del blanqueamiento y el automatismo de exposición con la misma cinética latente. Conviene permitir pliegues más tenues y dedo aislado. Hacen falta tomas independientes para evaluar si las diferencias se repiten. No se han cambiado los parámetros ni las reglas de admisión a partir de los resultados de esta prueba.

## Integridad y reproducción

Se comprobaron identidad, SHA-256, etiquetas, dimensiones entre gemelos, 30 fps, número de cuadros y decodificación completa de los 96 MP4. Ninguna de las 48 parejas transformadas se separó antes que su pareja original. La primera separación del original nunca precedió a la bifurcación de las curvas. Esto no exige que el códec conserve diferencias débiles exactamente en el primer cuadro. En la primera escena, cambiar las etiquetas T, modo y guante sin alterar los píxeles produjo de nuevo los tres MP4 byte a byte. El ensayo no ejecuta predictores de T90.

Desde `Research/Autonomia80`, una vez disponibles los originales de `banco_video80.py`, usar el entorno local de investigación. La ejecución de referencia usó OpenCV 5.1.0 y FFmpeg 9.1. El generador reutiliza cada mano con manifiesto terminado. Para regenerar de cero deben conservarse los resultados anteriores en otra carpeta.

```sh
P="$PWD/../../build/r63/verificar/.venv/bin/python"
. ./entorno.sh
"$P" -B optica80.py
"$P" -B optica_auditoria80.py
"$P" -B optica_pruebas80.py
```

La generación también admite `--worker 0` y `--worker 1`, una familia por proceso. `build/r80/optica.json` vincula cada variante al original mediante `paired`. Las películas quedan en `build/r80/optica/clips/<key>.mp4`. Solo los píxeles y su reloj deben entrar al lector. Los metadatos y la geometría se reservan para generación y evaluación. [optica80.json](optica80.json) recoge los agregados y las huellas del manifiesto y de la referencia. El análisis del T90 se realiza por separado.
