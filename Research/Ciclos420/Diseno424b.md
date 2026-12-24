# Capilar 424 · Reproducir la prueba visual en manos nuevas

Se mantuvo el calendario de Capilar 418 y se cambiaron las 48 manos simuladas. La pregunta es si la diferencia entre recuperar el 90 % del color y detenerse poco antes sobrevive a la compresión en otros tejidos. Se comparan los videos de cada pareja hasta el primer píxel distinto y se verifican las secuencias completas. En esta prueba no se usan las predicciones de los nuevos modelos.

## Diseño fijado antes de evaluar

El examen usa semillas 31001001–31001024 y la réplica 31002001–31002024. El primer movimiento de retirada marca el cero. Se define el T90 como el primer cuadro en que el déficit óptico ponderado llega al 10 % o menos. Cada mano tiene un tiempo distinto, fijado a 30 Hz. Hay una mano en 7,933 s, otra en 8,000 s y otra en 8,033 s. El simulador llega hasta 10 s tras la retirada y el lector examina hasta 9,90 s.

| Serie | T90 programado | Manos | Con guante | Alcanzan T90 | Se detienen antes | Sin evento |
|---|---|---:|---:|---:|---:|---:|
| Examen | 2 a <6 s | 6 | 3 | 48 | 48 | 24 |
| Examen | 6 a <7 s | 6 | 1 | 48 | 48 | 24 |
| Examen | 7 a <8 s | 6 | 4 | 48 | 48 | 24 |
| Examen | 8 a 8,5 s | 6 | 3 | 48 | 48 | 24 |
| Réplica | 2 a <6 s | 6 | 3 | 48 | 48 | 24 |
| Réplica | 6 a <7 s | 6 | 4 | 48 | 48 | 24 |
| Réplica | 7 a <8 s | 6 | 1 | 48 | 48 | 24 |
| Réplica | 8 a 8,5 s | 6 | 2 | 48 | 48 | 24 |
| **Total** | **2 a 8,5 s** | **48** | **21** | **384** | **384** | **192** |

Los controles se agrupan por el T90 de la llegada de la misma mano. Una detención y una secuencia sin evento carecen de T90. El banco aporta 288 llegadas de 6 a 8,5 s en 36 manos. Hay ocho versiones de cada llegada por mano. Se debe remuestrear la mano completa para estimar incertidumbre. Este diseño equilibra los tiempos de interés para estudiar el método. Carece de datos clínicos e imágenes reales del iPhone.

Cada mano se representa mediante curvas de Hill y de dos velocidades. Para cada cinética se genera una llegada y su detención pareada, además de un control sin evento compartido. Se distribuyen tres manos por tope en cada tramo al combinar las dos series. Los topes son 88 %, 89 %, 89,5 % y 89,9 %. Cada tramo y serie contiene tres manos de contraste 1,1 y tres de contraste 2,65. El guante varía entre manos.

Las cinco trayectorias de cada mano se registran con luz estable y descendente. Una de las dos luces se acompaña de movimiento adicional. Se invierte esa asignación para tres de las seis manos de cada tramo y serie. Por ello, la luz y el movimiento están parcialmente confundidos dentro de una mano. Cada una de las diez escenas se codifica a CRF 18 y 28 con idéntica entrada RGB en las dos calidades. Se comprueba por separado la identidad del programa de tiempos, topes, contrastes y factores respecto de 418.

## Separación del entrenamiento

La [auditoría de las simulaciones](Banco424b.json) verificó 240 originales, 480 entradas RGB al codificador y **960 MP4 distintos**. Ninguna semilla, clave o huella MP4 coincide con los 12.584 intentos de 370 a 418 ni con los 144 videos del desafío de velocidad 406. También se compararon los originales y los flujos RGB ajustados contra los exámenes 412 y 418, los entrenamientos 409 y 415 de 768 videos cada uno y los lotes de velocidad 412, 418 y 424 de 288 videos cada uno. El entrenamiento reutiliza ambos lotes históricos. La comprobación independiente de velocidad 424 produjo la huella conjunta de claves y MP4 `b142409aac6bb7f1e4e095748246f307c8b423cf3e2ccd32e42a00d4f8533ec7`.

## Cuánto tiempo se ven iguales

La [comparación cuadro a cuadro](Pixeles424b.json) examina los planos YUV 4:2:0 de cada llegada frente a su detención emparejada. La primera diferencia puede ser un solo píxel en cualquier parte de la imagen. Se verifican las marcas temporales y se incluye el cuadro del corte indicado. Hay 48 parejas por tramo y calidad.

| T90 | CRF | Iguales hasta T90 | T90 + 0,5 s | T90 + 1 s | 9,9 s desde la retirada |
|---|---:|---:|---:|---:|---:|
| 2 a <6 s | 18 | 1 | 0 | 0 | 0 |
| 2 a <6 s | 28 | 13 | 1 | 0 | 0 |
| 6 a <7 s | 18 | 4 | 0 | 0 | 0 |
| 6 a <7 s | 28 | 16 | 0 | 0 | 0 |
| 7 a <8 s | 18 | 4 | 0 | 0 | 0 |
| 7 a <8 s | 28 | 15 | 1 | 1 | 0 |
| 8 a 8,5 s | 18 | 6 | 0 | 0 | 0 |
| 8 a 8,5 s | 28 | 16 | 4 | 1 | 1 |
| Total | 18 | 15 | 0 | 0 | 0 |
| Total | 28 | 60 | 6 | 2 | 1 |

En 424, **75 de 384 parejas** de 21 manos siguen visualmente idénticas al T90. Medio segundo después son seis de cuatro manos, todas a CRF 28. Dos corresponden al tope de 89,9 %, dos al 89,5 %, una al 89 % y una al 88 %. En el [banco 418](../Ciclos414/Pixeles418b.json) eran 71 al T90 y nueve a medio segundo, estas últimas solo al 89,9 % y todas a CRF 28. La asociación con mayor compresión se repite. La concentración exclusiva en el tope más cercano al 90 % no se reproduce.

Una pareja sigue idéntica hasta el final. En la mano **31001016**, la llegada a los **8,167 s** y la detención en **89,5 %** con curva de dos velocidades dan exactamente los mismos cuadros con CRF 28, guante, contraste 1,1, luz estable y sin movimiento adicional. Las claves son `4339cbaeb94b019e3b2be361` y `94da0b5e725e1b2282294d47`. Los archivos difieren. FFmpeg y PyAV coinciden en la huella SHA-256 de los planos YUV de ambos videos, `45811677eb6112cef9ae441d39abedb63225087a7fdb4a5e9a5146ff64f818ba`.

Se conservaron ambos registros. Un lector determinista basado en esas imágenes ha de dar la misma respuesta en ambos. Para no afirmar un cruce inexistente deberá abstenerse en esa llegada. En otras parejas, encontrar una diferencia entre videos emparejados puede seguir siendo insuficiente para reconocer un cruce en un video aislado. La primera diferencia tampoco identifica la región que cambia ni la causa física del cambio.

La comprobación completa de las 960 secuencias, incluidas las 192 sin evento, encontró **959 secuencias YUV distintas**. La única coincidencia corresponde a esa pareja. La huella conjunta de las claves y las huellas YUV en orden de diseño fue `3b7cb69764cb3da720a625af9876d79d32208b59dfe6a595d7d8c05f0389ead7`.

## Reproducción

Desde `Research/Ciclos420`, con las tablas históricas, los metadatos de los bancos previos y el lote de velocidad 424 renderizado, ejecutar lo siguiente.

```bash
source ./entorno.sh
bash simular424.sh render
"$P" -Bu pruebas424b.py --audit
uv run --with av==19.1.0 --with numpy python -Bu pixeles424b.py
uv run --with av==19.1.0 --with numpy python -Bu pruebas424b.py --full-yuv
"$P" -B -m unittest pruebas424b
"$P" -Bu pruebas424b.py --speed
bash simular424.sh parity
CAP_CPU=7 CAP_COLOR=2 bash simular424.sh capture
bash simular424.sh profiles
```

El renderizado y la captura se solaparon en la ejecución local. La prueba `parity` verificó en cuatro videos la igualdad de los bytes de salida entre la lectura directa y la que reutiliza las huellas de archivos históricos sin cambios. Se alternó el orden de ambas vías. Cada video se verificó individualmente.

Se prepararon los 960 registros de referencia y **480 perfiles de color válidos en cada serie**. Se comprobaron las dimensiones de entrada de los tres escenarios de luz y las huellas que vinculan cada perfil a su película. Las cuatro salidas de paridad coincidieron con sus registros en el banco principal. Se adelantaron los últimos 80 registros de la réplica en una carpeta aislada al quedar libres dos puestos. Tras integrarlos se cotejaron sus 80 huellas y cada clave consta una sola vez. Los comandos de reproducción pueden ejecutarse en serie sin ese adelanto. La disponibilidad de un perfil de entrada no implica que se haya podido medir un T90.
