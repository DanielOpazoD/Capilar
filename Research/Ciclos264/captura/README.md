# Capilar 268 · Sincronizar la cámara con una referencia externa

**Una imagen mal centrada puede conservarse muy bien al comprimirla.** La coincidencia del color antes y después de H.264 informa de la pérdida del códec, pero deja abierta la pregunta de si ambas vías observan el sitio correcto. El ensayo añade una referencia con reloj independiente del video y pone a prueba esa distinción.

**Estado de la evidencia.** No se encontraron nuevas tomas de Señales 256 con referencia instrumental en las ubicaciones locales accesibles revisadas. Xcode enumeró un iPhone físico emparejado por red, sin túnel activo. No se instaló la app ni se activó la cámara. Las imágenes y el instrumento de esta prueba son sintéticos. La codificación y decodificación H.264 se ejecutaron con VideoToolbox en el Mac. Falta hacer el experimento óptico real. No hay tiempos de recuperación ni estimaciones de cobertura clínica en esta prueba.

[Patrón de reloj](Baliza268.html) · [Protocolo e interfaz de datos](Instrumento.md) · [Resultados](Resultados.json) · [Auditoría independiente](auditar268.py)

## Qué se implementó

En **Prueba de cámara · Laboratorio → Señales 256**, la opción **Baliza de referencia · 268** añade un octavo promedio de verde en cada vía, en la misma fila que el centro. Está desactivada inicialmente. Los siete datos de color siguen representando regiones fijas. Se conserva el formato del archivo de captura con un campo opcional `beaconGreen` en cada cuadro. Se comparan las mismas regiones antes y después de H.264 en memoria. No se guarda una película.

La app o el lector Swift de Mac aceptan dos entradas externas distintas.

* El [patrón de pantalla](Baliza268.html) genera siete pulsos irregulares y guarda sus tiempos de dibujo. La comparación informa exclusivamente de sincronización. El programa impide declarar esta pantalla como instrumento calibrado.
* Una referencia externa de siete verdes calibrados contiene además las marcas de la misma baliza. Se verifica el acuerdo de tiempos entre cámara directa, H.264 e instrumento. Solo los dos pulsos extremos ajustan el origen y el ritmo relativo. Los pulsos interiores permiten detectar un reloj incompatible. La señal del tejido no interviene en el ajuste. Se comparan centro, anillo, centro frente a anillo y testigo cercano frente al lejano.

La captura ordinaria de la app y el lector de T90 no se modifican. Los resultados de sincronía y las métricas se muestran en la app. Para repetir el análisis se deben conservar por separado el JSON de la captura y el de la referencia.

## Ensayo de integración

Se generaron dos secuencias de 252 cuadros cada una, 1080 × 1920 y marcas de 30 cuadros/s. La primera mantiene fijos los parches. La segunda traslada horizontalmente los cinco centrales hasta 20 píxeles en cada dirección, dejando los dos testigos y la baliza inmóviles. Los parches miden 47 × 47 píxeles y los cuadros de medición 39 × 39. Se produce una pérdida controlada de correspondencia espacial.

Una serie externa sintética a 250 Hz expresa los verdes programados antes de cuantizar a ocho bits. Se creó por separado a partir del estímulo matemático común. Su reloj tiene 234 ms de origen relativo y un factor de 1,004, con cinco marcas interiores desplazadas deliberadamente hasta 7,7 ms. La sincronización recuperó un factor de 1,00400002. La mayor discrepancia interior fue **7,73 ms** y los siete pulsos coincidieron en ambas vías de cámara. La tolerancia de la prueba se apoya en el intervalo entre cuadros. Una coincidencia por construcción no permite atribuir una precisión de milisegundos a un teléfono real.

En cada caso se analizaron **214 ventanas comunes** de unos 250 ms. Se usó el cambio del contraste centro–anillo, calculado como 2,2 veces el logaritmo del verde central dividido por la mediana de las cuatro medias periféricas. Los números siguientes son errores absolutos medios en unidades logarítmicas, sin unidades de tiempo.

| Situación | Directa frente a externa | H.264 frente a externa | Directa frente a H.264 | Sensibilidad al reloj |
|---|---:|---:|---:|---:|
| Parches fijos | 0,00746 | 0,01225 | 0,00933 | 0,01336 |
| Traslación de los cinco parches | 0,06365 | 0,06176 | 0,00795 | 0,01336 |
| Referencia con zonas intercambiadas | 0,07189 | 0,06936 | 0,00933 | 0,00565 |

* La traslación multiplicó por 8,53 el error de la vía directa frente a la referencia. Al mismo tiempo, la diferencia entre las dos señales de la cámara disminuyó. El contraste de los dos testigos, que no fueron desplazados, conservó un error directo de 0,00948 en ambas secuencias.
* El intercambio usa la misma toma fija y permuta el centro y el testigo cercano en el archivo de referencia. Las marcas de tiempo correctas permitieron el emparejamiento. Esto demuestra que una referencia del sitio equivocado puede superar los controles de reloj. La aplicación no identifica por sí sola ese error.
* La sensibilidad informa del mayor cambio de la referencia al adelantar o retrasar el reloj 33,334 ms en cada ventana y promediar esas magnitudes. Los cuatro indicadores no son componentes aditivos ni límites estadísticos. Los errores frente a la referencia combinan registro espacial, cuantización, exposición, calibración e incertidumbre temporal según el ensayo.

Las 214 ventanas se superponen. Los tres renglones proceden de solo dos secuencias. Esta prueba no acredita que la baliza física, las regiones anatómicas o un sensor de referencia se comporten como en la simulación.

## Pruebas y reproducción

Desde esta carpeta, con Python 3 y la biblioteca estándar, ejecutar

```sh
python3 -B auditar268.py
```

El auditor comprueba las huellas de los estímulos directos, regenera las siete señales teóricas de la referencia, detecta las subidas de baliza y recalcula el ajuste, las ventanas y los tres renglones desde [Banco268.json.gz](Banco268.json.gz). El archivo solo contiene trazas sintéticas numéricas. La lista de 17 rechazos en [Resultados.json](Resultados.json) procede de las pruebas Swift. Para repetir esos rechazos y el recorrido de VideoToolbox hace falta el repositorio, macOS y Xcode.

```sh
bash Research/Ciclos264/captura/probar.sh
```

Con Chrome y `playwright-core` disponible para Node, añadir `--pantalla`. Se comprobó la vista a dos anchuras, el número y ubicación de los parches, la cancelación, la interrupción, los siete pulsos y la descarga sin red con el reloj del navegador controlado. El lector Swift aceptó el archivo de pantalla con una cámara simulada, no produjo métricas de color y rechazó una marca interior alterada. Esta comprobación no usa el panel físico de la pantalla como sensor.

Se verificaron las compilaciones Release arm64 y Debug para pruebas en iOS sin firma. Los ensayos se ejecutaron en Mac. Las 17 contrapruebas de Swift cubren controles de formato, sincronización, continuidad, saturación, bloqueo y baliza. Se rechazaron además seis alteraciones de archivos mediante la ruta de lectura del Mac. La regresión de las siete series sin baliza reprodujo el resumen previo de 1.254 pares. En una ejecución con alta carga el generador llenó la cola del códec al intentar recuperar tiempo en ráfagas. La prueba se detuvo. Se espació la entrega de los cuadros sintéticos de 268 sin cambiar sus tiempos simulados ni el criterio de rechazo de la app. Falta medir la capacidad de sostener 30 cuadros/s en un iPhone real.

Para contrastar dos archivos locales tras la compilación, sin cargar imágenes ni enviar datos, desde la raíz del repositorio

```sh
build/ciclos264/captura/contrastar --comparar /ruta/toma.json /ruta/referencia.json
```

El resultado se imprime en la terminal. Mantener los archivos de personas fuera de la distribución. La aplicación no verifica el origen físico de las señales ni la calibración declarada por quien generó la referencia.
