# Examen 227 · 240 manos sintéticas nuevas

El diseño conserva las tres poblaciones del examen 221 para comparar métodos con la misma mezcla de casos. Cambian las manos, las películas y las claves. Dentro del directorio privado del 227 se conserva el alias técnico `173` para que las funciones históricas reconozcan la estructura de diez tomas. Los archivos nuevos se escriben en `build/ciclos222/banco`. Los manifiestos de 168, 174, 180, 186, 192, 198, 204, 210 y 216 se consultan para verificar la separación.

| Grupo | Semillas | Manos | Recuperaciones | Controles |
|---|---|---:|---:|---:|
| Principal | 12100001–12100048 y 12100101–12100148 | 96 | 384 | 576 |
| Deriva de color | 12200001–12200048 | 48 | 96 | 96 |
| Reto de 6 a menos de 8 s | 12300001–12300096 | 96 | 384 | 384 |
| Total | | 240 | 864 | 1.056 |

La unidad de comparación es la mano completa. Una misma mano aparece varias veces con iluminaciones, movimientos, recuperaciones y detenciones vinculadas. La distribución del reto lento cubre 24 subdivisiones por cámara y nivel de aumento del contraste. Los controles se mantienen aunque su video resulte idéntico al de la recuperación asociada. La ausencia de perfil se conserva en los denominadores.

## Entradas y evaluación

* `173/x.npy`, `deriva/x.npy` y `estres/x.npy` contienen los perfiles observados con las 38 ventanas y las 244 variables de campo168. Se guardan antes del enmascaramiento del lector. Para preparar el lector 154 se ponen a cero los canales 0 a 171 sobre una copia. El 178 conserva únicamente los 66 canales desde el índice 178. Los archivos `raw/{key}.npz` contienen además la matriz observada de 39 tiempos, 150 posiciones y 4 canales, o un vector vacío si no se obtuvo seguimiento.
* En cada `Lecturas.json` el campo `idx` da el índice en la matriz del grupo. Vale null si el seguimiento no produjo perfil. `onset` es la retirada estimada. `last` y `prior154` conservan las predicciones de los lectores sellados 136 y 154. El campo `diagnostic.anatomy` guarda el seguimiento anatómico. Se omiten los lectores 166 y 172 así como el cálculo de métricas.
* Los campos `T`, `start`, las semillas, las claves y los identificadores de escena son metadatos de auditoría. Se excluyen del modelo. El instante de cruce de referencia en el reloj de la película es `start + T` cuando existe. Los archivos `luz/*.npz` permiten verificar la trayectoria simulada y el color por zona con iluminación fija. Se reconstruyen independientemente de las predicciones y son exclusivos de evaluación.
* Se preservan los perfiles estimados por los lectores históricos. Restringir las ventanas de entrada no implica que el seguimiento anatómico previo sea causal desde el primer cuadro. Un análisis estrictamente en línea requiere volver a extraer el perfil sobre cada prefijo.

## Auditoría y reproducción

En una copia del repositorio con el entorno de simulación de 168, modelos, biblioteca de piel y manifiestos históricos, ejecutar `bash repetir.sh` desde esta carpeta. El guion usa el Python de investigación local o la ruta absoluta de la variable P. Las etapas se pueden solapar durante la primera generación. El código se detiene si las huellas de los resultados ya guardados no coinciden. Para una regeneración desde cero usar una copia sin el directorio temporal de este banco.

`auditar.py --diseno` comprueba las 240 semillas frente a 11.074 históricas del estudio, incluyendo las series 174, 180, 186, 192, 198, 204, 210 y 216, el contraste pareado de 48 manos y la réplica independiente 148R. Una vez generados los tres grupos, `auditar.py` contrasta claves y huellas SHA-256 de películas, valores CRF de las cabeceras x264, prefijos protegidos y alineación entre perfiles, sensores y referencias. El [informe de integridad](Integridad.json) no contiene puntuaciones de los métodos. Una mano nueva del simulador sigue compartiendo familia óptica y mecanismos de generación con el desarrollo. Sin material clínico ni consulta de la reserva 2.1.5.

## Momento de la primera diferencia

El [control de prefijos](Prefijos.json) usa las 384 parejas del reto lento y compara tres momentos. Primero cambia un píxel del video decodificado. Después se comprueba cuándo se distinguen las 13 medidas centrales y cuándo se distinguen los 66 canales ópticos de entrada. Para cada ventana se usa el momento en que ya terminó de observarse, desde 0,625 a 9,875 s tras la retirada estimada. El análisis de sensores exige perfiles presentes en ambos videos y coincidencia del origen temporal. Se cuenta cualquier diferencia numérica, sin suponer que sea informativa ni suficiente para identificar el T90. El campo `differentBeforePixels` sirve para detectar diferencias prematuras de procesamiento. Las primeras diferencias fotograma a fotograma de las cuatro intervenciones por mano están en `estres/intervencion.json`, dentro del campo `details`.

### Densidad y tiempo disponible

El [diagnóstico de densidad](Densidad.json) toma las parejas con seguimiento alineado y pregunta qué señales llegaron a distinguirse al T90, a los 250 ms y a los 500 ms posteriores. Cada comparación acumula toda la información anterior a ese tiempo. Para RGB se compara la diferencia absoluta máxima en canales y posiciones sobre las ventanas posteriores a la retirada, excluyendo el fotograma de reposo. `rgb13` y `rgb127` exigen cualquier diferencia numérica. Las variantes `tenth` y `one` exigen superar 0,1 y 1 unidad RGB, respectivamente. Estos dos umbrales solo describen magnitudes, sin afectar al lector.

La partición de casos distingue entre archivos indistinguibles hasta ese instante, un primer cambio sin otra ventana cerrada desde entonces y una ventana cerrada con o sin cambio en el tejido. La comparación con `features66` incluye calidad, densidad respecto al reposo y referencias externas. Los 66 canales pueden por ello cambiar pese a que las 127 medidas RGB del tejido sean idénticas. Una diferencia puede deberse a movimiento o al códec. Contarla no demuestra que permita recuperar la fecha.

## Dependencias, paridad y familias

La ruta abreviada de [preparar.py](preparar.py) llama a las mismas funciones del comparador histórico con los mismos tamaños de lote y un hilo de PyTorch para las operaciones de inferencia y otro para la coordinación. Se conserva la separación entre confirmación y fecha. La prueba de paridad del ciclo 197 reprodujo exactamente las claves, la retirada, el índice de seguimiento, los dos relojes y la anatomía del grupo de deriva del 191 en sus 192 filas. La prueba comprueba igualdad de salidas, sin consultar sus aciertos.

Los controles de [familias](familias.py) verifican el número de tomas, las referencias entre pares, las condiciones comunes y el equilibrio por cámara y señal base o ampliada en cada banco. Comparan además las semillas, claves y huellas de los MP4 con los manifiestos del experimento continuo. Separar estas identidades evita repetir manos y archivos. El simulador, las leyes de recuperación y la biblioteca de texturas subyacentes siguen siendo compartidos.

La [auditoría temporal](prefijos227.py) compara las 38 ventanas de 250 ms con el primer píxel distinto de la película decodificada para cada intervención. Un cierre de ventana exactamente igual al instante de ese fotograma no debería incluirlo. El estudio registra cualquier diferencia anterior o simultánea y cuenta por separado las diferencias mayores de 0,01 entre los descriptores. El control tiene carácter retrospectivo y no certifica que el lector pueda anunciar resultados durante la captura.

## Procedencia y separación

El examen incluye 96 familias principales, 48 de deriva y 96 del reto lento. La comprobación de independencia incluye los bancos históricos hasta el 221, las tres series adicionales del 192, las 48 manos de transferencia del 198 y las 64 manos de frontera del 204. Se comprueban también semillas, claves y huellas contra las 64 manos del 210 en sus tres codificaciones de frontera. Las 32 manos del reto de frontera del 216, con semillas 12000001 a 12000032, también forman parte del historial excluido. En esta ronda se reutilizan esos manifiestos únicamente para cotejar la disjunción del 227.

El generador utiliza doce procesos, cinco para el grupo principal, dos para la deriva y cinco para el reto lento. Se puede iniciar la extracción de los perfiles mientras se generan las películas. La comprobación de bordes trabaja sobre perfiles ya guardados y la inferencia espera las 960, 192 o 768 filas del grupo correspondiente. Las lecturas y los archivos de referencias por zona se publican por separado.

## Relojes históricos

[previo227.py](previo227.py) reproduce la rama de perfiles del ciclo 221 con los mismos lotes, máscaras, relojes y atlas. Se omite la preparación de pares del 180. Al completar cada `Lecturas.json` se publica el archivo correspondiente en `build/ciclos222` mediante un cambio de nombre atómico. [verificar_previos.py](verificar_previos.py) contrasta dimensiones y tipos de las 24 matrices con las del 221 y exige que las claves sigan exactamente el orden de los índices válidos en `registros.json`. También comprueba la integridad de los contenedores, valores finitos de atlas y señal, y que las entradas para `evaluar221.one` coincidan con sus registros. No puntúa a los lectores.

Para reproducir el banco con `bash repetir.sh` se requieren los manifiestos históricos, incluidas las tres codificaciones del 216, y los archivos `previo173.npz`, `previoderiva.npz` y `previoestres.npz` del examen 221 en `build/ciclos216`. Para regenerar solo los tres archivos nuevos se puede usar `bash previo.sh` después de completar los registros. Si el destino ya existe se verifica su huella antes de descartar la copia temporal.

## Control por territorio

[referencias227.py](referencias227.py) separa el pulpejo (127 puntos), el halo (8) y la falange (15) en cada pareja con perfil y origen temporal coincidente del reto lento. Compara por separado las intervenciones de perfusión, luz y movimiento de cámara. Para perfusión agrupa también por condición y acumula desde la primera ventana hasta el T90 de referencia, 250 ms después y 500 ms después. El seguimiento original se conserva, incluso si las posiciones anatómicas reconstruidas difieren entre tomas.

El [informe](Referencias.json) contabiliza diferencias RGB posteriores a la retirada, diferencias del reposo y ventanas que ya difieren antes de que se pueda usar el primer píxel distinto. Para cada región calcula por ventana la mediana de verde menos rojo y resta las medianas de las dos tomas. La magnitud sostenida es la mayor diferencia absoluta que se mantiene con igual signo en dos ventanas consecutivas, tomando la menor magnitud de las dos. Los cortes estrictos de 0,1 y 1 unidad RGB describen el cambio sin intervenir en el lector. Las columnas de coincidencia distinguen si cambia solo una referencia, ambas o ninguna. El canal de calidad queda fuera de estas cuentas.

Los cambios externos detectan sensibilidad potencial de la referencia a una intervención. El seguimiento, el códec y la geometría también pueden contribuir. Esta prueba por sí sola no identifica la causa ni cuantifica el error del T90. Los recuentos RGB combinados se cotejan con [Densidad.json](Densidad.json) y los del pulpejo con [Adelantos.json](Adelantos.json). Ejecutar `"$P" -B pruebas227.py` tras cargar `entorno.sh` para comprobar signos, umbrales, cierres temporales y separación espacial con matrices artificiales.

## Resultados de integridad del reto lento

De 384 parejas recuperación–detención, 378 tienen los dos perfiles alineados y 6 carecen de al menos uno. En el conjunto completo el video de la recuperación y el de la detención comparten los mismos píxeles hasta el T90 en 32 parejas, hasta 250 ms después en 8 y hasta 500 ms después en 4. Una sigue siendo idéntica durante todo el video. La tabla restringe el análisis a las 378 parejas alineadas. Cada fila reparte ese total en cuatro grupos excluyentes.

| Instante acumulado | Píxeles iguales | Ya cambió el video, falta cerrar la ventana | Cambio RGB en 127 puntos invisible en los 13 | Cambio visible en los 13 |
|---|---:|---:|---:|---:|
| T90 | 31 | 23 | 0 | 324 |
| T90 + 250 ms | 8 | 13 | 1 | 356 |
| T90 + 500 ms | 4 | 3 | 1 | 370 |

Al T90 el muestreo adicional no recuperó diferencias que faltaran en los 13 puntos. El tiempo de observación sí cambió lo distinguible. Entre las 54 parejas sin diferencia RGB en el pulpejo al T90, 47 ya presentaban alguna diferencia 500 ms después. Un solo píxel basta para distinguir dos grabaciones y puede no tener información útil para fechar el cruce.

| Hasta el instante indicado | Pulpejo >1 | Halo >1 | Falange >1 | Solo halo >0,1 | Solo falange >0,1 | Ambas >0,1 | Ninguna >0,1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| T90 | 93 | 62 | 21 | 52 | 21 | 140 | 165 |
| T90 + 250 ms | 118 | 69 | 27 | 65 | 23 | 165 | 125 |
| T90 + 500 ms | 145 | 88 | 31 | 75 | 32 | 191 | 80 |
| Última ventana | 307 | 247 | 104 | 32 | 4 | 335 | 7 |

Se cuenta el cambio sostenido de la mediana de verde menos rojo en las mismas 378 parejas. Las tres primeras columnas pueden solaparse. Las cuatro últimas se refieren solo a las dos referencias. La falange cambia con menor frecuencia que el halo bajo esta intervención. Cuando las dos tomas de cada pareja incluyen movimiento de cámara, las referencias superan juntas 0,1 en las 190 parejas alineadas al considerar todas las ventanas. Estas comparaciones dentro de una misma mano son dependientes.

Al cambiar solo la perfusión no hubo adelantos de los descriptores ni diferencias en el reposo. Al cambiar la luz el reposo reconstruido difirió en 204 de 378 parejas alineadas. En 164 de las 334 con alguna ventana cerrada antes o al primer píxel diferente ya cambiaban los descriptores. En 134 la diferencia se adelantó más de un fotograma. En la comparación de movimiento el reposo cambió en las 376 parejas alineadas y ninguna tenía una ventana cerrada antes del cambio de píxel. El efecto del procesamiento retrospectivo impide deducir el comportamiento durante la captura a partir de estos perfiles completos.

## Composición del banco y seguimiento

Las 240 manos incluyen 114 con guante del operador. Las 12 ausencias de perfil se concentran en el reto lento, con 8 tomas de una mano y 4 de otra, ambas sin guante. Se incluyen en los denominadores. El reparto por duración simulada permite comprobar el alcance del seguimiento antes de evaluar la decisión de emitir una cifra.

| T90 simulado | Videos | Con perfil | Sin perfil | Operador con guante |
|---|---:|---:|---:|---:|
| Menos de 4 s | 192 | 192 | 0 | 84 |
| 4 a menos de 6 s | 96 | 96 | 0 | 48 |
| 6 a menos de 8 s | 480 | 474 | 6 | 228 |
| 8 a menos de 9,5 s | 96 | 96 | 0 | 44 |
| Control sin T90 | 1.056 | 1.050 | 6 | 488 |
| Total | 1.920 | 1.908 | 12 | 892 |

Las 480 recuperaciones entre 6 y 8 s representan el 55,6 % de las 864 recuperaciones. La mezcla enfatiza ese tramo y no estima la distribución de pacientes. Las 1.920 claves corresponden a 1.919 huellas de archivo distintas porque una pareja del reto lento comparte los mismos bytes. Los [controles de familias](Familias.json), [separación](Separacion.json) y [matrices previas](Previos.json) complementan el [informe de integridad](Integridad.json).
