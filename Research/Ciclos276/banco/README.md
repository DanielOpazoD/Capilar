# Examen independiente 281

El banco conserva los tres grupos del examen 275 y cambia las 240 manos simuladas. Una misma mano aporta varias películas emparejadas para observar el efecto de intervenir en el tejido, la iluminación y el movimiento. La mano es la unidad independiente del análisis.

| Grupo | Semillas | Manos | Recuperaciones | De 6 a menos de 8 s | Controles |
|---|---|---:|---:|---:|---:|
| Principal 173 | 21100001–21100048 y 21100101–21100148 | 96 | 384 | 64 | 576 |
| Deriva | 21200001–21200048 | 48 | 96 | 32 | 96 |
| Reto lento | 21300001–21300096 | 96 | 384 | 384 | 384 |
| Total | | 240 | 864 | 480 | 1.056 |

El denominador de cobertura incluye las 864 recuperaciones, incluso si alguna carece de perfil por pérdida de seguimiento. Los controles se mantienen fuera de ese denominador. Este directorio prepara y verifica los datos sin evaluar al candidato.

## Reproducción

Desde esta carpeta, con Python 3.12, FFmpeg y los bancos históricos de Capilar disponibles localmente, ejecutar `nice -n 7 bash repetir.sh`. Se conservan los MP4, las matrices previas y el directorio de referencia `banco/luz` en `build/ciclos276` para el examen primario y en `build/ciclos276/confirmacion` para la comprobación independiente.

Las tres matrices del examen se llaman `previo173.npz`, `previoderiva.npz` y `previoestres.npz`. La confirmación tiene su propio `previoestres.npz`. En cada grupo `banco/<grupo>/Lecturas.json` mantiene todas las observaciones en orden y el campo `idx` indica la fila de la matriz cuando existe. El verificador contrasta las claves, dimensiones, tipos de datos y normalización de los 24 campos con el formato del 275. Reconstruye además el atlas con lotes de 17 frente a 48 observaciones y comprueba su igualdad exacta. Las referencias latentes de iluminación constante y las etiquetas del simulador se usan por separado para comprobar el banco.

## Separación

El guion de reproducción coteja las semillas frente al historial de 13.634 semillas, 103.773 claves y 104.430 huellas distintas. Las tres colecciones se comprueban por separado, porque una clave histórica puede tener varias codificaciones. Se verifican físicamente tanto los 1.920 MP4 del 275 como los 384 de su confirmación y las huellas de los manifiestos congelados. El cotejo visual independiente comprueba que todas las variantes de una misma mano compartan el primer fotograma a la resolución del rastreador y que este se distinga de los de otras manos. Se incluyen el 239 y su extensión, el 245, el 251 y su confirmación, el 257 y su confirmación, el 263 y su confirmación, el 269 y su confirmación, el 275 y su confirmación, y los dos grupos nuevos.

El historial se amplía con el 281 antes de comprobar la nueva confirmación. Sus 48 manos de las semillas 21400001–21400048 generan 384 MP4, 192 recuperaciones de 6 a menos de 8 s y 192 controles. Se asignan 12 manos a cada combinación de cámara y contraste, con tres por intervalo de medio segundo. Los resultados de ambas pruebas se mantienen separados.

## Comparaciones dentro de cada mano

`Parejas.json` comprueba todas las combinaciones entre una recuperación y un control de la misma mano, aunque puedan tener distintas perturbaciones. Se cotejan los bytes por huella, los 150 puntos registrados con el origen temporal, los 192 descriptores del atlas por ventana y los 23 campos numéricos sin las claves. En material idéntico se exige que las entradas numéricas sean iguales. Si falta un perfil, esa combinación queda fuera del cotejo de señales.

El examen contiene 4.032 combinaciones de este tipo y la confirmación 768. Hay además un subconjunto con la misma escena, la misma intervención y el mismo principio de curva. Se trata en [Visibilidad.md](Visibilidad.md). Las parejas no constituyen observaciones independientes. Tampoco la separación técnica entre bancos de un mismo simulador establece generalización a pacientes reales.

## Confirmación independiente

[ConfirmacionEntradas.json](ConfirmacionEntradas.json) documenta 48 manos, 22 con guante y 26 sin guante. Se incluyeron 192 recuperaciones de 6 a menos de 8 s, 96 detenciones bruscas y 96 suaves. Faltaron dos perfiles de la mano 21400020, una recuperación y un control. Se conservaron los dos casos en el registro y en los denominadores. Las 768 combinaciones de recuperación y control dentro de la mano son distintas al comparar los archivos. Las 761 con ambos perfiles son distintas también en el rastreo, el atlas y los campos numéricos.

La [auditoría visual](Escenas.json) verificó 18.240 fotogramas iniciales a la resolución del rastreador. Todas las variantes de cada mano comparten la misma imagen inicial y las 2.272 manos presentan imágenes iniciales diferentes.

## Integridad del examen 281

[Integridad.json](Integridad.json) y [Previos.json](Previos.json) registran las entradas disponibles antes de evaluar al lector. La cobertura del T90 se calcula sobre todas las recuperaciones, incluidas las seis que perdieron el perfil.

| Grupo | Recuperaciones con perfil | Controles con perfil | Total con perfil |
|---|---:|---:|---:|
| Principal 173 | 384/384 | 575/576 | 959/960 |
| Deriva | 92/96 | 92/96 | 184/192 |
| Reto lento | 382/384 | 382/384 | 764/768 |
| Total | 858/864 | 1.049/1.056 | 1.907/1.920 |

Las 13 ausencias se concentran en cinco manos. Se conservaron perfiles para 478 de las 480 recuperaciones entre 6 y menos de 8 segundos. Las 1.920 claves y las 1.920 huellas de archivo son distintas y están separadas del historial verificado. El [cotejo por parejas](Parejas.json) verificó 4.032 combinaciones entre una recuperación y un control, con 4.006 que tienen ambos perfiles. Estas últimas presentan diferencias en las tres representaciones numéricas de la película completa. El [estudio de visibilidad](Visibilidad.md) distingue los empates tempranos de la persistencia posterior.
