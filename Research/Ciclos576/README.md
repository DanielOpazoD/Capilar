# Capilar 576–583 · ¿Vuelve el color o cambia la iluminación?

[Abrir el visor interactivo](Capilar583.html) · [Auditoría de las rondas previas](Historia.md) · [34.020 decisiones](Tomas582.csv) · [Resultados por banco](Resultados582.json)

**Decisión. Mantener la app sin cambios.** En la réplica habitual 582 obtiene 144 aciertos de 640 frente a 31 de 574. La mejora se reduce a un acierto adicional en cuadros de 1080p. Ante sombras locales complejas hay más falsos positivos y ante movimientos emparejados hay abstención total. Ninguno de los dos modelos nuevos cumple las condiciones de promoción. 574 es el comparador experimental anterior, distinto del algoritmo habitual de la app. Todos los ensayos son simulados, con retirada conocida y sin validación clínica.

## Qué se comparó

La referencia es el primer cruce del 90 % de recuperación programada desde el comienzo de la retirada del operador. El límite es 8 s. Cada lector nuevo toma una decisión con datos hasta ese instante. Puede añadir una cifra al segundo 10 si el cruce se estima dentro de los primeros ocho. Nunca cambia una cifra previa. La lectura se abstiene si falta información. Una abstención no establece que el tiempo esté prolongado.

**Acierto** exige error absoluto inferior a 0,5 s. La cobertura útil divide aciertos por todas las llegadas, incluso las rechazadas. El error medio absoluto (EMA) solo incluye llegadas con cifra. Los falsos positivos son tiempos en controles sin cruce. Las atribuciones prematuras en casos que sí cruzan después de 8 s se cuentan aparte. Los bancos no se combinan para estimar una precisión general.

### Réplica independiente de 582 · 13.852 tomas

| Prueba | Aciertos 574 | Aciertos 580 | Aciertos 582 | EMA 582 | FP de 574 a 582 | FP nuevos de 582 frente a 574 |
|---|---:|---:|---:|---:|---:|---:|
| Señales habituales | 31/640 | 183/640 | 144/640 | 0,087 s | 18 → 1 de 3.840 | 1 |
| Iluminación difícil | 6/640 | 25/640 | 25/640 | 0,108 s | 3 → 0 de 3.840 | 0 |
| [Cuadros de 1080p](Cuadros582.md) | 2/144 | 1/144 | 3/144 | 0,118 s | 1 → 0 de 300 | 0 |
| [Movimiento igualado](Movimiento.md) | 11/240 | 0/240 | 0/240 | Sin cifras | 15 → 0 de 1.440 | 0 |
| [Sombras con relieve y luz mixta](Desafios.md) | 24/480 | 69/480 | 49/480 | 0,089 s | 35 → 89 de 720 | 81 |

- 582 gana 130 casos y pierde 17 frente a 574 en el banco habitual. El beneficio neto es de 17,7 puntos porcentuales. Intervalo descriptivo del 95 % por 3.000 remuestreos de familias, de +14,2 a +21,1 puntos. En las 14 llegadas con cifra de ambos, el EMA pasa de 0,140 a 0,109 s. El nuevo falso positivo es una detención. Ninguna de las 1.568 llegadas posteriores al segundo 8 provocó anticipación con 582.
- En 1080p, los tres aciertos se ganaron y se perdieron los dos de 574. El intervalo de la diferencia abarca de −3,5 a +4,9 puntos. Se mantienen diez tomas ilegibles en los denominadores. La validación en una cámara física sigue pendiente.
- En la franja de 6 a 8 s, los aciertos habituales pasan de 7 a 85 de 400. Entre 7,5 y 8 s, de 0 a 16 de 160. En estos 16 el EMA fue 0,106 s. Responder siempre 7,75 s sabiendo de antemano la franja daría 0,116 s. Distinguir con precisión los tiempos dentro de esa franja sigue siendo difícil.
- El candidato 582 obtuvo 74 aciertos habituales con los primeros 8 s y añadió 70 al segundo 10, sin revocar cifras. En el banco difícil pasó de 2 a 25. El tiempo adicional tiene valor, pero cambian tanto la ventana como la regla y los pesos. La diferencia no identifica el efecto aislado de esperar.

### Qué aprendimos al cambiar el simulador

En el primer [examen precerrado](Criterio.md) 580 logró 168/640 frente a 18/640. Las tres sombras y el caso mixto entre examen y adverso motivaron [581 y 582](Hipotesis582.md). Los resultados de 582 en esos dos bancos son retrospectivos. Se ensayó una señal de irregularidad espacial y una alternativa de variación suave que compite contra 24 trayectorias de luz. En réplica 580 sigue siendo más sensible. 582 reduce parte de sus falsos a costa de cobertura.

El desafío de relieve se diseñó para romper las premisas del generador y no refleja una prevalencia de uso. Hubo 50 cifras en 480 llegadas, con 49 aciertos, y 89 cifras en 720 controles. De las 89, diez eran copias ópticamente indistinguibles. Las otras 79 tenían alguna diferencia observable. Se rechazaron las 240 recuperaciones de gradiente casi uniforme. En 44 pares aceptados con iluminación aditiva débil, la mediana de la diferencia de tiempos fue **0,0043 s**, aunque solo una rama cruzaba el 90 %. [Detalle de los pares](Pares582.json).

El [piloto de adquisición 583](Piloto583.md) usa un patrón simulado de luz simétrica y un testigo. Distingue mejor una contribución aditiva cuando el testigo permanece estable. Si ambas luces se alteran de igual manera, el problema persiste. No calcula T90. El siguiente experimento de mayor valor es verificar en un objeto estable que una referencia adicional siga informando sobre la iluminación local durante el movimiento, antes de entrenar otra red o activar cambios de luz en el iPhone.

## Reproducción

Se usaron cuatro NVIDIA L4 para 16 redes, con 86.400 pasos en total, más dos bosques de 96 árboles y cálculos ópticos locales. [Entrenamiento](nube/Nube.json) · [Limpieza](nube/Restauracion.json) · [Protocolo inicial](Plan.md) · [Cierre de 579](Cierre579.json) · [Banco Swift](Nativo.md). La reserva 2.1.5 y los videos privados no se utilizaron. El cierre 399eba6d precede al examen de 580 y el 3e11db95 a las cinco réplicas de 582.

En una copia limpia, con macOS Apple Silicon, Xcode y Python con NumPy y PyTorch, ejecutar desde esta carpeta. El script recompila los bancos, lee pesos guardados y evalúa sin cobrar servicios de nube. Se probó con Python 3.12.16, NumPy 2.5.5 y PyTorch 2.15.0 en el Mac. No se necesita scikit-learn salvo para volver a ajustar los árboles.

```bash
CAPILAR_PYTHON=python3 bash reproducir583.sh
```

Para analizar localmente una señal individual usar el valor cameraUS del cuadro de inicio de retirada, anotado externamente. El ejemplo usa cuatro segundos desde el comienzo del registro. Se requiere la exportación de señal 570 de la app. Un MOV o un resumen de resultados carecen de los sensores requeridos.

```bash
export CAPILAR_PYTHON=python3
source entorno.sh
"$P" -B lector582.py /ruta/Senal-Capilar-570.json --retirada-us 4000000
```

El CSV incluye fases 0 (desarrollo), 1 (examen de 580 reutilizado para diseñar 582) y 2 (réplica cerrada de 582). Las columnas c574, c580 y c582 contienen las cifras aceptadas. Los campos vacíos corresponden a abstenciones o datos ausentes. Las columnas internas de ajuste y red incluyen tiempos descartados. Los índices de decisión no son probabilidades. Para la confirmación de 582 se usa segundo582, con 0 si no hubo cifra.
