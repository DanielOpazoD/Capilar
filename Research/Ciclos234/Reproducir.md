# Reproducción de Capilar 234–238

El paquete incluye las decisiones individuales, los pesos nuevos, las pruebas y el código de esta ronda. Para verificar las tablas desde una carpeta independiente hacen falta Python 3.12 y NumPy, con las aserciones activadas.

```sh
python3 -B sello238.py
python3 -B comparar239.py
python3 -B informe239.py
python3 -B desglose239.py
python3 -B verExtra.py
python3 -B nube/auditar.py
python3 -B tejido/auditar238.py
python3 -B tejido/control238.py
```

El sello identifica el contenido del lector y sus reglas. Por sí solo no certifica la fecha. El segundo comando comprueba el resultado del examen y recalcula los intervalos de las diferencias por mano. El tercero comprueba la relectura directa y la generación del panel. Chrome con Playwright Core permite ejecutar `node comprobar.cjs` para verificar el panel a dos anchos.

## Lector y visor privado

Para procesar videos nuevos se necesita el repositorio completo. Se conservan los módulos históricos y sus configuraciones. Se requieren NumPy, SciPy, OpenCV, PyTorch, scikit-learn para el entrenamiento y FFmpeg para las comprobaciones del archivo. En la instalación local, partir de la raíz de Capilar.

```sh
cd Research/Ciclos234
. ./entorno.sh
P="$PWD/../../build/r63/verificar/.venv/bin/python"
"$P" -B pruebas238.py
"$P" -B lector238.py "$VIDEO"
"$P" -B lectorAcuerdo.py "$VIDEO"
"$P" -B privado238.py "$VIDEO" "$DESTINO_HTML"
node comprobarVisor.cjs "$DESTINO_HTML"
```

El visor funciona con una retirada localizable y suficientes cuadros posteriores. El destino debe ser nuevo. El documento enlaza el original y contiene posiciones y observaciones cromáticas. Debe permanecer privado. La comparación con el verde y el azul es exploratoria. El visor no infiere T90, ni intenta reconstruir numéricamente valores recortados.

Para video BT.709 YUV420 de ocho bits con rango de video se puede ejecutar `"$P" -B canales238.py "$VIDEO"`. Examina la matriz de color del flujo de video tras la decodificación, con transformación a RGB en coma flotante sin limitar a 255. Se compara la mediana del parche de cada punto con el límite de 254/255. El resultado puede diferir entre decodificadores, matrices y órdenes de reducción y redondeo. No diagnostica saturación del sensor.

## Experimentos con el repositorio y los bancos de desarrollo

Repetir en una copia sin salidas previas. Preservar los archivos del examen publicado. Los programas de preparación necesitan los bancos locales, la matriz de desarrollo del 222, las estimaciones por campaña del 232 y los perfiles históricos. Los medios originales se excluyen del paquete y del repositorio.

1. Consultar [la prueba híbrida](tejido/README.md), [el banco 239](banco/README.md) y [las redes 236](nube/README.md). Para recalcular el lector con los pesos entregados no se necesitan nuevos recursos de nube.
2. Preparar los comparadores congelados con `preparar239.py archivo` y `preparar239.py deriva estres 173`. Los datos de entrada se mantienen en matrices distintas de las etiquetas del evaluador. Se cotejan los registros antiguos antes de usar sus resultados.
3. Ejecutar por orden `desarrollo.py`, `aprendizaje237.py` y `calibrar238.py`. El modo `--ensayo` de los dos últimos reutiliza las redes 229 durante el desarrollo y no produce pesos finales. El piloto inicial con predicciones del bosque ajustado sobre sus propias filas se descartó. Se excluyó esa variable del ajuste temporal y se usaron predicciones por campaña de la rama anterior para desarrollar la nueva.
4. Verificar con `sello238.py`. Para una investigación distinta, fijar un nuevo protocolo antes de cerrar materiales nuevos con `--cerrar`. No reemplazar el sello original ni reajustar los umbrales de esta prueba.
5. Ejecutar `evaluar239.py archivo` y `evaluar239.py deriva estres 173`, luego `releer239.py`, `comparar239.py` y `desglose239.py --extraer`. La relectura parte del MP4 original en los cambios de admisión, los errores de al menos medio segundo del 238, los falsos positivos y una muestra sistemática. Exige las mismas admisiones que el procesamiento por lotes y diferencias de tiempo inferiores a un milisegundo.

6. Para el ensayo posterior ejecutar `bash repetirExtra.sh` con los bancos disponibles. Comprueba las huellas de cada MP4 y la separación del historial. El generador de [la prueba](Concordancia.md) se conserva byte a byte como `consenso234.py`. Su nombre original en el sello coincidía con un módulo histórico. El script restaura el nombre original en una carpeta temporal aislada para la generación. La regla se mantuvo intacta.
7. Generar el panel con `informe239.py` cuando estén disponibles ambos informes y comprobarlo con `node comprobar.cjs`. Para la comprobación portátil bastan los comandos del principio.

La auditoría de nube compara la nueva red con [la referencia 229](nube/Estres229.json), una copia del resultado anterior cuya huella exige el verificador. La referencia se incluye en el paquete para permitir la auditoría sin otras carpetas de investigación.
