# Capilar 2.1.9 · Qué se recupera después de un rechazo

La prueba independiente dio **tres intervalos adicionales en 480 recuperaciones simuladas**. No cambió ninguna de las 218 lecturas anteriores. La cobertura con cifra puntual sigue en 18/480. El único falso positivo fue el mismo en ambas versiones. El resultado permite conservar la mejora para investigación. Tres casos dan poca información sobre su fiabilidad futura.

## Diseño y decisión

El [plan previo](Plan.md) separa el desarrollo de una prueba con otras semillas. Se compararon 2.1.8 (`94be6d8`) y el motor congelado de 2.1.9 (`7ee0a21`). El programa recibió rutas a vídeos, sin etiquetas. Se compararon las predicciones guardadas por identificador con el T90 programado, descontando la fracción de cuadro hasta el primer desplazamiento visible. Todos los vídeos de esta evaluación son sintéticos. Comparten generador y no permiten inferir eficacia en pacientes.

Se mantuvieron la elección única del pulpejo, el inicio del reloj al empezar la retirada, el cruce observado del 90 % y el requisito de precisión para una cifra. El reposo previo solo comprueba el color final. La reserva 2.1.5 no intervino en el desarrollo. No se utilizaron las respuestas del observador.

| Prueba con 1.280 vídeos | 2.1.8 | 2.1.9 |
|---|---:|---:|
| Lecturas de cualquier tipo en 480 recuperaciones | 218 (45,42 %) | 221 (46,04 %) |
| Solo intervalo | 200 | 203 |
| Cifras consultables | 18 | 18 |
| Rechazos entre las 480 | 262 | 259 |
| Error absoluto medio de las cifras visibles | 0,119 s | 0,119 s |
| Error absoluto medio del cruce interno | 0,711 s | 0,705 s |
| Sesgo medio del cruce interno | +0,504 s | +0,497 s |
| Cruces dentro del margen de laboratorio | 82/218 | 84/221 |
| Intervalos que incluyen la referencia, también al dar cifra | 197/218 | 200/221 |
| Ancho medio del intervalo | 4,096 s | 4,090 s |
| Falsos positivos, incluso intervalos, en 720 controles | 1 | 1 |
| Cifras en 80 recortes | 0 | 0 |

La comparación incluye todos los campos compartidos de la salida del banco, con centro, trayectoria, tiempos, bandas y métodos secundarios. El cambio de error medio viene de los casos añadidos. Las 18 cifras están dentro del margen mayor entre 0,15 s y 5 % de la referencia, en este lote. El margen se aplica al valor interno antes del redondeo. El cruce interno de una toma limitada **no es una cifra comunicable**. De los 203 resultados con solo intervalo, 21 dejaron fuera la referencia. La banda representa sensibilidad técnica y no tiene cobertura estadística garantizada.

**Controles y recortes.** El falso positivo fue un intervalo con aviso de meseta no alcanzada en un control de dos dedos activos. La región siguió al vecino. Como diagnóstico posterior se comparó el centro de cada cuadro con la posición nominal del objetivo según el generador. La distancia máxima fue 3,21 radios en el control y 0,25 en las 221 recuperaciones aceptadas. Esta comprobación incluye el desplazamiento subpíxel de cámara, solo es posible en simulación y no interviene en la decisión. En los 80 recortes hubo 47 rechazos y 33 resultados sin meseta, todos sin cifra. Solo 20 de esas 33 bandas incluyeron la referencia. Un aviso de meseta no alcanzada no permite asumir que el intervalo acote el T90.

## Dónde se ganó cobertura

| Subgrupo de recuperaciones | Vídeos | Lecturas antes | Lecturas después | Cifras después |
|---|---:|---:|---:|---:|
| Con guante | 240 | 101 | 103 | 9 |
| Sin guante | 240 | 117 | 118 | 9 |
| Varios dedos | 212 | 100 | 101 | 8 |
| Un dedo examinado | 268 | 118 | 120 | 10 |
| Menos de 2 s | 121 | 45 | 45 | 5 |
| De 2 a menos de 5 s | 179 | 82 | 84 | 9 |
| Desde 5 s | 180 | 91 | 92 | 4 |
| Codificación de alta calidad | 360 | 191 | 193 | 18 |
| Codificación habitual | 120 | 27 | 28 | 0 |

Las filas se solapan entre criterios. Las dos series de codificación también difieren en el contraste que genera la simulación. Esta comparación no aísla la causa de la diferencia.

| Altas nuevas | Comprobación decisiva | Error firmado del cruce | Ancho del intervalo |
|---|---|---:|---:|
| Retirada gradual, guante gris | Luz vecina | −0,158 s | 1,45 s |
| Retirada gradual, sin guante | Color por zonas | −0,159 s | 7,06 s |
| Dos dedos, guante azul | Color por zonas | +0,332 s | 2,37 s |

Los tres intervalos incluyen la referencia. El más ancho aporta poca precisión. El inicio coincide con el primer desplazamiento en dos casos y difiere un cuadro en el tercero. La distancia máxima al centro nominal fue inferior a 0,17 radios en los tres. La escena «retirada gradual» describe el vídeo generado y no implica que se activara la vía auxiliar del mismo nombre.

## Qué comprueba la app

El motor agota primero la secuencia de 2.1.8. Solo ante fallos concretos intenta una verificación adicional en el mismo sitio. Una lectura nueva exige un mecanismo auxiliar único, meseta estable, reposo compatible, ajuste libre próximo al cruce, señal concordante por sectores y control óptico vecino. Solo puede dar un intervalo.

- `espectro_local` comprueba en los cuatro cuadrantes los cambios de rojo y azul respecto del verde, tanto durante la recuperación como frente al final. Se requieren también cinco señales locales compatibles.
- `luz_verificada` exige que una misma variación de intensidad aparezca en los canales del control y en dos discos laterales antes de corregir el contraste central. Se repite la verificación de color por cuadrantes.
- `eje_local` compara perfiles bilaterales de la falange cuando el umbral global no encontró bordes. Un desplazamiento medido mantiene el veto.
- `retirada_gradual` admite un barrido continuo de más de 0,53 s y hasta 0,72 s con reposo anterior y eje estable. Conserva el primer cuadro de movimiento. Ni esta vía ni la del eje aportaron altas en la prueba independiente.

En las 221 lecturas, 143 mostraron discrepancia entre cruce y ajuste y 109 repitieron valores de color cerca del cruce. Estos motivos se pueden superponer. Repetir valores puede tener varias causas, incluida la codificación. No se infieren observaciones entre muestras. Los dos motivos más frecuentes de rechazo fueron la ausencia de un inicio claro y la recuperación desigual entre mitades, con 35 vídeos cada uno.

En **Ver T90 y motores** se muestran las limitaciones que impiden una cifra. El último campo `limites_cifra` del CSV contiene todos sus códigos separados por `|`. En lecturas puntuales queda vacío. Antes de interpretar una fila hay que comprobar que exista una lectura y consultar `t90_presentacion`.

## Desarrollo y pruebas reproducibles

En [desarrollo](resultados/ensayo.json) se pasó de 60 a 61 lecturas en 120 recuperaciones, con 6 cifras en ambas versiones, sin lecturas en 180 controles y sin cifras en 20 recortes. Hubo una cifra fuera del margen en ambas versiones. Una alternativa que duplicaba la tolerancia de discordancia habría producido tres fallos en cuatro nuevas cifras candidatas. Se descartó. La [prueba independiente](resultados/prueba.json) recoge los resultados por grupo, los identificadores sintéticos añadidos y las huellas SHA-256 del CSV de referencia y de las dos salidas, en ese orden.

Para reproducir la prueba se necesita un clon con historial en un Mac con Apple Silicon, Swift, FFmpeg con x264, Python, NumPy y OpenCV. La ejecución original usó Swift 6.3.3, FFmpeg 9.1, Python 3.12, NumPy 2.5.5 y OpenCV 5.1.0. Distintas versiones de códec pueden cambiar el vídeo y el resultado. Elegir un directorio de salida nuevo.

```bash
./signal-test.sh
./pulpejo-test.sh
THREADS=5 ./Research/Cobertura/ensayar.sh ./build/cobertura-nueva --historico
```

Sin `--historico` se ejecutan los 320 casos de desarrollo y los 1.280 de prueba. Los resultados quedan en la subcarpeta `resultados`. La comprobación de las dos versiones falla si cambia una lectura anterior. El protocolo también rechaza un falso positivo nuevo aunque desaparezca otro.

**[Regresión histórica](resultados/historico.json).** Se volvieron a procesar 1.460 vídeos de tres series de 2.1.8. Se conservaron todas las 441 lecturas anteriores y no hubo positivos nuevos entre los 1.020 controles. El único error previo, un intervalo en un doble destello, se mantuvo. Ese vídeo pertenece a ambos recuentos. Estas series reutilizan escenas a distintas calidades o duraciones, por lo que se informan aparte de la prueba independiente. La regresión seleccionó los controles y las lecturas anteriores, sin pretender medir la cobertura de todas las maniobras históricas.
