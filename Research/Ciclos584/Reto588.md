# Capilar 588 · Una misma película aparente bajo dos fuentes activas

**Pregunta del desafío.** Si el RGB pasivo, el movimiento y la textura permiten dos explicaciones opuestas, ¿qué información aportan los incrementos de luz reflejada? El [generador](reto588.py) impone deliberadamente esa ambigüedad. El reto es sintético y su mezcla de causas no estima la frecuencia de los errores en pacientes.

## Diseño

El banco contiene 1.968 tomas de 240 familias con semillas 5.889.000 a 5.889.239. Se conservan las mediciones pasivas de [una recuperación de 576](../Ciclos576/banco576.py) en todos los integrantes de cada familia. Se asignan causas alternativas al mismo cambio pasivo y se simula la respuesta que producirían ante dos fuentes separadas. Es un experimento de identificabilidad bajo observaciones emparejadas. No se reconstruye una escena tridimensional que produzca simultáneamente todos los campos de luz posibles.

Cada familia tiene una llegada, seis controles, una llegada posterior a 8 s y, en una de cada cinco familias, un control idéntico adicional. Hay **240 llegadas** dentro de plazo, 150 entre 6 y 8 s y 60 entre 7,5 y 8 s. Hay **1.488 controles** y **240 pendientes**. Las 128 familias del generador habitual y las 112 de la variante adversa se reparten por igual entre reposo y movimiento dentro de cada variante. Los ocho intervalos de duración de 576 tienen 30 llegadas cada uno.

| Caso | Cantidad | Causa programada y dificultad |
|---|---:|---|
| `llega` | 240 | El tejido modifica los incrementos de ambas fuentes y alcanza el 90 % dentro de 8 s. |
| `detenida` | 240 | La curva del tejido se detiene justo antes del umbral. El ambiente completa la señal pasiva. Las dos luces activas conservan el déficit. |
| `sombra_una` | 240 | Un filtro local atenúa una de las fuentes activas. La otra permite contrastar esa explicación. |
| `sombra_doble` | 240 | Ambos trayectos pasan por un filtro coloreado con profundidad y desplazamiento variables. La concordancia entre colores puede engañar. |
| `traslape` | 240 | Tras el reposo, los códigos se mezclan entre 30 y 49 %. Un filtro intenso en un trayecto puede afectar las dos mediciones. |
| `testigos` | 240 | El contraste central activo permanece fijo. Los ocho testigos cambian juntos en dirección contraria y la corrección crea una señal central aparente. |
| `reflejo` | 240 | Un reflejo aditivo coloreado depende de las propias fuentes. Sobrevive a la resta del ambiente. |
| `pendiente` | 240 | El tejido cruzará después del segundo 8. Una cifra dentro de plazo se cuenta como anticipación. |
| `copia` | 48 | Un filtro se atribuye el mismo cambio que el tejido, con observaciones idénticas en todos los canales y el mismo ruido. Se mantiene en el recuento principal. |

No hay observaciones independientes dentro de una familia. Una regla determinista basada exclusivamente en las entradas pasivas que emita en una llegada también emitirá en sus seis controles y en su pendiente. Las dos señales adicionales rompen algunas igualdades. Incluso con ellas, una regla sin ningún falso positivo en este banco podría admitir a lo sumo 192 de 240 llegadas (80 %). Ese máximo supone reconocer los 48 pares imposibles antes de emitir. Es una cota del diseño, no un rendimiento alcanzable garantizado.

## Cómo se obtienen las señales

La simulación agrega 13 posiciones centrales para la parte activa y conserva ocho testigos exteriores. Cada instante de la rejilla contiene ocho submuestras sintéticas en bandas R y G. Las fuentes A y B siguen los códigos `01100110` y `00111100`. Al centrar los códigos se obtiene una pareja ortogonal, simétrica en el tiempo y ortogonal a una deriva lineal. El estimador resta el promedio de estados bajos al de estados altos de cada fuente. La simulación incluye pendiente y curvatura del ambiente, ganancia espectral compartida, retraso de cada código, ruido proporcional a la raíz de la intensidad y cuantización lineal a 13 bits. Los ocho estados son una construcción matemática. No se comprobó que el iPhone pueda adquirirlos con la cadencia, sincronización, linealidad o relación señal a ruido necesarias.

Para cada fuente, si R y G son sus incrementos estimados, se guardan dos cantidades en logaritmos naturales.

- **Cambio cromático** mediante log(G) − log(R).
- **Cambio de intensidad** mediante [log(G) + log(R)] / 2.

Se resta primero la mediana de 20 instantes de reposo por zona y luego la mediana de los ocho testigos a la señal central. También se conserva el cambio mediano de intensidad de esos testigos. La intensidad aporta una dimensión distinta al cociente de color, pero ambas proceden de los mismos fotones.

La diferencia se entiende con un ejemplo ideal. Para un déficit cromático positivo d, el ejemplo de tejido multiplica las bandas por exp(−0,28d) y exp(0,72d). La sombra con igual profundidad añade un factor exp(−1,5d) en ambas bandas. El cociente da d en los dos casos. La intensidad logarítmica cambia en +0,22d para el tejido y −1,28d para la sombra. **El signo es una hipótesis del generador.** Medir su discriminación exige variar la geometría, el espectro de los filtros y el brillo conjunto del tejido, además de contrastarlo con datos físicos. Una corrección incorrecta de exposición o un cambio de distancia pueden alterar ese signo.

## Controles técnicos y reproducción

Ejecutar desde `Research/Ciclos584` con el intérprete de Python que tenga NumPy instalado y acceso a `Ciclos576`.

```bash
PYTHONPATH="../Ciclos576:${PYTHONPATH:-}" python3 -B reto588.py
```

Se escriben dos archivos en `build/ciclos584`.

- `reto_x.npz` contiene `x` y `largo` con 81 y 101 instantes de 60 variables pasivas. La matriz `luz` contiene 101 instantes de 12 variables. Las columnas 0–2 son contrastes pasivo, A y B, las 3–5 son dispersiones de los testigos, las 6–8 estiman ruido de reposo y las 9–11 indican disponibilidad. La calidad activa comprueba rango y magnitud mínima del incremento. No detecta un sesgo de luz común. La matriz `brillo` contiene 101 instantes de cuatro variables con las intensidades centrales corregidas A y B seguidas de los cambios medianos de sus testigos.
- `reto_y.json` conserva los identificadores, etiquetas, familias, referencias y el indicador `parIdentico` para las dos ramas de los 48 pares imposibles. Todos estos campos, el orden y las otras filas quedan fuera del lector.

Las aserciones comprueban el balance de casos, los códigos, el contraste pasivo, la igualdad del ruido de reposo entre condiciones y las copias exactas. El canal de intensidad se incorporó antes de consultar predicciones. Se verificó que la ampliación preservaba todas las entradas anteriores y las referencias bit a bit.

## Cómo intentar refutar la hipótesis

1. Cruzar trayectorias de orientación con sombras y tejido de igual intensidad global. Variar el factor gris independientemente del cromático en ambas causas.
2. Hacer que un testigo exterior esté protegido de la sombra y después cubrirlo con el resto. Medir si el detector reconoce la pérdida de independencia antes de emitir.
3. Medir en un patrón físico de reflectancia estable si cada fuente puede identificarse por separado y cuánto cambia su respuesta cuando solo se modifica la otra. Una mezcla de 49 % deja una diferencia de códigos de apenas el 2 % de la original.
4. Comparar siempre RGB solo, incrementos cromáticos y adición del brillo en las mismas familias, con los mismos controles imposibles y el mismo límite de 8 s.
