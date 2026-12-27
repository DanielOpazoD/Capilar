# Cómo revisar Capilar 396–400

## Paquete autónomo

Abrir Capilar400.html desde el disco. La selección de escena solo afecta a la visualización. Para repetir la contabilidad desde Evaluacion400.csv y Curvas400.json basta con Python 3.12 y NumPy con las aserciones activas, desde una copia extraída del paquete.

```bash
python3 -B verificar396.py
python3 -B metricas400.py
python3 -B pares400.py
python3 -B auditoria400.py
python3 -B balance400.py
python3 -B panel400.py
python3 -B -m unittest pruebas397 pruebas399 pruebas400
```

Con Node, Chrome y Playwright disponibles se puede ejecutar además `node navegador400.cjs Capilar400.html` y `node navegadorCuadros400.cjs`. La variable SCREENSHOTS indica la carpeta de destino de las capturas. Las pruebas de arquitectura y la ejecución completa del lector requieren los módulos de ciclos anteriores del repositorio. El paquete no incluye películas, entornos de entrenamiento ni perfiles de los bancos históricos.

## Repositorio completo

Conservar intacta la copia de referencia. Para regenerar las entradas usar otra copia, con los requisitos de [390](../Ciclos390/Reproducir.md), las carpetas históricas de desarrollo y los pesos suministrados. Se verifica la coincidencia de los datos con sus huellas. En otra plataforma, una diferencia al codificar o decodificar debe documentarse como otra ejecución.

```bash
cd Research/Ciclos396
source ./entorno.sh
mkdir -p "$U/nube"
"$P" -Bu datos396.py historical
"$P" -Bu datos396.py
"$P" -Bu previos396.py
"$P" -Bu inferir396.py
"$P" -Bu desarrollo400.py
"$P" -B -c "from lector400 import verify; verify()"
bash simular400.sh render
"$P" -Bu pruebas400b.py --audit
"$P" -Bu pixeles400b.py
bash simular400.sh capture
bash simular400.sh profiles
"$P" -Bu evaluar400.py
"$P" -Bu pares400.py
"$P" -Bu auditoria400.py
"$P" -Bu balance400.py
"$P" -Bu cuadros400.py
"$P" -Bu panel400.py
"$P" -B -m unittest pruebas396 pruebas397 pruebas399 pruebas400b prueba_pares400b pruebas400
```

[Entrenamiento](nube/README.md) documenta el cálculo de los pesos. La ejecución descrita arriba usa los pesos ya entrenados y no consume recursos de la nube. Sello400.json protege el lector, la política, las métricas, los insumos centrales y el sello previo. El modo de creación exclusiva `--sellar` se utilizó antes de abrir el banco. Los cambios deliberados de modelo necesitan otro ensayo. Para comprobar un archivo de investigación local, definir MOV con la ruta del archivo y ejecutar `"$P" -Bu lector400.py --video "$MOV"`. La rutina de video corto puede diagnosticar seguimiento sin emitir una cifra.

## Diccionario mínimo

- T es el T90 del simulador. Una celda vacía identifica un control. start y origin representan la retirada programada y la detectada. valid en el CSV indica que existe perfil óptico. Las estimaciones auxiliares que se calculan sobre perfiles inválidos se ignoran.
- base, principal, revisada, anterior, previa, ultima, referencia y final identifican 334R, 364, 370R, 376, 382, 388, 394 y 400. El sufijo _side distingue menos de 8 s (−1), desde 8 s (1), categoría incierta (0) y abstención (vacío). _t es el tiempo puntual y _at el instante absoluto de confirmación. En el grupo prolongado el objetivo es clasificar.
- En Resultados400.json, valid cuenta cifras confirmadas después del cruce. joint exige también categoría correcta y error absoluto estrictamente menor de 0,5 s. useful suma las clasificaciones prolongadas correctas. fp incluye respuestas en controles y confirmaciones prematuras. under y over identifican confusiones de lado. Los campos new comparan con 334R. changes y gate usan comparaciones por archivo contra cada lector.
- Los 10.000 remuestreos conservan manos completas dentro de cada serie y lado del corte de 8 s. Los intervalos son percentiles del cambio de 376 a 400. Se excluye de cada media el remuestreo sin denominador y se cuenta cuántos contribuyen.
- En Curvas400.json los déficits target, prior y multi corresponden al simulador, a 394 y a 400. El primero se alinea con la retirada programada y los otros con la detectada. trace estima el cruce retrospectivo por ventana. fit, stalled y density provienen del ajuste de 394. P0, Ps, Pshort y Plong son las probabilidades de ausencia, detención y cruce en cada uno de los dos tramos. clock es el reloj interno de 400 condicionado a un cruce antes de 8 s. No sustituye a final_t.
