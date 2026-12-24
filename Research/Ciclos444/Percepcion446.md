# 446 · Fin visual experimental

**Pregunta.** ¿Se puede localizar un cambio de aspecto persistente del pulpejo sin exigirle a la persona que estime un porcentaje? El objetivo de esta hipótesis es reproducir una duración declarada. Un observador puede dejar de ver el cambio incluso en una recuperación incompleta. La predicción visual se conserva por separado de la decisión de comunicar un T90.

## Modelo

`percepcion446.predict(x)` lee perfiles de `datos402.expand(datos402.observations(z, inp), z)`. Hay 38 observaciones entre 0,50 y 9,75 s desde la retirada detectada. Cada predicción utiliza una sola toma. Se excluyen los canales del reloj y de predicciones temporales previas. Las etiquetas, las respuestas personales y los datos del video emparejado se incorporan después en la evaluación.

1. **Contraste.** Cada una de las 13 zonas tiene su referencia de palidez en el percentil 75 de las cuatro primeras muestras. El color procede de la corrección local de 399 y, cuando dispone de apoyo, de la corrección externa de 392. La segunda puede modificar como máximo 1,5 veces el ruido observado. Se exige señal inicial de al menos tres veces el ruido en tres de las cinco zonas internas y cinco de las ocho externas.
2. **Evolución.** La velocidad combina la variación de la mediana en un segundo y la diferencia de velocidad entre centro y periferia. La dispersión espacial combina el contraste entre ambas regiones y la desviación absoluta mediana de los trece residuos. Cada magnitud se calcula en relación con la palidez inicial de cada zona.
3. **Visibilidad.** El apoyo decae con el movimiento aparente de 399, el cambio cromático transversal de 397 y el conflicto entre referencias de 392. El ruido relativo `n` es el cociente entre ruido y amplitud mediana inicial, limitado a 0,15. La evidencia conjunta es la norma euclídea de contraste, velocidad y dispersión, divididos respectivamente por `hypot(0.18, 1.6n)`, `hypot(0.20, 2n)` y `hypot(0.32, 3n)`. Son constantes exploratorias sin calibración psicofísica. Las cifras del piloto previo ya se conocían al formular la hipótesis.
4. **Persistencia.** Hace falta una reducción de contraste de al menos 0,50 entre los bloques inicial y final. Se busca el primer descenso de la evidencia conjunta a 1 o menos. En las cinco muestras del siguiente segundo, incluida la inicial, cuatro deben tener distancia de hasta 1,10 y cuatro visibilidad de al menos 0,20. Se veta un retorno posterior a contraste superior a 0,40 durante tres muestras consecutivas. La prueba usa cuadros posteriores y por ello es retrospectiva.
5. **Salida.** `time` es la duración interpolada en segundos, con 0 reservado a abstención. `confidence` resume estabilidad y visibilidad sin interpretación probabilística. En abstenciones, las magnitudes de diagnóstico describen la última ventana. El origen puede ser impreciso y la interpolación entre ventanas separadas 0,25 s no acredita resolución de milisegundos.

Una meseta prematura puede satisfacer todas estas condiciones. Los controles parciales y los nulos se informan por separado. Si se tratara el fin aparente como T90, cualquier cifra sobre estos controles sería un falso positivo.

## Reproducción

Desde la carpeta de este ciclo, ejecutar los comandos que correspondan. Los perfiles deben haberse generado previamente.

```sh
cd ../Ciclos438
. ./entorno.sh
cd ../Ciclos444
"$P" -B -m unittest pruebas446
"$P" -B evaluar446.py
"$P" -B evaluar446.py --piloto /ruta/privada/Curvas.csv
"$P" -B evaluar446.py --sesion /ruta/privada/Capilar-piloto447.csv
```

- Sin argumentos se crea `Resultados446.json` para el banco 444. Se informa la concordancia descriptiva entre fin visual y T90 simulado en casos completos, los finales aparentes de controles y los cambios al introducir un vecino. Esta comparación carece de respuestas humanas. Cada par comparte mano y los videos de cada mano están correlacionados.
- `--piloto` emplea el CSV reconstruido del primer piloto 441 con las columnas `id_sintetico`, `respuesta_s`, `T90_s`, `toma_posible` y `efecto_vecino`. Se conservan las dos tomas indistinguibles sin asignarles respuestas individuales. La comparación principal debe usar las mismas observaciones para las dos reglas. La diferencia media puede bajar simplemente por omitir la toma más difícil.
- `--sesion` acepta el CSV completo del nuevo piloto 447. El informe separa tomas principales, repeticiones y desafíos con vecino. Distingue la duración declarada de la pulsación final. Solo para la segunda, alinea la retirada detectada por el lector con la programada en el archivo. Se exige una respuesta numérica y se comparan las marcas finales con T90 y con el fin visual sobre la misma intersección. Las dudas y los controles se conservan en el detalle.
- En los dos análisis personales se escribe el JSON al lado del archivo de entrada. Conservar ambos fuera del repositorio. `bias` es estimación menos referencia y el acierto exige diferencia absoluta estrictamente inferior a 0,5 s.

Estas observaciones se limitan a clips simulados. No establecen un criterio clínico de recuperación ni un umbral universal de percepción.
