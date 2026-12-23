# 390 · Separar los factores de una recuperación lenta

La pregunta es qué decisión cambia cuando se modifica una sola condición de la misma escena. En 388 la segunda serie combinaba otra cinética con diferencias de iluminación, movimiento y compresión. Aquí se compara cada intervención dentro de cada mano. El objetivo temporal sigue siendo el primer cruce del 90 % desde el comienzo de la retirada del operador.

## Diseño de las 960 observaciones

Dos series de 12 manos simuladas cada una, con 40 condiciones por mano. Las semillas de examen son 30501001–30501012 y las de réplica 30502001–30502012. Ambas series usan la misma receta. La réplica cambia las manos y la asignación entre manos. Se comprobaron identificadores de mano, claves de película y huellas SHA-256 frente a las 7.784 observaciones de las rondas 370 a 388. Se trata de 24 unidades experimentales sintéticas. El diseño no mide sensibilidad clínica, frecuencia de los artefactos en la práctica ni transferencia a otro generador.

| Componente de cada mano | Niveles |
|---|---|
| Trayectorias | Hill y doble exponencial, cada una con cruce y con detención. Un quinto control sin evento |
| Iluminación añadida | Sin cambio adicional o con ganancia RGB descendente después de la retirada |
| Movimiento añadido | Sin desplazamiento extra o con traslación y oscilación según el perfil 336 multiplicado por 1,5 |
| Compresión | H.264 YUV 4∶2∶0 a CRF 18 o 28 desde exactamente los mismos bytes RGB |

Cada una de las cinco trayectorias se renderiza una vez y se bifurca en ocho MP4. Los efectos propios de la cámara y la escena, incluido un posible reflejo local, se mantienen al variar los tres últimos factores. Por ello «estable» y movimiento 0 identifican ausencia de esa intervención adicional. Las dos cinéticas usan la misma meta, el mismo campo anatómico y diferentes perfiles de velocidad y latencia por zona. La cinética representa un conjunto de cambios de forma espacial y temporal. Los nulos conservan el tratamiento de 354 que fuerza el foco local, incluso si estaba ausente en los otros brazos.

Hay 24 tiempos distintos de 6,0 a 9,2 s, alineados a 30 fps, estratificados en los bordes 6, 6,5, 7, 7,5, 8, 8,7 y 9,4 s. De las 384 recuperaciones, 256 tienen T90 entre 6 y menos de 8 s y 128 alcanzan o superan 8 s. Se incluyen 384 controles detenidos y 192 sin evento. Cada límite de detención (88 %, 89 %, 89,5 % y 89,9 %) se aplica en seis manos. Cada multiplicador del contraste (1,1 y 2,65) aparece en doce. En diez manos se usaron guantes. El límite de detención, el contraste, la duración y los guantes varían entre manos. Sus diferencias descriptivas no aíslan causalmente esos factores.

El generador verifica el cruce en la trayectoria sin redondear a 30 Hz. Las 38 muestras guardadas para ilustración tienen intervalos de 0,25 s. Los lectores reciben un MP4 por vez. No se les da la curva verdadera, el manifiesto ni el video emparejado.

## Qué se conserva al comprimir

[Banco390.json](Banco390.json) registra 120 flujos antes de aplicar las intervenciones ópticas, 480 flujos RGB justo antes de comprimir y **959 archivos distintos por contenido**. En la mano 30501009 dos flujos RGB diferentes se convirtieron en archivos idénticos con CRF 28, con cinética doble y sin luz ni desplazamiento adicionales. Una trayectoria cruza a los 7,367 s y la otra se detiene en 89 %. Una regla determinista que solo recibe los bytes tiene que producir la misma respuesta para esas dos entradas. Se conservan ambas condiciones para evitar borrar una pérdida de información real del simulador.

[Pixeles390.json](Pixeles390.json) compara los 384 pares de recuperación y detención de la misma mano, cinética e intervenciones. Se decodifican sin conversión adicional los planos Y, Cb y Cr de cada archivo con PyAV 19.1.0 sobre FFmpeg a un hilo. Los resultados agregados cuentan pares con igualdad exacta de todas las muestras. El sufijo Movie cubre toda la película, Post incluye el primer cruce programado y lo que sigue hasta 10 s, Half cubre los primeros 15 cuadros desde el cruce y Last los últimos 15 cuadros de la película. Chroma evalúa solo Cb y Cr. Para la comparación se usa el mismo intervalo temporal en el control. El campo sameUntilHalf abarca todos los cuadros de la toma hasta completar esos 15 cuadros desde el cruce, inclusive. Dos archivos diferentes pueden decodificarse al mismo color.

De 192 pares con CRF 28, 13 tuvieron exactamente los mismos valores YUV en los 15 cuadros a partir del cruce. De esos 13, **12 pares pertenecientes a cinco manos también coincidieron durante toda la parte anterior de la toma**. Con CRF 18 no se encontró ninguna igualdad en esos 15 cuadros entre los 192 pares. En un par con CRF 28 coincidieron todos los píxeles durante el video completo. En dos, la crominancia coincidió durante todo el video.

Los campos postY y postC son medias absolutas sobre el cuadro completo tras el cruce, en niveles digitales. postCfraction es la fracción de muestras de crominancia diferentes en ese intervalo. En el resumen se informa la mediana entre pares. La igualdad exacta proporciona una prueba de pérdida. Una diferencia de píxeles en cualquier parte del cuadro no garantiza información identificable sobre la recuperación del tejido.

## Cómo interpretar los contrastes

[Contrastes390.json](Contrastes390.json) se genera después de cerrar la evaluación. Cada pareja fija mano, caso y los otros factores. Los controles nulos carecen de cinética, por lo que se excluyen del contraste entre familias. Las secciones son events (todos los cruces), target (6 a menos de 8 s), late (desde 8 s), stops y nulls. Se conservan las abstenciones en los denominadores. anterior corresponde a 376 y final a 394.

- Los niveles se leen de Hill a doble, de luz estable a descenso, de 0 a 1 y de CRF 18 a 28. El campo counts muestra los recuentos en ese orden. Hay una observación por nivel en cada bloque.
- Para dos factores el orden de counts es 00, 01, 10, 11. El efecto de interacción es 11 − 10 − 01 + 00. Por ejemplo, light*crf mide cuánto cambia el efecto de la luz descendente al aumentar la compresión.
- pp es la diferencia en puntos porcentuales. plus y minus cuentan bloques con diferencia positiva y negativa. El intervalo exploratorio del 95 % proviene de 5.000 remuestreos por mano, estratificados por serie y lado de 8 s. Las muchas comparaciones, la pequeña cantidad de manos y los sucesos raros limitan su interpretación. Un intervalo de cero no demuestra ausencia de riesgo.
- valid cuenta cifras tras el cruce, joint exige error absoluto menor de 0,5 s y lado correcto de 8 s, useful también admite categoría prolongada correcta. early indica comprobación anterior al cruce real. controlFP cuenta falsas alarmas en controles.
- common contiene error absoluto y sesgo con signo, en segundos, solo en parejas con dos cifras. commonBothModels exige que ambos lectores midan ambos videos. Las medias se ponderan por pareja y se informa cuántas manos contribuyen.

## Reproducción

Desde Research/Ciclos390, con el repositorio y los entornos de 384, se parte de un directorio de banco nuevo. Las pruebas sintéticas de los contrastes funcionan también con la carpeta de resultados y NumPy. Los MP4 y los datos intermedios se guardan en build/ciclos390/banco.

```bash
source entorno.sh
"$P" -Bu pruebas390.py
bash simular390.sh render
"$P" -Bu pruebas390.py --audit
uv run --with av==19.1.0 --with numpy python -Bu pixeles390.py
bash simular390.sh capture
bash simular390.sh profiles
# Una vez generado Evaluacion394.csv con el candidato fijado
"$P" -Bu contrastes390.py
```


### Ejecución local y comparación entre dispositivos

La lectura histórica por CPU conserva una caché de cuadros y promedios para una sola película. Los promedios se reutilizan solo con los mismos instantes de retirada y de reposo. Se libera la caché en cada cambio de película. Las comprobaciones de huellas y las reglas históricas permanecen activas. La captura del perfil de color se ejecuta aparte en un único proceso con Metal. La separación limita sesiones simultáneas. Los archivos terminados se retoman por huella. Durante esta ronda la primera parte se procesó con el lector histórico sin la nueva caché y se reanudó con ella al disminuir el número de procesos por presión de memoria.

[Control de paridad](Entorno390.json). En los cinco primeros MP4 del banco 388 por nombre, conservar los cuadros dio el mismo resultado histórico que antes en las cuatro salidas comparadas (base, prior, route y side). Al ensayar CPU en lugar de Metal para la captura de color en los primeros cuatro perfiles guardados por nombre, cambiaron las muestras en los cuatro. Los máximos fueron 3,625 en raw y 0,00236 en la posición del centro. Las referencias y el inicio coincidieron en esta muestra. Este ensayo detecta discrepancias numéricas de entrada, sin inferir su efecto final sobre el T90. Se mantuvo el dispositivo original.

Con las películas 388 disponibles, estas dos comprobaciones opcionales imprimen los bloques cache y cpu. El cambio de dispositivo se limita a la segunda orden.

```bash
"$P" -Bu paridad390.py cache
DEVICE67=cpu "$P" -Bu paridad390.py cpu
```

Si hay capacidad, se puede ejecutar en macOS `"$P" -Bu apoyo390.py` en paralelo a capture. Lee desde el final de la cola con la misma función de CPU y publica mediante enlace exclusivo. Interrumpe la incorporación de tareas si se supera el umbral local de memoria comprimida. La reproducción secuencial prescinde de este apoyo.
