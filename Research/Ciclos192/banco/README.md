# Examen 197 · 240 manos sintéticas nuevas

El diseño conserva las tres poblaciones del examen 191 para comparar métodos con la misma mezcla de casos. Cambian las manos, las películas y las claves. Dentro del directorio privado del 197 se conserva el alias técnico `173` para que las funciones históricas reconozcan la estructura de diez tomas. Los archivos nuevos se escriben en `build/ciclos192/banco`. Los manifiestos de 168, 174, 180 y 186 se consultan para verificar la separación.

| Grupo | Semillas | Manos | Recuperaciones | Controles |
|---|---|---:|---:|---:|
| Principal | 9700001–9700048 y 9700101–9700148 | 96 | 384 | 576 |
| Deriva de color | 9800001–9800048 | 48 | 96 | 96 |
| Reto de 6 a menos de 8 s | 9900001–9900096 | 96 | 384 | 384 |
| Total | | 240 | 864 | 1.056 |

La unidad de comparación es la mano completa. Una misma mano aparece varias veces con iluminaciones, movimientos, recuperaciones y detenciones vinculadas. La distribución del reto lento cubre 24 subdivisiones por cámara y nivel de aumento del contraste. Los controles se mantienen aunque su video resulte idéntico al de la recuperación asociada. La ausencia de perfil se conserva en los denominadores.

## Entradas y evaluación

* `173/x.npy`, `deriva/x.npy` y `estres/x.npy` contienen los perfiles observados con las 38 ventanas y las 244 variables de campo168. Se guardan antes del enmascaramiento del lector. Para preparar el lector 154 se ponen a cero los canales 0 a 171 sobre una copia. El 178 conserva únicamente los 66 canales desde el índice 178. Los archivos `raw/{key}.npz` contienen además la matriz observada de 39 tiempos, 150 posiciones y 4 canales, o un vector vacío si no se obtuvo seguimiento.
* En cada `Lecturas.json` el campo `idx` da el índice en la matriz del grupo. Vale null si el seguimiento no produjo perfil. `onset` es la retirada estimada. `last` y `prior154` conservan las predicciones de los lectores sellados 136 y 154. El campo `diagnostic.anatomy` guarda el seguimiento anatómico. Se omiten los lectores 166 y 172 así como el cálculo de métricas.
* Los campos `T`, `start`, las semillas, las claves y los identificadores de escena son metadatos de auditoría. Se excluyen del modelo. El instante de cruce de referencia en el reloj de la película es `start + T` cuando existe. Los archivos `luz/*.npz` permiten verificar la trayectoria simulada y el color por zona con iluminación fija. Se reconstruyen independientemente de las predicciones y son exclusivos de evaluación.
* Se preservan los perfiles estimados por los lectores históricos. Restringir las ventanas de entrada no implica que el seguimiento anatómico previo sea causal desde el primer cuadro. Un análisis estrictamente en línea requiere volver a extraer el perfil sobre cada prefijo.

## Auditoría y reproducción

En una copia del repositorio con el entorno de simulación de 168, modelos, biblioteca de piel y manifiestos históricos, ejecutar `bash repetir.sh` desde esta carpeta. El guion usa el Python de investigación local o la ruta absoluta de la variable P. Las etapas se pueden solapar durante la primera generación. El código se detiene si las huellas de los resultados ya guardados no coinciden. Para una regeneración desde cero usar una copia sin el directorio temporal de este banco.

`auditar.py --diseno` comprueba las 240 semillas frente a 9.450 históricas del estudio, incluyendo las series 174, 180 y 186, el contraste pareado de 48 manos y la réplica independiente 148R. Una vez generados los tres grupos, `auditar.py` contrasta claves y huellas SHA-256 de películas, valores CRF de las cabeceras x264, prefijos protegidos y alineación entre perfiles, sensores y referencias. El [informe de integridad](Integridad.json) no contiene puntuaciones de los métodos. Una mano nueva del simulador sigue compartiendo familia óptica y mecanismos de generación con el desarrollo. Sin material clínico ni consulta de la reserva 2.1.5.

## Momento de la primera diferencia

El [control de prefijos](Prefijos.json) usa las 384 parejas del reto lento y compara tres momentos. Primero cambia un píxel del video decodificado. Después se comprueba cuándo se distinguen las 13 medidas centrales y cuándo se distinguen los 66 canales ópticos de entrada. Para cada ventana se usa el momento en que ya terminó de observarse, desde 0,625 a 9,875 s tras la retirada estimada. El análisis de sensores exige perfiles presentes en ambos videos y coincidencia del origen temporal. Se cuenta cualquier diferencia numérica, sin suponer que sea informativa ni suficiente para identificar el T90. El campo `differentBeforePixels` sirve para detectar diferencias prematuras de procesamiento. Las primeras diferencias fotograma a fotograma de las cuatro intervenciones por mano están en `estres/intervencion.json`, dentro del campo `details`.

### Densidad y tiempo disponible

El [diagnóstico de densidad](Densidad.json) toma las parejas con seguimiento alineado y pregunta qué señales llegaron a distinguirse al T90, a los 250 ms y a los 500 ms posteriores. Cada comparación acumula toda la información anterior a ese tiempo. Para RGB se compara la diferencia absoluta máxima en canales y posiciones sobre las ventanas posteriores a la retirada, excluyendo el fotograma de reposo. `rgb13` y `rgb127` exigen cualquier diferencia numérica. Las variantes `tenth` y `one` exigen superar 0,1 y 1 unidad RGB, respectivamente. Estos dos umbrales solo describen magnitudes, sin afectar al lector.

La partición de casos distingue entre archivos indistinguibles hasta ese instante, un primer cambio sin otra ventana cerrada desde entonces y una ventana cerrada con o sin cambio en el tejido. La comparación con `features66` incluye calidad, densidad respecto al reposo y referencias externas. Los 66 canales pueden por ello cambiar pese a que las 127 medidas RGB del tejido sean idénticas. Una diferencia puede deberse a movimiento o al códec. Contarla no demuestra que permita recuperar la fecha.

## Dependencias, paridad y familias

La ruta abreviada de [preparar.py](preparar.py) llama a las mismas funciones del comparador histórico con los mismos tamaños de lote y un hilo de PyTorch para las operaciones de inferencia y otro para la coordinación. Se conserva la separación entre confirmación y fecha. La prueba de [paridad](paridad.py) reprodujo exactamente las claves, la retirada, el índice de seguimiento, los dos relojes y la anatomía del grupo de deriva del 191 en sus 192 filas. La prueba comprueba igualdad de salidas, sin consultar sus aciertos.

Los controles de [familias](familias.py) verifican el número de tomas, las referencias entre pares, las condiciones comunes y el equilibrio por cámara y señal base o ampliada en cada banco. Comparan además las semillas, claves y huellas de los MP4 con los manifiestos del experimento continuo. Separar estas identidades evita repetir manos y archivos. El simulador, las leyes de recuperación y la biblioteca de texturas subyacentes siguen siendo compartidos.

La [auditoría temporal](prefijos197.py) compara las 38 ventanas de 250 ms con el primer píxel distinto de la película decodificada para cada intervención. Un cierre de ventana exactamente igual al instante de ese fotograma no debería incluirlo. El estudio registra cualquier diferencia anterior o simultánea y cuenta por separado las diferencias mayores de 0,01 entre los descriptores. El control tiene carácter retrospectivo y no certifica que el lector pueda anunciar resultados durante la captura.

### Disponibilidad temporal del reto lento

Se pudieron alinear 382 de las 384 parejas de perfusión. Dos carecían de seguimiento suficiente. Al llegar al T90 simulado, 28 de las 382 parejas seguían siendo visualmente idénticas. En otras 34 había al menos un píxel distinto y todavía se esperaba el cierre de la siguiente ventana. Dos parejas ya tenían una ventana cerrada sin cambios RGB del tejido. Las 318 restantes mostraban diferencias tanto con 13 posiciones como con 127.

| Parejas con al menos una diferencia | Al T90 | 250 ms después | 500 ms después |
|---|---:|---:|---:|
| Cualquier píxel del video | 354 | 375 | 380 |
| RGB de 13 posiciones centrales | 318 | 367 | 377 |
| RGB de 127 posiciones | 318 | 367 | 377 |
| 66 canales con referencias y calidad | 319 | 367 | 377 |

Los [controles de anticipación](Adelantos.json) no detectaron cambios prematuros entre las 382 parejas de perfusión ni las 380 de movimiento alineadas. En la intervención de iluminación aparecieron cambios antes de su primer píxel distinto en 184 de 382 parejas. En 170 se adelantaron más de un fotograma. El uso retrospectivo de la geometría sigue siendo una limitación que impide interpretar los cambios de los descriptores como si hubiesen estado disponibles en directo.

## Integridad de la serie 197

Las 1.920 películas tuvieron huellas SHA-256 distintas entre sí y respecto de las 71.780 huellas históricas. Se comprobó la exclusión de 9.450 semillas y 71.789 claves de tomas ya existentes. Los [grupos por familia](Familias.json) incluyen el mismo número de manos por cada combinación de cámara y nivel de contraste. La [comprobación de independencia](Separacion.json) comparó además los 576 videos del estudio continuo y los 192 del ensayo de transferencia. En ambos casos se verificaron cero coincidencias de semilla, clave y huella con el examen 197.

| Grupo | Videos | Con perfil | Pérdidas |
|---|---:|---:|---:|
| Principal | 960 | 950 | 10 |
| Deriva de color | 192 | 192 | 0 |
| Reto lento | 768 | 764 | 4 |
| Total | 1.920 | 1.906 | 14 |

Las 14 pérdidas conservan su fila original y deben formar parte del denominador de la evaluación. El análisis describe la integridad de los datos y la disponibilidad de señal en el simulador. La exactitud del lector y su posible aplicación clínica requieren evaluaciones independientes.
