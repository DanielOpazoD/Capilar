# Capilar 664–665 · Cómo leer la auditoría

La referencia es 657P. La selección aplica el [plan de la ronda](Plan660.md) a la misma observación en ambos lectores. La decisión de cada lector se calcula antes de emparejar sus resultados con la llegada o el control de la misma familia. En ningún momento se elige una exposición usando la respuesta correcta.

## Dos situaciones que pueden confundirse

Una llegada fechada con 0,5 s o más de diferencia es un error de tiempo. Un control sin cruce al 90 % que recibe una cifra es un falso positivo aunque la cifra se parezca a la de una llegada auténtica de la misma familia. Si la recuperación está pendiente al concluir los 8 s, emitir una cifra es una anticipación y se cuenta por separado.

En los controles de tipo `mixta` el tejido simulado deja de recuperarse antes del 90 % y una perturbación de luz compensa parte de lo que falta. El panel muestra cuántas cifras similares reciben la llegada y la mezcla de la misma familia, junto con las veces que el modelo consigue diferenciarlas. Una copia óptica idéntica presenta un límite importante. Con la misma señal de entrada un lector determinista debe repetir la respuesta.

## Archivos Causas664.csv y Causas665.csv

Cada fila representa una réplica, origen, cámara, lector y causa. Para comparar toda la etapa, seleccionar `replica=total` y `camara=juntas`. Elegir `origen=general` para la población general o `origen=total` para todos los orígenes. Las filas agregadas ya incluyen sus partes.

| Campo | Lectura |
|---|---|
| `tomas` | Controles de esa causa en las exposiciones seleccionadas. |
| `previas`, `actuales` | Alarmas de 657P y del lector seleccionado, respectivamente. |
| `nuevas`, `evitadas` | Alarmas que cambian por identidad exacta. Evitar una alarma y crear otra en otra toma impide promover al candidato. |
| `ambasConCifra`, `ambasCercanas` | El lector fecha ambas escenas del par. En las cercanas, la diferencia entre las dos cifras es inferior a 0,5 s. |
| `separadas` | En la misma exposición, acierta la llegada con menos de 0,5 s de error y se abstiene en el control. |
| `gananSeparacion`, `pierdenSeparacion` | Pares que pasan a cumplir o dejan de cumplir el criterio de separación frente a 657P. |
| `familiasConAlarma`, `familiasConAlarmaNueva` | Familias únicas con alguna alarma y familias con alguna alarma nueva en una toma, respectivamente. Puede haber una alarma anterior en otra toma de la misma familia. |
| `familiasSinAlarmaAhora` | Familias antes afectadas y ahora sin ninguna alarma de esta causa. |
| `familiasSeparadasEnTodas` | Se separaron correctamente el control y la llegada en cada cámara incluida. |
| `familiasAciertoSinAlarma` | Se acertó la llegada en alguna cámara y no se emitió ninguna alarma de esta causa en las cámaras incluidas. |

Una familia puede aportar más de una causa. Sumar los recuentos de familias entre causas duplicaría algunas de ellas. El recuento por causa es descriptivo y se conserva también para candidatos vetados.

## Comprobación

Desde `Research/Ciclos660` se puede ejecutar una prueba con datos ficticios. Estos comandos no leen las series reservadas.

```bash
source entorno.sh
"$P" -B -m unittest pruebas_evaluar664 pruebas_informes665 pruebas_causas664
```

Para generar el panel desde los informes agregados de la carpeta de trabajo se usa `python3 -B visor664.py`. Si los archivos ya fueron copiados al directorio del código, se puede indicar `--directorio "$PWD"`. El visor funciona sin conexión. Las cifras se refieren a simulaciones y carecen de validación clínica.
