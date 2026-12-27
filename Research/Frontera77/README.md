# Capilar 77 · ¿Cuándo confiar en una medición adicional?

**Conservar los tiempos anteriores y admitir solo tres lecturas nuevas dio el mejor resultado observado.** Las tres acertaron a menos de medio segundo. La hipótesis principal, que también cambiaba las cifras anteriores, falló los criterios fijados. La versión conservadora se estudió como comparación secundaria y necesita confirmación independiente. Ninguna de las dos se activó en macOS o iPhone.

[Panel interactivo](Panel.html) · [Revisión crítica de la trayectoria del proyecto](Historia.md) · [Trabajos comparables](Estudios.md) · [Opiniones de Fable y Neon](Asesores.md) · [Métodos](Metodos.md) · [Reproducción](Reproducir.md)

## Qué se puso a prueba

360 manos simuladas nuevas en dos bloques, 2.160 películas y 1.872 variantes de iluminación. Los 720 cruces y 3.312 controles se compararon por identidad. Los últimos incluyen 1.440 controles originales y 1.872 variantes dependientes. Los 44.320 registros anteriores se usaron como desarrollo. No se tocó la reserva 2.1.5. Se fijó la regla en Git antes de abrir los dos bloques. La referencia es el primer movimiento de retirada hasta el T90 de la señal simulada. Se usa información hasta 9,90 segundos después de la retirada.

| Lector | Cifras válidas | Cobertura | Aciertos entre cifras | Aciertos sobre 720 | Error medio absoluto | Falsos |
|---|---:|---:|---:|---:|---:|---:|
| 76 | 76 | 10,56 % | 54/76 · 71,05 % | 7,50 % | 0,451 s | 19 |
| Corrección local sin las redes de 77 | 76 | 10,56 % | 55/76 · 72,37 % | 7,64 % | 0,452 s | 19 |
| Solo cambiar los tiempos | 76 | 10,56 % | 53/76 · 69,74 % | 7,36 % | 0,453 s | 19 |
| 77 completo, hipótesis principal | 79 | 10,97 % | 56/79 · 70,89 % | 7,78 % | 0,441 s | 19 |
| Solo admitir casos adicionales | 79 | 10,97 % | 57/79 · 72,15 % | 7,92 % | 0,439 s | 19 |

Se considera acierto un error absoluto estrictamente menor de 0,50 s. El promedio se calcula entre las cifras válidas, que excluyen los falsos. El descenso del error medio en la opción conservadora se explica enteramente por las tres nuevas lecturas. El error de las 76 previas quedó idéntico. El percentil 90 del error de la opción conservadora fue 1,038 s.

| Cohorte | 76 | 77 completo | Solo admisión | Falsos comunes |
|---|---:|---:|---:|---:|
| 160 manos · 320 cruces | 24/34 | 24/35 | 25/35 | 7 |
| 200 manos · 400 cruces | 30/42 | 32/44 | 32/44 | 12 |

Se muestran aciertos/cifras. El modelo completo ganó seis aciertos y perdió cuatro. La primera cohorte no ganó aciertos netos. Los intervalos del 95 % por mano para el cambio de cobertura (0 a +0,97 puntos porcentuales) y de error medio (−0,036 a +0,019 s) incluyen cero. En la variante conservadora el intervalo exploratorio del error fue de −0,028 a 0 s. No se ha demostrado superioridad.

## Por qué sigue siendo insuficiente

- **Entrada.** En 250 de los 720 cruces la red nueva no recibió perfil. Faltó señal previa en 14 y el filtro anterior descartó 236. Entre estos últimos hubo 152 incumplimientos de contraste y 83 de amplitud inicial, con solapamientos. En los otros 470 perfiles se permitieron 79 cifras. El filtro anterior explica parte del problema.
- **Tiempos lentos.** En 169 eventos de 8 a 9,5 s solo hubo cuatro cifras, dos acertadas en 76 y tres con el ajuste completo. No aumentó la cobertura. Los tres rescates tuvieron tiempos reales simulados de 1,384, 1,958 y 2,525 s. Dos incluyeron guante. Todos eran recuperaciones completas. No se puede inferir beneficio para rellenos lentos ni para el uso con guantes en general.
- **Falsos.** Se conservaron los mismos 19 de 3.312 controles (0,57 %) sin anticipos en las dos pruebas nuevas. Cinco entre 1.440 controles originales y 14 entre 1.872 variantes ópticas. Seis fueron cambios cromáticos tempranos, cinco pulsos locales y tres imitaciones tardías. Ningún fallo antiguo compensó uno nuevo. En desarrollo quedaron los mismos 135, dos de ellos anticipos.
- **Comparación de capas.** Con todos los perfiles utilizables de cruce, la mediana condicional de las redes acertó en 164 de 470 y la ventana de máxima masa en 181. Esta última aumentó el error medio en ambos bloques. La pérdida auxiliar de reconstrucción mejoró el error cuadrático de probabilidad frente a la básica en ambos bloques. Sin embargo, en ambos fue peor que el pronóstico constante 0,5 (Brier 0,25). Las probabilidades internas crudas no son confianza clínica. Las tres familias tienen resultados próximos y los casos sin cruce predominan en este examen. La reponderación de entrenamiento y la distribución artificial pueden influir.
- **Final observado.** En 186 perfiles históricos con T90 ≤6 s, repetir el último vector tras un segundo adicional movió la estimación interna ≥0,5 s en 38, frente a 7 tras tres segundos. Reducir a la mitad el contraste la movió en 34. Es una intervención sobre sensores con trayectoria conocida, no una regla para decidir cuándo detener la grabación.

## Decisión y experimento siguiente

Mantener el lector de servicio. Para ensayar localmente la variante conservadora ejecutar, tras cargar el entorno, `python conservar77.py ruta/al/video.mov`. La herramienta experimental puede abstenerse y explica el motivo. El ejemplo personal corto se comprobó solo localmente. Devolvió «sin retirada» y no cubre los 9,90 s requeridos. No se usó para entrenar ni como referencia clínica.

1. Medir en paralelo una vía de observación antes del filtro de contraste y otra con el filtro intacto. Registrar disponibilidad y error de coordenadas en el tejido comprimido. Para una vía alternativa exigir confirmación en controles, sin relajar el umbral de servicio.
2. Hacer variar de forma independiente la luz local, los reflejos y el rebote en ambos lados del 90 %. Incluir detenciones y recuperaciones con la misma historia inicial y recortes reales con máscara explícita de datos ausentes. Evitar confundir una imagen repetida con color estable. Recalibrar la probabilidad sin mezclar manos.
3. Comparar la opción conservadora congelada con 76 en tomas reales sincronizadas y un banco nuevo dimensionado por la tasa de falsos por mano. Publicar fallos de captura, aciertos por intento y error entre cifras. Mantener separado el observador humano de la referencia física.

## Recursos y evidencia

27 redes con 7.104 secuencias de aprendizaje y 1.248 de verificación, 81.000 pasos y 6.804.000 presentaciones. Son reutilizaciones y perturbaciones de secuencias, no millones de pacientes. Pico de nueve GPU, tres RTX PRO 6000 Blackwell y seis L4. La nube solo recibió código y tensores sintéticos. El gasto de cómputo y compilación se estimó en USD 0,63–1,20 según la duración considerada, con tarifas de [Cloud Run](https://cloud.google.com/run/pricing) y [Cloud Build](https://cloud.google.com/build/pricing). No incluye almacenamiento, transferencia o impuestos ni confirma aplicación de créditos. Se retiraron los recursos temporales y se verificaron los servicios y permisos iniciales.

[Plan](Plan.md) · [Selección](Eleccion.md) · [Sello](Sello.json) · [Resultados completos](Resultados.json) · [Detalle por registro](Comparacion.csv) · [Capas](Ablacion.json) · [Acceso](Acceso.json) · [Censura](Censura.json) · [Nube](Nube.json)
