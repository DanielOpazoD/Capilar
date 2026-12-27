# Capilar 82 · Protocolo de comparación

El objetivo es medir el tiempo desde el comienzo de la retirada del operador hasta la recuperación del 90 % del color latente del pulpejo comprimido. La observación termina a los diez segundos. Se compara con el lector autónomo 81 desde el mismo archivo MP4. La propuesta nueva es retrospectiva, con emisión a los 9,90 s de la retirada estimada. Un acierto exige una cifra válida con error absoluto estrictamente inferior a 0,50 s. Un falso es cualquier cifra en un control sin cruce o emitida antes del cruce de referencia. Una cifra con error de tiempo puede ser válida y fallar el criterio de acierto.

## Intervenciones

1. Entrenar con pares de idéntico comienzo con y sin rebote, penalizando discrepancias de clasificación y de distribución temporal. En los perfiles históricos la perturbación añadida no garantiza que el original esté libre de rebote.
2. Incluir dos negativos ópticos sobre la misma detención lenta, con destello local y con una aparente recuperación cromática. Conservar detención sin efecto, nulo y actividad sin cruce.
3. Separar los parámetros de la red de admisión y los del reloj. El reloj se entrena únicamente en positivos observados. Para una fecha local dispone de dos ventanas posteriores. El clasificador, la normalización de fechas, el seguimiento y el lector completo son retrospectivos.
4. Entrenar un especialista con mayor peso a partir de cuatro segundos. Comparar las cuatro combinaciones de especialización e invariancia con tres inicializaciones apareadas por combinación. El lector nunca recibe la duración verdadera ni selecciona el experto a partir de ella.

## Partición

Se reutilizan 720 manos de entrenamiento de 81 y 100 de validación de pasos, con perturbaciones solo en perfiles. Se incorporan 40 manos nuevas con MP4 de ajuste de 82, las primeras 20 por cámara. Las otras 50 quedan para el desarrollo de la decisión. Es lícito usar para esa decisión los datos históricos de 80 y 81 ya examinados. No se reutiliza ninguna mano de examen de 82. Las semillas 3690001–3690060 y 3691001–3691060 se reservan para una única evaluación de la política congelada. Se permite generar películas y obtener perfiles sin examinar predicciones ni métricas. Ninguna selección usará la reserva 2.1.5 ni videos personales.

## Condiciones de avance

Examen de 120 manos, mitad con contraste ampliado y mitad con generador anterior. En cada mano dos cruces de distinta duración por duplicado y seis controles. Son 480 películas positivas correspondientes a 240 cruces y 720 controles. Primario lento desde 6 s, secundario desde 4 s. Exigir simultáneamente en lentos y globalmente mayor cobertura, más aciertos, error medio no mayor y fracción de aciertos entre cifras válidas no inferior. Exigir además más parejas lentas acertadas en ambas versiones, sin reducir el recuento pareado global, y ningún falso nuevo por identidad. Si faltan cifras para evaluar algún criterio, no declararlo cumplido. Medir las diferencias de tiempo entre duplicados y la sensibilidad del reloj al ocultar ventanas después de T90 + 0,50 s. Estos diagnósticos no eligen el umbral.

Los fallos de perfil quedan en el denominador. Remuestrear manos por brazo, sin contar como independientes las versiones de cada cruce. Separar los criterios descriptivos de la incertidumbre estadística. Conservación de una lectura anterior por diseño no demuestra que el nuevo método sea superior. No cambiar umbrales tras abrir el examen. La aplicación permanece sin cambios y no se infiere rendimiento clínico.
