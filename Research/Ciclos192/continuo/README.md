# Intervalos de entrenamiento y transferencia temporal · Capilar 192

El laboratorio compara dos distribuciones de duraciones con la misma escena y reserva dos formas de curva para estudiar la transferencia del lector. Los datos corresponden a videos sintéticos. Se mantiene el mismo generador de anatomía y cámara, por lo que la prueba cambia la cinética y no evalúa generalización a personas.

## Entrenamiento

[Generación de MP4](generar.py) · [Perfiles y parejas](perfiles.py)

Para cada una de las 144 manos de entrenamiento se programan cuatro videos. Una pareja tiene un T90 continuo entre 6 y menos de 8 s y la otra entre 4 y menos de 9 s. Cada pareja compara un cruce y una detención que comienza con la misma trayectoria. En las cuatro películas se mantienen el dedo, el operador, la cámara, el contraste, el comienzo de la retirada, la perturbación y el tipo de curva. La hipótesis es que el intervalo de tiempos aprendido puede desplazar las fechas hacia el centro del intervalo.

| Muestra | Manos | Videos | Cruces programados | Detenciones |
|---|---:|---:|---:|---:|
| Entrenamiento, grupo 0 | 144 | 288 | 144 | 144 |
| Entrenamiento, grupo 1 | Las mismas 144 | 288 | 144 | 144 |
| Transferencia, Hill | 48 nuevas | 96 | 48 | 48 |
| Transferencia, gamma | Las mismas 48 | 96 | 48 | 48 |

Las semillas 10100001–10100144 cubren 16 combinaciones de dos cámaras, dos grupos de contraste y cuatro condiciones ópticas. Son imagen limpia, foco de luz, movimiento o ambos. Las nueve manos de cada combinación cubren nueve subintervalos de igual longitud con un tiempo aleatorio continuo por subintervalo. El contraste tisular base es 1. En la mitad de contraste aumentado se reparten los multiplicadores 2, 3,25 y 4,5. Ese grupo también varía la exposición. Es una condición compuesta y no sirve por sí sola para identificar el efecto del contraste. El brazo se aplica en el renderizado por separado de la selección de la trayectoria. Los pares conservan la misma forma de control y el mismo déficit de detención.

El registro de video usa el motor original y produce perfiles de 38 instantes con 92 variables. El archivo local perfiles.npz conserva x, y, keys, seed y group. Las columnas de y indican cruce, T90 y posición del control emparejado dentro del mismo archivo. El valor −1 indica que el campo no procede o falta el control. El [constructor de entrenamiento](../datos192.py) filtra los grupos incompletos y vuelve a asignar los índices de pareja al añadir material histórico. Las claves y semillas sirven para auditar la separación.

## Prueba de transferencia

[Generador de Hill y gamma](transferencia.py) · [Auditoría de trayectorias y píxeles](comprobar.py)

Cada una de las 48 manos adicionales, semillas 10101001–10101048, utiliza un T90 entre 4 y menos de 9 s compartido por dos familias nuevas de curva. Hay un tiempo por cada una de 48 subdivisiones. Cada combinación de cámara, grupo de contraste y perturbación tiene una mano en cada tercio del intervalo. Ambas familias se aplican a la misma mano. Las diferencias de cámara, contraste y T90 quedan emparejadas entre familias.

Para cada una de las 13 regiones se usa el tiempo normalizado por una escala positiva tras el retardo local, limitado por abajo a cero. Si ese tiempo es u, el déficit de color en el grupo 0 sigue la función de Hill 1/(1 + uᵖ), con exponente aleatorio por mano entre 1,3 y 3,8. El grupo 1 sigue la supervivencia gamma regularizada Q(a, u), con forma aleatoria entre 2,1 y 5,8. La escala se resuelve con el método de Brent por mano y familia para que el déficit agregado, ponderado por masa del tejido, valga 0,10 en el tiempo continuo elegido. Esto se comprueba con tolerancia de 10⁻⁸. El control limita la recuperación antes del cruce siguiendo la misma regla de detención brusca o suave empleada en el desarrollo.

El tiempo de referencia pertenece al modelo latente de color. Que el déficit atraviese 0,10 no implica que una cámara pueda distinguir ese instante del control, especialmente si la compresión oculta las diferencias. La comprobación de coherencia recorre los fotogramas de cada pareja y exige igualdad hasta la separación de las trayectorias del tejido. Los pares visualmente indistinguibles permanecen en la muestra.

## Reproducción local

Desde Research/Ciclos192/continuo en una copia completa de Capilar con los pesos previos y los recursos del simulador.

```sh
. ./entorno.sh
WORKERS=7 "$P" -B generar.py
"$P" -B perfiles.py
"$P" -B comprobar.py continuo
WORKERS=3 "$P" -B transferencia.py
"$P" -B comprobar.py transferencia
"$P" -B Verificar.py --generar
```

Usar un directorio de construcción limpio para regenerar el material. Los MP4, los registros intermedios y los manifiestos quedan en build/ciclos192/continuo y su subdirectorio transferencia. Sin los MP4 se puede revisar la separación y el equilibrio de las muestras con Python estándar mediante `python3.12 -B Verificar.py`. El script no entrena ni evalúa predicciones.

## Límites de resolución de la prueba de transferencia

La [verificación de las dos curvas](Integridad-transferencia.json) confirmó 192 MP4 distintos, cada uno a 30 fotogramas por segundo. En las 96 parejas el primer cambio visible no precedió a la bifurcación del tejido. El primer fotograma posterior al T90 se retrasó como máximo 0,032 s respecto del objetivo continuo. El déficit mínimo en los controles fue 0,10092. El orden de magnitud de esa diferencia ilustra la dificultad de distinguir un cruce del 90 % de una detención cercana.

Al T90, tres parejas Hill y cuatro gamma todavía tenían secuencias idénticas hasta ese instante, incluidos todos los píxeles. Medio segundo después, al menos un fotograma difería en cada pareja. Una diferencia aislada de píxel no garantiza que el cruce pueda identificarse. Un modelo que acceda al video completo puede usar evidencia posterior al instante estimado.

## Rendimiento del generador

En la [matriz de desarrollo](Perfiles.json) se conservaron los 576 perfiles de 144 manos. El [control de integridad](Integridad-continuo.json) verificó los 576 MP4 y la coincidencia de los prefijos de color de las 288 parejas. En el intervalo estrecho hubo 11 parejas aún idénticas al T90, una de ellas hasta medio segundo después. En el amplio hubo ocho al T90 y ninguna medio segundo después. Se comparó cualquier cambio en el video decodificado.

| Intervalo del T90 del simulador | Grupo estrecho | Grupo amplio |
|---|---:|---:|
| 4 a menos de 5 s | 0 | 27 |
| 5 a menos de 6 s | 0 | 33 |
| 6 a menos de 7 s | 77 | 25 |
| 7 a menos de 8 s | 67 | 35 |
| 8 a menos de 9 s | 0 | 24 |

Las nueve franjas de muestreo tienen igual longitud dentro de cada grupo. Sus bordes no coinciden necesariamente con los segundos enteros. El [diseño de ambos conjuntos](Diseno.json) conserva claves, huellas de archivo, tiempos y el primer fotograma de separación. Todas las 768 películas son distintas. Las muestras de una misma mano son dependientes.
