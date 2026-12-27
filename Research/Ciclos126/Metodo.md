# Qué se puso a prueba

El [protocolo](Protocolo.md) distingue entre detectar un cruce real en la simulación y asignarle una fecha. Una toma que se detiene justo antes del 90 % puede ser casi idéntica a otra que sí lo alcanza. Cada ingreso tiene dos costes potenciales, un anuncio falso y un tiempo erróneo. La cobertura por sí sola no evalúa ninguno.

## Datos y separación

| Uso | Series | Alcance |
|---|---|---|
| Ajustar redes | 84–95 salvo 88 y el banco simétrico adicional | 6.968 perfiles de 718 manos |
| Seleccionar época | 88 | 480 perfiles de otras 48 manos |
| Ajustar detectores y relojes locales | 96–107 | 6.672 perfiles, rotando un banco fuera del ajuste |
| Calibración histórica | 109, 110, 111, 113 y sus retos | 3.319 perfiles |
| Comparar alternativas | 119, 125 y sus retos | 3.811 perfiles |
| Único examen posterior al cierre | 131, deriva y estrés | 1.920 MP4 de 240 manos distintas |

Las series históricas hasta el 125 se consideran desarrollo, incluidas las que antes sirvieron de examen. Las etiquetas simuladas se emplean para entrenar o puntuar. En la lectura de cada MP4 el modelo desconoce el tiempo real, la condición óptica, el control gemelo y la identidad de la mano. Los tres bancos nuevos se generaron antes de decidir la regla. Se comprobó su integridad y se estudió la codificación sin usar las salidas del lector. Las semillas, claves y huellas de los videos se contrastaron con las colecciones anteriores. Todos proceden de simuladores relacionados. La independencia de manos no equivale a una validación externa con otras cámaras o personas.

## 126 y 127 · Suprimir el salto por fecha

En 124 la puntuación requerida para un ingreso adicional bajaba de 3,462 a 1,969 cuando el T90 propuesto alcanzaba 7,7 s. La [intervención histórica](r126/Discontinuidad.json) mantiene fijos la elegibilidad y el puntaje y sustituye solo la banda. De 627 propuestas elegibles, 244 hubieran cambiado al forzar la banda contigua. De las 34 dentro de ±0,25 s del límite, nueve cambiaron. Este segundo resultado describe la vecindad del corte. Ninguno cuenta errores observados directamente.

El [primer detector](puerta127.py) observa contrastes, dispersión entre modelos y zonas, evolución al final, saturación y evidencia de recuperación. Una regresión logística regularizada estima cruce visible al terminar la ventana. Con un corte común superior al peor negativo de ajuste y calibración por 0,20, la [versión sin votos](r127/Puro.json) evitó falsos históricos y perdió 315, 147 y 157 cifras válidas del 85, respectivamente. Esta versión tampoco incluye las nuevas redes.

Se mantuvo la separación entre decisión y fecha. El [detector combinado](motor129.py) usa como apoyo dos indicadores binarios de que 82B y 85 habían emitido. Si coinciden en emitir, se requiere un consenso superior a 0,46 y puntuación superior a −1. Si solo emite uno, se exigen 0,88 y 0,70. Si ambos callan, se veta la saturación grave o la mala calidad y se evalúa una puntuación corregida por calidad, riesgo de saturación y dispersión. Su corte supera por 0,15 al mayor valor de los negativos sin esos dos votos durante ajuste y calibración. Estos márgenes son heurísticos de desarrollo. No son probabilidades ni garantías de especificidad.

La fecha propuesta y la decisión del 124 no intervienen en esa puerta. Los lectores previos y las formas de las curvas sí pueden codificar información temporal. Se distingue entre invariancia al sustituir una fecha y sensibilidad al desplazar observaciones. [Primera revisión de Neon](r126/Neon.md) y [segunda revisión](r129/Neon.md).

## 128 · Redes y señal

Cada perfil tiene 38 ventanas de 0,25 s. La red utiliza datos ópticos del tejido y dos referencias exteriores. Las primeras 172 columnas quedan excluidas, lo que se comprueba en el [ensayo](r128/ensayo.py). Trece zonas seguidas se conectan por vecindad. El modelo estima RGB residual respecto al reposo, escala del error, fracción que falta para recuperar el color y su dinámica. Una cabeza calcula existencia y otra distribuye la fecha entre las 38 ventanas condicionada a que el cruce exista. La masa restante representa ausencia de cruce. El refinamiento retrospectivo comparte parámetros entre instantes. Las salidas por ventana y el refinamiento al terminar la grabación cumplen funciones diferentes.

Las doce réplicas cruzan dos intervenciones con tres semillas por combinación. Una introduce deriva cromática común. La otra aumenta suavemente el peso de errores de fecha cerca de 7 s, con ancho de 1,05 s y peso máximo cuatro, e introduce una penalización de sesgo. Todas incluyen objetivos de cinética, error de color compartido y contraste entre recuperaciones y detenciones. Véanse [arquitectura y pérdida](r128/red128.py), [datos](r128/Banco.json) y [registro](r128/Entrenamiento.json).

## 129 · Qué se ajusta antes de abrir el examen

El detector compara cuatro pesos para una segunda regresión sobre casos de mayor consenso y tres pesos para calidad. La [utilidad de desarrollo](aprender129.py) penaliza cada falso nuevo con mil puntos, da más valor a aciertos en la banda objetivo y penaliza errores grandes. Los doce ajustes por bancos generan predicciones fuera de pliegue para los perfiles de desarrollo 96–107. En los demás se promedian los ajustes. Las decisiones no usan los tiempos del banco examinado.

Se evalúan seis relojes a igualdad de admisión. El inicial es la mediana de estimaciones. Una regresión Huber corrige el desplazamiento general y otra refuerza los ejemplos en torno a siete segundos. La mezcla continua se basa en la mediana propuesta. Dos variantes combinan la fecha corregida con la del 85 cuando existe, con desplazamiento acotado. Para elegir se ponderan error absoluto, sesgo, desaciertos y errores de al menos un segundo, con 55 % de peso para 6–8 s y 45 % para el conjunto. [Comparación completa](r129/Comparacion.json) y [testigo sin las redes de 128](r127/Sin128.json).

El [ensayo de desplazamiento](r129/Desplazamiento.json) usa perfiles históricos del 125. Primero sustituye tiempos explícitos en ambos lectores previos y en las propuestas, sin alterar los votos. Luego mueve dos ventanas hacia cada lado con repetición de extremos, con y sin un cambio común del canal verde en las trece zonas. En este segundo ensayo se altera solo la entrada de la rama 128. El contraste es de un segundo entre versiones. Es una prueba de sensibilidad, no una simulación física completa de una retirada a otra hora.

## 130 · Medición independiente

El reloj empieza en la retirada estimada del operador. El lector decide a 9,9 s desde esa retirada y fecha retrospectivamente el T90 dentro de 0,50–9,75 s. Decidir y fechar son actos distintos. El error es la diferencia entre el tiempo informado y la duración simulada. Una emisión sin cruce o que se anuncia antes del verdadero cruce es falsa. Las ausencias de perfil se incluyen en los denominadores y siguen la salida del lector heredado. La prueba principal conserva 96 manos, cuatro recuperaciones y seis controles por mano. El desafío incluye 96 manos con cuatro intervenciones ópticas por pareja y 24 manos por medio segundo. Deriva añade 48 manos. Las medidas no se suman como si los videos de una misma mano fueran independientes.

El [dictamen](r131/Dictamen.json) sigue exclusivamente el protocolo previo. Los intervalos del [análisis factorial](r131/Factorial.json) se obtienen remuestreando 10.000 veces las manos con recuperaciones en la banda objetivo. Para error medio y precisión se omiten réplicas en las que algún lector carece de cifras válidas y se indica cuántas quedaron. La banda incluye 6,00 y excluye 8,00 s. Los anuncios en controles se evalúan sobre todos los controles de su banco, sin asignarles un T90.

Los análisis secundarios conservan el selector y la hora de anuncio de un lector y cambian la fecha. El brazo oldNew conserva las admisiones del 124. El brazo newOld conserva las del 130 y emplea la propuesta continua del 124 donde este calló. El instante se acota al tiempo ya observado. El brazo noVotes retira ambos votos y la fecha heredada. El brazo no128 repite el ajuste histórico sin la nueva red. Retirar componentes cambia la distribución de los casos, por lo que también se comparan las tomas comunes. Ningún brazo secundario sustituye al candidato tras ver el examen. El contraste de recodificación es exploratorio, con cinco parejas seleccionadas por la similitud de sus píxeles.

## Verificación

En el paquete descargable se pueden verificar las cifras y regenerar las tablas con Python 3.12 y biblioteca estándar.

```sh
python3.12 -B verificar131.py
python3.12 -B pruebas131.py
python3.12 -B auditoria/pruebas.py
python3.12 -B comprobar_relectura.py
python3.12 -B nube/auditar.py
python3.12 -B tablas131.py
python3.12 -B detalle131.py
python3.12 -B contraste131.py
```

El lector requiere el repositorio completo, los pesos de etapas anteriores y el entorno científico local. Desde Research/Ciclos126 se puede ejecutar una toma incluida.

```sh
. ./entorno.sh
../../build/r63/verificar/.venv/bin/python -B lector130.py r131/131-0-0.mp4
```

La reproducción del entrenamiento y del examen completo requiere también los bancos anteriores y regenerar los bancos de esta ronda. [Generación](simulador/README.md) · [Óptica](reto/README.md) · [Compresión](compresion/README.md) · [Nube](nube/README.md).
