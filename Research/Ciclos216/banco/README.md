# Examen 221 · 240 manos sintéticas nuevas

El diseño conserva las tres poblaciones del examen 215 para comparar métodos con la misma mezcla de casos. Cambian las manos, las películas y las claves. Dentro del directorio privado del 221 se conserva el alias técnico `173` para que las funciones históricas reconozcan la estructura de diez tomas. Los archivos nuevos se escriben en `build/ciclos216/banco`. Los manifiestos de 168, 174, 180, 186, 192, 198, 204 y 210 se consultan para verificar la separación.

| Grupo | Semillas | Manos | Recuperaciones | Controles |
|---|---|---:|---:|---:|
| Principal | 11700001–11700048 y 11700101–11700148 | 96 | 384 | 576 |
| Deriva de color | 11800001–11800048 | 48 | 96 | 96 |
| Reto de 6 a menos de 8 s | 11900001–11900096 | 96 | 384 | 384 |
| Total | | 240 | 864 | 1.056 |

La unidad de comparación es la mano completa. Una misma mano aparece varias veces con iluminaciones, movimientos, recuperaciones y detenciones vinculadas. La distribución del reto lento cubre 24 subdivisiones por cámara y nivel de aumento del contraste. Los controles se mantienen aunque su video resulte idéntico al de la recuperación asociada. La ausencia de perfil se conserva en los denominadores.

## Entradas y evaluación

* `173/x.npy`, `deriva/x.npy` y `estres/x.npy` contienen los perfiles observados con las 38 ventanas y las 244 variables de campo168. Se guardan antes del enmascaramiento del lector. Para preparar el lector 154 se ponen a cero los canales 0 a 171 sobre una copia. El 178 conserva únicamente los 66 canales desde el índice 178. Los archivos `raw/{key}.npz` contienen además la matriz observada de 39 tiempos, 150 posiciones y 4 canales, o un vector vacío si no se obtuvo seguimiento.
* En cada `Lecturas.json` el campo `idx` da el índice en la matriz del grupo. Vale null si el seguimiento no produjo perfil. `onset` es la retirada estimada. `last` y `prior154` conservan las predicciones de los lectores sellados 136 y 154. El campo `diagnostic.anatomy` guarda el seguimiento anatómico. Se omiten los lectores 166 y 172 así como el cálculo de métricas.
* Los campos `T`, `start`, las semillas, las claves y los identificadores de escena son metadatos de auditoría. Se excluyen del modelo. El instante de cruce de referencia en el reloj de la película es `start + T` cuando existe. Los archivos `luz/*.npz` permiten verificar la trayectoria simulada y el color por zona con iluminación fija. Se reconstruyen independientemente de las predicciones y son exclusivos de evaluación.
* Se preservan los perfiles estimados por los lectores históricos. Restringir las ventanas de entrada no implica que el seguimiento anatómico previo sea causal desde el primer cuadro. Un análisis estrictamente en línea requiere volver a extraer el perfil sobre cada prefijo.

## Auditoría y reproducción

En una copia del repositorio con el entorno de simulación de 168, modelos, biblioteca de piel y manifiestos históricos, ejecutar `bash repetir.sh` desde esta carpeta. El guion usa el Python de investigación local o la ruta absoluta de la variable P. Las etapas se pueden solapar durante la primera generación. El código se detiene si las huellas de los resultados ya guardados no coinciden. Para una regeneración desde cero usar una copia sin el directorio temporal de este banco.

`auditar.py --diseno` comprueba las 240 semillas frente a 10.802 históricas del estudio, incluyendo las series 174, 180, 186, 192, 198, 204 y 210, el contraste pareado de 48 manos y la réplica independiente 148R. Una vez generados los tres grupos, `auditar.py` contrasta claves y huellas SHA-256 de películas, valores CRF de las cabeceras x264, prefijos protegidos y alineación entre perfiles, sensores y referencias. El [informe de integridad](Integridad.json) no contiene puntuaciones de los métodos. Una mano nueva del simulador sigue compartiendo familia óptica y mecanismos de generación con el desarrollo. Sin material clínico ni consulta de la reserva 2.1.5.

## Momento de la primera diferencia

El [control de prefijos](Prefijos.json) usa las 384 parejas del reto lento y compara tres momentos. Primero cambia un píxel del video decodificado. Después se comprueba cuándo se distinguen las 13 medidas centrales y cuándo se distinguen los 66 canales ópticos de entrada. Para cada ventana se usa el momento en que ya terminó de observarse, desde 0,625 a 9,875 s tras la retirada estimada. El análisis de sensores exige perfiles presentes en ambos videos y coincidencia del origen temporal. Se cuenta cualquier diferencia numérica, sin suponer que sea informativa ni suficiente para identificar el T90. El campo `differentBeforePixels` sirve para detectar diferencias prematuras de procesamiento. Las primeras diferencias fotograma a fotograma de las cuatro intervenciones por mano están en `estres/intervencion.json`, dentro del campo `details`.

### Densidad y tiempo disponible

El [diagnóstico de densidad](Densidad.json) toma las parejas con seguimiento alineado y pregunta qué señales llegaron a distinguirse al T90, a los 250 ms y a los 500 ms posteriores. Cada comparación acumula toda la información anterior a ese tiempo. Para RGB se compara la diferencia absoluta máxima en canales y posiciones sobre las ventanas posteriores a la retirada, excluyendo el fotograma de reposo. `rgb13` y `rgb127` exigen cualquier diferencia numérica. Las variantes `tenth` y `one` exigen superar 0,1 y 1 unidad RGB, respectivamente. Estos dos umbrales solo describen magnitudes, sin afectar al lector.

La partición de casos distingue entre archivos indistinguibles hasta ese instante, un primer cambio sin otra ventana cerrada desde entonces y una ventana cerrada con o sin cambio en el tejido. La comparación con `features66` incluye calidad, densidad respecto al reposo y referencias externas. Los 66 canales pueden por ello cambiar pese a que las 127 medidas RGB del tejido sean idénticas. Una diferencia puede deberse a movimiento o al códec. Contarla no demuestra que permita recuperar la fecha.

## Dependencias, paridad y familias

La ruta abreviada de [preparar.py](preparar.py) llama a las mismas funciones del comparador histórico con los mismos tamaños de lote y un hilo de PyTorch para las operaciones de inferencia y otro para la coordinación. Se conserva la separación entre confirmación y fecha. La prueba de paridad del ciclo 197 reprodujo exactamente las claves, la retirada, el índice de seguimiento, los dos relojes y la anatomía del grupo de deriva del 191 en sus 192 filas. La prueba comprueba igualdad de salidas, sin consultar sus aciertos.

Los controles de [familias](familias.py) verifican el número de tomas, las referencias entre pares, las condiciones comunes y el equilibrio por cámara y señal base o ampliada en cada banco. Comparan además las semillas, claves y huellas de los MP4 con los manifiestos del experimento continuo. Separar estas identidades evita repetir manos y archivos. El simulador, las leyes de recuperación y la biblioteca de texturas subyacentes siguen siendo compartidos.

La [auditoría temporal](prefijos221.py) compara las 38 ventanas de 250 ms con el primer píxel distinto de la película decodificada para cada intervención. Un cierre de ventana exactamente igual al instante de ese fotograma no debería incluirlo. El estudio registra cualquier diferencia anterior o simultánea y cuenta por separado las diferencias mayores de 0,01 entre los descriptores. El control tiene carácter retrospectivo y no certifica que el lector pueda anunciar resultados durante la captura.

## Procedencia y separación

El examen incluye 96 familias principales, 48 de deriva y 96 del reto lento. La comprobación de independencia incluye los bancos históricos hasta el 215, las tres series adicionales del 192, las 48 manos de transferencia del 198 y las 64 manos de frontera del 204. Se comprueban también semillas, claves y huellas contra las 64 manos del 210 en sus tres codificaciones de frontera. Se reservan las semillas 12000001 a 12000032 para el nuevo reto del 216.

El generador utiliza doce procesos, cinco para el grupo principal, dos para la deriva y cinco para el reto lento. Se puede iniciar la extracción de los perfiles mientras se generan las películas. La comprobación de bordes trabaja sobre perfiles ya guardados y la inferencia espera las 960, 192 o 768 filas del grupo correspondiente. Las lecturas y los archivos de referencias por zona se publican por separado.

## Relojes históricos

[previo221.py](previo221.py) reproduce la rama de perfiles del ciclo 215 con los mismos lotes, máscaras, relojes y atlas. Se omite la preparación de pares del 180. Al completar cada `Lecturas.json` se publica el archivo correspondiente en `build/ciclos216` mediante un cambio de nombre atómico. [verificar_previos.py](verificar_previos.py) contrasta dimensiones y tipos de las 24 matrices con las del 215 y exige que las claves sigan exactamente el orden de los índices válidos en `registros.json`. Esta comprobación usa la integridad de los contenedores, sus cabeceras y las claves. No puntúa a los lectores.

Para reproducir el banco con `bash repetir.sh` se requieren los tres manifiestos de la prueba de frontera del 216 y los archivos `previo173.npz`, `previoderiva.npz` y `previoestres.npz` del 210. Para regenerar solo los tres archivos nuevos se puede usar `bash previo.sh` después de completar los registros. Si el destino ya existe se verifica su huella antes de descartar la copia temporal.

## Integridad del banco 221

Se verificaron 240 manos sintéticas y 1.920 claves, sin coincidencias con las 10.802 semillas, 81.085 claves y 81.517 huellas de MP4 anteriores. El [control de familias](Familias.json) conserva juntas las variantes de cada mano. La [comparación de los manifiestos](Separacion.json) comprueba también el aislamiento de las tres codificaciones del reto de frontera del 216.

| Grupo | Videos | Perfiles presentes | Filas sin perfil | MP4 con huella distinta |
|---|---:|---:|---:|---:|
| Principal | 960 | 958 | 2 | 960 |
| Deriva de color | 192 | 192 | 0 | 192 |
| Reto de 6 a menos de 8 s | 768 | 768 | 0 | 766 |
| Total | 1.920 | 1.918 | 2 | 1.918 |

Son dos circunstancias independientes. En el principal se conservan dos filas sin perfil. En el reto lento, dos parejas del brazo limpio contienen la misma película comprimida para recuperación y detención. Las cuatro filas tienen perfil. Un lector que observe solo ese MP4 carece de información para distinguir los dos miembros de cada pareja. El banco conserva ambos y comprueba que las entradas sean iguales.

Los tres archivos de [relojes históricos](Previos.json) se generaron sobre los perfiles disponibles. Para medir cobertura hay que recuperar las filas sin perfil y contar las 1.920 tomas, con la mano como unidad de agrupación.

### Controles temporales de las entradas

[Adelantos.json](Adelantos.json) compara los perfiles retrospectivos de 384 parejas por intervención, correspondientes a 96 manos en el reto lento. El reposo estimado se compara por separado en 127 posiciones. Las ventanas posteriores solo se pueden comparar si al menos una se había cerrado antes de que se observara el primer cambio de píxel.

| Intervención | Reposo distinto | Con ventana comparable | Diferencias prematuras de RGB | Diferencias prematuras en los 66 canales |
|---|---:|---:|---:|---:|
| Perfusión | 0/384 | 384 | 0/384 | 0/384 |
| Luz | 268/384 | 314 | 206/314 | 206/314 |
| Movimiento de cámara | 384/384 | 0 | Sin comparación | Sin comparación |

La estimación retrospectiva de reposo puede cambiar al variar la luz o el movimiento posterior, aun cuando el comienzo del video sea idéntico. En luz, 62 de las 70 parejas sin ventana comparable ya tenían distinto reposo estimado. Para comprobar que el lector funciona durante la grabación habría que repetir el seguimiento en prefijos truncados. Estos controles de las entradas no miden el efecto sobre el T90 ni acreditan rendimiento clínico.
