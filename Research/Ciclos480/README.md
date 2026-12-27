# Capilar 480–484 · Seguimiento del tejido y T90 alrededor de 8 segundos

[Explorar resultados](Capilar484.html) · [Ver el seguimiento](Trayectoria480.html) · [Descargar las 1.152 lecturas](Seguimiento484.csv) · [Reproducir el análisis](Reproducir.md)

**Decisión experimental.** Mantener 478R como referencia. El nuevo seguimiento reduce casi a la mitad el error espacial y el ajuste de tiempo mejora las cifras. 484R todavía deja más videos sin resultado y reconoce solo 6 de 72 prolongados cerca del corte. No se ha cambiado la aplicación del iPhone. El estudio es retrospectivo, enteramente simulado y sin validación clínica.

## Qué se midió

Se mide el primer cruce del 90 % de la recuperación programada del tejido comprimido. El origen es el comienzo de la retirada. Antes de 8 segundos se exige una cifra con error absoluto menor de 0,5 s. Desde 8 segundos se exige la categoría ≥8 s. El lector puede examinar hasta 9,9 s desde la retirada estimada para confirmar la decisión. Por ello los resultados no acreditan detección en tiempo real.

El banco nuevo tiene 144 manos y 1.296 archivos. Se reservan 16 manos para desarrollo. Cada una de las otras 128 aporta una recuperación, una detención al 89 o 89,5 % y una escena sin blanqueamiento, codificadas en RGB conservado y dos compresiones. Son nueve archivos relacionados por mano. El diseño sobrerrepresenta deliberadamente los casos difíciles cerca de 8 s.

## Confirmaciones independientes de 484R

Se fijó la [revisión](DecisionRevision484.md) antes de consultar el rendimiento en las dos series siguientes. En conjunto son 64 manos y 576 archivos. La banda de 7,5–8,5 s contiene 144 recuperaciones de 48 manos, con 72 a cada lado. Se incluyen ambos extremos y el valor exacto de 8 s pertenece a los prolongados.

| Indicador en la banda | 478R | 484 | 484R |
|---|---:|---:|---:|
| Videos con algún resultado | 47/144 | 41/144 | 41/144 |
| Resultados útiles | 21/144 (14,6 %) | 23/144 (16,0 %) | **25/144 (17,4 %)** |
| Cifras evaluables bajo 8 s | 28/72 | 26/72 | 26/72 |
| Aciertos con error <0,5 s | 15/72 | 19/72 | **19/72** |
| Error absoluto medio de esas cifras | 0,624 s | 0,451 s | **0,465 s** |
| Prolongados correctos | 6/72 | 4/72 | 6/72 |
| Clasificaciones al lado equivocado | 13 | 11 | 9 |
| Abstenciones | 97 | 103 | 103 |

La cobertura útil aumenta 2,8 puntos porcentuales y la proporción con cualquier respuesta baja 4,2 puntos. El error medio se calcula únicamente donde hay cifra y el lado es correcto. En los 25 archivos con cifra evaluable en ambos lectores, el error baja de 0,597 a 0,474 s. En 10.000 remuestreos por mano y serie, el intervalo percentil del 95 % de la diferencia fue de −0,175 a −0,074 s. Para los cuatro aciertos útiles adicionales, el intervalo fue de −2 a +10 archivos. El beneficio de cobertura útil todavía es incierto.

| Serie y lector | Útiles en banda | Cifras en banda | Error medio en banda | Útiles en todas las recuperaciones | FP en controles | Lado equivocado en toda la serie |
|---|---:|---:|---:|---:|---:|---:|
| 1 · 478R | 10/72 | 14/36 | 0,757 s | 17/96 | 5/192 | 7 |
| 1 · 484R | 13/72 | 13/36 | 0,516 s | 21/96 | 4/192 | 4 |
| 2 · 478R | 11/72 | 14/36 | 0,492 s | 19/96 | 0/192 | 7 |
| 2 · 484R | 12/72 | 13/36 | 0,415 s | 17/96 | 0/192 | 5 |

### Seguridad y límites de la comparación

Una emisión en un control o antes del cruce real cuenta como falso positivo. Una recuperación clasificada al lado equivocado de 8 s se cuenta por separado. Frente a 478R, 484R registró **cero FP nuevos y cero errores nuevos de lado** en ambas confirmaciones. Permanecen 4/384 controles con emisión y 9 errores de lado, frente a 5 y 14 previos. No hubo emisiones anticipadas. En las 192 recuperaciones de todos los tiempos, los dos lectores acertaron 9 de los 11 avisos ≥8 s.

Los cuatro FP de 484R fueron detenciones con bajo contraste, guante y movimiento en dos manos. Tres son codificaciones de la misma escena al 89,5 % y el cuarto es una detención al 89 %. El primero de esos fenómenos engañó al lector incluso en RGB conservado. La compresión por sí sola no explica los fallos.

**No se superó el criterio de promoción.** En cada confirmación se perdió una cifra evaluable de banda. En la segunda hubo dos resultados útiles menos al incluir las recuperaciones de todas las duraciones. El control estricto frente a todos los motores históricos también falló. Frente a 460 se observó un FP y dos errores de lado que 460 no cometía. El balance respecto de 478R no permite garantizar seguridad en otras muestras. Véanse las diferencias por archivo en [Verificacion484.json](Verificacion484.json).

## Cómo se llegó a 484R

En las 64 manos del [examen inicial y su réplica](Decision484.md), 484 elevó los resultados útiles de 22 a 24 entre 144 recuperaciones de banda. El error de las cifras bajó de 0,352 a 0,228 s. Frente a 478R conservó el mismo error en 384 controles. Perdió un prolongado correcto y añadió tres confusiones de lado al clasificar como ≥8 s dos manos de 7,83 y 7,97 s. La segunda aportó dos archivos. La puntuación de 484R en esa muestra, 27/144, es retrospectiva y no se suma a sus confirmaciones.

### Qué aportaron los cinco ciclos

1. **480, trayectoria.** Registra la retirada usando textura y contornos. En 128 manos, el error medio del centro seguido a 7,5, 8 y 8,5 s bajó de 2,455 a 1,243 píxeles en 382 de 384 cuadros RGB comparables. Son instantes de observación, independientemente del T90 real de cada caso. [Auditoría anatómica](Trayectoria480.md).
2. **481, dirección y superficie.** Estima la huella y verifica el registro antes de desplazar la malla. En reposo, 352 de 384 recuperaciones tenían el centro a ≤5 píxeles del objetivo y ahora son 378. No se indujeron cambios de dedo. Persistieron dos errores previos de dedo en controles nulos de la segunda confirmación. En el seguimiento completo se perdieron siete cuadros utilizables de 2.432.
3. **482, color oculto.** Reconstruye las regiones inicialmente ocultas. En el ensayo histórico al tapar 1,5 s de un sector, el error de contraste normalizado bajó del 23,13 al 10,45 %. Al quitar por turnos un cuadrante cambió el lado en 5 de 42 lecturas. La reconstrucción sola no certifica el cruce. [Experimento de oclusión](Oculto482.md).
4. **483, cruce y duración.** Se entrenaron 16 redes con 38 observaciones temporales y 19 muestras espaciales, 25 zonas centrales y cuatro referencias. Se comparó la entrada temporal sola con la combinación espacial, el contraste entre pares y cambios controlados de velocidad. En el examen inicial el área bajo la curva ROC del conjunto fue 0,922 para detectar la recuperación entre todos los casos válidos y 0,659 para distinguir los lados dentro de la banda. Son tareas de dificultad distinta. [Resultados con y sin cada componente](Resultados484.json).
5. **484, evidencia suficiente.** Separa la evidencia del cruce de la estimación de su lado. La revisión 484R limita aperturas a cifras con acuerdo, conserva prolongados previos salvo contradicción y veta algunas cifras. La proporción de resultados útiles de banda pasó de 13 a 15 entre 48 archivos RGB, se mantuvo en 7/48 con compresión moderada y pasó de 1 a 3 entre 48 con compresión fuerte.

### Una prueba exploratoria de cobertura fija

Tras analizar ambas confirmaciones, se mantuvo cada emisión, abstención, lado e instante de decisión de 478R y se cambió únicamente la cifra si el ajuste conservador estaba disponible. En las mismas 28 cifras de banda los aciertos pasaron de 15 a 20 y el error de 0,624 a 0,514 s. Se conservan por construcción los cinco falsos positivos y las 13 confusiones de banda. Fuera de esa banda, en la segunda confirmación hubo dos pérdidas de aciertos. El análisis [SoloTiempo484.json](SoloTiempo484.json) genera una hipótesis para una serie nueva.

## Destino de los recursos

El entrenamiento usó 2.430 archivos de 270 manos históricas con un pliegue excluido por red. Otras 58 manos históricas se destinaron a elegir los pesos por pérdida de verificación. Las 144 manos nuevas se mantuvieron aparte. En Google Cloud se ejecutaron cuatro tareas con NVIDIA L4 en dos regiones. El máximo de entrenamientos simultáneos fue dos. Se completaron 24.000 pasos y 3,84 millones de presentaciones con repetición. El cálculo de ejecución con esperas fue de **USD 0,19**. Es una estimación técnica de la ronda, sin conciliación con la factura ni con el saldo de créditos. Se subieron las matrices de simulación y el código de entrenamiento. [Registro de GPU](nube/Nube.json) · [Restauración de servicios y permisos](nube/Restauracion.json).

## Próxima prueba que justifica el resultado

Congelar el ajuste de tiempo a cobertura fija y probarlo en manos nuevas con detenciones, movimiento y bajo contraste. Contrastar la estabilidad de la señal al excluir zonas, manteniendo el mismo parche durante toda la toma. Para cada aviso cercano a 8 s, conservar una estimación de cruce original y comprobar durante el segundo siguiente si la recuperación continúa. Evaluar las dos decisiones en los mismos videos y contabilizar dónde la imagen ya no distingue los desenlaces. En el [banco primario](Banco484.md) tres pares completos de MP4 con desenlaces opuestos eran idénticos.
