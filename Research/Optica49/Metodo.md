# Cómo se separan luz, tejido y reloj

## Qué se observa

Se intenta fechar el primer 90 % de recuperación óptica del pulpejo que recibió la presión. El inicio es el primer movimiento de retirada del operador. En la simulación se conoce el déficit medio programado en el tejido. Su cruce por 0,10 define la referencia incluso si la mano tapa el primer tramo. Los algoritmos solo reciben imágenes, tiempos y las estimaciones del seguimiento. El tiempo real, la máscara del generador, el modo de cámara y la otra toma están fuera de la entrada.

La cifra se da en segundos desde la retirada estimada. La emisión es el momento del video en que ya había evidencia suficiente para darla. Alcanzar el plazo sin cifra significa que el registro es indeterminado. El sistema no deduce una duración mayor de 10 s de una ausencia de evidencia.

## Seis preguntas distintas

1. **¿Es el mismo tejido?** Se conserva el seguimiento de 48 y se usan 25 parches del contacto, 25 de la punta y dos grupos de 18 de la falange. Una segunda malla central usa nueve posiciones. Se eliminan instantes con soporte inferior a 0,4 o dispersión de seguimiento de 1,25 en adelante. No se rellenan vacíos de más de 0,55 s. La auditoría comprueba la identidad del dedo en la posición estimada del contacto a los 0,65 s de la retirada estimada. No demuestra identidad material de cada píxel durante todo el video.
2. **¿Lo explica la cámara?** El simulador mide el brillo del cuadro, ajusta lentamente la ganancia común y el balance por canal y aplica una curva tonal con compresión de altas luces, nivel negro y gamma. La evaluación varía la demora, la intensidad y el color del reflejo, el ruido y la compresión. Una de cada tres manos de cámara incluye un segundo pulso luminoso y cambios en la trayectoria que el piloto no contenía.
3. **¿Dónde aparece el cambio?** Se resta el cambio logarítmico de la falange al de cada punto y se conserva la discrepancia entre los dos grupos de referencia. La combinación de canales es 0,45 G + B − 1,45 R en unidades logarítmicas escaladas. La contribución de una muestra con saturación o exceso de rojo se reduce en un descriptor auxiliar solo mientras dure el exceso. Se añaden dos aproximaciones a la radiancia con gamma 1,8 y 2,4. La cámara exacta y la absorción absoluta siguen siendo desconocidas.
4. **¿Cuándo ocurrió?** La red temporal estima el residuo del reflejo sobre 31 instantes y 43 descriptores por instante. Usa tres capas residuales con separaciones de 1, 2 y 4 muestras. El origen de contraste es la mediana de las cuatro últimas muestras del tramo que ya se ha observado. Sirve para centrar y es una limitación en recuperaciones lentas. La llegada a cero de esta señal no autoriza un cierre.
5. **¿Qué tan ambiguo es?** Se conserva la decisión previa de 48T y se corrige el tiempo con el 60 % del error predicho, limitado a ±0,55 s. Se usan exclusivamente imágenes hasta la emisión original. Si el mapa no sirve se conserva la cifra previa. Una segunda oportunidad en el primer cuadro desde los 9,8 s combina la mediana de 192 árboles y la mediana de la mezcla de cuatro redes sobre 40 intervalos de 0,25 s. Se aplica el [veto fijado antes del examen](Plan.md). El color de reposo interviene solo en el veto. La dispersión de los árboles y los cuantiles de las redes son descriptivos. No hay una garantía de cobertura de intervalos para personas.
6. **¿Podría otra historia producir las mismas imágenes?** Se fuerza en el simulador una intervención por vez y se miden los efectos sobre la señal y el reloj. En el caso extremo, dos recuperaciones distintas quedaron codificadas en un único MP4 idéntico byte a byte. Ningún lector de ese archivo aislado puede distinguir los dos desenlaces. Una salida prudente es abstenerse.

El [motor](motor49.py) no puede mirar un segundo video de la mano. La red correctora se ajustó con 667 pares de entrenamiento con y sin reflejo. Para el reloj adicional se calcularon predicciones sobre cuatro bloques de manos excluidas de su propio ajuste óptico. El corrector fijo se aplicó al ajuste de residuos de la primera rama. Los parámetros de la comparación sin red se volvieron a aprender con la señal sin corregir, manteniendo falange, máscara y reglas de aceptación. Las dos ramas se comparan en [Resultados49.json](datos/Resultados49.json).

## Separación de muestras

| Función | Manos | Escenarios |
|---|---:|---:|
| Aprendizaje con bancos históricos | 1.848 | 7.176 |
| Selección de parámetros | 840 | 2.160 |
| Piloto de cámara | 96 | 768 |
| Examen nuevo de 49 | 1.032 | 3.696 |
| Réplica de compresión | 144 | 720 con dos codificaciones por escenario |

El examen final de 48C y la reserva 2.1.5 quedan fuera. El examen de 49 incluye 3.695 archivos distintos en 3.696 escenarios por la colisión documentada. Las dos etiquetas se conservan en sus grupos previstos. No se comparten manos ni archivos entre aprendizaje, desarrollo, piloto y examen. El análisis de 960 tomas recodificadas reutiliza manos del examen y queda separado de la réplica.

La incertidumbre de los cambios se resume con los percentiles 2,5 y 97,5 de 5.000 remuestreos por mano con todas sus versiones juntas. Para el error común se divide la suma de los cambios de error por el número de mediciones comunes de cada remuestreo. Cero falsos nuevos en una muestra no garantiza un riesgo futuro idéntico. La mezcla de escenarios está diseñada para explorar fallos y no se ha ponderado por prevalencias en la práctica.

## Reproducción en el proyecto

La carpeta de trabajo es `Research/Optica49`. Se necesitan el entorno Python del proyecto, FFmpeg con libx264, NumPy, SciPy, PyTorch, OpenCV, scikit-learn y [los bancos y modelos anteriores](../Huella48/Metodo.md). Los siete archivos de pesos de 49 van en `build/r49` y se verifican por SHA-256 al leerlos. El lector del estudio conserva 48T como comparación histórica por defecto. Para elegir 49 explícitamente se puede ejecutar lo siguiente con un video local.

```sh
source ./entorno.sh
shasum -a 256 -c codigo.sha256
shasum -a 256 -c replica.sha256
"$PYTHON" lector49.py /ruta/toma.mp4 --motor 49
```

La lectura individual devuelve JSON, vuelve a ejecutar el cierre sobre el tramo visible y omite la cifra si no se reproduce. En el examen se recortó el MP4 físicamente en cada emisión de 49. Se volvió a decodificar y analizar desde cero. Se comprobó también que retirar los datos de reposo impide que la rama nueva emita por sí sola y que eliminar cuadros futuros no cambia el cierre.

Para repetir el estudio completo en un directorio de trabajo con los modelos fijados se ejecuta la secuencia siguiente. Las comprobaciones de huella digital protegen contra la ejecución accidental de un motor diferente. No se deben desactivar las aserciones de Python.

```sh
source ./entorno.sh
set -e
"$PYTHON" banco49.py
"$PYTHON" camara49.py piloto sensor
"$PYTHON" examen49.py
"$PYTHON" resumen49.py
"$PYTHON" pruebas49.py
"$PYTHON" compresion49.py
"$PYTHON" verificar_compresion49.py
"$PYTHON" replica49.py
"$PYTHON" informe_replica49.py
"$PYTHON" panel49.py
export U="$work" Y="$PWD/../../../outputs/Capilar-49"
NODE_PATH="$base/r46/check/node_modules" node panel49.cjs
```

El visor funciona sin conexión e incorpora los MP4 de ocho comparaciones. Su prueba de navegador usa Chrome y playwright-core en la instalación local. Para entrenar de nuevo, trabajar en una copia separada antes de la fase de examen. Cambios de versiones o de plataforma pueden producir pesos distintos. La comparación publicada exige los archivos con los sellos originales.

```sh
"$PYTHON" cache49.py ajuste desarrollo piloto
"$PYTHON" preparar49.py ajuste desarrollo piloto
"$PYTHON" aprender49.py
"$PYTHON" entrenar49.py
"$PYTHON" entrenar_prefijo49.py
"$PYTHON" ajustar_distribucion49.py
```

El archivo `Medir-49.command` de este proyecto abre un selector local en macOS y ejecuta el lector con el motor 49. También acepta un argumento con la ruta del archivo. No envía el video fuera del equipo. La comprobación automática usó la ruta directa en una toma con cifra y otra indeterminada. El selector y el diálogo de macOS se verificaron por compilación. La lectura de archivos se limita al tramo inicial de 40 segundos y la decisión a la ventana óptica indicada. El visor de simulaciones se distribuye por separado y funciona sin Python.

Para regenerar el contraste posterior de los tres factores se ejecuta `"$PYTHON" factorial49.py` tras el estudio de compresión. Sus resultados son exploratorios. El proceso verifica que los bytes de la rama original coincidan con el MP4 ya evaluado antes de aceptar la nueva codificación.
