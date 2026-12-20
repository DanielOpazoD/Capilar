# Simulador 81 · Amplitud del tejido y exposición

El cambio de verde en una toma de referencia alcanzó −24,41 niveles. Los 16 originales de la prueba óptica de 80 registraron una mediana de −1,97. Aumentar el brillo de toda la escena podía acercar el valor medio del verde sin corregir esa variación. En 81 se separan las dos causas desde el renderizado.

## Intervención

El simulador anterior representa la alteración local del color lineal mediante el polinomio RGB `p(d) = d·(a + d·(b + d·c))`. La magnitud `d` depende del déficit regional, la presión y la amplitud original. En esta ronda el tejido diana aporta `A·p(d)` a su color de reposo. El color basal, los dedos vecinos y el operador conservan sus propiedades. La modificación ocurre antes de la deformación y de mezclar las oclusiones, sombras, reflejos y ruido. El factor independiente `E` multiplica la ganancia de cámara en RGB lineal sobre la imagen ya compuesta, antes de codificar y recortar los canales. Se conserva la respuesta adaptativa de exposición en las escenas que ya la tenían. Dicha respuesta puede cambiar como consecuencia de lo observado.

Las ponderaciones de las 13 zonas se calculan con los coeficientes originales, que permanecen disponibles al generar todas las curvas. Esto evita que al cambiar la óptica se cambie la definición del T90. El valor de referencia es el cruce latente del simulador. No se supone que los RGB codificados alcancen exactamente el 90 % en ese instante.

Es un modelo paramétrico de contraste, no un cálculo fisiológico de concentración sanguínea. Los factores altos son pruebas de sensibilidad. Pueden llevar canales a saturación, modificar la retroalimentación de la cámara y reducir la información. Solo se usan los agregados de la toma humana de [Realismo 78](../../Observacion78/Realismo.md). El renderizado no depende de imágenes de esa toma.

## Bancos independientes

| Banco | Semillas | Manos | MP4 | Diseño |
|---|---|---:|---:|---|
| ajuste | 3650001–3650060 | 60 | 360 | Desarrollo reforzado |
| escuelaA y escuelaB | 3651001–3651060 y 3652001–3652060 | 120 | 720 | Aprendizaje adicional del selector |
| prueba | 3660001–3660060 | 60 | 360 | Examen reforzado |
| testigo | 3661001–3661060 | 60 | 360 | Generador de 74, A = E = 1 |
| inversión | 3662001–3662024 | 24 | 144 | Desafío independiente de amplitud |
| factorial | 3670001–3670016 | 16 | 96 | Óptica, seis versiones por mano |

Cada uno de los tres bancos principales contiene 30 manos por familia de cámara. En ajuste y prueba se cruzan A ∈ {2, 3,25, 4,5} y E ∈ {0,88, 1,16, 1,48, 1,80, 2,10}, dos manos por combinación y cámara. Las dos escuelas auxiliares siguen el mismo diseño con semillas separadas. Los niveles se asignan mediante una permutación fija en cada estrato. Los seis videos de cada mano reciben la misma combinación. En orden se generan un cruce rápido y su control detenido, un cruce lento y su control detenido, una mano sin palidez reactiva y un relleno todavía activo. El rango de T90 simulado abarca 1,25–6 s en rápidos y 6–9,5 s en lentos. Se observan 10 s tras la retirada. Se conservan las velocidades, las pausas y las variantes de rebote o déficit residual de la ronda 74.

**Reto de inversión.** El brazo inversion conserva la cámara y la exposición por mano. A propósito, el contraste tisular es menor en los dos cruces (A = 1) que en sus detenciones y los demás controles (A de 2, 3,25 o 4,5). Cada cámara incluye las doce combinaciones de esos tres niveles y E de 0,88, 1,16, 1,80 o 2,10. El contraste está asociado a la clase por construcción. Es una prueba adversarial de dependencia de la amplitud. Esos pares pueden diferir antes de la bifurcación cinética y no se mezclan con el examen, el ajuste o la estimación de rendimiento general.

**Factorial óptico.** Para medir qué aporta el contraste y qué aporta la exposición se reutiliza la misma escena del primer positivo de cada una de 16 manos distintas. Se cruzan A de 1, 3,25 y 4,5 con E de 1 y 2,10. Se comprueba igualdad exacta de curvas, zonas, pesos, déficit y referencia temporal en cada render. La comparación incluye el original de 74 sobre esas mismas manos. No mide sensibilidad o especificidad del lector.

## Resultados del experimento óptico

![Cambio de verde en seis condiciones ópticas](Contraste.svg)

Se conservaron los 11 instantes de 0,50 a 1,50 s tras la retirada, el círculo de radio 0,22 diámetros a 0,58 diámetros de la punta y la escala de 18 píxeles por diámetro de 78. El cambio de verde es el promedio de las dos últimas muestras menos el de las dos primeras. Cada valor de la tabla resume la mediana de 16 manos con geometría recuperada, seis con guante. Los tiempos de referencia del grupo van de 2,08 a 5,73 s.

| A | E | Verde | Cambio de verde | Rojo ≥250 | Manos con cambio verde más cercano al ejemplo que en el original |
|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 134,0 | −5,18 | 0 % | Referencia simulada |
| 1 | 2,10 | 184,0 | −5,82 | 22,9 % | 10/16 |
| 3,25 | 1 | 152,6 | −16,00 | 0 % | 15/16 |
| 3,25 | 2,10 | 204,2 | −12,74 | 59,4 % | 13/16 |
| 4,5 | 1 | 162,0 | −19,81 | 0 % | 16/16 |
| 4,5 | 2,10 | 219,4 | −16,29 | 75,0 % | 13/16 |
| Toma humana | — | 150,9 | −24,41 | 91,7 % | — |

Elevar A a 4,5 manteniendo E en 1 redujo la distancia absoluta mediana al cambio verde del ejemplo de 19,22 a 7,55 niveles. Elevar también E acercó el rojo a saturación pero alejó el valor medio de verde del ejemplo y atenuó su cambio. Ninguna condición reprodujo simultáneamente el tono y la dinámica del ejemplo. La variación de A da información causal dentro del simulador porque se usaron las mismas manos y la misma trayectoria. La cifra −1,97 de 80 procede de otras manos. No se puede atribuir su diferencia con −5,18 a un cambio de código.

El cambio medio pareado al subir A de 1 a 4,5 con E constante en 1 fue de −14,43 niveles, intervalo del 95 % de −16,67 a −12,21. Subir solo E de 1 a 2,10 produjo −0,15 niveles, intervalo de −1,29 a +1,45. Se usaron 10.000 remuestreos por mano estratificados por cámara, con todas las variantes de una mano en el mismo bloque. La interacción media fue de +3,78 niveles, con intervalo de −1,17 a +9,11. No se puede asegurar que la sobreexposición atenúe el contraste en todas las escenas. De hecho, a exposición alta 4 de 16 manos tuvieron un cambio de verde menos negativo con A de 4,5 que con A de 1.

[Mediciones factoriales completas](Factorial.json) · [Diferencias pareadas](Interaccion.json) · [Control de pares y grupos](Integridad.json) · [Huellas de los manifiestos](Manifiestos.json)

## Qué se observa en las dos velocidades

En el banco reforzado de prueba, el cambio mediano del verde fue de −12,59 en rápidos y −6,23 en lentos. En el testigo de 74 fue de −3,05 y −1,25. En ambos casos 57 de 60 manos tenían geometría apta para esta comparación de color. La exclusión óptica no afecta a los denominadores del lector. Son manos diferentes, de modo que los tamaños del efecto se estiman mejor en el diseño factorial anterior.

En los tres bancos principales, los 360 pares cruce/detención tuvieron imágenes exactamente iguales hasta el fotograma anterior a la separación de sus curvas. Todos mostraron al menos un fotograma diferente después. Ninguno coincidió con las 3.164 semillas o los 19.324 hashes distintos encontrados en los manifiestos históricos disponibles. En el control sin señal de la primera mano de ajuste, pasar A de 1 a 4,5 conservó el archivo idéntico byte por byte. Cambiar únicamente la exposición sí produjo una película distinta.

## Reproducción y verificación

Se necesitan las dependencias de simulación del repositorio, sus atlas previos, Python y FFmpeg con libx264. El entorno de Autonomia80 debe estar activo. Desde `Research/Autonomia80` ejecutar `. ./entorno.sh` y `cd ../Competencia81/simulador`. Para una nueva generación se requiere un destino libre, dado que se evita escribir sobre bancos anteriores. En el entorno original se puede usar el intérprete de `../../../build/r63/verificar/.venv/bin/python`.

```sh
python -Bu banco81.py
python -Bu escuela_video81.py
python -Bu inversion81.py
python -Bu factorial81.py
python -B interaccion81.py
python -B grafico81.py
python -Bu auditar81.py
python -B pruebas81.py -v
```

Los bancos se guardan en `build/r81`. En los principales y en inversión cada `<grupo>/<semilla>.json` aparece mediante reemplazo atómico tras verificar los seis MP4 y sus SHA-256. El manifiesto agregado queda en `<grupo>.json`. Las películas están en `<grupo>/clips/<key>.mp4`. El banco óptico usa `factorial/banco.json`. Los campos `camera81`, `tissue81`, `exposure81`, las etiquetas y la geometría solo describen las intervenciones de simulación. El lector debe recibir solo la película y su reloj de presentación.

La auditoría de los tres bancos principales decodifica cada pareja de cruce y detención para comprobar que ningún cuadro difiera antes de la separación de las trayectorias. Comprueba además hashes, identidad de las etiquetas dentro de cada diseño y disyunción con los manifiestos locales previos de 74 a 80. Las pruebas de los siete bancos revisan hashes, claves y semillas. Se comprueba también que el estado del renderizador se restaure aunque ocurra una excepción.
