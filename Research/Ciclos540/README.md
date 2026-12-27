# Capilar 540–544 · ¿Seguimos el tejido que se comprimió?

[Comparador interactivo](Capilar544.html) · [Tabla por toma](Comparacion544.csv) · [Resultados completos](Resultados544.json) · [Criterios previos](Criterios544.md)

**Decisión.** Conservar el localizador 541 para investigación. No sustituir el lector corto experimental ni la ruta larga en el iPhone. Hay una mejora anatómica grande en simulación. La mejora temporal en videos cortos es pequeña e incierta, queda una cifra falsa y se pierden aciertos a los cinco segundos. Sin validación clínica.

## Examen congelado

Se generaron 96 manos nuevas con dos o tres dedos, 44 con guante y 52 sin guante. Cada mano aporta tres curvas del objetivo, cada una en tres versiones de codificación, para 864 tomas. El simulador conoce la huella de presión y el primer T90 desde la retirada. Los cortes indican cuánto tiempo se conserva tras soltar. Cada fila recorta los mismos videos ya codificados. Las cinco filas no son independientes.

| Tiempo disponible | Aciertos 538R | Aciertos 544 | Error medio 538R → 544 | FP 538R → 544, de 576 | Anticipos 538R → 544 |
|---|---:|---:|---:|---:|---:|
| 1,7–2,2 s | 5/204 | 8/204 | 0,327 → 0,327 s | 1 → 0 | 0 → 0 |
| 1 s | 0/39 | 0/39 | Sin cifras | 0 → 0 | 0 → 0 |
| 2 s | 7/216 | 7/216 | 0,234 → 0,275 s | 2 → 1 | 0 → 0 |
| 3 s | 25/255 | 26/255 | 0,200 → 0,186 s | 2 → 0 | 0 → 0 |
| 5 s | 36/264 | 24/264 | 0,232 → 0,188 s | 3 → 0 | 0 → 0 |

Un acierto requiere que exista cruce en la ventana, identidad anatómica y error absoluto inferior a 0,5 s. El error medio absoluto se calcula solo para cifras con cruce y cambia la selección de casos. 538R emitió 26 cifras con cruce a 3 s y 38 a 5 s. 544 acertó en todas sus cifras con cruce visible. Sigue sin demostrar precisión en los casos que rechaza. Los 576 controles incluyen 288 paradas al 89 o 89,5 % y 288 sin blanqueamiento. El lector no informa prolongaciones.

En la ventana principal, el centro y la malla cumplieron la regla anatómica en **442/864 frente a 838/864**. Con guante fue 198/396 → 396/396 y sin guante 244/468 → 442/468. En las escenas con actividad vecina programada pasó de 223/468 a 458/468. La ganancia en el seguimiento fue de 396 tomas, con intervalo percentil del 95 % de 320 a 472 por remuestreo de manos. Ver [definición de la máscara y tolerancias](Criterios544.md). Se evalúa pertenencia al tejido, sin garantizar que cada punto conserve su posición material exacta.

La cobertura de aciertos cortos pasó del 2,45 % al 3,92 %. Hay 7 manos con acierto frente a 3 antes. En 5 manos subió el número de aciertos y en 2 bajó. La diferencia de 3 tomas tiene intervalo de −2 a +8. En los tres bloques de examen los cambios fueron −1, +1 y +3. Se perdieron los aciertos cortos con mayor compresión CRF28, de 1 a 0 sobre 68. En 544, 347 de las 864 tomas se clasificaron por señal insuficiente, 255 por inestabilidad, 195 por puntuación baja, 44 por contacto dudoso y 15 por saturación. Las otras 8 fueron aceptadas.

**El único falso positivo de 544** fue la mano 31087023, con guante y dos dedos, detenida al 89 % a pesar de la apariencia de recuperación. A 2 s, con CRF18, 544 dio 1,263 s y 538R dio 1,289 s. Ambos siguieron el pulpejo correcto. El nivel medio previsto por las redes fue de 94,8 %. Las puntuaciones de las tres codificaciones fueron 0,643, 0,691 y 0,545 frente a un corte de 0,688. A 2,2 s ya no se emitió la cifra. No se elevó el corte después de ver este error. No hubo errores nuevos en controles ni anticipos frente a 538R en los mismos casos.

**Dónde se pierde precisión.** En el [control con reloj constante](auditoria/Reloj.json), las 8 referencias cortas varían de 0,83 a 1,93 s. La red comprimió ese rango a 1,10–1,46 s. Sobre esas mismas ocho emisiones, decir siempre 1,25 s acertaría 6 veces, con error medio de 0,442 s. Esta comparación exploratoria aísla el reloj de la selección. A 5 s, las 24 cifras proceden de la memoria a 3 s. El criterio tardío solo no rescata casos. Ningún T90 de referencia aceptado por 544 superó 2,17 s.

## Implementación y límites

1. **540.** Seis vistas del contacto desde 170 ms antes hasta 600 ms después del comienzo estimado de la retirada. Contraste espacial y tres diferencias temporales. Las máscaras se regeneraron y se verificó el RGB de referencia antes de la auditoría geométrica. La trayectoria se representa mediante imágenes sucesivas, sin medir fuerza ni una trayectoria física 3D.
2. **541.** Una CNN estima un mapa de localización de 18 × 18. Se congela antes de entrenar el reloj. En validación, el mejor punto de control obtuvo error medio de 3,23 píxeles en una imagen de ancho 108, con errores limitados a 30 píxeles y fotogramas de anclaje elegibles. Este valor no es el error del video real. Las vistas posteriores todavía pueden contener pistas del relleno.
3. **542.** Se estima el rojo recortado mediante razones de azul y verde, señal de falange y una regresión acotada. En 88.141 observaciones de validación sobreexpuestas artificialmente, el error bajó de 20,63 a 14,93 niveles. Son muestras correlacionadas. El método no recupera de forma demostrada un canal perdido en una cámara real.
4. **543.** Se transportan 25 celdas del pulpejo y 8 de falange con flujo de ida y vuelta y regularización. Hay cuatro variantes con cuatro inicializaciones cada una. Dos variantes combinan soporte de ponderación fijo y corrección del rojo. Dos añaden supervisión de identidad, cambio futuro, residuo y comparación con curvas detenidas. La comparación no aísla cada componente del paquete. Las convoluciones son causales tras fijar la malla inicial. Se necesitan vistas tempranas para el anclaje.
5. **544.** Se combinan la red temporal, el ajuste óptico y el bosque de 538 con verificaciones de contacto, soporte y estabilidad. Una parte de las lecturas largas exige concordancia con la instantánea a 3 s medidos. En desarrollo, añadir esa memoria pasó de 5 a 34 aciertos a los 5 s sobre 450 cruces. Esa mejora interna no implica superar a 538R. La red promedio sin filtros acertó 78 tiempos cortos, pero informó 50 cifras en controles. El ajuste exponencial aislado acertó 121 e informó 192 en controles.

## Auditoría independiente

Gemini Neon recomendó separar el localizador del ajuste temporal, impedir que el reloj desplace el centro y exigir identidad además del tiempo. Fable 5.2 Max revisó el diseño sin ver resultados del examen. Propuso escalonar las paradas alrededor del 90 %, auditar la dependencia del inicio del archivo y probar cambios de brillo mínimos. Su respuesta final llegó tras congelar la evaluación. Las verificaciones adicionales no modifican la decisión.

* Las dos pruebas ópticas predefinidas dieron 0/96 cifras cada una en cada corte. Se perturbaron señales extraídas, sin volver a simular la óptica completa.
* [Desplazamiento de la retirada](auditoria/Retirada.json). Se recortaron los ocho videos cortos aceptados y se antepusieron 0, 3 o 6 copias del primer fotograma. Las 24 lecturas conservaron el resultado a cinco decimales. El ensayo solo cubre los éxitos y un retraso máximo de 0,20 s.
* [Rampa de brillo](auditoria/Rampa.json). Sobre 480 controles detenidos de desarrollo se subió y bajó la ganancia de la malla hasta un 1 % en dos segundos. En ambos sentidos se obtuvieron 0 cifras de 480 por ventana.
* En una grabación personal de desarrollo con 1,9 s tras la retirada la CNN propuso una zona de fondo, mientras que el método geométrico previo apuntó al pulpejo. El veto de identidad bloqueó la cifra. Sin tiempo de referencia. La grabación, las capturas y las señales privadas no se incluyen. El examen simulado no contiene escenas con un solo dedo y no reproduce ese fallo de dominio de manera suficiente.

## Repetición local

En el paquete extraído, desde Research/Ciclos540, con Python 3.12, NumPy, PyTorch y OpenCV. El paquete incluye matrices sintéticas y predicciones previas, pesos y los módulos necesarios para repetir las decisiones desde matrices en CPU. Para regenerar videos, entrenar o ejecutar los dos controles adicionales con archivos de origen se requiere el repositorio y sus bancos de desarrollo. La reserva 2.1.5 se mantuvo aparte.

```sh
export PYTHONPATH="../Ciclos528:../Ciclos534"
python3 -B sellar544.py
python3 -B -m unittest pruebas544
python3 -B evaluar544.py
python3 -B panel544.py
python3 -B lector544.py --video /ruta/video-vertical.mov
```

Lector experimental para clips verticales que comienzan durante la compresión. El protocolo exige una ventana inicial de 2,12 s para detectar la retirada. Evalúa hasta cinco segundos tras ella. Ninguna abstención permite inferir gravedad. La salida es de investigación.

Se usaron 144 manos de entrenamiento, 24 de validación, 160 de desarrollo y 96 de examen. Cuatro tareas L4 en Google Cloud, pico medido de dos entrenamientos simultáneos, 20.480 pasos y 1.966.080 presentaciones de entrenamiento. Estimación del cómputo de esta ronda con espera de USD 0,139, pendiente de la factura real. [Registro de ejecución](nube/Nube.json) y [restauración](nube/Restauracion.json).

## Próxima prueba

Separar el contacto antes de que se vea la recuperación, con alternativas geométricas para fondos de color piel. Probar videos reales anotados y manos de un solo dedo. Cruzar sistemáticamente recuperación del objetivo y del vecino. Variar suavemente el máximo entre 85 y 92 % y comparar la misma escena bajo varias exposiciones y compresiones. Medir el sesgo hacia tiempos intermedios y exigir que las cifras ganadas a cinco segundos se confirmen en manos nuevas.
