# Capilar 429 · El reloj óptico y la selección de especialistas

La concordancia entre estaciones del pulpejo en la cola de la grabación tiene un significado distinto según el tiempo del cruce. Una observación rápida puede estar ya estable durante toda esa cola. En desarrollo, vetar toda cifra con puntuación 423 inferior a 0,45 eliminaba 5 falsas alarmas, pero también 22 aciertos rápidos y 5 lentos de 424.

## Decisión de una sola toma

El especialista recibe 40 indicadores de la señal óptica, el seguimiento y los lectores hasta 424 inclusive. Un modelo logístico regularizado incorpora interacciones con el reloj óptico 355, con una transición gradual entre 3,5 y 5,5 s. La puntuación resultante se utiliza para seleccionar candidatos. Las fuentes comparten video y entrenamiento previo, de modo que la puntuación no representa certeza clínica.

- Cuando tanto el reloj óptico como una cifra de 424 están por debajo de 5 s, propone su promedio.
- Si 424 rechazó una cifra rápida de 418, exige concordancia temporal y entre referencias de luz, déficit final inferior al 7 % bajo las perturbaciones y respaldo del modelo.
- Para una cifra nueva sin ese respaldo histórico exige evidencia de cruce de al menos 0,875, verificación del déficit terminal y escaso riesgo de rebasar los ocho segundos. El reloj propuesto cambia según la duración estimada.
- Si el reloj óptico alcanza 5 s y queda más de un cuarto del contraste inicial, exige que al menos uno de los dos lectores espaciales supere su umbral de respaldo. En caso contrario recomienda abstenerse.

## Exploración antes de la evaluación independiente

Cada banco de 960 videos se excluyó por turno del ajuste logístico, incluidos sus parámetros de normalización. Se conservaron los 4.800 intentos, de los cuales 4.790 tenían perfil válido. Área bajo la curva ROC de 0,884 y error de Brier de 0,136 en perfiles válidos. Se eligieron reglas y umbrales tras explorar estos mismos bancos. Los componentes históricos también pudieron usarlos. Las cifras son descriptivas del desarrollo.

| En desarrollo | 424 | 424 con 429 aislado |
|---|---:|---:|
| Cifras antes de 6 s | 121 | 132 |
| Aciertos antes de 6 s | 86 | 98 |
| Error medio antes de 6 s | 0,425 s | 0,403 s |
| Cifras de 6 a menos de 8 s | 229 | 229 |
| Aciertos de 6 a menos de 8 s | 161 | 164 |
| Error medio de 6 a menos de 8 s | 0,400 s | 0,384 s |
| Falsas alarmas | 34 | 31 |
| Prolongados confirmados | 12 | 12 |
| Prolongados clasificados como tempranos | 39 | 39 |

Tres cifras rápidas se rescataron de 418 y se propusieron otras doce cifras. El veto retiró cuatro cifras lentas erróneas y tres alarmas. No aparecieron nuevas alarmas ni clasificaciones por debajo del límite. **La mejora se concentró en el banco 424.** Proceden de allí los tres rescates y los siete vetos. En 412 se perdió un acierto rápido. La utilidad en manos nuevas sigue pendiente en esta etapa de desarrollo.

El archivo [Especialista429.json](Especialista429.json) compara los resultados por banco y en el ajuste completo. Para repetir el desarrollo en la copia de trabajo con los históricos preparados se ejecuta `"$P" -B entrenar429.py` tras `historico426.py`. Las pruebas portables se ejecutan con `python3 -B -m unittest pruebasEspecialista429`.
