# Cómo reproducir Capilar 55

## Uso local

Abre **Explorar.html** sin conexión en un navegador con soporte para MP4. Elige un parche y navega entre los ejemplos 01 y 02 con el botón de comparación. Conserva el tiempo y la zona. El cursor de reproducción mueve la imagen. Los botones de corte cambian los datos disponibles para el lector. El mapa de demora de los dos primeros ejemplos resume hasta los 9,8 s y no interviene en decisiones de cortes anteriores. Las ocho escenas se seleccionaron para explicar tanto aciertos como fallos.

En macOS, **Medir-55.command** abre un selector o admite una ruta local. Conserva la estructura completa del ZIP, instala FFmpeg con ffprobe y usa un intérprete con los paquetes de requisitos.txt. Se probó en Apple Silicon con Python 3.12. El paquete no incluye el entorno Python ni el programa de iOS. En la raíz extraída se puede comprobar la integridad y leer el ejemplo así

```sh
shasum -a 256 --status -c archivos.sha256
PYTHON="$(command -v python3)" zsh outputs/Capilar-55/Medir-55.command outputs/Capilar-55/Ejemplo-simulado.mp4
```

En la primera escena, el T90 simulado es de 5,41 s. La retirada estimada sucede a los 4,55 s del archivo. La cifra corregida es de 5,56 s y se confirma 9,80 s después de la retirada estimada. El momento de confirmación y el tiempo de recuperación son cantidades distintas. El archivo puede durar hasta 40 s. Si el lector se abstiene, la duración queda indeterminada.

Para probar la variante exploratoria temporal, añade `--temporal` antes de la ruta al video. Mantiene la anatomía de 54 y prescinde de la nueva geometría en la corrección y en el permiso adicional. La lectura predeterminada es 55.

## Qué sigue la cámara

El seguimiento, la selección del pulpejo comprimido y la referencia de la falange son los de las versiones anteriores. La malla principal de 25 posiciones se mueve con el dedo estimado. La alternativa aporta otras 25 y se usan 36 parches de referencia en dos grupos. La malla y el disco de 49 posiciones del centro óptico refinado son dos estimaciones del mismo tejido y sus centros pueden diferir. Una identificación equivocada del dedo puede afectar a todos los relojes.

En cada corte se vuelven a calcular 46 muestras desde 0,60 s hasta 0,14 s antes del corte. Se seleccionan fotogramas posteriores al inicio de la retirada, dentro del prefijo disponible. Se descartan series con huecos o seguimiento insuficiente. Se usan medianas de los tres fotogramas más próximos. La referencia de los últimos cuatro puntos centra las señales visibles. El T90 no se calcula por un porcentaje fijo de esa cola. Un corte temprano sigue siendo susceptible de sesgo. No se usa el color de reposo en las correcciones de tiempo.

Se separan los cocientes logarítmicos de color respecto de la falange y una aproximación a la luz lineal con exponente 2,2. La cámara simulada no siempre responde con ese exponente. La segunda transformación reduce algunas variaciones aditivas pero no garantiza separar el reflejo. Se ponderan la persistencia, los cambios de signo y la variación del rojo. El rojo es sensible a la luz y tampoco es una medida pura del brillo.

La representación temporal tiene 33 componentes. La espacial añade 21 con el contraste entre centro y periferia, la inclinación del campo, la correlación retardada entre vecinos y su coincidencia con la luz, sin una dirección privilegiada. Para dos parches A y B se compara A(t−d)B(t) con B(t−d)A(t), usando d de 0,30, 0,60 y 1,00 s aproximados al muestreo del prefijo. Al permutar las posiciones de los mismos parches en 300 prefijos cambiaron los 300 bloques espaciales. La variación máxima en los temporales fue 0,00000382, compatible con el redondeo de las operaciones.

## Aprendizaje y decisiones

- La primera familia entrenó tres redes por representación con 43.090 observaciones y 25.257 cruces observados. La segunda familia entrenó dos redes por representación sobre una selección común de 25.869 observaciones. Estas muestras se solapan y no se suman como casos independientes. Se estiman posición del cruce, indicios de pausa, cambio de fase y brillo.
- Calibración posterior en 3.826 visitas con cruce de otras 535 manos. Cinco divisiones por mano para las comparaciones de desarrollo. Los árboles aprenden el error respecto de la propuesta de 54 a varias escalas. Las redes y los pesos de inferencia se conservan en archivos NumPy con suma de comprobación. El brazo temporal retiene el seguimiento y la geometría ya presentes en 54.
- Si hay acuerdo en que el fenómeno es continuo, se reduce el ajuste. Si las señales sugieren una reanudación, se permite corregir un sesgo mayor. El T90 sigue entre la retirada y el instante en que se emite. Una ampliación exige haber llegado al control de 9,8 s, seguimiento estable, compatibilidad con el reposo, concordancia entre relojes y corroboración en los sectores del pulpejo. La secuencia espacial por sí sola nunca habilita una cifra.
- El lector conserva la primera decisión. Se verifican recortes físicos sin recodificar en las esperas y emisiones. La precisión de la localización de la retirada no se valida por separado en personas. Los índices internos y la dispersión de las redes no son intervalos de confianza clínicos. En 58 de las 625 válidas de los cinco exámenes no se pudo o no correspondía aplicar la corrección nueva.
- Los cinco exámenes suman 712 manos. Las otras 88 manos nuevas fueron pilotos y no cuentan en el resultado. Los 5.000 remuestreos agrupan todas las tomas de una misma mano. Se mantienen fuera el video personal, la reserva 2.1.5 y el banco 48C. El presente diseño no evalúa el rendimiento en pacientes ni la comparación con profesionales.

## Ejecución del laboratorio

Para rehacer la investigación se necesitan los bancos locales históricos y sus resultados hasta 54, incluidas las dos series de ondas de 54. El ZIP incluye los pesos para inferencia y la auditoría de esta ronda, sin los bancos completos. Se separan los resultados de desarrollo de los exámenes nuevos. Los programas de evaluación comprueban el sello del código y de los pesos antes de puntuar. Si se reentrena un modelo, los pesos pueden variar y el sello original deja de describir esa versión.

```sh
cd Capilar/Research/Propagacion55
source ./entorno.sh
"$PYTHON" banco55.py
"$PYTHON" previa55.py
"$PYTHON" datos55.py frentes curso anteriores desarrollo base
"$PYTHON" campo55.py frentes curso anteriores desarrollo base
for k in espacio temporal; do "$PYTHON" entrenar55.py "$k"; done
for k in onda curva; do
  for j in 0 1; do "$PYTHON" dinamica55.py "$k" "$j"; done
done
"$PYTHON" dinamica55.py pack 2
"$PYTHON" muestras55.py desarrollo piloto ensayo
"$PYTHON" calibrar55.py
"$PYTHON" comparar55.py
"$PYTHON" examen55.py piloto ensayo
"$PYTHON" verificar55.py piloto ensayo
"$PYTHON" examen55.py
"$PYTHON" verificar55.py
"$PYTHON" resumen55.py final
"$PYTHON" medir_ondas55.py
"$PYTHON" placebo55.py
"$PYTHON" controles55.py congelados
"$PYTHON" controles55.py
"$PYTHON" replica55.py
"$PYTHON" direccion55.py
"$PYTHON" comprobar_luz55.py
"$PYTHON" auditar55.py
"$PYTHON" tablas55.py
"$PYTHON" panel55.py
```

Usar un directorio de resultados limpio para reentrenar. Los archivos intermedios fase-*.json incluyen predicciones de las redes y solo son reutilizables con los mismos pesos. Para probar el visor se usaron Node, playwright-core y Chrome. El empaquetador entregar55.py incorpora el paquete verificado de Capilar 54.

La verificación física del modelo espacial en la réplica incluyó otras 196 emisiones y 160 esperas. En el modelo temporal ampliado se verificaron 644 emisiones en los cinco exámenes y 200 en la réplica, con los mismos 514 y 160 pasos de espera. El resumen de esta prueba está en datos/AuditoriaTemporal.json.

En las tablas, **sin_mapa** usa la corrección temporal en las mismas oportunidades de 54 y **reloj** hace lo mismo con la corrección espacial. **55 temporal exploratorio** en Comparativa.csv permite también mediciones adicionales. El conjunto de cinco exámenes y la réplica se presentan por separado. En Por-video.csv, el campo de emisión usa como origen la retirada programada, que el lector desconoce. Falsos-positivos.csv recoge las doce emisiones falsas compartidas por 54 y 55.
