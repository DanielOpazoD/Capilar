# Capilar 600 · Prueba de transferencia a la captura directa

Se quiere saber si un alumno que solo observa la señal de la cámara y el giro del teléfono puede medir el tiempo cuando cambia la escena. El banco usa cuadros sintéticos procesados localmente en macOS por el código Swift de captura del iPhone. No contiene grabaciones de personas. No hay entradas de los dos iluminadores virtuales de 588B.

## Diseño definido antes de evaluar los modelos

[Banco600.swift](Banco600.swift) amplía los ensayos de [594](../Ciclos590/Cuadros594.md). Para cada perfil se simulan una superficie curva con reflejos, una textura que se desplaza, cambios de orientación, un campo de iluminación variable, ganancia y respuesta tonal por canal, exposición, posición del dedo y desfase entre zonas. La ganancia se aplica a la imagen de referencia y a los cuadros siguientes. La respuesta tonal opera sobre los cambios locales. Es una aproximación a la señal ya procesada por la cámara. No reproduce toda la cadena óptica del iPhone.

| Partición | Perfiles | Tomas | Recuperaciones | Controles sin cruce | Cruces después de 8 s |
|---|---:|---:|---:|---:|---:|
| Piloto para desarrollo | 16 | 196 | 48 | 132 | 16 |
| Examen Swift | 48 | 588 | 144 | 396 | 48 |

Cada perfil aporta 12 tomas y, en un cuarto de los perfiles, una copia indistinguible adicional. Los cuatro grupos combinan cámara quieta o en movimiento con luz ambiental o luz continua integrada. La luz permanece fija durante la medición. Hay 36 llegadas por intervalo en el examen, de 1,05 a 3 s, de 3 a 6 s, de 6 a 7,5 s y de 7,5 a 8 s. Las tres variantes de llegada en un mismo perfil comparten T90. Son observaciones correlacionadas. Se debe remuestrear por perfil. Esta distribución no estima la prevalencia de dificultades en pacientes.

- Las tres llegadas de cada perfil corresponden a cambio local, cambio con oscilación neutra de toda la imagen y cambio con tres de los ocho testigos afectados.
- Los ocho controles fijos representan detención entre 87 y 89,99 %, detención con deriva de luz, sombra cromática lateral, contribución aditiva, giro, destello transitorio, reflejo coloreado y compensación local. En esta última, la luz compensa el déficit entre la curva detenida y la progresiva con distintas ganancias por canal entre 0,75 y 1,25.
- La copia reproduce byte por byte la señal de la llegada de su perfil con otra causa asignada en el simulador. Cualquier respuesta de un lector determinista ante una de las dos observaciones debe repetirse ante la otra. Ambas se conservan en los recuentos.
- La llegada pendiente cruza a los 8,03–9,88 s. Una cifra antes del límite se clasifica como anticipación. Una abstención no establece prolongación.

## Captura y controles

Se componen 421 cuadros BGRA de 1080 × 1920 a 30 Hz por toma, además de la comparación previa de luz en los perfiles que la usan. Es un patrón de prueba localizado en los parches de medida. No es una reconstrucción fotorrealista de un dedo. Durante la compresión se oculta el tejido. El inicio de la retirada se fija externamente en el cuadro 120, a 4.000.000 µs. No se mide aquí la capacidad de detectar ese instante. La referencia fisiológica sintética se define por la media de las fracciones latentes de 13 zonas con desfase espacial de media cero. El lector dispone de una ventana de 8 s y de otras 2 s para confirmar.

Los perfiles del piloto abarcan 60000–60015 y los del examen 60100–60147. Las semillas del render comienzan en 60.000.000 y las del calendario en 60.100.000, sin solapamiento. Ningún identificador entra en la extracción. El [puente](nativo600.py) usa el lector 594, conserva las pérdidas como NaN y separa las anotaciones del tensor de observación. Las tomas rechazadas permanecen en el denominador.

Cada fila tiene 20 muestras de reposo entre −4,0 y −2,1 s, y otras 101 entre la retirada y los 10 s, a 10 Hz. Se extraen tres contrastes relativos a la referencia de cámara, 22 log(R/G), 22 log(B/G) y 22 log(G), junto a la textura y dos ángulos integrados del giroscopio. El prefijo incluye la muestra de 8 s. Un hueco que aparece después de ese límite invalida solo la cola de confirmación. Las tres variantes positivas tienen clase `llega`. Las demás, incluidas `pendiente` y `copia`, entregan `None` en el campo de verdad.

## Reproducción local

Desde Research/Ciclos596, en macOS Apple Silicon con Xcode y Python con NumPy. La carpeta de salida debe estar libre de bancos previos. Se puede dirigir a otra carpeta con el primer argumento de cuadros600.sh y usar la variable CAPILAR_CUADROS600 al lanzar las pruebas.

```bash
export CAPILAR_PYTHON=python3
export PYTHONPATH="$PWD:$PWD/../Ciclos590:$PWD/../Ciclos576:$PWD/../Ciclos570:$PWD/../Ciclos564"
bash cuadros600.sh
"$CAPILAR_PYTHON" -B -m unittest pruebas600n
```

En cada partición se guarda la captura en camara600, la matriz de observación en senales600.npz y la anotación en plan600.json. La llamada samples("swift") de nativo600 devuelve identificador, perfil, clase, T90 de referencia o None, color [121,21,3], textura [121,21] y posición angular [121,2].

## Auditoría de captura sin abrir las predicciones

La tabla cuenta las tomas en que se pudo extraer la señal completa. El resultado describe el límite técnico de entrada al modelo. La cobertura de T90 se calcula por separado.

| Banco | Señales completas | Llegadas | Controles | Pendientes | Pares idénticos legibles |
|---|---:|---:|---:|---:|---:|
| Piloto | 184/196 | 45/48 | 124/132 | 15/16 | 4/4 |
| Examen Swift | 551/588 | 135/144 | 371/396 | 45/48 | 11/12 |

Los rechazos abarcan las variantes completas de cuatro perfiles móviles, todos con incidencias previas a la presión. En el examen quedan legibles 36/36, 33/36, 36/36 y 30/36 llegadas en los cuatro intervalos crecientes. Por tanto, incluso con un estimador perfecto, la exigencia de 21 zonas completas limita la cobertura de 7,5 a 8 s al 83,3 % en este banco.

| Perfil | Luz integrada | T90 programado | Tomas rechazadas | Motivo |
|---|---|---:|---:|---|
| 60001 | Apagada | 3,467 s | 12 | Deriva inicial en la zona 12 |
| 60111 | Apagada | 7,605 s | 13 | Deriva inicial en las zonas 1, 4, 5, 9, 10 y 12 |
| 60127 | Apagada | 7,788 s | 12 | Deriva inicial en las zonas 7 y 11 |
| 60141 | Encendida | 5,739 s | 12 | Pérdida de seguimiento desde el cuadro 56, antes de ocultar el tejido |

Las zonas se numeran desde cero. En los tres perfiles con deriva se conservaron los ocho testigos de la periferia. En 60141 la comparación de las variantes `mixta` y `llega` reveló que el registro del cuadro completo puede perderse en momentos distintos. La primera versión de la prueba suponía que los testigos exportados coincidirían incluso en ese caso. En nueve cuadros adicionales de `mixta`, Swift marcó las 21 zonas como perdidas. La prueba ahora exige igualdad siempre que haya observación y solo permite esta diferencia si las dos tomas se rechazaron y una tiene pérdida global explícita en ese cuadro.

Pasaron ocho pruebas de integridad, separación, emparejamiento, sincronización y tratamiento de pérdidas. Se conservaron sin cambios todas las filas de la primera generación. Las huellas SHA-256 permiten identificar los archivos exactos usados.

| Banco | Archivo | SHA-256 |
|---|---|---|
| Piloto | camara600/pruebas.json | `24b239a10029448d8703e6fca33638bfb2b5fe3efd7e5c7152d2e8d1d2cca50d` |
| Piloto | plan600.json | `71edd5e4c5772f518fb426a4e11a109d7ff77d53a3c137742cab2c643caac469` |
| Piloto | senales600.npz | `2e31006235696bc28cd6b4a9975ce78c44bbe6ac6bade44de13c24898b797619` |
| Swift | camara600/pruebas.json | `425f46efead469c32d698eca449de4a11218e49b5e0553c3b23ddc21fb322f32` |
| Swift | plan600.json | `51a32a784d6857496b78f1f73cf023cecabb1bb90792ddb70a019b0aead7dbaa` |
| Swift | senales600.npz | `a8c5bb10cca7135be5f6de3e2a4f0d33354407d1661add1c0269b0b8875e5f16` |
