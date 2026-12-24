# Capilar 436 · Huella visual de dos desenlaces

## Pregunta

¿Qué parte de la diferencia entre alcanzar el 90 % y permanecer por debajo del 90 % sobrevive a la compresión? Se comparan dos películas de la misma escena con distinto desenlace simulado. El lector individual recibe una sola película. Las parejas y los tiempos reales del simulador se usan exclusivamente para la auditoría.

## Diseño

El examen comprende las manos 31007001 a 31007024 y la réplica las manos 31008001 a 31008024. Ambas series son sintéticas y proceden del mismo simulador. Se repite el calendario de 430 con manos distintas. Los resultados de lectores diferentes deben compararse en las mismas películas.

El T90 es el primer cuadro que alcanza el 90 % de recuperación desde el comienzo de la retirada. Se simulan 10 s tras la retirada a 30 Hz. El lector puede observar hasta 9,90 s. Todas las posiciones del cuadro 234 al 246 se incluyen como tiempos de cruce de distintas manos. Hay 13 manos y 104 recuperaciones entre 7,80 y 8,20 s.

Cada mano aporta dos familias de curva, Hill y doble, con llegada al 90 % o detención previa. El tope de detención es de 88 %, 89 %, 89,5 % o 89,9 %, con tres manos por tope en cada banda temporal. La quinta variante es un control sin evento. Cada variante se simula con luz estable y en descenso. Una de las dos luces lleva movimiento añadido. La asignación se equilibra entre manos. La comparación dentro de una mano no permite separar directamente luz y movimiento. Cada escena se codifica dos veces en H.264 a partir de la misma entrada RGB, en CRF 18 y en CRF 28. La cifra mayor implica más compresión en esta prueba.

Las detenciones y controles sin evento se agrupan por el T90 de la llegada correspondiente y carecen de T90 propio. El guante pertenece al operador. Las veinte películas por mano son dependientes.

| Serie | T90 simulado | Manos | Con guante | Llegadas | Detenciones | Sin evento |
|---|---|---:|---:|---:|---:|---:|
| Examen | 2 a <6 s | 6 | 1 | 48 | 48 | 24 |
| Examen | 6 a <7 s | 6 | 3 | 48 | 48 | 24 |
| Examen | 7 a <8 s | 6 | 3 | 48 | 48 | 24 |
| Examen | 8 a 8,5 s | 6 | 3 | 48 | 48 | 24 |
| Réplica | 2 a <6 s | 6 | 3 | 48 | 48 | 24 |
| Réplica | 6 a <7 s | 6 | 3 | 48 | 48 | 24 |
| Réplica | 7 a <8 s | 6 | 3 | 48 | 48 | 24 |
| Réplica | 8 a 8,5 s | 6 | 2 | 48 | 48 | 24 |
| Total | 2 a 8,5 s | 48 | 21 | 384 | 384 | 192 |

## Control de identidad

La [auditoría](Banco436b.json) comprobó 240 originales y 480 entradas RGB al codificador. No se comparten semillas, claves o MP4 con los 14.504 registros de las tablas de 370 a 430 ni con los 144 del desafío 406. Se compararon también los RGB originales y ajustados de las evaluaciones 412, 418, 424 y 430, de los bancos de entrenamiento 409 y 415 y de los lotes de velocidad 412, 418, 424 y 430.

Hay 960 grabaciones, 956 MP4 distintos y 956 flujos YUV distintos. Se comprobó el formato YUV 4:2:0 a 30 Hz, el número de cuadros y la marca temporal de cada cuadro. La huella del conjunto ordenado de claves y huellas YUV es `6487096fca664edebacd3d7507e0e3ca3a8e597e8961c77ddda2b0fbcd0d65dc`. Se retienen todas las observaciones.

Estas cuatro parejas comparten todos sus cuadros. Un lector determinista que solo observa la película y evita falsos positivos en estos controles debe abstenerse en las cuatro recuperaciones correspondientes. Eso fija un máximo teórico de 380 de 384 llegadas para este banco, incluso con acceso a los 10 s completos.

| Mano | T90 | Tope del control | Curva | Luz | CRF | Clave de llegada | Clave de control |
|---|---:|---:|---|---|---:|---|---|
| 31007011 | 7,667 s | 88,0 % | doble | En descenso | 28 | `94d568089c3e5d7fec33a076` | `5559c2d3243fb6f096189634` |
| 31008012 | 8,233 s | 89,9 % | Hill | En descenso | 28 | `c041500289e214f36132b380` | `d02b9d8f788cf453bb1d81b4` |
| 31008012 | 8,233 s | 89,9 % | doble | Estable | 28 | `e485f00479ad137d77eeb2a9` | `481bd4927f4ef150b8c528bd` |
| 31008012 | 8,233 s | 89,9 % | doble | En descenso | 28 | `99215fa64806f3f1f71464a5` | `33c255a6b1be07ade1b3286a` |

## Disponibilidad de diferencias entre las dos películas

El [informe por pareja](Pixeles436b.json) compara las 384 recuperaciones con los controles detenidos correspondientes. Se cuenta el primer cuadro que difiere en cualquier muestra de la imagen. La tabla muestra cuántas parejas permanecieron idénticas desde el primer cuadro hasta el instante indicado, ambos inclusive. Los 9,90 s se cuentan desde la retirada. Cada combinación de banda y compresión aporta 48 parejas.

| T90 de la llegada | CRF | Hasta T90 | Hasta T90 + 0,5 s | Hasta T90 + 1 s | Hasta 9,90 s |
|---|---:|---:|---:|---:|---:|
| 2 a <6 s | 18 | 2 | 0 | 0 | 0 |
| 2 a <6 s | 28 | 26 | 3 | 3 | 0 |
| 6 a <7 s | 18 | 3 | 0 | 0 | 0 |
| 6 a <7 s | 28 | 17 | 3 | 2 | 0 |
| 7 a <8 s | 18 | 1 | 0 | 0 | 0 |
| 7 a <8 s | 28 | 16 | 2 | 2 | 1 |
| 8 a 8,5 s | 18 | 4 | 0 | 0 | 0 |
| 8 a 8,5 s | 28 | 15 | 4 | 3 | 3 |
| Todas | 18 | 10 | 0 | 0 | 0 |
| Todas | 28 | 74 | 12 | 10 | 4 |

Al llegar al T90 se acumulan 84 parejas idénticas de 25 manos. De ellas, 50 corresponden al tope de 89,9 %. Medio segundo después quedan 12 parejas idénticas y al segundo quedan 10.

## Extensión, persistencia e intensidad

Se toma otra ventana que comienza en el cuadro de T90 y abarca 15 cuadros, excluyendo el de T90 + 0,5 s. En esta ventana se comparan los 192 escenarios a las dos compresiones. Para cada posición en la cuadrícula de luma, se cuenta en cuántos cuadros se alcanzan diferencias absolutas de 2 y 4 unidades de código sobre 8 bits. La extensión persistente es la fracción de posiciones que alcanzan el nivel indicado en al menos 8 de los 15 cuadros. Las diferencias breves alcanzan el nivel 4 en uno o dos cuadros. Los niveles son descriptivos y se fijaron antes de comparar los flujos.

Las medianas corresponden a las 192 parejas por compresión. Las dos últimas columnas cuentan cambios por escenario al pasar de CRF 18 a 28. Las proporciones no se comparan entre planos con distinta resolución.

| Magnitud | CRF 18 | CRF 28 | Disminuye | Aumenta |
|---|---:|---:|---:|---:|
| Diferencia absoluta media de luma | 0,441 | 0,101 | 142 | 50 |
| Diferencia absoluta media de crominancia | 0,255 | 0,046 | 136 | 56 |
| Fracción de muestras de luma distintas | 33,8570 % | 7,1698 % | 165 | 27 |
| Fracción de crominancia distinta | 21,1344 % | 3,3340 % | 163 | 29 |
| Posiciones persistentes de luma ≥2 | 2,0880 % | 0,8337 % | 93 | 99 |
| Posiciones persistentes de luma ≥4 | 0,0027 % | 0,0434 % | 41 | 122 |
| Posiciones breves de luma ≥4 | 2,6373 % | 0,9182 % | 92 | 97 |
| Pico en cualquier plano | 8,0 | 13,0 | 46 | 140 |

Durante esos quince cuadros, 0 pares en CRF 18 y 13 en CRF 28 carecieron de cualquier diferencia. Esta ventana tiene un inicio y un final distintos de la comparación acumulada hasta T90 + 0,5 s.

En 113 de 192 escenarios, distribuidos en 38 manos, aumentó el pico de diferencia al comprimir más, aunque disminuyó la fracción de muestras de luma distintas. En 95 escenarios de 35 manos disminuyó esa misma fracción y creció la proporción de posiciones con diferencias persistentes de al menos 4 unidades. Para reproducir los recuentos, agrupar por mano, familia, luz y movimiento, exigir `changedY` menor en CRF 28 y contar por separado los aumentos de `peak` y `persistentY4`. Esta observación exploratoria aconseja contrastar la intensidad y la persistencia con la extensión del cambio.

Las medidas se refieren a posiciones fijas de la imagen completa. Pueden depender de la codificación, del desplazamiento y de la textura. No acreditan el seguimiento del mismo tejido ni demuestran perfusión. Una diferencia en una sola muestra basta para distinguir dos películas en la auditoría y puede ser insuficiente para reconocer un cruce real en una sola toma.

## Control de las entradas del lector

La lectura directa y la lectura con caché produjeron resultados idénticos byte a byte en cuatro comprobaciones. La verificación de perfiles confirmó la correspondencia entre las claves, los archivos de video y sus entradas. Los 480 perfiles del examen y los 480 de la réplica pasaron el control técnico, con valores finitos en los tres escenarios de luz. Esa disponibilidad de entradas no implica que el lector obtenga 960 mediciones.

## Reproducción

Desde `Research/Ciclos432`, con las dependencias y materiales de los bancos históricos disponibles, ejecutar en orden. Es posible solapar el render y la captura porque cada mano se incorpora al banco al finalizar la escritura de sus metadatos.

```bash
source ./entorno.sh
bash simular436.sh render
"$P" -Bu pruebas436b.py --audit
uv run --with av==19.1.0 --with numpy python -Bu pixeles436b.py
uv run --with av==19.1.0 --with numpy python -Bu pruebas436b.py --full-yuv
"$P" -B -m unittest pruebas436b
bash simular436.sh parity
CAP_CPU=10 CAP_COLOR=3 bash simular436.sh capture
bash simular436.sh profiles
"$P" -Bu pruebas436b.py --profiles
```
