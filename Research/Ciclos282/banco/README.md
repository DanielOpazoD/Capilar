# Examen independiente 287

El banco conserva los tres grupos del examen 281 y cambia las 240 manos simuladas. Una misma mano aporta varias películas emparejadas para observar el efecto de intervenir en el tejido, la iluminación y el movimiento. La mano es la unidad independiente del análisis.

| Grupo | Semillas | Manos | Recuperaciones | De 6 a menos de 8 s | Controles |
|---|---|---:|---:|---:|---:|
| Principal 173 | 22100001–22100048 y 22100101–22100148 | 96 | 384 | 64 | 576 |
| Deriva | 22200001–22200048 | 48 | 96 | 32 | 96 |
| Reto lento | 22300001–22300096 | 96 | 384 | 384 | 384 |
| Total | | 240 | 864 | 480 | 1.056 |

El denominador de cobertura incluye las 864 recuperaciones, incluso si alguna carece de perfil por pérdida de seguimiento. Los controles se mantienen fuera de ese denominador. Este directorio prepara y verifica los datos sin evaluar al candidato.

## Reproducción

Desde esta carpeta, con Python 3.12, FFmpeg y los bancos históricos de Capilar disponibles localmente, ejecutar `nice -n 7 bash repetir.sh`. Se conservan los MP4, las matrices previas y el directorio de referencia `banco/luz` en `build/ciclos282` para el examen primario y en `build/ciclos282/confirmacion` para la comprobación independiente.

Las tres matrices del examen se llaman `previo173.npz`, `previoderiva.npz` y `previoestres.npz`. La confirmación tiene su propio `previoestres.npz`. En cada grupo `banco/<grupo>/Lecturas.json` mantiene todas las observaciones en orden y el campo `idx` indica la fila de la matriz cuando existe. El verificador contrasta las claves, dimensiones, tipos de datos y normalización de los 24 campos con el formato del 281. Reconstruye además el atlas con lotes de 17 frente a 48 observaciones y comprueba su igualdad exacta. Las referencias latentes de iluminación constante y las etiquetas del simulador se usan por separado para comprobar el banco.

## Separación

El guion de reproducción coteja las semillas frente al historial de 13.922 semillas, 106.077 claves y 106.734 huellas distintas. Las tres colecciones se comprueban por separado, porque una clave histórica puede tener varias codificaciones. Se verifican físicamente tanto los 1.920 MP4 del 281 como los 384 de su confirmación y las huellas de los manifiestos congelados. El cotejo visual independiente comprueba que todas las variantes de una misma mano compartan el primer fotograma a la resolución del rastreador y que este se distinga de los de otras manos. Se incluyen el 239 y su extensión, el 245, el 251 y su confirmación, el 257 y su confirmación, el 263 y su confirmación, el 269 y su confirmación, el 275 y su confirmación, el 281 y su confirmación, y los dos grupos nuevos.

El historial se amplía con el 287 antes de comprobar la nueva confirmación. Sus 48 manos de las semillas 22400001–22400048 generan 384 MP4, 192 recuperaciones de 6 a menos de 8 s y 192 controles. Se asignan 12 manos a cada combinación de cámara y contraste, con tres por intervalo de medio segundo. Los resultados de ambas pruebas se mantienen separados.

## Comparaciones dentro de cada mano

`Parejas.json` comprueba todas las combinaciones entre una recuperación y un control de la misma mano, aunque puedan tener distintas perturbaciones. Se cotejan los bytes por huella, los 150 puntos registrados con el origen temporal, los 192 descriptores del atlas por ventana y los 23 campos numéricos sin las claves. En material idéntico se exige que las entradas numéricas sean iguales. Si falta un perfil, esa combinación queda fuera del cotejo de señales.

El examen contiene 4.032 combinaciones de este tipo y la confirmación 768. Hay además un subconjunto con la misma escena, la misma intervención y el mismo principio de curva. Se trata en [Visibilidad.md](Visibilidad.md). Las parejas no constituyen observaciones independientes. Tampoco la separación técnica entre bancos de un mismo simulador establece generalización a pacientes reales.

La nueva comparación de [color alrededor del T90](Visibilidad.md#separación-del-color-alrededor-del-t90) conserva ventanas completas y registra separaciones entre los mismos pares de películas antes y después del cruce.

## Confirmación del reto lento

[ConfirmacionEntradas.json](ConfirmacionEntradas.json) registra 48 manos, 25 con guante y 23 sin guante. Sus 192 recuperaciones de 6 a menos de 8 s se comparan con 92 detenciones bruscas y 100 suaves. La mano 22400039 perdió un perfil de recuperación y uno de control. Ambos siguen en los denominadores. En 768 combinaciones de recuperación y control dentro de cada mano difieren los archivos. Las 761 combinaciones con ambos perfiles muestran también diferencias en el rastreo, el atlas y los campos numéricos.

El [cotejo visual](Escenas.json) comparó 20.544 fotogramas iniciales a la resolución del rastreador. Cada una de las 2.560 manos tiene una imagen inicial diferente que comparten todas sus variantes.

## Integridad del examen 287

[Integridad.json](Integridad.json) y [Previos.json](Previos.json) registran cuántas observaciones pudieron prepararse. La cobertura del T90 debe calcularse sobre las 864 recuperaciones.

| Grupo | Recuperaciones con perfil | Controles con perfil | Total con perfil |
|---|---:|---:|---:|
| Principal 173 | 380/384 | 568/576 | 948/960 |
| Deriva | 96/96 | 96/96 | 192/192 |
| Reto lento | 383/384 | 383/384 | 766/768 |
| Total | 859/864 | 1.047/1.056 | 1.906/1.920 |

Las 14 pérdidas de perfil se concentran en cuatro manos. Se conservaron perfiles para 477 de las 480 recuperaciones entre 6 y menos de 8 segundos. Las 1.920 claves y las 1.920 huellas de archivo son distintas y están separadas del historial verificado. En el [cotejo por parejas](Parejas.json), las 4.032 combinaciones de recuperación y control difieren en los archivos. Las 3.989 combinaciones que disponen de ambos perfiles también difieren en el rastreo, el atlas y los campos numéricos de la película completa.
