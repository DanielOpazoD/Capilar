# Capilar 602–607 · Medición con cámara sin accesorios

[Visor interactivo](Capilar607.html) · [Resumen CSV](Resumen607.csv) · [Resultados completos](Resultados607.json) · [Plan inicial](Plan.md) · [Plan de réplica](Plan607.md)

**607 es el lector predeterminado de investigación para Directa 570.** Usa una sola toma y la hora de retirada anotada. Para los registros con dos luces se conserva 588B como referencia global. El [selector](../ModeloActual/actual.py) elige el lector según el formato de la señal. La aplicación instalada en el teléfono sigue sin cambios.

### Cuatro series independientes de 607

Se estudiaron **25.120 secuencias sintéticas** agrupadas en 3.072 familias o perfiles. Hay 3.328 recuperaciones con T90 de hasta 8 s, 18.720 controles sin T90 y 3.072 cruces posteriores. El T90 se fecha desde el primer movimiento de retirada anotado. Se observan 20 muestras previas a la compresión y hasta diez segundos después de la retirada. En esta prueba el centro y los puntos del pulpejo están definidos de antemano. Los resultados no evalúan localizar el dedo correcto, detectar el inicio automáticamente o funcionar con oclusión durante la retirada. No se usaron pacientes, grabaciones personales, la reserva 2.1.5 ni servicios remotos. No hay validación clínica.

| Cámara | Cifras / 3.328 | Aciertos estrictos | Flexibles | Error absoluto medio en cifras | Falsas alarmas / 18.720 | Anticipaciones / 3.072 |
|---|---:|---:|---:|---:|---:|---:|
| 600 | 1.148 | 1.119 | 1.131 | 0,126 s | 417 | 16 |
| 600 estricto | 195 | 193 | 193 | 0,090 s | 26 | 0 |
| 600R | 387 | 384 | 384 | 0,089 s | 74 | 1 |
| 606 | 1.367 | 1.349 | 1.356 | 0,107 s | 305 | 9 |
| 606S | 1.001 | 993 | 998 | 0,091 s | 164 | 8 |
| **607** | **1.297** | **1.281** | **1.286** | **0,104 s** | **253** | **10** |
| 607S | 1.171 | 1.161 | 1.164 | 0,098 s | 193 | 5 |

La cobertura de cifras de 607 es 39,0 % frente a 34,5 % de 600. Los aciertos con error inferior a 0,50 s pasan del 33,6 % al 38,5 % del total de recuperaciones. La diferencia es de +4,87 puntos porcentuales con un intervalo de remuestreo al 95 % de +3,68 a +6,04. La tasa de falsas alarmas baja de 2,23 % a 1,35 %, diferencia de −0,88 puntos [−1,06, −0,70]. Se evitan 211 y aparecen 47 nuevas. En 1.034 recuperaciones medidas por ambos, el error absoluto medio baja de 0,114 a 0,099 s. La diferencia pareada fue de −0,015 s [−0,021, −0,009]. La diferencia en anticipaciones incluye el cero.

La precisión de las cifras emitidas en recuperaciones verdaderas excluye los casos sin T90. Al considerar **todas** las 1.560 cifras emitidas por 607, 1.281 fueron aciertos estrictos (82,1 %). Este porcentaje depende de la mezcla artificial de controles. Se informa la tolerancia flexible y el crédito gradual de [601](../Ciclos601/README.md) sin usarlos para eliminar falsas alarmas. La abstención no informa prolongación. No hay diagnóstico de falsa prolongación evaluable.

| Serie de confirmación | Aciertos 600 → 607 | Error medio 600 → 607 | Falsas alarmas 600 → 607 | Anticipaciones 600 → 607 |
|---|---:|---:|---:|---:|
| Principal, 1.536 llegadas | 780 → 837 | 0,122 → 0,093 s | 309 → 184 | 11 → 5 |
| Otras luces, 1.024 llegadas | 150 → 225 | 0,173 → 0,163 s | 20 → 24 | 4 → 5 |
| Copias ópticas, 384 llegadas | 11 → 1 | 0,287 → 0,088 s¹ | 44 → 5 | 0 → 0 |
| Swift, 384 llegadas | 178 → 218 | 0,089 → 0,084 s | 44 → 40 | 1 → 0 |

¹ Para 607 este error se basa en una sola llegada medida. En las copias, la entrada de cada llegada es exactamente la de un control. Una cámara pasiva que acierta en una de ellas produce necesariamente una falsa alarma en su copia. Los pares se conservan para comprobar ese límite físico. No procede interpretar el descenso del error condicionado como mejora general en esta serie.

- **Swift.** Con el extractor de la app se procesaron en el Mac 1.568 capturas sintéticas de 1080p, pertenecientes a 128 perfiles. Se conservaron 63 rechazos de entrada en los denominadores. Las 218 cifras de 607 en las llegadas quedaron dentro de medio segundo. Se evitaron nueve falsas alarmas y aparecieron cinco. Las 40 restantes incluyen 22 compensaciones luminosas, 17 copias ópticas y una sombra. La diferencia de aciertos es de +10,42 puntos [5,47, 15,36]. El intervalo de falsas alarmas incluye el cero. En las llegadas lentas de esta serie el error medio aumenta de 0,092 a 0,100 s, mientras los aciertos pasan de 74 a 86 sobre 192.
- **Cambio de iluminación.** En el [generador de transferencia](transferencia602.py) hay dos fuentes, detención progresiva, paralaje, respuesta tonal y luz variable por filas. Las 24 falsas alarmas de 607 son compensaciones luminosas. En los 131 casos comunes, el error medio sube de 0,168 a 0,178 s. El modo 607S obtuvo 187 aciertos, 16 falsas alarmas y una anticipación. Esta comparación sigue siendo sintética.
- **Rellenos lentos.** En el total de 6 a 8 s se pasa de 588 a 664 aciertos sobre 2.032, con error de 0,144 a 0,115 s entre las llegadas medidas. De 7,5 a 8 s se pasa de 166 a 182 aciertos sobre 832. Sigue habiendo muchas abstenciones en el extremo superior.

### Qué aportó cada cambio

1. [602](huella602.py) calcula 32 canales adicionales de contraste, gradientes, curvatura de la huella, textura e inercia frente a ocho testigos. [603](trayectoria603.py) estima cuánto se aparta cada zona de una atenuación del color que admite un desfase espacial. Se usa un ajuste retrospectivo sobre la trayectoria visible.
2. [604](red604.py) emplea tres inicializaciones de cuatro arquitecturas con salidas de causa, éxito del reloj, corrección y dispersión. La cuarta estudia la [fase prevista](fase604.py) con una aproximación exponencial y ventanas relativas al tiempo provisional. También usa más datos y entrenamiento, por lo que no se aísla la contribución de esta representación. Un [experto complementario](experto604.py) compara el ruido y la continuidad de los residuos. [605](Desarrollo605.md) fijó las reglas de lectura.
3. [606](Resultados606.json) obtuvo 2.211 aciertos frente a 1.916 de 600 en 4.096 familias. Las falsas alarmas bajaron de 778 a 608. En Swift aumentaron de 17 a 23 y bajo iluminación nueva de 11 a 18. Estas series se utilizaron para diseñar el ciclo siguiente y son retrospectivas para 607.
4. [607](pares607.py) agrega tres redes entrenadas para diferenciar la trayectoria completa de otra parcialmente compensada por luz. Cada entrada se procesa aislada. El emparejamiento se usa en la pérdida de entrenamiento. Los 9.216 pares de entrenamiento excluyen las copias visualmente idénticas del ordenamiento. Las 15 redes nuevas suman 5.587.200 presentaciones repetidas en la GPU local del Mac. El lector 607 ejecuta solo tres redes de fase, tres de comparación y las 16 anteriores del reloj 600. Los puntajes de decisión no están calibrados como probabilidades clínicas.
5. **Controles del mecanismo.** Manteniendo el mismo umbral de 607 y retirando el comparador se obtienen 1.164 aciertos, 216 falsas alarmas y 5 anticipaciones. Con el comparador se ganan 117 aciertos al coste de 37 alarmas y 5 anticipaciones adicionales a ese umbral. Al mantener las 1.297 llegadas elegidas por 607 y retirar solo la corrección temporal, el error sube de 0,104 a 0,121 s y los aciertos bajan de 1.281 a 1.276. 606 y 607 usan exactamente el mismo reloj en sus casos comunes.

### Decisión de investigación

Elijo **607 para Directa 570**. Frente a 606 reduce 52 falsas alarmas a cambio de 68 aciertos menos y una anticipación adicional en los cuatro exámenes. En Swift consigue 218 aciertos y 40 alarmas frente a 227 y 47 de 606. El criterio por recuentos, restando un punto por cifra errónea y dos por alarma o anticipación, da 739 para 607, 703 para 606 y 755 para 607S. El balance por tasas U(2) favorece a 606 con 36,15 frente a 34,66 de 607 y 32,20 de 607S. Elegí el punto intermedio por el balance entre cobertura y falsas alarmas, especialmente en Swift. No existe un ganador bajo todos los costes.

**588B sigue como referencia global de dos luces.** En la prueba principal independiente obtuvo 494 aciertos, 20 falsas alarmas y ninguna anticipación. En las siete series históricas con muchos vídeos indistinguibles, 588B obtiene 886 aciertos y 181 falsas alarmas frente a 816 y 4.252 de 607. Las dos luces simuladas contienen información que una captura común puede perder. Los registros se deben comparar según sus sensores.

Los intervalos provienen de 2.000 remuestreos de familias completas con los pesos fijos. La estimación del error común requiere al menos 20 familias compartidas. Los intervalos describen estas mezclas simuladas. La selección entre modelos al ver la réplica requiere otra confirmación antes de extrapolar. La prioridad pendiente es ensayar la captura con retirada parcial, condiciones de luz reales y referencia independiente.

### Uso

El selector se ejecuta desde la raíz del repositorio con Python 3.12, NumPy y PyTorch. Para Directa 570, la marca debe ser el valor real de cameraUS cuando empieza la retirada en esa grabación. La cifra de cuatro millones es exclusiva del ejemplo. El ejemplo tiene una copia visual de otra causa, por lo que sirve para probar la ejecución y la ambigüedad. Un MOV ordinario no contiene los canales de la exportación.

```bash
python3 -B Research/ModeloActual/actual.py
python3 -B Research/ModeloActual/actual.py Research/Ciclos590/ejemplos/par-identico.json --retirada-us 4000000
python3 -B Research/ModeloActual/actual.py Research/Ciclos584/ejemplos/llega.npz
```

Desde Research/Ciclos602 se puede ejecutar `source entorno.sh` y luego `python3 -B lector607.py archivo.json --retirada-us 4000000 --modo 607S`. Los otros modos son 606, 606S y 607. El campo probabilidadSimulada601 conserva los estimadores originales de recuperación y cruce de 601 como comentario experimental. No representa la certeza de 607. Si se aporta un T90 externo conocido con `--referencia-s`, se evalúa solo después de decidir.

### Reproducción

El visor local no requiere instalación. Los CSV y JSON publicados incluyen las pruebas completas. En Resumen607.csv la serie total agrega las cuatro series nuevas, sin incluir las retrospectivas. No sumar de nuevo esos renglones. Cada archivo de predicciones lleva una fila por toma. Las celdas vacías pueden indicar abstención y, para el profesor, falta del sensor correspondiente.

- Con pesos publicados, desde una copia limpia de Research/Ciclos602, ejecutar `bash reproducir607.sh`. Para Metal se usó `CAPILAR_597=mps CAPILAR_604=mps bash reproducir607.sh`. Esto genera las pruebas de señales, sin Swift ni el histórico, bajo build/ciclos602.
- Para incluir los cuadros Swift y la comparación histórica, ejecutar `bash reproducir607.sh --completo` en una copia limpia con Xcode y macOS Apple Silicon. Reproduce 600 si faltan sus matrices previas. Usa varios GB de disco y no necesita la nube.
- El modo opcional `--entrenar` reemplaza los pesos en una copia de trabajo. La elección de regla requiere además el piloto previo de 600. Escribe la regla de desarrollo en build/ciclos602 y conserva el criterio publicado para que el cambio de modelo sea explícito. Se usaron Python 3.12.16, NumPy 2.5.5, PyTorch 2.15.0 y scikit-learn 1.10.0 para el ajuste del experto. Distintos dispositivos pueden alterar levemente los resultados.
