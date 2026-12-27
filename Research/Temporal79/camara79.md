# Capilar 79 · Prueba de cámara por píxel

**Conclusión de desarrollo.** La recodificación por sí sola cambia qué videos reciben una cifra. La ganancia cálida con recorte fuerte aproxima el color estático de la toma humana y a la vez borra la mayor parte del detalle rojo. La compresión gradual preserva más variación, pero la única cifra emitida en ese brazo se desvía 1,45 s. No hay evidencia para recomendarla como corrección del T90.

## Diseño

De `ciega77`, ya usada para desarrollo de 78, se fijaron 16 manos, cuatro por combinación de familia de cámara y uso de guante. Se tomaron las cuatro primeras películas por mano, un cruce en 1,25–6 s, otro en 6–9,5 s y sus dos parejas detenidas. Se releyeron 64 películas en cuatro condiciones. Hay 16 unidades de mano correlacionadas, no 256 observaciones independientes. No se usaron ni el examen de 79 ni grabaciones personales como entradas del modelo.

- **Original** conserva el MP4 sintético.
- **Códec** decodifica y vuelve a codificar en H.264, YUV420p, BT.709 con rango de video, CRF 23, sin anticipación. Incluye conversión de color y redondeo.
- **Cálida** añade una cámara de estrés antes de esa codificación. Se aproxima la intensidad lineal elevando a 2,2 cada píxel normalizado. Se aplican ganancias RGB 2,25, 1,30 y 1,04, una oscilación suave de iluminación, exposición y blanco adaptativos calculados con cuadros anteriores. Se recorta cada componente a 1, se aplica la potencia inversa y se cuantiza a 8 bits antes de reducir resolución o promediar.
- **Gradual** usa exactamente la misma iluminación, exposición, balance y códec. Por encima de 0,72, la función de salida lineal es `0,72 + 0,28 × (1 − exp(−(L−0,72)/0,28))`.

El material de partida ya fue codificado. Este ejercicio comprueba sensibilidad a una intervención digital adicional. La transformación no reproduce el sensor RAW ni el procesamiento de un iPhone. Las ganancias globales son deliberadamente intensas. Cada zona recibe la misma función, con recorte distinto según sus píxeles. Para aislar la curva, comparar cálida contra gradual. Para el efecto combinado de ganancias, iluminación y curva, usar como referencia la recodificación sola.

## Resultado de 78

Se reestimaron retirada, seguimiento, calidad y decisión en los cuatro brazos con `Lector78.analizar`, sin inyectar una cifra previa de la película original. Esta es una comparación del lector local. Sus cifras no son directamente comparables con una evaluación que conserve resultados históricos externos. Se mantuvieron todas las abstenciones en los denominadores. El criterio de acierto es error absoluto <0,50 s. Una emisión sin cruce o antes del cruce cuenta como falso positivo.

| Condición | Perfiles con q /64 | Cifras /32 | Aciertos /32 | Error absoluto medio | FP en controles /32 | Anticipos /32 |
|---|---:|---:|---:|---:|---:|---:|
| Original | 60 | 3 | 2 | 0,334 s | 0 | 0 |
| Códec | 60 | 1 | 1 | 0,250 s | 0 | 0 |
| Cálida | 60 | 0 | 0 | sin cifras | 0 | 0 |
| Gradual | 60 | 1 | 0 | 1,452 s | 0 | 0 |

Ningún brazo emitió cifras en los 16 positivos lentos. Las tres cifras originales desaparecieron con la recodificación y surgió una diferente. Esa cifra se mantuvo en el brazo gradual con un desplazamiento de 1,70 s. Los errores medios corresponden a selecciones distintas y muy pequeñas. La ausencia de falsos en esta muestra no demuestra seguridad fuera de ella.

La señal interna de las 27 redes ayuda a entender la inestabilidad. Se examinó la media del tiempo condicional al cruce, referida al reloj del video mediante la retirada estimada en cada brazo. Entre los 30 positivos comunes con perfil, el desplazamiento mediano absoluto de original a códec fue 0,242 s, con 8 cambios ≥0,50 s. De códec a cálida fue 0,620 s y 17 cambios. De códec a gradual fue 0,378 s y 11 cambios. En las 15 parejas lentas observables, la masa estimada de cruce fue mayor para el positivo que para su control en 14, 12, 13 y 14 parejas, respectivamente. La diferencia mediana de masas cayó de 0,086 en original a 0,038 en cálida. El orden de los gemelos suele sobrevivir, aunque la confianza y el reloj cambian. Estas salidas internas nunca cuentan como mediciones.

## Dónde se pierde información

La existencia del perfil de calidad `q` se mantiene en las mismas 60 películas. En todas cambia al menos un campo con cada transformación, aplicando tolerancia absoluta y relativa de 10⁻⁶. La retirada se mantiene en los 60 casos al recodificar. Cambia en 8 al pasar del códec a cálida, en ninguno ≥0,25 s. La puerta histórica aislada `base74.available(q)` admitiría 40, 40, 0 y 12 perfiles. Con la recodificación desaparecen 5 y entran 5 distintos. Esta puerta es solo un componente de la cadena.

La mediana del indicador de recorte `q.clip` es 0, 0, 0,717 y 0,105. En cálida los 60 superan su límite histórico de 0,22 y en gradual lo superan 26. Si solo se ignorara ese campo, sin cambiar decisiones reales ni volver a calibrar el lector, la puerta admitiría 16 y 13, respectivamente. En cálida también cae la mediana de señal sobre ruido de 4,07 a 2,21 respecto al códec. Quitar un único límite dejaría otras degradaciones importantes.

Para medir la pérdida espacial se congelaron las coordenadas del seguimiento **original** en los cuatro brazos. Se usaron 13 zonas, un parche nativo de 3 × 3 píxeles por zona y el cuadro más cercano a cada una de las 38 muestras de 0,50 a 9,75 s. Las 29.640 ventanas proceden de 60 películas con seguimiento. Es un diagnóstico independiente de las medias temporales y del registro fino que calcula el lector en cada versión.

| Canal | Píxeles con flujo ≥1 en cálida | Ventanas con los 9 recortados | Detalle perdido en cálida | Detalle perdido en gradual |
|---|---:|---:|---:|---:|
| Rojo | 84,50 % | 79,16 % | 79,69 % | 20,11 % |
| Verde | 1,78 % | 1,14 % | 1,15 % | 0,02 % |
| Azul | 0,49 % | 0,23 % | 0,24 % | 0 % |

«Detalle perdido» es la fracción de parches inicialmente variables en ese canal que terminan con los nueve píxeles iguales antes del códec. Es una cota limitada de pérdida digital local. Incluye la cuantización y no identifica qué parte correspondía a textura, recuperación o ruido. En el centro la pérdida de detalle rojo llega al 87,0 % con recorte y al 28,9 % en gradual. Entre las 13 zonas varía desde 51,9 % hasta 96,5 % con recorte. Tras recodificar, el 12,0 % de los píxeles rojos efectivamente recortados se decodifican por debajo de 250. Ver los 13 desgloses y el agregado de zona −1 en [camara_zonas79.csv](camara_zonas79.csv).

## Cercanía a una toma humana

Se reutilizó solo la referencia agregada de [Realismo 78](../Observacion78/Realismo.md). En cada mano se comparó el primer positivo, 11 instantes de 0,50 a 1,50 s desde la retirada, círculo de radio 0,22 diámetros a 0,58 diámetros de la punta, escala de 18 píxeles por diámetro y registro del contorno en cada versión. Se muestran medianas de 16 manos. La cercanía se evalúa en la salida digital de OpenCV. La conversión de rango y matriz afecta estas medidas.

| Indicador | Ejemplo | Original | Códec | Cálida | Gradual |
|---|---:|---:|---:|---:|---:|
| Rojo medio | 252,3 | 163,8 | 162,0 | 251,6 | 246,0 |
| Verde medio | 150,9 | 115,0 | 113,8 | 162,4 | 162,7 |
| Azul medio | 115,9 | 91,7 | 89,5 | 119,6 | 118,7 |
| Rojo ≥250 | 91,7 % | 0 % | 0 % | 87,5 % | 14,6 % |
| Cambio de verde | −24,4 | −2,85 | −2,31 | −3,47 | −3,41 |
| Textura verde | 1,18 % | 1,45 % | 1,46 % | 1,44 % | 1,36 % |

La dinámica verde sigue lejos del ejemplo. Una toma sin T90 independiente no permite separar una recuperación distinta de una diferencia de exposición o pigmentación. Conviene variar la amplitud y fase de la señal en el simulador por separado de la respuesta de cámara, entrenar con pares de la misma escena recodificados y estimar la calidad del detalle por canal y zona. Probar después en otras manos, con falsos por identidad y sin relajar la admisión con estos datos.

## Reproducción local

Ejecutar desde `Research/Temporal79`, con los MP4 de desarrollo originales, pesos locales de la cadena y FFmpeg con libx264. Las pruebas se hicieron con FFmpeg 9.1. El programa reutiliza resultados existentes en `build/r79/camara/<key>`. Para recalcular desde cero usar un directorio de salida nuevo cambiando `HOME` en `camara79.py` o conservar aparte el directorio anterior.

```sh
P="$PWD/../../build/r63/verificar/.venv/bin/python"
. ./entorno.sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
"$P" -B camara79.py
"$P" -B camara_q79.py
"$P" -B camara_resultados79.py
"$P" -B camara_test79.py
```

La primera etapa admite reparto por `--workers 2 --worker 0` y `--workers 2 --worker 1`. Se verifican huellas de las películas, correspondencia de perfiles, conservación de muestras en el brazo de códec antes de guardar y consistencia del inicio de q. La prueba adicional verifica una rampa, un parche con un único píxel recortado y la reproducción de tres MP4 completos de la primera escena byte por byte, con perfiles iguales dentro de tolerancia 10⁻⁶ en el mismo entorno.

- [camara79.json](camara79.json) contiene el agregado, los contrastes por identidad y los estratos. Los archivos NPZ permanecen en `build/r79/camara`.
- `perfiles79.npz` incluye `key`, `arms`, `x[64,4,38,13,24]`, `available[64,4]` y `start[64,4]` estimado. Filtrar por disponibilidad antes de inferir. Los ausentes contienen NaN. `q79.npz` guarda los mismos identificadores, `fields`, `q[64,4,13]` y el indicador `base74`.
- En `<key>/datos.npz`, `fluxClip[t,z,p,c]` identifica el recorte duro antes del códec, con ejes de tamaño 38, 13, 9 y 3 en orden RGB. Corresponde solo al brazo cálido. `raw` contiene los valores originales decodificados del parche. `preCodec[t,b,z,p,c]` contiene códec, cálida y gradual, en ese orden. `pix_original`, `pix_codec`, `pix_calida` y `pix_rodilla` corresponden a lo decodificado. Si `fluxClip.size == 0`, la escena no tiene seguimiento de referencia. Las máscaras son instrumentos de diagnóstico sintético, inaccesibles para el lector de un video real.
