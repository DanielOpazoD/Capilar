# Examen independiente 263

El banco conserva los tres grupos del examen 257 y cambia las 240 manos simuladas. Una misma mano aporta varias películas emparejadas para observar el efecto de intervenir en el tejido, la iluminación y el movimiento. La mano es la unidad independiente del análisis.

| Grupo | Semillas | Manos | Recuperaciones | De 6 a menos de 8 s | Controles |
|---|---|---:|---:|---:|---:|
| Principal 173 | 18100001–18100048 y 18100101–18100148 | 96 | 384 | 64 | 576 |
| Deriva | 18200001–18200048 | 48 | 96 | 32 | 96 |
| Reto lento | 18300001–18300096 | 96 | 384 | 384 | 384 |
| Total | | 240 | 864 | 480 | 1.056 |

El denominador de cobertura incluye las 864 recuperaciones, incluso si alguna carece de perfil por pérdida de seguimiento. Los controles se mantienen fuera de ese denominador. Este directorio prepara y verifica los datos sin evaluar al candidato.

## Reproducción

Desde esta carpeta, con Python 3.12, FFmpeg y los bancos históricos de Capilar disponibles localmente, ejecutar `nice -n 7 bash repetir.sh`. Se conservan los MP4, las matrices previas y el directorio de referencia `banco/luz` en `build/ciclos258` para el examen primario y en `build/ciclos258/confirmacion` para la comprobación independiente.

Las tres matrices del examen se llaman `previo173.npz`, `previoderiva.npz` y `previoestres.npz`. La confirmación tiene su propio `previoestres.npz`. En cada grupo `banco/<grupo>/Lecturas.json` mantiene todas las observaciones en orden y el campo `idx` indica la fila de la matriz cuando existe. El verificador contrasta las claves, dimensiones, tipos de datos y normalización de los 24 campos con el formato del 257. Reconstruye además el atlas con lotes de 17 frente a 48 observaciones y comprueba su igualdad exacta. Las referencias latentes de iluminación constante y las etiquetas del simulador se usan por separado para comprobar el banco.

## Separación

El guion de reproducción coteja las semillas frente al historial de 12.770 semillas, 96.861 claves y 97.520 huellas distintas. Las tres colecciones se comprueban por separado, porque una clave histórica puede tener varias codificaciones. Se verifican físicamente tanto los 1.920 MP4 del 257 como los 384 de su confirmación y las huellas de los manifiestos congelados. El cotejo visual independiente comprueba que todas las variantes de una misma mano compartan el primer fotograma a la resolución del rastreador y que este se distinga de los de otras manos. Se incluyen el 239 y su extensión, el 245, el 251 y su confirmación, el 257 y su confirmación, y los dos grupos nuevos.

El historial se amplía con el 263 antes de comprobar la nueva confirmación. Sus 48 manos de las semillas 18400001–18400048 generan 384 MP4, 192 recuperaciones de 6 a menos de 8 s y 192 controles. Se asignan 12 manos a cada combinación de cámara y contraste, con tres por intervalo de medio segundo. Los resultados de ambas pruebas se mantienen separados.

## Comparaciones dentro de cada mano

`Parejas.json` comprueba todas las combinaciones entre una recuperación y un control de la misma mano, aunque puedan tener distintas perturbaciones. Se cotejan los bytes por huella, los 150 puntos registrados con el origen temporal, los 192 descriptores del atlas por ventana y los 23 campos numéricos sin las claves. En material idéntico se exige que las entradas numéricas sean iguales. Si falta un perfil, esa combinación queda fuera del cotejo de señales.

El examen contiene 4.032 combinaciones de este tipo y la confirmación 768. Hay además un subconjunto con la misma escena, la misma intervención y el mismo principio de curva. Se trata en [Movimiento.md](Movimiento.md). Las parejas no constituyen observaciones independientes. Tampoco la separación técnica entre bancos de un mismo simulador establece generalización a pacientes reales.

## Confirmación independiente

[ConfirmacionEntradas.json](ConfirmacionEntradas.json) registra las 48 manos nuevas con 384 perfiles completos. Incluye 26 manos con guante y 22 sin guante, 192 recuperaciones, 96 detenciones bruscas y 96 suaves. Ninguna de las 768 combinaciones de recuperación y control de la misma mano resultó idéntica al comparar la película completa, el rastreo, el atlas o el conjunto de campos numéricos.

En la [verificación visual](Escenas.json) se decodificaron los primeros fotogramas de 11.328 MP4. Las variantes de cada mano empiezan con la misma imagen de reposo a la resolución del rastreador y las 1.408 manos presentan primeras imágenes diferentes. Esta comprobación incluye las dos cohortes nuevas y las dos del 257.

## Integridad del examen principal

[Integridad.json](Integridad.json) y [Previos.json](Previos.json) registran las entradas disponibles para el lector. La fracción de perfiles describe la extracción de señal. La cobertura de T90 se debe evaluar sobre todas las recuperaciones, incluidas aquellas sin perfil.

| Grupo | Recuperaciones con perfil | Controles con perfil | Total con perfil |
|---|---:|---:|---:|
| Principal 173 | 380/384 | 569/576 | 949/960 |
| Deriva | 96/96 | 96/96 | 192/192 |
| Reto lento | 384/384 | 384/384 | 768/768 |
| Total | 860/864 | 1.049/1.056 | 1.909/1.920 |

Las once ausencias de perfil corresponden a dos manos con guante, una película de la 18100023 y diez de la 18100125. Se conservan perfiles para las 480 recuperaciones de 6 a menos de 8 s. El [cotejo por parejas](Parejas.json) confirmó 4.032 combinaciones con archivos distintos, 4.004 con ambos perfiles y ninguna coincidencia completa en las tres representaciones numéricas comparadas. Los 1.920 MP4 tienen huellas distintas sin superposición de semilla, clave o huella con el historial verificado.
