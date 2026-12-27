# Capilar 24 · Reflejos, pose y cámara

15 de diciembre de 2026. Investigación local con datos sintéticos. El motor Swift y el iPhone conservan el T90 del cambio de color del pulpejo desde el inicio de la retirada del operador. En este laboratorio se contrasta el tiempo estimado con el T90 de la **fracción de sangre programada**. Son magnitudes distintas. No hay validación clínica ni una comparación con observadores humanos en esta ronda.

## Decisión

Mantener la compensación continua como candidata de laboratorio. Mejoró el conteo respecto al lector experimental 23 en dos pruebas. La sensibilidad al reflejo lento sigue siendo demasiado alta. En la segunda prueba, al cambiar únicamente el T90 del reflejo de 1,1 a 7,2 s, la estimación cambió una mediana absoluta de 1,256 s en 62 parejas con dos cifras disponibles. El objetivo predefinido era como máximo 0,20 s.

## Qué se entrenó

- **Pose 3D.** Un bosque de árboles estima giro axial, inclinación, eje proyectado y posición del contacto a partir de contornos, textura y color finales. La orientación produce una normal tridimensional y alinea 25 parches sobre la falange. Se utilizaron 2.621 vistas sintéticas con punta localizable, más 72 escenas distintas para calibrar intervalos marginales de error angular. El seguimiento traslada los parches con la punta. La pose se estima en el cuadro final. El modelo supone una postura casi constante. No reconstruye una malla individual ni la deformación bajo presión.
- **Separación del brillo.** Un regresor se entrenó con 145.000 pares de colores espectrales generados a partir de la [óptica de la ronda 23](../Optica23/README.md). Se variaron independientemente blanqueamiento, luz aditiva, respuesta tonal y exposición. El modelo estima dos componentes locales sin recibir tiempos ni parámetros del generador. Un segundo bosque contrasta el centro, los bordes, la falange y el fondo. Se generaron 360 parejas con y sin recuperación, idénticas en los demás factores. Se usaron 356 casos y 356 controles con observaciones suficientes. El voto de los árboles es un filtro experimental. No es una probabilidad clínica.
- **Cámara.** La corrección estima por canal el cambio de ganancia que comparten fondo y falange. Se reduce el peso de zonas discordantes. Se compararon mantener la ganancia fija, seleccionar por residuo o compensar siempre. El entrenamiento cubrió perfiles sintéticos fijos, automáticos y cálidos. El cuarto perfil introduce mezcla de canales y compresión de altas luces sin mostrar esos parámetros al lector. Ningún perfil corresponde a una cámara comercial calibrada.
- **Revisión con Fable 5.2.** Se incorporaron la colisión temporal entre reflejo y recuperación y una proyección alternativa con dirección de tejido supuesta (0,25 de rojo por unidad de verde). El color del brillo se estima en testigos laterales y su amplitud se restringe a valores no negativos. Esta proyección depende de la linealización y falla cuando los colores no siguen esas direcciones.

## Diseño de los bancos

Se generaron 2.664 videos nuevos. Son 720 para entrenamiento emparejado, 72 de calibración, 144 de piloto, 864 de prueba y 864 de confirmación. Además se volvieron a leer los 960 históricos, sin usarlos como evidencia independiente. No se utilizó la reserva 2.1.5.

Cada evaluación comprende **72 escenas** de 12 variantes relacionadas, con siete recuperaciones y cinco controles por escena. El primer banco usa seis tiempos entre 0,95 y 7 s. El segundo usa duraciones continuas y otras semillas. Se varían la velocidad de decaimiento del reflejo, su posición y amplitud, la curvatura temporal del relleno, los pigmentos, la orientación, el guante, el vecino, la iluminación, la cámara y la compresión H.264. La ley espacial del brillo es gaussiana en desarrollo y racional en evaluación. El simulador geométrico básico es compartido. Hay poca diversidad de fondos y se mantiene la posición del paciente en cada toma. La luz principal permanece fija en estos bancos.

[Primer protocolo](Plan.md) fijado en a73a718. [Segunda evaluación](Contraste.md) fijada en bd838d1. Los resultados se unen a la verdad sintética después de la inferencia, comprobando identificadores, número de archivos, separación por semilla y hashes. Los intervalos descriptivos de la primera prueba se obtienen remuestreando las 72 escenas, sin tratar las 864 variantes como sujetos independientes.

## Resultados

Acierto significa error absoluto estrictamente menor de 0,5 s sobre **todas** las recuperaciones. El error medio solo incluye las cifras emitidas. Una cifra en un control sin recuperación cuenta como falso positivo.

| Banco y lector | Cifras | Aciertos | Error absoluto medio | Falsos positivos |
|---|---:|---:|---:|---:|
| Histórico · lector 23 | 501/672 | 341/672 | 0,515 s | 5/288 |
| Histórico · selector 24 | 583/672 | 407/672 | 0,461 s | 0/288 |
| Primera prueba · lector 23 | 319/504 | 140/504 | 1,005 s | 56/360 |
| Primera prueba · selector 24 | 390/504 | 181/504 | 0,891 s | 1/360 |
| Primera prueba · compensación continua exploratoria | 396/504 | 219/504 | 0,711 s | 1/360 |
| Confirmación · lector 23 | 297/504 | 127/504 | 0,997 s | 44/360 |
| Confirmación · selector 24 | 396/504 | 166/504 | 0,966 s | 2/360 |
| **Confirmación · compensación continua preseleccionada** | **398/504** | **209/504** | **0,752 s** | **2/360** |
| Confirmación · proyección ortogonal | 380/504 | 176/504 | 0,838 s | 0/360 |

En el piloto, el número de falsas lecturas pasó de 20 a 10 tras separar componentes, a ocho al regularizar la ganancia y a cero con la combinación final de selector y contraste. En la primera prueba, quitar el contraste emparejado produjo 49 falsas lecturas, frente a una con el filtro. Los cinco falsos históricos fueron rechazados por ese filtro. La diferencia en aciertos entre selector y lector 23 fue de +8,1 puntos porcentuales en la primera prueba, con intervalo descriptivo del 95 % de +2,18 a +14,48 puntos.

En la confirmación, entre los 275 casos leídos tanto por el lector 23 como por la compensación continua, el error absoluto medio pasó de 0,982 a 0,635 s. De las 398 cifras nuevas, 209 (52,5 %) cumplieron la tolerancia. El percentil 90 del error fue 1,831 s. Los dos controles con falsa lectura (escenas 34 y 59 del CSV) tenían brillo con cámara automática o cálida. Los dos retuvieron solo seis parches y sus votos rondaron 0,76. Se conservaron estos fallos sin ajustar el filtro a posteriori.

| Confirmación · compensación continua | Aciertos de 72 | Cifras | Error absoluto medio |
|---|---:|---:|---:|
| Sin reflejo añadido | 52 | 71 | 0,401 s |
| Reflejo rápido | 38 | 66 | 0,508 s |
| Reflejo al ritmo de la sangre | 37 | 60 | 0,473 s |
| Reflejo lento | 14 | 63 | 1,531 s |
| Automática con reflejo coincidente | 35 | 52 | 0,525 s |
| Cálida con reflejo coincidente | 12 | 53 | 1,275 s |
| Perfil desconocido con reflejo coincidente | 21 | 33 | 0,529 s |

Hubo 105/252 aciertos con guante y 104/252 sin guante. Con un vecino se lograron 85/252, frente a 124/252 con un solo dedo. Estas comparaciones son descriptivas. El diseño no permite atribuir toda diferencia a un único factor.

[Resultados de la primera prueba](resultados.json) · [Confirmación](confirmacion.json)

## Qué falló al cambiar la iluminación

En la primera prueba hubo pose en 850 de 864 videos. El error medio de giro fue 5,15°, el de inclinación 1,63° y el del eje en pantalla 0,66°. El error de localización bajó de 0,570 a 0,263 radios del dedo. Los intervalos nominales del 90 % cubrieron 90,4 %, 89,6 % y 84,2 % respectivamente. Subestiman parte de la incertidumbre y dependen de las condiciones simuladas.

En un [ensayo adicional](sensibilidad.json) sin pliegues, invertir la luz lateral elevó el error de giro de 2,74° a 38,21°. Una sección circular sin textura dio 23,57°. El resultado sugiere dependencia del sombreado y ambigüedad en superficies simétricas. En 4.000 mezclas sRGB independientes, la mediana de la razón entre déficit recuperado y programado fue solo 0,565. Con compresión tonal fue 0,586. El clasificador de presencia y la estimación de la amplitud son tareas distintas. Los mapas no constituyen mediciones cuantitativas de sangre.

Se entrenó una segunda pose con iluminación variable, 4.728 vistas y 494 fotogramas de calibración. En 240 nuevas configuraciones por dirección de luz, el error de giro entre las vistas localizadas bajó de 13,81° a 11,57° por la izquierda, de 28,29° a 14,69° de frente y de 35,20° a 11,32° por la derecha. El intervalo nominal de giro pasó a ±26,61°. Al cambiar solo la pose en la cadena de lectura y repetir la confirmación, los aciertos con compensación continua bajaron de 209 a 203 y los falsos subieron de dos a cinco. Este ensayo de transferencia reutiliza el banco y queda separado. No se reemplaza el primer modelo.

[Resultados de iluminación](luz.json) · [Relectura con la segunda pose](revisionLuz.json)

## Uso y reproducción

El visor HTML autónomo permite revisar las 864 variantes de la primera prueba, su falso positivo y las dos tablas. En el CSV las escenas empiezan en 1. En los JSON internos empiezan en 0. Las columnas vacías indican abstención o un método que no se probó en ese banco. Las predicciones se generan con Python 3.12, NumPy 2.5.5, SciPy 1.18.1, OpenCV 5.1.0, scikit-learn 1.10.0, joblib y FFmpeg 9.1 con libx264. Node comprueba el visor. El directorio de salida debe ser nuevo. El segundo argumento de reproducción apunta a la ronda 23 con su carpeta prueba ya generada. Los videos y modelos binarios quedan fuera de Git. Los ficheros joblib se cargan exclusivamente desde el entrenamiento local de confianza.

Desde Research/Optica24 con las dependencias activas se puede ejecutar lo siguiente.

```sh
./reproducir.sh ../../build/r24-replica ../../build/r23
python3 analizar24.py video-sintetico.mp4 lectura.json --modelos ../../build/r24
```

La línea de análisis genera JSON de investigación. El mapa y los detalles de ajuste corresponden al selector, con la compensación continua en su propio campo. Los resultados exactos y las huellas pueden variar entre versiones de códecs y bibliotecas. Los scripts no escriben en la app ni publican archivos.
