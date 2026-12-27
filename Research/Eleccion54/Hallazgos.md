# ¿Hay una firma espacial que diferencie el relleno del ruido?

**Encontramos evidencia de que el orden de los cambios entre zonas ayuda a reconocer un desfase artificial. Todavía no sirve para decidir por sí solo si hubo relleno.** Esta distinción importa porque un reflejo en movimiento también recorre zonas vecinas y una recuperación uniforme puede ocurrir sin un frente visible.

## Tres preguntas distintas

1. **Cuánto cambia el color en cada sitio.** En una cuadrícula de 5 × 5 seguimos el cambio cromático por segundo, comparado con dos conjuntos de referencias de la falange. El centro ocupa nueve parches y el borde dieciséis.
2. **Cómo se distribuye el cambio.** Medimos la diferencia entre sectores y entre vecinos. El gradiente espacial indica hacia dónde varía el contraste en una imagen. La derivada temporal indica la velocidad de cambio de cada parche.
3. **Qué sucede después en la zona contigua.** Comparamos si el cambio observado en un parche reaparece en el siguiente a los 0,3, 0,6 o 1,0 s y si el orden contrario explica igual de bien las señales. La hipótesis es que un desplazamiento organizado deja una asimetría temporal.

En el visor, mueve la barra de tiempo y pulsa un parche. El recuadro amarillo muestra dónde se midió. El anillo indica el centro óptico del lector previo. La cuadrícula gira con la orientación estimada del dedo y puede estar desplazada respecto del anillo. Los mapas indican cambios de contraste por segundo. El signo positivo corresponde a una caída del contraste, sin inferir el sentido del flujo sanguíneo.

## 1. Comparar las velocidades locales con el promedio

Usamos 2.102 trayectorias del desarrollo histórico para entrenar tres modelos auxiliares y 458 del antiguo piloto para fijar el corte por el percentil 99 de los controles. Entraron 673 de 1.152 tomas de la réplica principal y 373 de 576 de la variable. Exigimos seguimiento suficiente hasta 9,8 s y no filtramos por la decisión del lector. Se evaluaron 446 y 276 cruces observados en esa ventana. El error de regresión incluye todos esos cruces, incluso si Capilar se habría abstenido.

| Representación | AUC principal | Error medio principal | AUC variable | Error medio variable |
|---|---:|---:|---:|---:|
| Curva y velocidad global | 0,677 | 1,376 s | 0,526 | 2,096 s |
| Añadir variación entre parches | 0,690 | 1,357 s | 0,536 | 2,020 s |
| Añadir posición y vecinos | 0,678 | 1,367 s | 0,540 | 2,038 s |

El área bajo la curva ROC (AUC) mide la capacidad de ordenar un caso con cruce por encima de un control. Un orden aleatorio da 0,5 en promedio. Los intervalos por mano de la diferencia de AUC frente al modelo global incluyen cero en los dos bancos. En la réplica variable, añadir la distribución de velocidades redujo el error en 0,077 s, con intervalo de −0,115 a −0,033 s. Añadir posiciones no mejoró ese resultado. En el punto de corte fijado, los tres modelos dieron 19, 17 y 13 verdaderos positivos con 3, 4 y 1 falsos en la réplica principal. En la variable dieron 7, 4 y 4 verdaderos con 3, 1 y 1 falsos. Estas son clasificaciones auxiliares independientes de las cifras emitidas por Capilar.

## 2. Separar un desfase del cambio de intensidad

El generador anterior usaba una curva común de déficit d(t). En cada parche, el déficit era d × (1 + f × (1 − d)), con un factor espacial f fijo de media ponderada cero. Podía variar la intensidad y el momento del cruce local, pero una pausa de la curva común detenía todas las zonas juntas.

Para romper esa dependencia añadimos trece retardos locales distribuidos en una dirección aleatoria. Cada toma se emparejó con otra de recuperación uniforme que reproduce exactamente la misma media ponderada del déficit del simulador en cada instante. El T90 coincide en los dos videos. La cámara, la mano y los parámetros del ruido se mantienen. La óptica y la compresión sí pueden producir diferencias en el color promedio filmado. Los desfases máximos de 0,30, 0,75 y 1,50 s son intervenciones de simulación.

La primera tanda tuvo 96 manos y 384 videos. Se obtuvieron mapas válidos en los dos miembros de 137 de 192 pares. Si para puntuar se usa la dirección programada, el componente en esa dirección fue mayor en el video con desfase en 89 pares. Sin esa información, la magnitud del gradiente ordenó correctamente 73. Se exploraron diez variantes en este grupo y se eligió la correlación temporal entre vecinos con corrección local del rojo.

La prueba siguiente usó otras 96 manos y otros 384 videos. Hubo 120 pares completos de 192, procedentes de 65 manos. El lector de este experimento desconoce la dirección verdadera.

| Pregunta en los pares de prueba | Aciertos | Proporción |
|---|---:|---:|
| ¿Cuál tiene un gradiente más intenso? | 65/120 | 54,2 % |
| ¿Dónde se repite el cambio entre vecinos? | 79/120 | 65,8 % |
| ¿Dónde se repite tras corregir el canal rojo? | 79/120 | 65,8 % |
| Secuencia corregida sin reflejo | 48/62 | 77,4 % |
| Secuencia corregida con reflejo | 31/58 | 53,4 % |

La ganancia de la secuencia corregida frente al gradiente fue de 11,7 puntos porcentuales, con intervalo del 95 % de +0,8 a +22,8 puntos en 5.000 remuestreos por mano. La corrección del rojo no añadió aciertos netos. Los grupos pequeños y las exclusiones por seguimiento limitan la generalización. Cada pareja contiene dos recuperaciones con cruce. Este porcentaje no mide precisión del T90 ni distingue por sí solo una recuperación de un reflejo.

## 3. Comprobar qué ocurre con el ruido

Como control exploratorio adicional, en la réplica principal se emparejó una recuperación continua con una toma sin recuperación del mismo dedo bajo el mismo reflejo. Solo 51 de 96 pares permitieron medir ambas señales. La excursión cromática global fue mayor en el video con recuperación en **50 de 51**. La magnitud de la secuencia corregida fue mayor en solo **20 de 51**. La iluminación compartida y el movimiento también pueden crear un patrón ordenado. En las parejas de reanudación y detención de la réplica principal, la secuencia corregida acertó 50 de 112 y la excursión global 77 de 112.

**Decisión.** Mantener la comprobación global de cambio y de cierre. Usar las velocidades locales como evidencia auxiliar para estudiar qué reloj interpreta mejor la forma. No habilitar nuevas cifras por una secuencia espacial. El siguiente control importante es enfrentar señales de color parecidas, con relleno y sin él, variando de manera independiente la trayectoria del reflejo y la del tejido.

Los planes están en [Gradientes.md](Gradientes.md) y [Ondas.md](Ondas.md). Los recuentos completos están en [Gradientes.json](datos/Gradientes.json), [Ondas.json](datos/Ondas.json), [Secuencias.json](datos/Secuencias.json) y [Ruido.json](datos/Ruido.json). Investigación simulada, sin validación clínica.
