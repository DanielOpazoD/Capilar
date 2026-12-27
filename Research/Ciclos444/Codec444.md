# Capilar 444 · Qué cambió al comprimir menos la misma señal

En la primera auditoría, las diez parejas de evaluación sin diferencias observables hasta el T90 habían pasado por H.264 en CRF 28. Para separar el efecto del codificador de la anatomía, la luz y el movimiento, repetimos **todas** las manos de examen y réplica asignadas a ese nivel. Es un análisis posterior al hallazgo inicial sobre las mismas escenas. No se eligieron las manos por el éxito de un lector.

Se regeneraron las 128 secuencias de llegada e interrupción de esas 32 manos con y sin vecino artificial. Se comprobaron las huellas SHA-256 del RGB antes y después de aplicar las condiciones ópticas, incluyendo todos los cuadros de entrada al codificador. Solo se cambió el CRF de 28 a 18 en libx264. La segunda codificación parte del RGB original y evita arrastrar las pérdidas del primer MP4. Se conservaron los archivos originales y se verificaron sus huellas. Esta auditoría precede a la lectura secundaria de 448. Los clips recodificados quedaron fuera del entrenamiento y del examen principal.

| Comparación entre llegada e interrupción | CRF 28 | CRF 18 |
|---|---:|---:|
| Idénticos hasta el cuadro T90, sin efecto vecino | 5/32 | 0/32 |
| Idénticos hasta el cuadro T90, con efecto vecino | 5/32 | 0/32 |
| Alguna diferencia persistente de luminancia en los siguientes 15 cuadros desde T90 | 58/64 | 64/64 |

El primer cuadro con alguna diferencia de Y, U o V se adelantó una mediana de 2,5 cuadros, unos 0,083 s a 30 Hz. El indicador de persistencia exige al menos un píxel fijo de la imagen cuya luminancia difiera en dos niveles o más en al menos ocho de los quince cuadros, incluido el T90. La comparación es sobre toda la imagen y no exige que el píxel esté dentro del pulpejo. Las dos variantes de una mano son dependientes.

La intervención permite atribuir a la configuración del codificador la pérdida de información temprana en esos diez pares bajo estas condiciones sintéticas. Una diferencia entre cuadros de dos películas conocidas no implica que pueda reconocerse la recuperación en una sola película. El experimento secundario de 448 evalúa al lector. Quedan pendientes la percepción de una persona y la transferencia al iPhone.

## Repetición

Se necesita el banco local de [444](Banco444.md) y [su auditoría de píxeles](Pixeles444.json). Los nuevos MP4 se escriben en build/ciclos444/codec444, separado de build/ciclos444/banco. Cada fase emplea tres procesos. Los [resultados](Codec444.json) permiten comprobar los conteos sin recodificar.

```bash
source ./entorno.sh
bash simularCodec444.sh render
uv run --offline --with av==19.1.0 --with numpy python -B codec444.py compare
"$P" -B -m unittest pruebas444 pruebasCodec444
```
