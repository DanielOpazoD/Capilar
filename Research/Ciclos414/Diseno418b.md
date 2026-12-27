# Capilar 418 · Qué distingue la cámara entre una recuperación y una detención

**71 de 384 parejas mostraron exactamente los mismos píxeles hasta el T90 programado.** Medio segundo después quedaban nueve, todas comprimidas a CRF 28 y con una detención al 89,9 %. Se concentraban en tres manos de la réplica. En dos parejas la igualdad persistió hasta el último cuadro. La prueba estudia la información que quedó en videos simulados. Se realizó sin ejecutar los candidatos de esta ronda.

## Qué se fijó antes de medir

Se generaron dos series de 24 manos nuevas cada una, con semillas 30901001–30901024 y 30902001–30902024. La retirada marca el cero y el T90 corresponde al primer cuadro donde el déficit óptico ponderado llega al 10 % o menos. Cada mano tiene un T90 distinto, en cuadros enteros a 30 Hz. Se cambió el calendario de 412 y su asignación a las manos. Los tiempos más cercanos a 8 s son 7,933, 8,000 y 8,033 s. El simulador termina a los 10 s desde la retirada y el lector dispone de observaciones hasta 9,90 s.

| Serie | T90 programado | Manos | Con guante | Alcanzan T90 | Se detienen antes | Sin evento |
|---|---|---:|---:|---:|---:|---:|
| Examen | 2 a <6 s | 6 | 4 | 48 | 48 | 24 |
| Examen | 6 a <7 s | 6 | 3 | 48 | 48 | 24 |
| Examen | 7 a <8 s | 6 | 3 | 48 | 48 | 24 |
| Examen | 8 a 8,5 s | 6 | 2 | 48 | 48 | 24 |
| Réplica | 2 a <6 s | 6 | 3 | 48 | 48 | 24 |
| Réplica | 6 a <7 s | 6 | 4 | 48 | 48 | 24 |
| Réplica | 7 a <8 s | 6 | 2 | 48 | 48 | 24 |
| Réplica | 8 a 8,5 s | 6 | 4 | 48 | 48 | 24 |
| **Total** | **2 a 8,5 s** | **48** | **25** | **384** | **384** | **192** |

Las detenciones y los controles sin evento se agrupan por el tiempo de la llegada correspondiente a su mano. Carecen de un T90 propio. Los 20 videos de una misma mano comparten anatomía. Para evaluar incertidumbre se deben remuestrear manos completas. El balance por tiempo busca detectar problemas de velocidad. Ambas series proceden del mismo simulador y carecen de validación clínica o de capturas reales de iPhone.

Cada mano aporta cinco trayectorias. En cada una de dos cinéticas, Hill y dos velocidades, se genera una llegada y una detención emparejada. La quinta trayectoria carece de evento. Por tramo combinado hay tres manos por tope de detención, al 88 %, 89 %, 89,5 % y 89,9 %. En cada serie y tramo se asigna contraste 1,1 a tres manos y 2,65 a las otras tres.

Cada trayectoria se registra con luz estable y descendente. En una de las dos se añade movimiento. Esta asignación se invierte en tres de las seis manos de cada serie y tramo. Las dos escenas se codifican a CRF 18 y 28 partiendo del mismo flujo RGB en cada escena. Es posible estudiar la compresión dentro de cada escena. La luz y el movimiento varían a la vez dentro de una mano, y el guante depende de la mano. Esos efectos pueden confundirse.

## Qué sobrevive a la compresión

La [auditoría física](Banco418b.json) comprobó 240 originales, 480 entradas RGB al codificador, 960 intentos y 958 MP4 distintos. El [cotejo de píxeles](Pixeles418b.json) comparó los planos YUV 4:2:0 completos de cada pareja de llegada y detención en orden, con comprobación de frecuencia y marcas temporales hasta la primera diferencia. Se incluyen los cuadros de los instantes de corte. En cada fila de tramo hay 48 parejas.

| T90 | CRF | Iguales hasta T90 | T90 + 0,5 s | T90 + 1 s | 9,9 s desde la retirada |
|---|---:|---:|---:|---:|---:|
| 2 a <6 s | 18 | 0 | 0 | 0 | 0 |
| 2 a <6 s | 28 | 14 | 0 | 0 | 0 |
| 6 a <7 s | 18 | 5 | 0 | 0 | 0 |
| 6 a <7 s | 28 | 18 | 7 | 1 | 0 |
| 7 a <8 s | 18 | 0 | 0 | 0 | 0 |
| 7 a <8 s | 28 | 13 | 0 | 0 | 0 |
| 8 a 8,5 s | 18 | 6 | 0 | 0 | 0 |
| 8 a 8,5 s | 28 | 15 | 2 | 2 | 2 |
| Total | 18 | 11 | 0 | 0 | 0 |
| Total | 28 | 60 | 9 | 3 | 2 |

En la mano **30902012**, la llegada de 8,3 s y su detención al 89,9 % con la cinética de dos velocidades produjeron MP4 idénticos en CRF 28 bajo ambas iluminaciones. Las entradas RGB sí diferían. Se mantuvieron los cuatro registros con sus etiquetas. Un algoritmo determinista que solo recibe el video tendrá que dar la misma respuesta en ambos miembros de cada pareja. Para evitar afirmar un cruce inexistente deberá abstenerse también en las dos llegadas.

La segunda pasada decodificó las 960 secuencias hasta el último cuadro, incluidas las 192 películas sin evento. Encontró **958 secuencias YUV distintas** y las dos coincidencias ya identificadas. La huella conjunta de claves y huellas YUV ordenadas según el diseño fue `dc3b2e108468bc34efbe9e631e5ca8084cccb2a9a733cb7a2a1a411c940175a1`.

FFmpeg verificó de manera independiente las huellas SHA-256 de los planos YUV decodificados por PyAV de los cuatro videos implicados.

| Iluminación | Clave de llegada | Clave de detención | SHA-256 de YUV compartido |
|---|---|---|---|
| Estable | `02d17e02bc30d1c6d612444e` | `7a21c354f013bde06ce4d05b` | `31a065b6c28150853a55da36accef61618c47bb73605ce4c541ef427aa20ef64` |
| Descenso | `ba7ace24b29e6bf7fe3712aa` | `3bec8ee79abe0624a741ce16` | `71bc66f152e417ed9a818b5a4b297a827414ac26877989ed9b8a357934533dec` |

La diferencia de un solo píxel basta para que dos películas dejen de contarse como idénticas. El lector recibe cada película aislada. La comparación entre pares por sí sola no determina si una diferencia permite medir el T90, si procede del tejido o si puede reconocerse a tiempo. Los cortes temporales usan la retirada programada por el simulador.

## Independencia y reproducción

Las claves, semillas y huellas MP4 son ajenas a las 11.624 observaciones históricas de 370 a 412 y a las 144 del desafío de velocidad de 406. Se verificaron además las huellas de entrada RGB y originales contra los 960 intentos del examen 412, los 768 de entrenamiento de 409, los 288 de velocidad de 412 y los 768 de entrenamiento de 415. La auditoría requiere esas tablas y metadatos locales.

Ejecutar desde `Research/Ciclos414`. El cotejo de velocidad requiere que se haya completado el renderizado independiente de ese lote.

```bash
source ./entorno.sh
bash simular418.sh render
"$P" -Bu pruebas418b.py --audit
uv run --with av==19.1.0 --with numpy python -Bu pixeles418b.py
uv run --with av==19.1.0 --with numpy python -Bu pruebas418b.py --full-yuv
"$P" -B -m unittest pruebas418b
"$P" -Bu pruebas418b.py --speed
bash simular418.sh parity
CAP_CPU=6 CAP_COLOR=2 bash simular418.sh capture
bash simular418.sh profiles
```

## Comprobaciones de esta ejecución

La comparación `--speed` verificó también la independencia frente a los 288 videos en las 12 manos de velocidad de 418, incluidas las huellas RGB. La huella conjunta de sus claves y MP4 fue `bd33fea2c3faec2baf893559e930c8c69345061891690c9fd0171fdf9706f972`.

Se usaron seis procesos para el lector histórico y dos para la extracción de color. Mientras los dos de color esperaban el final del primer grupo, otros dos procesos adelantaron los últimos 80 registros de referencia de la réplica en una carpeta aislada. Se comprobó el SHA-256 del video original y se incorporó cada registro con una sola clave. El comando de reproducción puede procesar todo en secuencia sin esta redistribución.

La prueba `parity` comparó el lector directo con la reutilización de huellas de ficheros históricos invariantes. Para cuatro películas alternó el orden de ejecución. En las cuatro, los bytes de las dos lecturas y los registros del lote final coincidieron. La comprobación de perfiles solo acredita su disponibilidad como entrada. El rendimiento del modelo se determina por separado.

El lote terminó con **960 registros** y **950 perfiles de color disponibles**. Las 480 entradas del examen tienen perfil. En la réplica faltan 10 de 480. El extractor histórico indicó «retirada discordante» en las 10 variantes CRF 28 de la mano 30902021, sin guante. En esa mano están disponibles las 10 variantes CRF 18. Los 10 perfiles ausentes corresponden a cuatro llegadas de 4,6 s, cuatro detenciones y dos controles sin evento. Se mantienen todos los intentos en los denominadores. Este fallo de extracción se localizó antes de evaluar los candidatos. En las llegadas de 6 a 8,5 s estuvieron disponibles los 288 perfiles de color previstos.
