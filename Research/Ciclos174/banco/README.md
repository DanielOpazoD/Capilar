# Examen 179 · 240 manos sintéticas nuevas

El diseño conserva las tres poblaciones del examen 173 para comparar métodos con la misma mezcla de casos. Cambian las manos, las películas y las claves. Dentro del directorio privado del 179 se conserva el alias técnico `173` para que las funciones históricas reconozcan la estructura de diez tomas. Los archivos nuevos se escriben en `build/ciclos174/banco`. El directorio `build/ciclos168` se consulta solo para verificar la separación.

| Grupo | Semillas | Manos | Recuperaciones | Controles |
|---|---|---:|---:|---:|
| Principal | 8400001–8400048 y 8400101–8400148 | 96 | 384 | 576 |
| Deriva de color | 8500001–8500048 | 48 | 96 | 96 |
| Reto de 6 a menos de 8 s | 8600001–8600096 | 96 | 384 | 384 |
| Total | | 240 | 864 | 1.056 |

La unidad de comparación es la mano completa. Una misma mano aparece varias veces con iluminaciones, movimientos, recuperaciones y detenciones vinculadas. La distribución del reto lento cubre 24 subdivisiones por cámara y nivel de aumento del contraste. Los controles se mantienen aunque su video resulte idéntico al de la recuperación asociada. La ausencia de perfil se conserva en los denominadores.

## Entradas y evaluación

* `173/x.npy`, `deriva/x.npy` y `estres/x.npy` contienen los perfiles observados con las 38 ventanas y las 244 variables de campo168. Se guardan antes del enmascaramiento del lector. Para reproducir el enmascaramiento del 172 hay que poner a cero los canales 0 a 171 sobre una copia.
* En cada `Lecturas.json` el campo `idx` da el índice en la matriz del grupo. Vale null si el seguimiento no produjo perfil. `onset` es la retirada estimada. `prior166` y `event` conservan las predicciones de los lectores sellados 166 y 172. La función de puntuación se omite durante la preparación.
* Los campos `T`, `start`, las semillas, las claves y los identificadores de escena son metadatos de auditoría. Se excluyen del modelo. El instante de cruce de referencia en el reloj de la película es `start + T` cuando existe. Los archivos `luz/*.npz` permiten verificar la trayectoria simulada y el color por zona con iluminación fija. Se reconstruyen independientemente de las predicciones y son exclusivos de evaluación.
* Se preservan los perfiles estimados por los lectores históricos. Restringir las ventanas de entrada no implica que el seguimiento anatómico previo sea causal desde el primer cuadro. Un análisis estrictamente en línea requiere volver a extraer el perfil sobre cada prefijo.

## Auditoría y reproducción

En una copia del repositorio con el entorno de simulación de 168, modelos, biblioteca de piel y manifiestos históricos, ejecutar `bash repetir.sh` desde esta carpeta. El guion usa el Python de investigación local o la ruta absoluta de la variable P. Las etapas se pueden solapar durante la primera generación. El código se detiene si las huellas de los resultados ya guardados no coinciden. Para una regeneración desde cero usar una copia sin el directorio temporal de este banco.

`auditar.py --diseno` comprueba las 240 semillas frente a 8.682 históricas del estudio, incluyendo la serie 168 y la réplica independiente 148R. Una vez generados los tres grupos, `auditar.py` contrasta claves y huellas SHA-256 de películas, valores CRF de las cabeceras x264, prefijos protegidos y alineación entre perfiles, sensores y referencias. El [informe de integridad](Integridad.json) no contiene puntuaciones de los métodos. Una mano nueva del simulador sigue compartiendo familia óptica y mecanismos de generación con el desarrollo. Sin material clínico ni consulta de la reserva 2.1.5.

## Momento de la primera diferencia

El [control de prefijos](Prefijos.json) usa las 384 parejas del reto lento y compara tres momentos. Primero cambia un píxel del video decodificado. Después se comprueba cuándo se distinguen las 13 medidas centrales y cuándo se distinguen los 66 canales ópticos de entrada. Para cada ventana se usa el momento en que ya terminó de observarse, desde 0,625 a 9,875 s tras la retirada estimada. El análisis de sensores exige perfiles presentes en ambos videos y coincidencia del origen temporal. Se cuenta cualquier diferencia numérica, sin suponer que sea informativa ni suficiente para identificar el T90. El campo `differentBeforePixels` sirve para detectar diferencias prematuras de procesamiento. Las primeras diferencias fotograma a fotograma de las cuatro intervenciones por mano están en `estres/intervencion.json`, dentro del campo `details`.

### Límite de observación encontrado

En las 1.920 tomas del examen se encontraron 1.919 MP4 distintos. En la mano sintética 8600049, ranuras 0 y 1, una recuperación de T90 6,5365 s y su detención emparejada produjeron exactamente los mismos bytes en H.264 a CRF 27. Los perfiles de 38 ventanas y 244 valores también son idénticos. Una decisión determinista basada únicamente en estos datos necesariamente coincide en ambos casos. La auditoría verifica directamente la igualdad y conserva las dos tomas. En el conjunto se extrajeron 1.914 perfiles. Las seis pérdidas de seguimiento se mantienen para el análisis de cobertura.
