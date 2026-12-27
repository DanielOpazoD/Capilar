# Ampliación 651–652 · Recuperar familias con dos criterios complementarios

El experimento 649–650 queda cerrado. Su ganador según el plan registrado fue 648D. Solo recuperó dos exposiciones generales y en ambas otras cámaras ya permitían medir la recuperación. El criterio 648S había recuperado siete exposiciones generales adicionales a las de 648D. Eso justifica un segundo experimento. Los bancos 649 y 650 pasan a ser históricos y sus métricas no se combinan con las nuevas para decidir.

Se aplican [las mismas reglas de selección y confirmación](Plan644.md) con 641S como referencia, otras 8.192 familias y los intervalos de semillas fijados en [banco651.py](banco651.py). Antes de abrir 651 se añade el veto de cualquier falsa medición o anticipación nueva en las doce celdas históricas 649–650. Se repite la prueba Swift de 649 con cada regla. No se cuenta como otra muestra independiente. La selección usará las nuevas series e651 y f651. En g652 y h652 se confirma exclusivamente a quienes superen la selección, en el orden de preferencia ya fijado. No se ajustan umbrales en estas cuatro series.

Se vuelven a comparar 648D y 648S. Las variantes adicionales están en [decision651.py](decision651.py).

- 651J toma la unión de 648D y 648S. Sus tiempos deben coincidir cuando los dos dan cifra.
- 651T cambia la corrección fija de 651J por una que depende del procesamiento y la luz estimados por las redes de la toma. Se conserva el límite de 0,4 s antes de ponderar la diferencia.
- 651V añade a 651T la revisión de recuperaciones parciales ya exigida por 648V.
- 651F añade a 651T una posible admisión temprana si el reloj 647 estima menos de 4,5 s y hay evidencia suficiente de recuperación en la cola. Se excluye cualquier cifra retirada anteriormente.
- 651P aplica esa misma admisión temprana y corrección adaptativa a 648S por separado.

Las alternativas nuevas compiten con el ganador anterior en las mismas exposiciones. Se informarán tanto las nuevas exposiciones del grupo general como las familias sin medición en las tres condiciones que pasan a tener alguna. Para la promoción se conserva U2 global y los vetos de seguridad, aciertos y cobertura del grupo general. Si ningún candidato cumple los requisitos de las dos etapas adicionales, se conserva 641S. El usuario recibe la lectura de una sola exposición.
