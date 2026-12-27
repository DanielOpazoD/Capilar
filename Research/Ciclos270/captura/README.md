# Capilar 271 · ¿Coinciden las dos imágenes porque las dos se equivocan?

Un códec puede conservar muy bien el verde de una zona mal encuadrada. Para distinguir las dos cosas se necesita una referencia ajena al vídeo. Este laboratorio separa la discrepancia introducida por la primera codificación del error que ya estaba presente y persiste. Conserva las siete medias originales, también cuando una zona alternativa parece mejor.

**Alcance.** Nueve secuencias de patrones sintéticos generadas en Mac, con codificación y decodificación H.264 por VideoToolbox. Ninguna toma de hardware con referencia independiente estuvo disponible. El iPhone vinculado figuraba desconectado. No se activó la cámara ni se instaló software en él. Las unidades son logarítmicas. Este ensayo no mide T90, rendimiento clínico, cobertura de vídeos de pacientes ni falsos positivos de recuperación.

## Resultado

Cada fila tiene 252 cuadros emparejados a 30 Hz. Los 221 cuadros interiores válidos producen 214 ventanas de cambio y 1.498 observaciones de zona por escenario. Las ventanas se solapan. La tabla muestra medias absolutas sobre **cambios** a 250 ± 25 ms. D y C son el error respecto al patrón antes y después de H.264. Códec es la diferencia entre ambas vías. El intervalo recoge la sensibilidad a la sincronización y las cotas declaradas en la referencia.

| Patrón | D | C | Códec | Compartido [mín., máx.] | Correspondencia entre zonas |
|---|---:|---:|---:|---:|---|
| Estable, 12 Mb/s | 0,00040 | 0,00649 | 0,00638 | 0,00025 [0, 0,03391] | Alineadas |
| Estable, 2 Mb/s | 0,00040 | 0,01833 | 0,01818 | 0,00028 [0, 0,03350] | Alineadas |
| Sesgo constante +8 | 0,00592 | 0,00866 | 0,00588 | 0,00435 [0, 0,03668] | Alineadas |
| Deriva común ±8 | 0,06529 | 0,06548 | 0,00620 | 0,06228 [0,03268, 0,09620] | Alineadas |
| Desplazamiento ±20 px | 0,09291 | 0,09468 | 0,00595 | 0,09082 [0,06982, 0,12457] | Alineadas |
| Intercambio 0 y 5 | 0,03566 | 0,03938 | 0,00637 | 0,03433 [0,02574, 0,06779] | Permutadas |
| Intercambio desde cuadro 124 | 0,01828 | 0,02317 | 0,00633 | 0,01756 [0,01292, 0,05114] | Cambiaron |
| Señales idénticas | 0,00034 | 0,00496 | 0,00496 | 0,00017 [0, 0,02585] | Indeterminadas |
| Señal plana | 0,00006 | 0,00159 | 0,00159 | 0,00003 [0, 0,00486] | Indeterminadas |

* Las entradas directas de 12 y 2 Mb/s son idénticas. Al bajar la tasa objetivo, la discrepancia por códec creció 2,85 veces en esta ejecución. La tasa efectiva puede diferir de la solicitada.
* Con sesgo constante, el error de **nivel** fue 0,13316 antes y 0,11397 después de codificar. La compresión compensó parte del sesgo accidentalmente. Medir solo cambios hace difícil verlo.
* Con desplazamiento, la correspondencia siguió alineada aunque cada cuadrado incluyó parte del fondo. El error de **nivel directo** bajó de 0,08217 en 39 × 39 a 0,02386 en el núcleo de 13 × 13. El borde solo dio 0,09051. Al considerar las cotas, el núcleo fue mejor en 856 de 1.547 observaciones, la zona entera en 51 y quedaron 640 sin resolver. En el patrón estable a 12 Mb/s los errores de zona entera y núcleo fueron 0,00807 y 0,00807. No hay selección automática del núcleo.
* Al ampliar las cotas a ±1 código y ±8 ms, el desplazamiento quedó indeterminado. Con ±2 códigos y ±16 ms los ocho escenarios de sensibilidad quedaron indeterminados. Las dos señales sin identidad distinguible siguieron indeterminadas incluso sin errores extras de calibración.

## Cómo se mide

El generador dibuja parches de 47 × 47 sobre fondo variable en BGRA 1080 × 1920, con ruido reproducible de −3 a +4 códigos y redondeo fraccionario. El estímulo de referencia se calcula antes de añadir ruido, deriva, movimiento o intercambio. Siete ondas con diferentes fases o frecuencias permiten distinguir zonas. Se ensayan también ondas idénticas y color constante. Estas ondas se diseñaron para diagnosticar errores de adquisición. El ensayo no simula fisiología. La referencia conoce el patrón ideal y comparte su definición matemática con el generador. Un auditor independiente lo vuelve a calcular en Python.

1. El reloj usa los pulsos ópticos primero y último y comprueba los interiores. Hay siete en este ensayo. La referencia opera a 250 Hz con origen desplazado 234 ms y factor de reloj 1,004. Se introducen perturbaciones interiores de hasta 7,7 ms antes de transformar el reloj. Se conservan las comprobaciones de continuidad, bloqueo, emparejamiento y calibración de 268.
2. Para cada muestra se usa la transformación convencional `2,2 ln(G)` de la media verde. Es una representación aproximada de color procesado. Se evalúan también cambios en `2,2 ln(centro / mediana de los cuatro vecinos)` y `2,2 ln(testigo cercano / lejano)`. En el cálculo de cambios se reinicia el historial ante una muestra inválida.
3. Para señal directa d, decodificada c y referencia x, la parte compartida es la distancia de x al intervalo entre d y c. Equivale a `(|d−x| + |c−x| − |d−c|)/2`. Restarla del error de d da la magnitud retirada y restarla del error de c da la añadida. Ambas suman la discrepancia del códec. Son identidades aritméticas. Un error común puede deberse al encuadre, la iluminación, la transformación de cámara o la propia referencia.
4. La ventana de tiempo se expande en cada dirección por el mayor de 33.334 µs y la separación máxima entre cuadros, convertido al reloj externo, más la incertidumbre temporal del instrumento. Se incluyen todos los nudos de interpolación interiores y los dos extremos, se amplía cada zona por la cota de calibración y se propagan extremos conservadores por cocientes y diferencias. Solo se usa el intervalo entre pulsos, sin extrapolar. Se informa la mejor y peor distancia compartida y si la compresión mejora o empeora el error en todo el intervalo. **No son intervalos de confianza**. Pueden ser amplios porque permiten que extremos incompatibles coincidan.
5. La identificación examina por separado 104 y 102 ventanas antes y después del centro de los pulsos. Ocho ventanas que lo cruzan solo intervienen en los otros análisis. En cada mitad se comparan las 5.040 permutaciones de las siete zonas por suma de errores cuadráticos de los cambios. Se exige un mínimo de 20 ventanas por mitad y el mismo ganador directo y decodificado con ventaja frente a cada alternativa incluso al tomar los extremos adversos de referencia. La ventaja media redondeada a siete decimales debe ser positiva. La diferencia de cuadrados es afín en la referencia, así que bastan sus extremos. Cada índice de la asignación va de zona externa a zona de cámara. Un cambio de asignación entre mitades se registra sin corregir los datos. Una mezcla, una sustitución breve o una deformación pueden pasar inadvertidas.
6. El núcleo de 169 píxeles y su borde de 1.352 se comparan sobre las mismas muestras. Se omiten ambos si en uno de los dos se recorta al menos el 5 % del verde en cualquiera de las vías al adquirir la muestra. El cuadrado entero sigue siendo la medición primaria. Los registros antiguos sin núcleo siguen siendo legibles.

## En el iPhone

En **Prueba de cámara → Señales 256** activa **Baliza de referencia**. Sigue el protocolo de `Research/Ciclos264/captura/Instrumento.md` en el repositorio. El patrón mostrado en otra pantalla solo verifica el reloj. Para comparar el color hace falta un instrumento independiente, en el mismo soporte espacial y calibrado previamente a códigos verdes comparables. Comprueba la correspondencia de las siete zonas y los pulsos antes de interpretar diferencias. Una señal de otro tejido o en unidades arbitrarias no sirve de referencia. La aplicación no certifica la calibración declarada.

La referencia `capilar-green-268` acepta un campo opcional `uncertainty`. En el banco sintético se utilizó el siguiente valor ilustrativo.

```json
{"greenCodes":[0.15,0.15,0.15,0.15,0.15,0.15,0.15],"timingUS":1000}
```

Usa siete cotas absolutas adicionales, no negativas y compatibles con valores de verde mayores que 0 y hasta 255. El tiempo adicional debe estar entre 0 y 250.000 µs. En una adquisición real se deben justificar de manera independiente. Al faltar el campo, `clockOnly` indica que el intervalo solo considera la sensibilidad temporal de la cámara.

**Guardar resumen 271…** requiere confirmación. Con el par solo se exportan conteos de calidad y métricas agregadas de los contrastes locales mediante `capilar-pair-271`. Con referencia de color se ofrece además `capilar-study-271` con errores, sensibilidad, comprobaciones espaciales y, si existe, información agregada del núcleo. Se omiten imágenes, series, fechas, identificadores, tiempos individuales y ajustes de cámara. El resumen puede seguir siendo sensible y no garantiza anonimato. No permite reconstruir las cotas originales. Conserva el protocolo de calibración por separado.

El registro completo 256 es otra exportación y contiene señales sensibles. Si tras iniciar la prueba con baliza falla la codificación o el emparejamiento, una secuencia directa válida de al menos dos cuadros se puede guardar como `capilar-direct-only-271`. Este formato no permite comparar el códec. Al cancelar se descarta la toma. Nada se guarda automáticamente. Mantén los datos en **En mi iPhone** y usa siempre material autorizado.

## Reproducción

En la carpeta de esta auditoría basta Python 3 con su biblioteca estándar.

```sh
python3 -B auditar271.py
python3 -B sensibilidad271.py
```

El primero comprueba la huella SHA-256 de `Banco271.json.gz`, los tiempos, los pulsos, la entrada común de las dos tasas y los cálculos frente a `Resultados.json` con tolerancia numérica cercana a 10⁻⁷. El segundo repite seis niveles de incertidumbre en ocho casos frente a `Sensibilidad.json`. Se archivaron solo valores numéricos sintéticos. La misma huella no prueba la procedencia del archivo.

Desde la raíz del repositorio completo en macOS con Xcode se puede regenerar el banco y comprobar ambos formatos.

```sh
bash Research/Ciclos270/captura/probar.sh
```

Los artefactos nuevos van a una subcarpeta de `build/ciclos270/captura`. Al regenerar se verifican las huellas de `Directas.json` de la primera ejecución sin núcleo, omitiendo únicamente el nuevo campo. El códec y el sistema pueden producir otros valores decodificados. El ejecutable `analizar` acepta `--par captura.json` y `--comparar captura.json referencia.json` para auditar localmente los registros completos con autorización.

Se ejecutaron en Mac los controles de 343 ternas algebraicas, 21 intercambios de zonas, discrepancia entre vías, cambios de identidad, pérdida de soporte, cancelación, rescate y rechazo de datos inválidos. Los nueve pares y sus referencias se releyeron inyectando identificadores de prueba en campos desconocidos y seis registros alterados se rechazaron. También pasaron las regresiones 268 y 256. Se compiló para iOS arm64 sin firma en Release y se compilaron los tests Debug con `build-for-testing`. No se ejecutaron en dispositivo.
