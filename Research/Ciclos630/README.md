# Capilar 630–636 · Un reloj para fechar y otra decisión para medir

[Explorar Capilar 636](Capilar636.html) · [Prueba fallida de 635](Capilar635.html) · [Resultados por grupo](Resumen636.csv) · [Criterio de decisión](Plan636.md)

**636 pasa a ser el lector experimental de las exportaciones Directa 570 del iPhone sin accesorios.** Se conserva 588B para dos iluminadores modulados. Esta evaluación trabaja con series simuladas del pulpejo. Presupone el dedo correcto y la marca del inicio de la retirada. No demuestra exactitud clínica ni corresponde a una instalación nueva del motor de video en el teléfono.

## Qué se ganó y dónde

Las dos réplicas nuevas de 636 tienen 4.096 familias, cada una con ocho escenas y tres exposiciones de las mismas escenas. Son 98.304 secuencias, sin sumar las cámaras como personas distintas. Cada fila incluye 4.096 recuperaciones con T90 hasta 8 s, 24.576 controles sin T90 del tejido y 4.096 recuperaciones aún pendientes a los 8 s. Se observan los primeros 10 s desde la retirada y se conserva el umbral del 90 %. Todas las comparaciones siguen el orden **629 → 636**.

| Condición | Cobertura | Aciertos a menos de 0,5 s | Error absoluto medio en las mediciones | Falsos positivos | Anticipaciones |
|---|---:|---:|---:|---:|---:|
| Sin ajuste | 35,16 → 36,38 % | 1.424 → 1.477 | 0,0704 → 0,0680 s | 192 → 188 | 7 → 5 |
| Ajuste de cámara | 37,74 → 38,75 % | 1.490 → 1.534 | 0,1469 → 0,1463 s | 230 → 229 | 71 → 59 |
| Luz de color cambiante | 10,45 → 10,82 % | 408 → 431 | 0,1406 → 0,1162 s | 71 → 71 | 0 → 0 |

No se incorporó ningún falso positivo ni anticipación por identidad en ninguna de las seis comparaciones. Las alarmas restantes siguen siendo relevantes. Por ejemplo, 189 de los 229 falsos positivos con ajuste proceden de recuperaciones parciales que un cambio de iluminación hace parecer completas. No se estiman duraciones de más de 8 s ni se convierte una abstención en una prolongación.

| Comparación en las mismas tomas | Sin ajuste | Ajuste de cámara | Deriva cromática |
|---|---:|---:|---:|
| Mediciones compartidas | 1.438 | 1.543 | 426 |
| Error absoluto medio en comunes | 0,0704 → 0,0691 s | 0,1470 → 0,1465 s | 0,1412 → 0,1181 s |
| Cifras nuevas y retiradas | +52 y −2 | +44 y −3 | +17 y −2 |
| Aciertos en las cifras nuevas | 52 de 52 | 43 de 44 | 17 de 17 |
| Error medio en cifras nuevas | 0,037 s | 0,137 s | 0,068 s |
| Aciertos en 2.560 llegadas de 6 a 8 s | 744 → 773 | 794 → 806 | 202 → 217 |
| Aciertos en 1.024 llegadas de 7,5 a 8 s | 186 → 189 | 247 → 242 | 34 → 35 |

El último subgrupo está incluido en el anterior. **Con ajuste de cámara empeoró el tramo de 7,5 a 8 s.** El error absoluto medio pasó de 0,167 a 0,175 s y se perdió una cifra neta. Las siete cifras retiradas entre las tres condiciones eran aciertos. En los 352 casos que ambos lectores midieron bajo las tres exposiciones, la distancia media entre el mayor y el menor tiempo pasó de 0,200 a 0,180 s. Acertar en las tres condiciones pasó de 329 a 347 de 4.096 familias. Ver [seguimiento por familia](Seguimiento636.json).

**La cobertura nueva está concentrada.** Las 113 incorporaciones entre exposiciones pertenecen al generador de dos fuentes ambientales de distinto color. La captura sigue siendo pasiva y de una sola cámara. En el grupo general, las cifras pasaron de 853 a 852, de 920 a 917 y permanecieron en 274 con deriva. Con deriva, el modelo sigue sin emitir una cifra en casi nueve de cada diez llegadas. La mejora no se puede extrapolar a una grabación real sin comprobarla. Las copias ópticas de controles con entradas idénticas a una llegada mantienen el límite de lo que se puede distinguir con las imágenes disponibles.

## Por qué se eligió 636

1. El [banco 630](Banco630.md) cambia la iluminación y el procesado de una misma historia. El [selector 630](Selector630.md) recupera la dirección de los desacuerdos temporales y estima el riesgo de una lectura errónea.
2. La red 631 usa tres combinaciones de contraste cromático entre 13 zonas centrales y ocho periféricas. Se entrenó para reconstruir tejido, entorno óptico y efecto de cámara. La fase final y la estimación de tiempo se aprenden juntas. El [experimento de control](Notas635.md) encontró que la perturbación cromática mejora el reloj bajo deriva y lo empeora en iluminación estable.
3. La fusión 632 reduce el peso del reloj nuevo cuando discrepan las redes. Las reglas de 633 se fijaron antes de 634. El candidato 633A ganó en dos réplicas y falló en la [confirmación de 635](Notas635.md). En 635 se mantuvo 629. Esas familias quedaron fuera de 636.
4. En 636T el nuevo reloj puede ajustar las cifras existentes o retirar una ante evidencia adversa. En 636 una cifra adicional requiere corroboración entre selectores. Estos comparten entradas y no son mediciones independientes. Se fijó [el plan de 636](Plan636.md) antes de evaluar las dos nuevas réplicas. En 151 comprobaciones individuales en CPU, incluidas las 139 que cambiaron de decisión, la admisión coincidió con la de los lotes y la diferencia máxima fue inferior a 0,000001 s.
5. El balance U2 se calcula por cada cien llegadas. Se resta a los aciertos el número de errores de 0,5 s o más y se penaliza con peso doble cada tasa de falsos positivos y anticipaciones. Cada réplica y exposición tienen el mismo peso. La variante 636T mejora 0,43 puntos. La [decisión de 636](Decision636.json) mejora 1,33 puntos con intervalo descriptivo del 95 % de 1,04 a 1,63. Se remuestrearon familias 2.000 veces conservando exposición y estrato. La mejora de U2 se repite en las seis celdas. El intervalo no cubre la selección entre alternativas ni la transferencia al mundo real.

## Ejecución y verificación

Desde la raíz de Capilar, con Python 3.12, NumPy, SciPy y PyTorch. Para entrenar los selectores locales se requiere también scikit-learn. El ejemplo es sintético. La opción de retirada usa microsegundos del reloj de la cámara. Se puede añadir `--guardar-componentes archivo.csv` para exportar los tres contrastes medios de 631 y su error de cierre o `--guardar-color zonas.csv` para la reconstrucción por zona de 609. Se requieren nombres de salida nuevos.

```bash
python3 -B Research/ModeloActual/actual.py Research/Ciclos590/ejemplos/par-identico.json --retirada-us 4000000
cd Research/Ciclos630
bash reproducir636.sh --paneles
bash reproducir636.sh --pruebas
bash reproducir636.sh
```

La ejecución sin argumentos reconstruye las señales y repite el ensayo de 636 en build/ciclos630. Para la selección y confirmación anteriores usar `bash reproducir636.sh --635`. Las pruebas que requieren bancos históricos locales dependen de su disponibilidad. En este Mac se usó MPS para los lotes mediante CAPILAR_610, CAPILAR_616, CAPILAR_624 y CAPILAR_631. El lector individual procesa en CPU. Las diferencias numéricas entre dispositivos pueden afectar casos en los bordes.

La [ejecución en Google Cloud](nube/Nube.json) usó cuatro NVIDIA L4 para 50.400 pasos y 6.451.200 presentaciones con repetición. La red de control y una red con perturbación comparten las mismas 7.168 familias. Las cuatro redes en conjunto vieron 21.504 familias distintas. El coste orientativo con espera fue US$0,44 para esta ejecución. El contador acumulado de este registro local solo incluye esta ronda. No es una factura. Se [retiraron los recursos temporales](nube/Restauracion.json). Los pesos se comprueban contra sus huellas y el manifiesto. La reproducción local usa esos pesos y no crea recursos externos.

Siguiente prioridad de investigación. Medir por qué las recuperaciones de la serie general no pasan el filtro y distinguir una recuperación parcial compensada por luz sin perder los cinco aciertos cercanos a 8 s. La comprobación de transferencia necesita grabaciones independientes con retirada y referencia temporal documentadas. Se mantuvo fuera la reserva 2.1.5.
