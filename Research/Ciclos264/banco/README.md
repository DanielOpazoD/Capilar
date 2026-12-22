# Examen independiente 269

El banco conserva los tres grupos del examen 263 y cambia las 240 manos simuladas. Una misma mano aporta varias películas emparejadas para observar el efecto de intervenir en el tejido, la iluminación y el movimiento. La mano es la unidad independiente del análisis.

| Grupo | Semillas | Manos | Recuperaciones | De 6 a menos de 8 s | Controles |
|---|---|---:|---:|---:|---:|
| Principal 173 | 19100001–19100048 y 19100101–19100148 | 96 | 384 | 64 | 576 |
| Deriva | 19200001–19200048 | 48 | 96 | 32 | 96 |
| Reto lento | 19300001–19300096 | 96 | 384 | 384 | 384 |
| Total | | 240 | 864 | 480 | 1.056 |

El denominador de cobertura incluye las 864 recuperaciones, incluso si alguna carece de perfil por pérdida de seguimiento. Los controles se mantienen fuera de ese denominador. Este directorio prepara y verifica los datos sin evaluar al candidato.

## Reproducción

Desde esta carpeta, con Python 3.12, FFmpeg y los bancos históricos de Capilar disponibles localmente, ejecutar `nice -n 7 bash repetir.sh`. Se conservan los MP4, las matrices previas y el directorio de referencia `banco/luz` en `build/ciclos264` para el examen primario y en `build/ciclos264/confirmacion` para la comprobación independiente.

Las tres matrices del examen se llaman `previo173.npz`, `previoderiva.npz` y `previoestres.npz`. La confirmación tiene su propio `previoestres.npz`. En cada grupo `banco/<grupo>/Lecturas.json` mantiene todas las observaciones en orden y el campo `idx` indica la fila de la matriz cuando existe. El verificador contrasta las claves, dimensiones, tipos de datos y normalización de los 24 campos con el formato del 263. Reconstruye además el atlas con lotes de 17 frente a 48 observaciones y comprueba su igualdad exacta. Las referencias latentes de iluminación constante y las etiquetas del simulador se usan por separado para comprobar el banco.

## Separación

El guion de reproducción coteja las semillas frente al historial de 13.058 semillas, 99.165 claves y 99.824 huellas distintas. Las tres colecciones se comprueban por separado, porque una clave histórica puede tener varias codificaciones. Se verifican físicamente tanto los 1.920 MP4 del 263 como los 384 de su confirmación y las huellas de los manifiestos congelados. El cotejo visual independiente comprueba que todas las variantes de una misma mano compartan el primer fotograma a la resolución del rastreador y que este se distinga de los de otras manos. Se incluyen el 239 y su extensión, el 245, el 251 y su confirmación, el 257 y su confirmación, el 263 y su confirmación, y los dos grupos nuevos.

El historial se amplía con el 269 antes de comprobar la nueva confirmación. Sus 48 manos de las semillas 19400001–19400048 generan 384 MP4, 192 recuperaciones de 6 a menos de 8 s y 192 controles. Se asignan 12 manos a cada combinación de cámara y contraste, con tres por intervalo de medio segundo. Los resultados de ambas pruebas se mantienen separados.

## Comparaciones dentro de cada mano

`Parejas.json` comprueba todas las combinaciones entre una recuperación y un control de la misma mano, aunque puedan tener distintas perturbaciones. Se cotejan los bytes por huella, los 150 puntos registrados con el origen temporal, los 192 descriptores del atlas por ventana y los 23 campos numéricos sin las claves. En material idéntico se exige que las entradas numéricas sean iguales. Si falta un perfil, esa combinación queda fuera del cotejo de señales.

El examen contiene 4.032 combinaciones de este tipo y la confirmación 768. Hay además un subconjunto con la misma escena, la misma intervención y el mismo principio de curva. Se trata en [Visibilidad.md](Visibilidad.md). Las parejas no constituyen observaciones independientes. Tampoco la separación técnica entre bancos de un mismo simulador establece generalización a pacientes reales.

## Confirmación independiente

[ConfirmacionEntradas.json](ConfirmacionEntradas.json) registra las 48 manos nuevas con 384 perfiles completos. Incluye 20 manos con guante y 28 sin guante, 192 recuperaciones, 96 detenciones bruscas y 96 suaves. Las 768 combinaciones entre recuperación y control de una misma mano tienen diferencias en el archivo completo, el rastreo, el atlas y el conjunto de campos numéricos.

En el [cotejo visual](Escenas.json) se decodificó el primer fotograma de 13.632 MP4. A la resolución del rastreador, las variantes de cada mano comparten la misma imagen inicial. Las 1.696 manos tienen imágenes iniciales distintas. Esta comprobación incluye tanto los bancos principal y confirmatorio del 263 como los del 269.

## Integridad del examen 269

[Integridad.json](Integridad.json) y [Previos.json](Previos.json) registran las entradas disponibles para el lector. Los perfiles disponibles indican cuántas películas conservaron la señal de entrada. El denominador de cobertura de T90 sigue incluyendo los videos sin perfil.

| Grupo | Recuperaciones con perfil | Controles con perfil | Total con perfil |
|---|---:|---:|---:|
| Principal 173 | 384/384 | 576/576 | 960/960 |
| Deriva | 94/96 | 94/96 | 188/192 |
| Reto lento | 380/384 | 380/384 | 760/768 |
| Total | 858/864 | 1.050/1.056 | 1.908/1.920 |

Las doce pérdidas de perfil corresponden a cuatro películas por cada mano 19200012, 19300045 y 19300070. En las recuperaciones de 6 a menos de 8 s hay 474 perfiles de 480. El [cotejo por parejas](Parejas.json) incluye 4.032 combinaciones de recuperación y control con 4.004 que disponen de ambos perfiles.

Los 1.920 videos tienen claves distintas y 1.918 huellas diferentes. Las posiciones 0 y 1 de las manos 19300005 y 19300033 tienen, dentro de cada pareja, idénticos bytes de MP4, registros de seguimiento, atlas y campos numéricos. Ambas parejas completas y sus etiquetas originales permanecen en el examen. No hay coincidencias de semillas, claves ni huellas con el historial verificado. La [auditoría de visibilidad](Visibilidad.md) muestra cómo cambian las dos parejas al recodificar los mismos cuadros RGB con menor compresión.
