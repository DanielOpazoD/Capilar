# Capilar 475 · Color oculto al levantarse el operador

[Implementación](oculto475.py) · [Comprobación histórica](Resultados475.json) · [Ocho pruebas](pruebas475.py)

**Pregunta.** ¿Qué parte del déficit de color a la retirada ya desapareció cuando se obtiene la primera muestra útil a los 0,5 s? La respuesta importa porque el 10 % del primer déficit visible suele ser menor que el 10 % del déficit original. Un cruce calculado con esa referencia puede llegar tarde.

## Método

1. La entrada de `predict(surface)` es la malla óptica de 468 con hasta 37 zonas y 19 muestras por zona cada medio segundo. Se fijan los pesos iniciales y se calcula una trayectoria robusta usando la mediana y una media recortada alrededor de ella. Se exigen, entre otras condiciones, tres zonas válidas, 55 % del peso inicial y 14 instantes disponibles. El ruido combina las segundas diferencias temporales y la dispersión regional sin tratar cada zona como una réplica independiente.
2. Cada hipótesis de déficit residual d(t) parte de 1 a la retirada y vale 0,10 en el T90 hipotético. Se consideran latencias de 0, 0,2 y 0,4 s con curvas exponenciales, de Hill o biexponenciales. El ajuste compara la razón d(t)/d(0,5) con los datos. Se ponderan 5.940 hipótesis mediante una pérdida robusta. El rango de T90 de 1,2 a 11 s incluye un margen de censura en el extremo superior. Una alternativa por hipótesis se detiene cuando queda un déficit de 0,105. Esto aproxima las detenciones simuladas cercanas al corte. No cubre todas las formas posibles de pausa o recaída.
3. La ganancia de reconstrucción es la mediana ponderada de 1/d(0,5) bajo continuidad. `initial` estima el contraste inicial multiplicando la intensidad visible por esa ganancia y `hidden` es la fracción recuperada inferida, 1 − 1/ganancia. `gainLow` y `gainHigh` son los cuantiles 10 y 90 de la ganancia. `forecast`, `low` y `high` expresan mediana y cuantiles del T90 hipotético. `late` es el peso relativo de las hipótesis de 8 s o más suponiendo que la recuperación continúa. `event` compara la continuidad con una detención. Estos índices y bandas dependen de la cuadrícula de curvas y no tienen calibración clínica.
4. El ajuste hasta los 7 s anticipa la señal de los cinco instantes restantes. Se comprueba su discrepancia mediana con la cola observada. Se mide el ruido con la secuencia disponible y se usa registro retrospectivo. Esta prueba interna no representa una predicción en vivo. `time` solo se habilita cuando el ajuste de continuidad supera 0,60 de peso relativo, el déficit reconstruido cae a 0,10 o menos durante dos muestras consecutivas, la mediana terminal está por debajo del corte y se superan los controles de ajuste, cola y ventana. Nunca se entrega una cifra por extrapolación más allá de la última muestra. El motor superior decide si usa la evidencia y presenta solo la categoría a partir de 8 s.
5. Como diagnóstico adicional, se regresa el contraste terminal de cada zona sobre su intensidad inicial visible. Una deriva común aditiva cambia el intercepto. La pendiente dividida por la ganancia es el déficit terminal alternativo `tailGradient`. Se requieren al menos cinco zonas y variación de intensidad suficiente. `disagreement` es la diferencia absoluta respecto a la vía directa y `tailSpread` la mediana del residuo absoluto normalizado. Las velocidades locales diferentes y los reflejos no uniformes también alteran la pendiente.

## Auditoría exploratoria en el histórico 472

Las 88 manos aportan 792 archivos de examen, réplica y dos extensiones, en tres formatos relacionados. Estos datos se inspeccionaron para desarrollar el método. La verdad del simulador se consulta solo después de estimar cada trayectoria. A los 0,5 s se contrasta la recuperación inferida con la fracción programada desde la retirada verdadera. El error incluye posibles diferencias de origen temporal y de escala entre color y curva latente.

| Grupo | Trayectorias ajustables / recuperaciones | Error ignorando el lapso oculto | Error al reconstruirlo |
|---|---:|---:|---:|
| Total | 216/264 | 7,68 pp | 2,15 pp |
| Hill | 106/132 | 1,09 pp | 0,67 pp |
| Biexponencial | 110/132 | 14,04 pp | 3,58 pp |
| RGB conservado | 79/88 | 7,55 pp | 2,47 pp |
| Compresión moderada | 79/88 | 7,82 pp | 1,58 pp |
| Compresión fuerte | 58/88 | 7,67 pp | 2,50 pp |

Los errores absolutos se expresan en puntos porcentuales de recuperación. La banda de ganancia transformada a fracción recuperada incluyó el valor programado en 173 de 216 casos. En una exponencial pura normalizada por la primera imagen, distintas latencias pueden dar exactamente la misma señal visible. La ganancia no siempre es identificable. En los controles y registros sin una recuperación demostrable, `hidden` solo tiene sentido bajo la hipótesis de continuidad.

En los 96 positivos que entregaron ambos relojes, el error absoluto del T90 auxiliar pasó de 0,504 s en 469 a 0,450 s en 475 y el sesgo de −0,107 a +0,007 s. El reloj óptico aislado de 475 dio 135 tiempos entre 264 recuperaciones y 10 entre 528 controles. De las 66 recuperaciones prolongadas, 23 dispusieron de un tiempo auxiliar y solo 12 se reconocieron como prolongadas. También se clasificaron como prolongadas 14 recuperaciones breves y una detención. Una clasificación final exige corroboración externa a esta malla.

Al exigir retrospectivamente una discrepancia disponible de hasta 0,05 entre pendiente y vía directa, se conservaron 91 de los 135 positivos, entre ellos 11 prolongados bien clasificados. Se descartaron las siete detenciones engañosas. Quedaron dos controles sin blanqueamiento del objetivo, ambos de la misma mano con cambio en un vecino (31028052). Persistieron diez confusiones de breve a prolongado. Esta observación motivó evaluar la identidad de contacto por una vía separada. El resultado del filtro aislado es exploratorio.

## Reproducción local

Desde este directorio, con las cachés históricas de 472 disponibles en el repositorio completo, ejecutar los comandos siguientes. Las ocho pruebas sintéticas solo requieren NumPy.

```bash
source ./entorno.sh
"$P" -B pruebas475.py
"$P" -B evaluar475.py
```
