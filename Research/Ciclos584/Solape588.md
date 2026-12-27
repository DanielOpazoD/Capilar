# Solape 588 · Cuando el brillo de una sombra tiene el mismo signo que el tejido

**Pregunta.** ¿Cuánto depende el lector de que el tejido devuelva más luz y una sombra devuelva menos? El [generador](solape588.py) emplea el [detector de incrementos de 588](reto588.py) en un banco separado. Se diseñó para poner en duda esa premisa antes de consultar predicciones.

## Intervención dentro de cada familia

Se construyeron 120 familias con semillas 5.895.000 a 5.895.119. En cada una se conserva la misma observación pasiva de 576 y se reutiliza la misma realización del ruido de adquisición. Se cambia la modulación de los incrementos activos R y G. Las bandas se permiten distintas por fuente.

Para el tejido, el logaritmo de la ganancia tiene una parte cromática, con coeficientes −0,5 y +0,5 para R y G, y una componente de brillo común a ambas bandas. La última permite un término de espectro variable, una deriva local y un cambio gris transitorio de orientación o distancia. Su signo puede cambiar. Se conserva el T90 programado del generador de la familia.

Los dos controles principales contienen el mismo filtro cromático, con transmisión menor o igual a uno. El control `sombra_fija` incorpora la deriva local. El control `sombra_geometria` añade una ganancia de iluminación local sobre ambas bandas, variable entre familias y con la recuperación aparente. Puede representar un cambio de inclinación o de distancia entre fuente y superficie. Es una intervención adversa que fuerza la sincronía con la curva aparente y no está calibrada en una cámara real. El filtro sigue siendo atenuante aunque aumente la energía neta reflejada.

El cociente G/R de ambos controles coincide antes del ruido en las dos fuentes y en cada instante. Se comprueba mediante una aserción. La demodulación, la mezcla entre fuentes, la cuantización y el ruido dependiente de la intensidad pueden introducir diferencias en el cociente medido.

## Comprobación del diseño

Se tomó la media del logaritmo de intensidad central corregido por testigos, combinando las dos fuentes y los cinco primeros instantes desde la retirada (0,0 a 0,4 s). Se comparó su signo con el de la llegada emparejada en la misma familia.

| Causa | Brillo positivo | Mismo signo que la llegada |
|---|---:|---:|
| Llegada | 78/120 | 120/120 |
| Sombra fija | 0/120 | 42/120 |
| Sombra con ganancia geométrica | 53/120 | 73/120 |

El solapamiento del signo pasa del 35,0 % al 60,8 %. Es una descripción de las entradas. La comparación de los errores entre los dos controles debe conservar las parejas y el denominador completo, incluidas las abstenciones.

## Estructura y límites

- Las 744 tomas comprenden 120 llegadas, 120 pendientes y 504 controles. Hay 75 llegadas de 6 a 8 s y 30 de 7,5 a 8 s.
- Los controles incluyen 120 detenciones parcialmente compensadas por luz ambiente, 120 sombras de una fuente, las dos clases de sombra doble con 120 ejemplos cada una y 24 copias indistinguibles. Las copias y sus respectivas llegadas llevan `parIdentico`. Una política determinista sin falsos positivos tendría como máximo 96 llegadas admisibles sobre 120 en este banco.
- Las 64 familias con ruido habitual corresponden a reposo y las 56 adversas a movimiento. No se puede separar el efecto de esos dos factores en esta réplica. Las dos sombras de una familia sí comparten la misma variante y el mismo movimiento.
- Los efectos geométricos se representan mediante ganancias y derivas, sin reconstruir un volumen tridimensional ni imponer mediciones de laboratorio. Se utilizan supuestos de adquisición idealizados descritos en [Reto588.md](Reto588.md). La calidad instrumental comprobada por el detector es válida en todas estas series y no garantiza que una causa se identifique correctamente.

## Reproducción

Desde `Research/Ciclos584` con NumPy instalado, ejecutar el siguiente comando.

```bash
PYTHONPATH="../Ciclos576:${PYTHONPATH:-}" python3 -B solape588.py
```

Genera `build/ciclos584/solape_x.npz` con las matrices `x`, `largo`, `luz` y `brillo` según el formato de 588, y `solape_y.json` con referencias e identificadores reservados para evaluación. Imprime el control de solapamiento sin cargar modelos.
