# 578 · Un reloj óptico independiente de la red

[Implementación local](fisica578.py) · [Señales de entrada](../Ciclos570/observacion570.py)

La pregunta es qué queda del retorno de color al descontar un cambio común de luz, un posible cambio debido al giro y un patrón que se limita a cambiar de intensidad. Se analiza una maniobra completa con origen suministrado, sin estimar aquí la retirada. El resultado es un candidato de investigación en segundos o una abstención. El reloj no necesita pesos neuronales.

## Cómo decide

1. **Separar cámara quieta y cámara móvil.** Si el desplazamiento angular máximo desde el reposo es inferior a 0,075° en dos ejes, se usa directamente el contraste corregido por los ocho testigos periféricos. En movimiento se emplea la corrección angular de 570 solo si el giro máximo es menor de 0,40°, el reposo tiene suficiente variabilidad angular y baja el error en las seis muestras reservadas. Sin giroscopio sincronizado se rechaza. Un teléfono quieto no demuestra que el pulpejo permanezca quieto.
2. **Medir la trayectoria.** Cada contraste logarítmico se orienta y normaliza respecto del primer instante de la retirada. Se ponderan rojo/verde y azul/verde según la amplitud inicial. El verde aporta una comprobación de coherencia. Los tres canales proceden de la misma cámara.
3. **Contrastar dos alternativas.** El residuo esperado es `r(t) = 10^(-(t/T)^b)`. Por construcción, al llegar a T queda el 10 %. Se ensayan valores entre 1,0 y 9,1 s, en pasos de 0,1 s, y formas de 0,65 a 2,10. Las plantillas que exceden 8 s permiten explicar pendientes sin publicar una cifra. Se ajustan una amplitud y un desplazamiento constante penalizado hacia cero, equivalente a dos observaciones del reposo. La alternativa `max(0.10, r(t))` se estabiliza en el límite. Se exige una reducción del error cuadrático penalizado superior a diez veces la varianza residual con un suelo de 0,01². Es una puntuación de contraste heurística. No es una probabilidad calibrada.
4. **Comprobar las zonas.** En los dos ejes del pulpejo se ajusta el gradiente espacial de los 13 parches contra una constante, el contraste medio y el término transitorio `r(t) × (1 − r(t))`. Los primeros dos componentes absorben un patrón rígido que cambia de escala. Se exige una contribución transitoria medible y coherente. Esta premisa puede perder recuperaciones reales homogéneas y necesita comprobarse en personas.
5. **Confirmar el final.** Se limita la deriva del contraste de textura en nueve bloques, se exige ajuste estrecho y se comprueba que el residuo medio en las últimas tres muestras sea inferior al 9,5 % tanto antes como después de descontar el fondo estimado. También se comprueba el verde en las cinco últimas muestras. El reloj solo emite hasta 8 s. Un llenado con escasa señal tras el cruce puede quedar sin cifra.

## Desarrollo y límites

Los límites se eligieron durante desarrollo con las familias sintéticas de entrenamiento y calibración de 570, incluidas pruebas exploratorias con iluminación alterada sobre semillas de entrenamiento. Los recuentos de esta tabla son descriptivos del desarrollo. No estiman la transferencia.

| Banco | Cifras entre llegadas | Útiles con error menor de 0,5 s | Error absoluto medio | Útiles de 6 a 8 s | Útiles de 7,5 a 8 s | Falsos | Anticipaciones |
|---|---:|---:|---:|---:|---:|---:|---:|
| Entrenamiento | 209/1.536 | 202/1.536 | 0,120 s | 76/960 | 4/384 | 0/9.216 | 0/1.536 |
| Calibración | 45/384 | 45/384 | 0,094 s | 13/240 | 0/96 | 0/2.304 | 0/384 |

En las recuperaciones con giro bajo y sincronizado hubo 21 aciertos de 96 en entrenamiento y 5 de 31 en calibración. La prueba de gradiente redujo cobertura. El reloj sigue siendo especialmente débil en el extremo tardío y ante cualquier copia que iguale las observaciones. Ninguna señal permite diferenciar dos causas con entradas exactamente iguales. No se utilizó la reserva 2.1.5 ni se examinaron los resultados de transferencia para elegir los umbrales.

## Reproducción

Desde Research/Ciclos576, con NumPy y el generador 571 disponible, este ejemplo reconstruye los dos bancos sin acceder a la nube.

```bash
PYTHONPATH=../Ciclos570 python3 -B - <<'PY'
import numpy as np
from banco571 import BLOCKS, pack
from fisica578 import estimar

for name in ("entrena", "calibra"):
    seed, count = BLOCKS[name]
    y, p = [], []
    for s in range(seed, seed + count):
        x, labels = pack(s)
        y.extend(labels[:, 1])
        p.extend(estimar(x))
    t = np.asarray(y)
    z = np.asarray(p)
    error = abs(t - z)
    correctas = (t > 0) & (error < .5)
    print(name, np.isfinite(z).reshape(-1, 8).sum(0),
          correctas.sum(), (correctas & (t >= 6)).sum(),
          (correctas & (t >= 7.5)).sum(), np.nanmean(error[t > 0]))
PY
```
