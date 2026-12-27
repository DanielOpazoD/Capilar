# Capilar 584–588B · ¿Qué puede distinguir la luz adicional?

[Visor de cuatro pares](Capilar588.html) · [22.392 decisiones](Comparacion588.csv) · [Resultados iniciales por motor](Resultados588.json) · [Réplica de la corrección](Replica588B.json)

**Decisión. Conservar 588B como experimento y mantener intacta la app.** El nuevo lector distingue muchas sombras que antes reproducían exactamente el color del pulpejo. Todavía acepta reflejos, cambios geométricos y filtros que alteran todas las observaciones por igual. La regla de cero falsos positivos nuevos no se cumplió. Todo el estudio es simulado y no establece exactitud clínica.

## Qué cambió

1. **584.** En cada instante, dos fuentes virtuales A y B usan códigos distintos de ocho subexposiciones. Se estiman por separado los incrementos de rojo y verde que aporta cada fuente. Los códigos son ortogonales al nivel constante y a una deriva lineal ideal dentro del bloque. Se comparan los cambios del pulpejo y puntos periféricos respecto al reposo.
2. **585.** Cuatro L4 entrenaron cuatro réplicas de cada representación, desde color pasivo hasta dos luces con contrastes temporales. Se emplearon 24.576 secuencias de entrenamiento y otras 2.560 de selección. La red estima la evolución, el tipo de señal y el tiempo. [Recibo de las 16 redes](nube/Nube.json) y [restauración de los servicios](nube/Restauracion.json).
3. **586.** El [estimador físico](Ajuste586.md) compara tres ajustes de tiempo, amplitud, persistencia e incertidumbre. El resultado de incertidumbre es una medida orientativa de dispersión en segundos. No es un intervalo calibrado.
4. **587.** Se conserva la energía reflejada mediante el logaritmo de la media geométrica de R y G además de su cociente. Un cambio proporcional de ambos canales puede dejar intacto el cociente. Se contrasta la magnitud del cambio del pulpejo con la de los testigos.
5. **588.** El tiempo combina ocho predicciones neuronales, un ajuste de tres modalidades y otro de las dos activas. Se conserva solo si hay acuerdo, soporte temporal y óptico. En **588B** se comprueba además si el cambio aparente se explica por una alteración común de los testigos. El filtro solo puede retirar cifras.

[Protocolo](Plan.md) · [Cierre de 588](Criterio.md), commit 9db65036 · [Cierre de 588B](PlanB.md), commit 2ed2ca6d. Los resultados del primer examen se conservan incluso donde la corrección posterior mejora el rendimiento.

## Examen de 588 · 13.280 series en cinco bancos

El origen es la retirada programada, nunca la reaparición del pulpejo. Un acierto requiere menos de medio segundo de error respecto al primer cruce del 90 %. El denominador incluye todas las llegadas antes del horizonte, incluidas las rechazadas. El error absoluto medio solo considera llegadas con cifra. Ambos lectores disponen de diez segundos. 582 congela sus decisiones a los ocho segundos y puede agregar mediciones después. 588 usa la última ventana para confirmar cruces que ocurrieron hasta el segundo ocho.

| Banco | Aciertos de 582 a 588 | De 6 a 8 s | Error medio de 588 | FP de 582 a 588 | FP nuevos frente a 582 |
|---|---:|---:|---:|---:|---:|
| Series habituales | 152 → 305 de 640 | 93 → 152 de 400 | 0,083 s | 765 → 0 de 3.840 | 0 |
| Iluminación difícil | 14 → 129 de 640 | 8 → 54 de 400 | 0,101 s | 70 → 0 de 3.840 | 0 |
| [Cuadros a 1080p](Cuadros588.md) | 1 → 76 de 96 | 1 → 34 de 48 | 0,078 s | 3 → 8 de 200 | 8 |
| [Sombras y reflejos](Reto588.md) | 40 → 154 de 240 | 23 → 76 de 150 | 0,086 s | 246 → 173 de 1.488 | 133 |
| [Brillo solapado](Solape588.md) | 21 → 36 de 120 | 11 → 19 de 75 | 0,085 s | 87 → 15 de 504 | 12 |

Los falsos nuevos corresponden a tomas concretas en las que 582 se abstuvo. Se cuentan por separado las llegadas posteriores al horizonte. En los cinco bancos 588 no anticipó ninguna de las 1.672 pendientes. Una abstención no permite declarar prolongación. Las cifras en controles pueden ser completamente falsas aunque el error en llegadas con cifra sea pequeño.

En el banco habitual 588 ganó 200 aciertos y perdió 47. La diferencia neta fue de 23,9 puntos porcentuales, con intervalo descriptivo de 19,4 a 28,4 al remuestrear 3.000 veces por familia. Entre las 105 llegadas medidas por ambos, el error medio pasó de 0,082 a 0,074 s. Cerca del límite de 7,5 a 8 s, los aciertos subieron de 11 a 30 de 160. La resolución temporal sigue siendo limitada en esa franja.

### Lo que significa esta comparación

- Los 765 falsos de 582 en el primer banco son cinco controles con el mismo RGB por cada una de 153 llegadas aceptadas. En iluminación difícil son 14 por cinco. La comparación estudia el valor de una entrada adicional. No estima la frecuencia de falsas alarmas en la vida real ni la ventaja de entrenar otra red con el mismo video.
- Una fuente adicional en el banco habitual logró 301 aciertos con 40 falsos y dos anticipaciones. Dos fuentes sin la decisión conservadora alcanzaron 559 aciertos con tres falsos y seis anticipaciones. La política final devuelve menos cifras. El estimador físico solo ya alcanza 245 aciertos y cero falsas alarmas.
- La prueba de cuadros consta de 224 capturas pasivas sintéticas que pasan por la extracción Swift y 104 variantes que reutilizan los mismos cuadros. Las respuestas activas se sintetizan por separado a partir de la cinética y la geometría programadas. Las diez pérdidas de un perfil se conservaron. Los 76 aciertos corresponden a 26 de 32 perfiles. Las ocho falsas alarmas son las ocho copias indistinguibles. No se ha demostrado que un iPhone proporcione estas señales.
- Quitar la comprobación de brillo manteniendo todo lo demás fijo lleva de 173 a 211 falsos en sombras y reflejos, con los mismos 154 aciertos. En brillo solapado pasa de 15 a 61 errores y de 36 a 68 aciertos. El beneficio depende del generador y de cuánto se superpongan las causas.

## 588B · Comprobación con otras 2.712 series

Cuando se oscurecen juntos los testigos, restar su señal puede crear una recuperación aparente en el centro. El nuevo filtro compara sus cambios con la intensidad directa del pulpejo antes de restarlos. En el banco que motivó la idea se retiraron 104 de 106 errores de ese tipo. Los resultados posteriores en otras semillas son los siguientes.

| Réplica | Aciertos 588 y 588B | FP de 588 a 588B | Desglose de los restantes |
|---|---:|---:|---|
| Sombras y reflejos | 134/240 | 149 → 65 de 1.488 | 35 reflejos y 30 copias |
| Brillo solapado | 52/120 | 24 → 24 de 504 | 13 sombras geométricas y 11 copias |

El primer banco dejó de aceptar los 84 cambios comunes de testigos que engañaron a 588. Aun así hay 56 y 16 falsos nuevos frente a 582 respectivamente. Las copias se incluyen en todos los totales. La intervención óptica por sí sola no garantiza una medición identificable.

**Siguiente hipótesis.** Comparar una señal sensible al reflejo superficial con otra que lo atenúe, por ejemplo con polarización cruzada en un banco óptico. Mantener la misma cámara y geometría, contrastar contra una referencia independiente y probar sombras de brillo solapado. Antes de llevarlo al teléfono habrá que comprobar sincronización, ruido de las diferencias, estabilidad del tejido entre exposiciones y comienzo de retirada en tomas reales. El diseño ideal de ocho subexposiciones en cada paso de 100 ms exige 80 lecturas por segundo y sincronización con los emisores. El programa no activa luz ni cambia la cámara del dispositivo.

## Ejecución local

En macOS Apple Silicon con Xcode, Python 3.12, NumPy y PyTorch. Desde esta carpeta, con los pesos incluidos y sin servicios remotos.

```bash
export CAPILAR_PYTHON=python3
source entorno.sh
"$P" -B lector588.py ejemplos/llega.npz
"$P" -B lector588.py ejemplos/testigos.npz --version 588
"$P" -B lector588.py ejemplos/testigos.npz --version 588B
bash reproducir588.sh
```

La última instrucción reconstruye las simulaciones en una copia limpia. Las anteriores leen dos ejemplos individuales. El lector requiere un NPZ con tiempo relativo a la retirada, 101 muestras de 0 a 10 s, matriz luz de 101 × 12 y brillo de 101 × 4. Luz contiene déficit pasivo y dos activos en log(G/R), dispersión de testigos, ruido basal y validez por vía. Brillo guarda la variación de intensidad central corregida de las dos fuentes y la variación de los dos testigos agregados. Un MOV o la exportación actual 570 no disponen de esas observaciones.

[Resultados completos de 588](Tomas588.csv) conserva las salidas de cada motor. [Comparación de 588B](Comparacion588.csv) añade las dos réplicas. Cada fila es una toma. Un tiempo vacío significa abstención o ausencia de referencia. Las columnas internas de los relojes incluyen cálculos descartados. Los bancos de ajuste suman 6.400 tomas y no forman parte de los exámenes.
