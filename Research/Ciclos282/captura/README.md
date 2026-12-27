# Capilar 286 · Calibrar en una toma y verificar en otra

[Explorar los 13 ensayos en el visor local](Laboratorio286.html) · [Protocolo fijado antes de la evaluación](Protocolo.md)

El laboratorio del iPhone permite calibrar el verde directo con una escalera de luz medida por un fotodiodo externo y contrastarlo en otro ensayo. Se conservan el registro original, el reloj y la lectura normal de la aplicación.

**Alcance real.** El iPhone vinculado figuraba desconectado. Se usó un fotodiodo simulado y se generaron 14 secuencias sintéticas BGRA de 1080 × 1920, 14 s y 30 Hz. Una se destinó íntegramente a calibrar y las otras trece a verificar. VideoToolbox codificó y decodificó los 5.880 cuadros en Mac con objetivo H.264 de 12 Mb/s. Se compiló para iPhone sin firma. No hubo instalación, captura de personas ni prueba con fotodiodo físico. Estos resultados solo describen los estímulos del banco.

## Resultado principal

El sensor simulado confirmó ocho cruces de luz y cinco detenciones. Comparamos la vía directa de 280, la corrección de iluminación con seis parches fijos y la corrección completa con la respuesta tonal aprendida.

| Vía | Tiempos comparables de 8 | Error absoluto medio sobre los mismos 7 | Error < 0,5 s de 8 | Cruces espurios de 5 | Abstenciones en los 5 controles |
|---|---:|---:|---:|---:|---:|
| Directa original | 8 | 1,263 s | 2 | 5 | 0 |
| Con testigos | 8 | 0,595 s | 4 | 4 | 1 |
| Con testigos y tabla tonal | 7 | 0,153 s | 6 | 1 | 1 |

Sobre todos los tiempos disponibles en cada vía, los errores medios absolutos fueron 1,184 s, 0,599 s y 0,153 s. **La calibración perdió un tiempo comparable** al quedar indeterminado el caso tardío. En las cinco detenciones, la versión completa distinguió tres sin cruce, se abstuvo ante la obstrucción de tres testigos y produjo un cruce espurio con deriva exclusiva del centro. La interfaz suprime el desfase cuando el fotodiodo no respalda el cruce de cámara. La tasa de cruces espurios se calcula antes de aplicar esa comprobación externa.

Como análisis complementario, la vía H.264 sin calibrar produjo siete tiempos comparables, dos de ocho con error menor de 0,5 s y cuatro cruces espurios de cinco, con una abstención entre los controles. La tasa de bits es un objetivo de codificación. La tabla tonal se ajustó exclusivamente para la vía directa.

### Desfase respecto del sensor

Los valores negativos indican adelanto. Los tiempos corresponden al disparo eléctrico del banco y a la recuperación de la luz del objeto.

| Ensayo | Cruce del sensor | Original | Testigos | Completa |
|---|---:|---:|---:|---:|
| Rápido | 1,646 s | −92 ms | −92 ms | +8 ms |
| Lento | 7,346 s | −384 ms | −384 ms | +49 ms |
| Ganancia cambiante | 6,202 s | +1.508 ms | −292 ms | +42 ms |
| Un testigo alterado | 7,646 s | −1.675 ms | −511 ms | +22 ms |
| Pausa y reanudación | 8,126 s | −3.213 ms | −1.880 ms | +21 ms |
| Meseta al 91 % | 6,814 s | −1.420 ms | −453 ms | +48 ms |
| Otra respuesta tonal | 6,798 s | +551 ms | +551 ms | +884 ms |
| Tardío | 9,610 s | −630 ms | −630 ms | Incierto |
| Deriva común | Sin cruce | Espurio | Espurio | Sin cruce |
| Detención al 89 % | Sin cruce | Espurio | Espurio | Sin cruce |
| Detención al 89,5 % | Sin cruce | Espurio | Espurio | Sin cruce |
| Deriva exclusiva del centro | Sin cruce | Espurio | Espurio | Espurio |
| Tres testigos tapados | Sin cruce | Espurio | Abstención | Abstención |

Entre el 85 y el 95 % de avance del sensor, el error medio absoluto de color fue 5,078, 2,295 y 1,191 puntos porcentuales respectivamente. Se promediaron por igual los doce ensayos con señal en las tres vías. En 616 ventanas de avance suficiente, 112, 7 y 0 retuvieron menos del 75 % del avance externo. Las ventanas se superponen y este criterio solo detecta atenuación. No descarta una curva desplazada en el tiempo ni un avance exagerado.

## El límite de los testigos

Hay dos fallos distintos. En el ensayo de respuesta tonal cambiada, los valores de los extremos siguen siendo válidos aunque se altere el comportamiento entre ellos. La tabla aprendida empeoró el desfase de +551 a +884 ms. Es prudente comprobar niveles intermedios independientes al cambiar la cámara, el modo o el procesado.

En el otro fallo, una variación que afecta solo al centro deja intactos todos los testigos. La contraprueba adicional de `pruebas286.py` mantiene exactamente los cuadros de cámara y cambia la explicación física del estímulo. No cuenta como un ensayo primario adicional.

* Con una deriva local de hasta 3,2 códigos de verde, el estímulo se detiene al 89 %. La vía calibrada registra un cruce aparente a los 5,569 s.
* Una segunda trayectoria sin deriva produce matemáticamente el mismo verde de cámara. El fotodiodo alternativo cruza a los 5,558 s. La cámara sigue dando 5,569 s.

La segunda trayectoria se obtiene invirtiendo la respuesta del generador en su rama monótona. La prueba comprueba la igualdad del verde ideal con tolerancia de 10⁻⁹ códigos y mantiene sin cambios la entrada a Swift. Las tres predicciones de cámara permanecen idénticas cuando se cambia solo la lectura externa. Por eso el desacuerdo no se resuelve contando más cuadros del mismo estímulo. Para separarlo hace falta otra observación que responda de forma distinta al cambio local.

## Cómo se protegió la separación

1. El generador y el protocolo se fijaron en el commit `b3dd42df`. La calibración usa una sola toma con 20 niveles, mientras la verificación usa otras texturas, curvas, marcas de baliza, relojes y perturbaciones. El generador comparte la misma familia óptica en la mayoría de las pruebas. Es un banco determinista pequeño y deliberadamente difícil. Los ensayos no equivalen a personas independientes ni predicen la frecuencia de fallos reales.
2. La cámara directa se obtiene del búfer BGRA previo al primer H.264. Ya puede contener procesamiento de cámara. El reloj externo se alinea con pulsos ópticos de 280. Un disparo eléctrico fija el origen. Las anclas del 100 % y el 0 % se leen antes de disparar. Se miden 10 s y se exige un tramo de 200 ms al 90 % o más. Se informa el primer cuadro del tramo.
3. Se aprende la mediana de cada testigo durante los 10 s de calibración. Por cuadro, se estima la ganancia común mediante la mediana de pendientes entre testigos separados al menos 18 códigos y el desplazamiento por mediana de residuos. Se ajusta una recta final con al menos cinco de seis testigos dentro de 0,8 códigos. La ganancia admitida va de 0,90 a 1,10. El centro queda fuera del ajuste. La pérdida del soporte en cualquier cuadro del intervalo analizado impide informar una corrección.
4. En los 300 ms centrales de cada escalón se emparejan la mediana del verde corregido y el logaritmo de la mediana del fotodiodo corregido por oscuridad. Se exige una tabla estrictamente monótona con al menos ocho cambios de sentido en el estímulo. Se interpola linealmente y se rechaza la extrapolación. Se expresa la salida en código equivalente para conservar el cálculo de 280.
5. Se retira cada nivel interior de la tabla y se calcula su error de interpolación. Con 18 valores, el percentil 95 por rango superior coincide con el máximo. Este banco dio 0,09654 códigos equivalentes. Esa cota, con mínimo de 0,05, y la excursión de las anclas se emplean para el análisis de sensibilidad. Los rangos resultantes no tienen cobertura estadística garantizada.
6. La función Swift `traces` recibe cuadros de cámara, el perfil congelado y la sincronización. No recibe intensidades del fotodiodo de verificación. Dicho sensor comprueba la validez del ensayo y permite puntuar la comparación. Se rechaza reutilizar la misma secuencia de pulsos o mezclar procedencia simulada e instrumental. La app no puede certificar que un archivo provino físicamente de otro dispositivo.

## Preparar un ensayo físico

Se requiere una fuente difusa de luz controlable, un fotodiodo lineal que observe el mismo parche central, otro canal óptico para la baliza y una línea de disparo en el mismo registrador. Conserva el montaje, la cámara, los ajustes, la distancia y los seis parches fijos entre tomas. Usa niveles de verde distintos, separados al menos diez códigos y con recorrido total de al menos setenta. Los parches cubren los cuatro cuadrados blancos periféricos y los dos amarillos. El parche central es el único que reproduce la escalera y la trayectoria. Esta disposición es para objetos de banco.

Consulta `Research/Ciclos276/captura/Instrumento.md` en el repositorio para el cableado lógico, las anclas, la sincronización y el conversor de CSV a `capilar-photodiode-280`. La columna temporal es relativa, en microsegundos. Las otras tres columnas son cuentas del sensor, cuentas de baliza y disparo binario. Mide las cotas del registrador y comprueba que la fuente no satura.

1. En **Prueba de cámara → Señales 256**, activa **Baliza de referencia**. Para calibrar, usa primero las anclas de 280 y luego veinte escalones de 500 ms desde el disparo. Alterna niveles separados, incluye niveles interiores próximos al 90 % y cubre un rango de luz más amplio que todos los estímulos de verificación. Guarda por separado el par 256 y su JSON de fotodiodo.
2. Repite con otra trayectoria, manteniendo el montaje. Cambia el tren de pulsos. Para la misma cantidad de pulsos, al menos tres intervalos entre subidas deben diferir en 70 ms o más. Guarda el registro externo correspondiente a esta segunda toma.
3. En el informe de la segunda toma, elige **Comparar con referencia externa…** y selecciona su registro óptico. En **Calibración independiente · 286**, selecciona **juntos** los dos archivos de la primera toma. Se calcula un perfil temporal en memoria. La app no lo instala ni modifica los datos originales.
4. **Guardar resumen 286…** requiere confirmación y conserva métricas y tiempos relativos, sin cuadros, series completas, rutas ni identificadores directos. Guarda los archivos solo con autorización y en **En mi iPhone**. El resumen puede seguir siendo sensible.

## Comprobación portátil

Dentro de esta carpeta, con la biblioteca estándar de Python 3, ejecuta

```sh
python3 -B auditar286.py
python3 -B pruebas286.py
python3 -B visor286.py copia-del-visor.html
```

El primer programa comprueba el SHA-256 del banco compacto y reconstruye la referencia sintética a partir de las fórmulas. Vuelve a ajustar los testigos y la tabla con la escalera, calcula los cruces y compara cada campo con los resultados de Swift. El archivo incluye solo tiempos relativos, verde directo de las siete zonas, verde central decodificado y dos balizas sintéticas. El segundo programa verifica el contraejemplo. El tercero regenera el visor autocontenido, sin conexiones externas.

En el repositorio completo, macOS y Xcode permiten repetir la generación y las compilaciones mediante `bash Research/Ciclos282/captura/probar.sh`. Los artefactos nuevos se crean en `build/ciclos282/captura`. VideoToolbox puede producir resultados de compresión diferentes en otro equipo. Para comparar archivos de banco locales autorizados con el ejecutable generado, utiliza

```sh
./medir --comparar escalera256.json fotodiodo-escalera.json prueba256.json fotodiodo-prueba.json
```

Pasaron las pruebas Swift en Mac, las regresiones de 280, nueve rechazos de entradas alteradas, una abstención por extrapolación y las pruebas de campos ajenos a la exportación. La app arm64 para iOS se compiló sin firma en Release y las pruebas se compilaron en Debug con `build-for-testing`. No se ejecutaron en un iPhone. El visor se comprobó localmente en Chrome en las 13 escenas y sus dos niveles de escala.
