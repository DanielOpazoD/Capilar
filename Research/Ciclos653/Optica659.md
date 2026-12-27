# Capilar 658–659 · Color por zona y cobertura por familia

## Cómo reproducir el análisis

Desde `Research/Ciclos653`, con el entorno de investigación preparado, ejecutar las pruebas y generar las referencias. La generación utiliza solo las semillas, la asignación de origen y el simulador. Las referencias de esta ejecución ya se prepararon en `build/ciclos653/optica`.

```bash
source entorno.sh
"$P" -B -m unittest pruebas_evaluar658 pruebas_optica659
"$P" -Bu optica659.py preparar 658 659 --workers 3
```

Tras cerrar la selección, ejecutar la primera orden de evaluación. Reservar la segunda para cuando termine la confirmación. Con `--device cpu` se puede ejecutar en CPU y con `--batch` se ajusta el lote, que por defecto tiene 192 tomas. El análisis requiere los archivos de observaciones originales y los pesos de 654. El visor solo lee los informes agregados.

```bash
"$P" -Bu optica659.py evaluar 658 --device mps
"$P" -Bu optica659.py evaluar 659 --device mps
python3 -B visor658.py
```

## Qué se compara

Cada etapa incluye dos réplicas con 768 familias del grupo general en cada una. Una familia contiene ocho variantes sobre la misma anatomía simulada. Cada variante se observa sin ajuste, con ajuste de cámara y con deriva cromática. Son 1.536 familias y 36.864 tomas por etapa. Las condiciones ópticas se informan por separado.

La regla de `datos602.family("general", seed)` toma dos valores del generador inicializado con `[602, seed]`. El primero elige 596 si es inferior a 0,56 o 590 en otro caso. El segundo activa la condición desplazada por debajo de 0,33. Con esas mismas opciones, `objetivo608.family` entrega la señal tisular relativa al reposo bajo iluminación blanca fija, sin ruido ni compresión. La referencia conserva la respuesta tonal del simulador.

Las 13 zonas del pulpejo tienen tres canales, expresados como 22 veces los cambios de logaritmo natural de R/G, B/G y G. Se excluyen los ocho testigos exteriores del cálculo del error. Sombra, reflejo, luz extendida y giro tienen cambio tisular de referencia cero y sí cuentan en la evaluación. Llegada, recuperación detenida, mezcla y pendiente conservan su componente tisular. La evaluación comprueba el orden y una huella de cada señal original en la exposición base. La red recibe únicamente observaciones de color, textura y posición.

Los métodos de `Optica658.csv` y `Optica659.csv` son los siguientes.

| Método | Qué se resta de la referencia para obtener el error absoluto |
| --- | --- |
| cruda | Señal relativa del sensor en las 13 zonas sin corrección adicional |
| recentrada | La misma señal después de restar la media de las 20 muestras de reposo por zona y canal |
| control | Promedio de las predicciones de las redes 0 y 2, con supervisión de la media cromática |
| regional | Promedio de las redes 1 y 3, con supervisión adicional por zona, consistencia entre iluminaciones y error proyectado |

Los promedios de redes se forman antes de calcular el error. Los tres objetivos adicionales cambian a la vez. Una diferencia entre los dos brazos estima su efecto conjunto.

## Cómo interpretar las columnas

- **maeSitio** promedia el error absoluto sobre los 13 sitios, el tiempo y los tres canales. Las columnas `maeZona01` a `maeZona13` separan cada sitio.
- **maeMedia** calcula el promedio espacial por canal e instante antes de tomar el valor absoluto del error. Dos errores opuestos en sitios distintos pueden cancelarse.
- **maeEspacial** retira la media de cada mapa en cada instante y canal y mide el error de las variaciones locales. Un sesgo que afecta igual a las 13 zonas desaparece en esta métrica.
- **ventanaS** distingue 0–10 s, 6–8 s y 8–10 s desde la retirada. Cada extremo está incluido. Las ventanas cortas comparten la muestra de 8 s y describen el borde de decisión y la observación posterior. Están fijadas por reloj, sin usar el T90 verdadero para recortar.
- **delta…Control** y **delta…Cruda** restan el MAE del comparador al del método de la fila. Un valor negativo indica menor error. Los límites `Inf95` y `Sup95` son descriptivos, con aproximación normal basada en la desviación estándar de las diferencias pareadas por familia y 1,96 errores estándar. En `todas` se promedian primero las ocho variantes de cada familia. Los intervalos no se ajustan por comparaciones múltiples.

Una reducción del error cromático por sí sola no demuestra mejor lectura del T90. Las métricas no modifican los umbrales, el orden de candidatos ni los vetos.

## Qué significa recuperar una familia

`Familias658.csv` y `Familias659.csv` describen la única llegada programada de cada familia y sus tres exposiciones. Para cada réplica, grupo y tramo de T90 se informa también la agrupación total. Los tramos se superponen y las filas de total ya incluyen sus componentes.

- `conCifra` y `conAcierto` cuentan una familia una sola vez si se midió o se acertó en al menos una exposición. Un acierto exige error absoluto estrictamente menor de 0,50 s.
- `sinCifraAntes` cuenta las familias donde 648S se abstuvo en las tres exposiciones. `recuperadasConAcierto` es el subconjunto en que el nuevo lector acierta al menos una vez. `recuperadasConErrorTambien` identifica las que también produjeron algún error. `recuperadasConTresAciertos` exige acertar en todas.
- `gananAcierto` incluye también familias en que 648S ya daba alguna cifra pero todas eran erróneas. `pierdenAcierto` recoge el cambio contrario. `nuevasSinAcierto` cuenta familias antes sin cifra que ahora solo producen cifras erróneas.
- `tomasConCifra` y `tomasConAcierto` cuentan por separado cada una de las tres exposiciones. Estas cifras usan como denominador tres veces el número de familias.

La cobertura con alguna cámara cuantifica las oportunidades de lectura del simulador. En una grabación individual se desconoce qué exposición habría dado el valor correcto. La elección del modelo conserva los criterios de [Plan653](Plan653.md). Falta estudiar la transferencia a videos reales.
