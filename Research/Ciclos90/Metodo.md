# Método y reproducción experimental

La fecha objetivo es el primer T90 del simulador, medido desde el comienzo de la retirada. El lector procesa un video y compara 38 ventanas a 4 Hz de 0,50 a 9,75 s con una observación en reposo. Los nuevos ajustes de fecha usan una decisión retrospectiva a los 9,9 s del inicio estimado. Se conserva la hora declarada por las lecturas previas que no se revisan. Se cuentan como falsos los controles con emisión y las cifras anunciadas antes del cruce. Una cifra a tiempo con error de 0,50 s o superior es válida pero inexacta. Ver [criterios previos](Protocolo.md).

## Observación y aprendizaje

Los 150 puntos del seguimiento previo alimentan el análisis en luz lineal aproximada. Se miden logaritmos relativos de verde y azul sobre rojo, contraste rojo menos verde, brillo y calidad en 13 zonas. Otros 114 puntos completan el disco para estimar gradientes y variación espacial. Se usan ocho puntos del anillo y quince de la falange como referencias. Los cambios de estabilidad y orientación del patrón son indicadores indirectos de movimiento. Un reflejo cromático focal puede engañar a todos ellos.

La primera colección procede de 84–87 y contiene 1.905 perfiles. Se elige la época de entrenamiento en 480 perfiles de 88 y se calibran decisiones con 953 de 89. Ninguno de estos tres conjuntos es confirmatorio en este estudio. Los ciclos 93 y 94 agregan 766 perfiles con intervenciones controladas y preservan la partición por mano. El banco adicional comparte generador y factores con la prueba de intervención. Esto mide transferencia a otras manos del mismo mundo simulado. Hacen falta distintos modelos de cámara y pruebas externas con referencias independientes.

El banco de GPU tiene solo matrices de observaciones y de supervisión. Las vinculaciones entre vistas existen únicamente en la función de entrenamiento. El lector desconoce la semilla, el tipo de control, el tiempo verdadero y los gemelos. Las redes 92–94 incorporan observaciones de 83. Las salidas de versiones previas se usan solo si el comparador correspondiente está en la cadena de decisión. Las inferencias por lotes pueden diferir levemente de las individuales. Relectura.json cuantifica ese efecto antes de la corrección y RelecturaEstable.json después.

## Reproducir desde el repositorio

Los resultados, 48 videos de ejemplo y el verificador estándar viajan en el paquete. Para volver a ejecutar la inferencia se necesitan el repositorio con los lectores anteriores, sus dependencias y los datos generados. Trabajar en Research/Ciclos90. El entorno empleado usa Python 3.12, PyTorch, OpenCV y NumPy.

```sh
python3 -B verificar.py
python3 -B auditoria/pruebas.py
. ./entorno.sh
export P="$PWD/../../build/r63/verificar/.venv/bin/python"
"$P" -B pruebas90.py
"$P" -B lector90.py r95/muestra0-0.mp4
"$P" -B lector90.py --ciclo 91 r95/muestra0-0.mp4
```

Para los datos consultar el [generador de los seis lotes](simulador/README.md) y el [diseño factorial](reto/README.md). Tras reproducir las carpetas de datos y los perfiles históricos, extraer90.py prepara los lotes 90 a 95, reto90.py capture prepara el reto y bancoRival.py capture prepara su complemento de entrenamiento. Para generar bancos en una copia de trabajo sin sellos previos se usan evidencia90.py para 90, bancoPares.py 91, bancoRival.py 92 y simetria93.py 93. Se reutiliza este último banco como banco94.npz. Las huellas de los archivos comprimidos dependen del entorno. Revisar el [procedimiento de réplica de GPU](nube/README.md) antes de realizar un entrenamiento nuevo que implique gasto.

Cada carpeta r90–r94 incluye la hipótesis, la respuesta de Gemini, la calibración, los pesos, el sello y la comparación. Las consultas compartieron preguntas técnicas y resultados agregados de simulación. Las propuestas de Gemini son material de discusión. Las decisiones se documentan en Hipotesis.md y Balance.json. Para reconstruir la inferencia con pesos existentes usar ciclo90.py K evaluate en una copia de trabajo. Los programas comun90.py, diagnostico90.py 95, incertidumbre94.py, ablacion93.py y reto90.py evaluate realizan los análisis secundarios. El cierre de 95 es previo a estos análisis. No deben utilizarse para volver a seleccionar al ganador.

## Alcance

La comparación evalúa los mismos MP4 para cada par de lectores y no extrapola de las cifras seleccionadas al total de videos. Los intervalos de las diferencias se obtienen con 10.000 remuestreos por mano. Las pruebas adaptativas son exploratorias. Los ejemplos del panel se eligen después de la evaluación. El análisis no comprueba fiabilidad clínica, equivalencia con perfusión real ni superioridad sobre observadores humanos. La aplicación de iPhone y macOS permanece sin cambios.
