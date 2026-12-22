# Examen independiente 257

El banco conserva los tres grupos del examen 251 y cambia las 240 manos simuladas. Una misma mano aporta varias películas emparejadas para observar el efecto de intervenir en el tejido, la iluminación y el movimiento. La mano es la unidad independiente del análisis.

| Grupo | Semillas | Manos | Recuperaciones | De 6 a menos de 8 s | Controles |
|---|---|---:|---:|---:|---:|
| Principal 173 | 17100001–17100048 y 17100101–17100148 | 96 | 384 | 64 | 576 |
| Deriva | 17200001–17200048 | 48 | 96 | 32 | 96 |
| Reto lento | 17300001–17300096 | 96 | 384 | 384 | 384 |
| Total | | 240 | 864 | 480 | 1.056 |

El denominador de cobertura incluye las 864 recuperaciones, incluso si alguna carece de perfil por pérdida de seguimiento. Los controles se mantienen fuera de ese denominador. Este directorio prepara y verifica los datos sin evaluar al candidato.

## Reproducción

Desde esta carpeta, con Python 3.12, FFmpeg y los bancos históricos de Capilar disponibles localmente, ejecutar `nice -n 5 bash repetir.sh`. Se conservan los MP4, las matrices previas y el directorio de referencia `banco/luz` en `build/ciclos252` para el examen primario y en `build/ciclos252/confirmacion` para la comprobación independiente.

Las tres matrices del examen se llaman `previo173.npz`, `previoderiva.npz` y `previoestres.npz`. La confirmación tiene su propio `previoestres.npz`. En cada grupo `banco/<grupo>/Lecturas.json` mantiene todas las observaciones en orden y el campo `idx` indica la fila de la matriz cuando existe. El verificador contrasta las claves, dimensiones, tipos de datos y normalización de los 24 campos con el formato del 251. Reconstruye además el atlas con lotes de 17 frente a 48 observaciones y comprueba su igualdad exacta. Las referencias latentes de iluminación constante y las etiquetas del simulador se usan por separado para comprobar el banco.

## Separación

El guion de reproducción coteja las semillas frente al historial de 12.482 semillas, 94.557 claves y 95.216 huellas distintas. Las tres colecciones se comprueban por separado, porque una clave histórica puede tener varias codificaciones. Se verifican físicamente tanto los 1.920 MP4 del 251 como los 384 de su confirmación y las huellas de los manifiestos congelados. El cotejo visual independiente comprueba que todas las variantes de una misma mano compartan el primer fotograma a la resolución del rastreador y que este se distinga de los de otras manos. Se incluyen el 239 y su extensión, el 245, el 251 y su confirmación, y los dos grupos nuevos.

El historial se amplía con el 257 antes de comprobar la nueva confirmación. Sus 48 manos de las semillas 17400001–17400048 generan 384 MP4, 192 recuperaciones de 6 a menos de 8 s y 192 controles. Se asignan 12 manos a cada combinación de cámara y contraste, con tres por intervalo de medio segundo. Los resultados de ambas pruebas se mantienen separados.

## Comparaciones dentro de cada mano

`Parejas.json` comprueba todas las combinaciones entre una recuperación y un control de la misma mano, aunque puedan tener distintas perturbaciones. Se cotejan los bytes por huella, los 150 puntos registrados con el origen temporal, los 192 descriptores del atlas por ventana y los 23 campos numéricos sin las claves. En material idéntico se exige que las entradas numéricas sean iguales. Si falta un perfil, esa combinación queda fuera del cotejo de señales.

El examen contiene 4.032 combinaciones de este tipo y la confirmación 768. Hay además un subconjunto con la misma escena, la misma intervención y el mismo principio de curva. Se trata en [Gemelos.md](Gemelos.md). Las parejas no constituyen observaciones independientes. Tampoco la separación técnica entre bancos de un mismo simulador establece generalización a pacientes reales.

## Comprobación independiente de 48 manos

[ConfirmacionEntradas.json](ConfirmacionEntradas.json) recoge las 384 películas con perfil, 23 manos con guante y 25 sin guante. Los 192 controles incluyen 132 detenciones bruscas y 60 suaves. La comparación de las 768 combinaciones de recuperación y control dentro de la misma mano encontró diferencias en las cuatro representaciones estudiadas. La separación por semilla, clave y huella incluye el examen 257.

## Integridad del examen 257

[Integridad.json](Integridad.json) y [Previos.json](Previos.json) documentan la disponibilidad de señales. Las ausencias de perfil se concentran en cinco manos. La tabla cuenta películas que disponen de un perfil de entrada. La cobertura del T90 requiere además que el lector emita una estimación.

| Grupo | Recuperaciones con perfil | Controles con perfil | Total con perfil |
|---|---:|---:|---:|
| Principal 173 | 372/384 | 559/576 | 931/960 |
| Deriva | 94/96 | 94/96 | 188/192 |
| Reto lento | 382/384 | 382/384 | 764/768 |
| Total | 848/864 | 1.035/1.056 | 1.883/1.920 |

Las recuperaciones de 6 a menos de 8 s conservan 476 de 480 perfiles. El [cotejo por parejas](Parejas.json) encontró 4.032 combinaciones con MP4 distintos y 3.944 con ambos perfiles disponibles. En estas últimas siempre hubo diferencias en cada representación completa. En ciertos casos la diferencia aparece bastante después del T90, como muestra el [desglose temporal](Gemelos.md).

El [cotejo visual](Escenas.json) encontró 1.120 fotogramas iniciales distintos para 1.120 manos en 9.024 películas, incluidas ambas confirmaciones. El banco principal tiene 1.920 huellas de video distintas y ninguna coincidencia de semilla, clave o huella con el historial comprobado.
