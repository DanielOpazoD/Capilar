# Capilar 502 · Qué información conserva el video entre 8 y 8,5 segundos

[Referencias](Auditoria502.json) · [Coincidencias de imagen](Colisiones502.json) · [Diferencias espaciales](HuellaBanco502.json) · [Generador](banco502.py) · [Pruebas](pruebasBanco502.py)

Esta auditoría usa la verdad programada del simulador y los cuadros de los videos. Se ejecuta con independencia de las predicciones. La pregunta es cuánto se puede distinguir una recuperación que llega al 90 % de otra que se detiene un poco antes.

## Muestra sintética

Cada mano tiene tres desenlaces del pulpejo comprimido. El primero cruza el 90 %, el segundo se detiene al 89 o al 89,5 % y el tercero carece de blanqueamiento. Cada desenlace genera tres películas desde los mismos cuadros de entrada. Una codificación RGB sin pérdida sirve de referencia y dos versiones H.264 YUV 4:2:0 usan CRF 18 y 28. Las nueve películas de una mano comparten condiciones y cuentan como una unidad para remuestreo.

| Serie | Semillas | <7,5 s | 7,5 a <8 s | 8 a 8,5 s | >8,5 s | Manos | Archivos |
|---|---|---:|---:|---:|---:|---:|---:|
| Desarrollo | 31049001–31049008 | 2 | 2 | 3 | 1 | 8 | 72 |
| Examen | 31050001–31050024 | 3 | 6 | 12 | 3 | 24 | 216 |
| Réplica | 31051001–31051024 | 6 | 6 | 6 | 6 | 24 | 216 |
| Extra | 31052001–31052016 | 3 | 4 | 6 | 3 | 16 | 144 |
| Evaluación sin desarrollo | | **12** | **16** | **24** | **12** | **64** | **576** |

La evaluación abarca 2,1–9,5 s y contiene 192 recuperaciones y 384 controles. De las 72 recuperaciones en la franja objetivo, seis cruzan a los 8 s exactos y seis a los 8,5 s. Se observan 15 de los 16 tiempos posibles a 30 cuadros por segundo entre ambos extremos. Falta el cuadro 247, correspondiente a 8,233 s.

La referencia temporal empieza con la retirada del operador. El T90 es el primer cuadro en que la recuperación ponderada de 13 zonas alcanza el 90 %. El video termina 10 s después de la retirada programada. En las 72 manos, la trayectoria programada detenida coincide en todas las muestras con la curva completa recortada en el nivel de detención. La prueba sin blanqueamiento carece de porcentaje de recuperación.

El diseño equilibra por bloques de ocho manos la familia de curva, la luz, el contraste y el parámetro de movimiento de cámara. Se comprobaron por serie el equilibrio y la ortogonalidad de esas cuatro columnas. En la generación inicial, el sorteo de la duración del último estrato adicional alteraba también el de las condiciones de escena. Se aisló ese sorteo y se reconstruyeron las manos 31052001 y 31052011 antes de extraer sus datos de imagen. Todos los tiempos programados permanecieron iguales.

De las 24 manos objetivo, 11 tienen operador con guante, 17 presentan traslación añadida y 17 incluyen un cambio de color del dedo vecino. Las tres condiciones coinciden en seis manos. Hay 13 curvas biexponenciales y 11 de Hill. El contraste bajo se asignó a 13 manos. Estos factores pueden estar asociados dentro de la franja. El simulador excluye las variantes de reflejo intenso.

El capturador dejó 648 registros de entrada para las cuatro series. Almacenó 639 matrices ópticas. En las nueve películas de la mano 31050015 (examen, T90 de 2,1 s), marcó «reposo oculto» y omitió la matriz. Las nueve películas siguen en el banco y en sus denominadores. Todas las manos de la franja objetivo tienen las nueve matrices.

## Qué pasaría al cambiar el porcentaje

Los siguientes cálculos usan la curva programada de cada una de las 24 manos objetivo y el control detenido de la misma mano. Los cambios se promedian con una observación por mano.

| Corte | Cambio medio respecto a T90 | Recuperaciones que seguirían en ≥8 s | Controles detenidos que alcanzarían el corte |
|---|---:|---:|---:|
| 88,5 % | −0,618 s | 0/24 | 24/24 |
| 89 % | −0,425 s | 5/24 | 24/24 |
| 89,5 % | −0,206 s | 16/24 | 12/24 |
| 90 % | 0,000 s | 24/24 | 0/24 |
| 90,5 % | +0,257 s | 24/24 | 0/24 |
| 91 % | +0,515 s | 24/24 | 0/24 |

La posición de los controles al 89 y al 89,5 % se eligió para poner a prueba el T90. Por construcción, bajar el corte cambia la pregunta y permite cruces en esos controles. El experimento tampoco establece el umbral que percibiría una persona.

Incluso responder siempre 8 s daría un error inferior a 0,5 s en 22 de las 24 manos objetivo y en 36 de las 64 activas. Una regla indiscriminada también respondería en los 384 archivos de control. De ahí la necesidad de publicar el acierto del lado de ocho segundos, las abstenciones, las cifras en controles y el rendimiento fuera de la franja.

## Cuándo aparece una diferencia distinguible

Se compara cada recuperación con su versión detenida dentro de la misma codificación. Si coinciden todos los píxeles BGR decodificados desde el inicio hasta un instante inclusive, un lector determinista que solo use esos cuadros recibirá exactamente la misma entrada en los dos casos. La mera presencia de una diferencia tampoco garantiza que permita determinar el T90.

| Parejas que continúan idénticas | Al T90 | Medio segundo después | A 9,9 s desde la retirada | Al final, 10 s |
|---|---:|---:|---:|---:|
| RGB sin pérdida, todas | 0/64 | 0/64 | 0/64 | 0/64 |
| CRF 18, todas | 1/64 | 0/64 | 0/64 | 0/64 |
| CRF 28, todas | 21/64 | 9/64 | 3/64 | 3/64 |
| RGB sin pérdida, T90 de 8 a 8,5 s | 0/24 | 0/24 | 0/24 | 0/24 |
| CRF 18, T90 de 8 a 8,5 s | 0/24 | 0/24 | 0/24 | 0/24 |
| CRF 28, T90 de 8 a 8,5 s | **7/24** | **5/24** | **0/24** | **0/24** |

El plazo de 9,9 s se refiere al cuadro 297 tras la retirada programada. El reloj del lector usa su propia estimación del inicio. Para reproducir la columna se cuentan los pares de [Colisiones502.json](Colisiones502.json) cuyo campo `firstFrame` está ausente de señal (valor nulo) o supera 297. Ninguna pareja presentó divergencia de imagen antes de la primera diferencia en la recuperación programada.

En la franja objetivo de CRF 28, la primera diferencia llegó hasta 37 cuadros (1,233 s) después del T90. Las siete parejas idénticas al cruce correspondían a manos con vecino activo y el parámetro `arm90` en cero. El recuento fue 7/13 con ese valor y 0/11 con `arm90` de dos. Esta asociación entre manos requiere variar por separado el vecino y el movimiento manteniendo fija la misma escena para investigar sus causas.

De 576 películas de evaluación hay 573 archivos de contenido distinto. Las tres parejas indistinguibles hasta el final corresponden a T90 de 5,067, 7,567 y 9,233 s en CRF 28. Conservan sus dos etiquetas para contabilizar la ambigüedad. Las tres son idénticas byte a byte. En el resto no se detectaron colisiones de archivo, ni coincidencias de identidad con los bancos históricos comprobados.

## Distinguir un cambio difuso de una señal localizada

Para cada cuadro se resta el verde de la versión detenida al de la completa. Se identifican las coordenadas donde cambia el verde de la versión RGB sin pérdida. En ellas se calcula la diferencia entre el número de signos concordantes e invertidos en la versión comprimida, dividida por el total de coordenadas. Se compara con el promedio del mismo cálculo desplazando el mapa comprimido un tercio del ancho en cada sentido. La ventana es favorable si durante los últimos cinco cuadros consecutivos el acuerdo es positivo y supera al de los desplazamientos. Sin diferencia en RGB, el cuadro no califica.

| Desde la retirada | Recuperaciones que ya alcanzaron T90 | Parejas idénticas hasta ese momento en CRF 28 | Ventana favorable en CRF 18 | Ventana favorable en CRF 28 |
|---|---:|---:|---:|---:|
| 8,0 s | 2/24 | 17/24 | 0/24 | 0/24 |
| 8,5 s | 24/24 | 5/24 | 13/24 | 9/24 |
| 9,0 s | 24/24 | 4/24 | 19/24 | 10/24 |
| 9,5 s | 24/24 | 0/24 | 21/24 | 15/24 |
| 10,0 s | 24/24 | 0/24 | 20/24 | 20/24 |

Cada fila usa las mismas 24 manos. La última ilustra el límite de la grabación, fuera del horizonte nominal del lector. Aunque al llegar a 9,5 s ya difieren todas las parejas de CRF 28, solo 15 muestran una ventaja local sostenida en ese instante. El movimiento o la propagación espacial de un cambio por el códec pueden afectar al contraste.

### La evidencia aparece y desaparece

La tabla compara ventanas de cinco cuadros terminadas en el instante señalado con todas las que han terminado desde el T90 hasta ese momento. El punto de anclaje es el T90 verdadero de cada mano.

| Instante | CRF 18 ahora | CRF 18 alguna vez | CRF 28 ahora | CRF 28 alguna vez |
|---|---:|---:|---:|---:|
| T90 | 6/24 | 6/24 | 1/24 | 1/24 |
| +0,5 s | 17/24 | 20/24 | 13/24 | 17/24 |
| +1,0 s | 19/24 | 24/24 | 12/24 | 20/24 |
| +1,5 s | 19/24 | 24/24 | 16/24 | 23/24 |

En CRF 28, siete manos con señal favorable en algún momento carecen de ella en la ventana de +1,5 s. Esto sugiere investigar un lector que conserve episodios de evidencia localizada y verifique después que corresponden al mismo tejido. Elegir el máximo entre muchas ventanas también puede elevar los falsos positivos. La comparación debe incluir la misma búsqueda en controles.

Estas pruebas conocen el video emparejado de desenlace opuesto, las coordenadas de cambio RGB y, en la última tabla, el T90 real. Esos datos solo sirven para diagnosticar el simulador. Los recuentos no miden sensibilidad clínica ni rendimiento de un lector de una sola película.

## Reproducción

Desde esta carpeta, con los entornos e insumos históricos locales disponibles, se puede reconstruir la auditoría sin entrenar ni evaluar modelos.

```bash
source entorno.sh
CAP_RENDER=10 bash simular502.sh render
"$P" -B auditar502.py
"$P" -B colisiones502.py
"$P" -B -m unittest pruebasBanco502
```

La prueba de perfiles requiere antes ejecutar `CAP_CPU=10 bash simular502.sh capture` y `bash simular502.sh profiles`. Las pruebas independientes de los videos se pueden repetir sobre los tres informes JSON publicados.
