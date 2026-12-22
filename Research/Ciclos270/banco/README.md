# Examen independiente 275

El banco conserva los tres grupos del examen 269 y cambia las 240 manos simuladas. Una misma mano aporta varias películas emparejadas para observar el efecto de intervenir en el tejido, la iluminación y el movimiento. La mano es la unidad independiente del análisis.

| Grupo | Semillas | Manos | Recuperaciones | De 6 a menos de 8 s | Controles |
|---|---|---:|---:|---:|---:|
| Principal 173 | 20100001–20100048 y 20100101–20100148 | 96 | 384 | 64 | 576 |
| Deriva | 20200001–20200048 | 48 | 96 | 32 | 96 |
| Reto lento | 20300001–20300096 | 96 | 384 | 384 | 384 |
| Total | | 240 | 864 | 480 | 1.056 |

El denominador de cobertura incluye las 864 recuperaciones, incluso si alguna carece de perfil por pérdida de seguimiento. Los controles se mantienen fuera de ese denominador. Este directorio prepara y verifica los datos sin evaluar al candidato.

## Reproducción

Desde esta carpeta, con Python 3.12, FFmpeg y los bancos históricos de Capilar disponibles localmente, ejecutar `nice -n 7 bash repetir.sh`. Se conservan los MP4, las matrices previas y el directorio de referencia `banco/luz` en `build/ciclos270` para el examen primario y en `build/ciclos270/confirmacion` para la comprobación independiente.

Las tres matrices del examen se llaman `previo173.npz`, `previoderiva.npz` y `previoestres.npz`. La confirmación tiene su propio `previoestres.npz`. En cada grupo `banco/<grupo>/Lecturas.json` mantiene todas las observaciones en orden y el campo `idx` indica la fila de la matriz cuando existe. El verificador contrasta las claves, dimensiones, tipos de datos y normalización de los 24 campos con el formato del 269. Reconstruye además el atlas con lotes de 17 frente a 48 observaciones y comprueba su igualdad exacta. Las referencias latentes de iluminación constante y las etiquetas del simulador se usan por separado para comprobar el banco.

## Separación

El guion de reproducción coteja las semillas frente al historial de 13.346 semillas, 101.469 claves y 102.126 huellas distintas. Las tres colecciones se comprueban por separado, porque una clave histórica puede tener varias codificaciones. Se verifican físicamente tanto los 1.920 MP4 del 269 como los 384 de su confirmación y las huellas de los manifiestos congelados. El cotejo visual independiente comprueba que todas las variantes de una misma mano compartan el primer fotograma a la resolución del rastreador y que este se distinga de los de otras manos. Se incluyen el 239 y su extensión, el 245, el 251 y su confirmación, el 257 y su confirmación, el 263 y su confirmación, el 269 y su confirmación, y los dos grupos nuevos.

El historial se amplía con el 275 antes de comprobar la nueva confirmación. Sus 48 manos de las semillas 20400001–20400048 generan 384 MP4, 192 recuperaciones de 6 a menos de 8 s y 192 controles. Se asignan 12 manos a cada combinación de cámara y contraste, con tres por intervalo de medio segundo. Los resultados de ambas pruebas se mantienen separados.

## Comparaciones dentro de cada mano

`Parejas.json` comprueba todas las combinaciones entre una recuperación y un control de la misma mano, aunque puedan tener distintas perturbaciones. Se cotejan los bytes por huella, los 150 puntos registrados con el origen temporal, los 192 descriptores del atlas por ventana y los 23 campos numéricos sin las claves. En material idéntico se exige que las entradas numéricas sean iguales. Si falta un perfil, esa combinación queda fuera del cotejo de señales.

El examen contiene 4.032 combinaciones de este tipo y la confirmación 768. Hay además un subconjunto con la misma escena, la misma intervención y el mismo principio de curva. Se trata en [Visibilidad.md](Visibilidad.md). Las parejas no constituyen observaciones independientes. Tampoco la separación técnica entre bancos de un mismo simulador establece generalización a pacientes reales.

## Confirmación independiente

[ConfirmacionEntradas.json](ConfirmacionEntradas.json) recoge 48 manos, 21 con guante y 27 sin guante. Las 192 recuperaciones se acompañan de 84 detenciones bruscas y 108 suaves. Las ocho películas de la mano 20400033 carecen de perfil. Se conservaron en el denominador. El seguimiento queda disponible en 188 recuperaciones y 188 controles. Las 768 combinaciones entre recuperación y control de una misma mano muestran diferencias de archivo. Las 752 con ambos perfiles son distintas también en el rastreo, el atlas y los campos numéricos.

La [verificación visual](Escenas.json) comparó el primer fotograma de 15.936 MP4 a la resolución del rastreador. Las películas de cada mano comparten la misma imagen inicial y las 1.984 manos simuladas tienen imágenes iniciales diferentes.

## Integridad del examen 275

[Integridad.json](Integridad.json) y [Previos.json](Previos.json) documentan la disponibilidad de las señales antes de evaluar al lector. El denominador de la cobertura de T90 sigue incluyendo las recuperaciones sin perfil.

| Grupo | Recuperaciones con perfil | Controles con perfil | Total con perfil |
|---|---:|---:|---:|
| Principal 173 | 380/384 | 567/576 | 947/960 |
| Deriva | 94/96 | 94/96 | 188/192 |
| Reto lento | 376/384 | 376/384 | 752/768 |
| Total | 850/864 | 1.037/1.056 | 1.887/1.920 |

Las 33 películas sin perfil pertenecen a ocho manos. Se conservaron perfiles para 472 de las 480 recuperaciones de 6 a menos de 8 segundos. Las 1.920 películas tienen claves y huellas distintas sin coincidencia con el historial comprobado. El [cotejo por parejas](Parejas.json) incluye 4.032 combinaciones con archivos distintos y 3.952 con ambos perfiles disponibles. En estas últimas hubo diferencias en el rastreo, el atlas y los campos numéricos de la película completa. El [estudio de visibilidad](Visibilidad.md) muestra cuándo aparecen las primeras diferencias y qué parte de ellas sobrevive a la compresión.
