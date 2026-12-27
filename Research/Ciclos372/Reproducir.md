# Reproducir 372–376

## En la carpeta del ZIP

El laboratorio Capilar376.html funciona al abrirlo sin red. El ZIP contiene el nuevo código, las matrices de pesos, las curvas de evaluación y los informes por intento. Las grabaciones, los entornos y los modelos anteriores permanecen fuera del ZIP.

Con Python 3.12 y NumPy, desde una copia de la carpeta descomprimida, se pueden comprobar los sellos locales, volver a puntuar los intentos y regenerar la página. Las pruebas portátiles revisan las constancias guardadas de relectura. La inferencia desde píxeles requiere el repositorio completo.

```bash
python3 -B verificar374.py
python3 -B pruebas376.py
python3 -B metricas376.py
python3 -B contraste376.py
python3 -B panel376.py
```

La comprobación de navegador requiere Chrome y Playwright para Node. Ejecutar `node navegador376.cjs`. Capturas a 390 y 1.200 píxeles de ancho en el directorio temporal o en SCREENSHOTS.

## Desde el repositorio completo

Partir de los entornos y perfiles de Ciclos366 y dependencias previas. La referencia 334R requiere los modelos de investigación anteriores. Usar una copia de trabajo con build/ciclos372 nuevo. La reproducción original se hizo en un Mac con Apple M5 Max y PyTorch. La codificación, decodificación y aritmética pueden variar entre plataformas. El programa se ejecuta sin la opción de desactivar aserciones.

```bash
cd Research/Ciclos372
set -e
source ./entorno.sh
mkdir -p "$W/nube"
"$P" -B -c 'from lector376 import verify; verify()'
"$P" -Bu prueba_luz373.py
"$P" -Bu prueba_red374.py
"$P" -Bu abiertos374.py
"$P" -Bu comparar375.py
bash simular372.sh render
bash simular372.sh capture
bash simular372.sh profiles
"$P" -Bu evaluar376.py
"$P" -Bu explorar376.py
"$P" -Bu pruebas376.py
"$P" -Bu contraste376.py
"$P" -Bu panel376.py
```

La comparación de desarrollo se puede repetir para cada una de las tres ramas con el siguiente programa, en el mismo entorno tras generar abiertos.json.

```python
from comparar375 import rows, compare_dev
from politica375 import decide
rr = rows()
for arm in ("central", "multi", "mix"):
    print(arm)
    compare_dev(rr, lambda *args: decide(*args, arm)[0])
```

Para reentrenar de forma separada consultar [el protocolo de GPU](nube/README.md). El análisis local de una grabación autorizada se ejecuta con `"$P" -Bu lector376.py --video "$MOV"`. La ruta se define mediante la variable MOV. La [prueba de transferencia](Transferencia.md) documenta el diagnóstico de adquisición.

## Datos y límites

- `Evaluacion376.csv` tiene una fila por intento. key identifica el intento, sha la huella de los bytes y seed la mano simulada. Las duraciones T, la clase y las luces programadas solo intervienen en la evaluación. T vacío representa un control. Se mantiene cada intento aunque otro comparta sus bytes. Muchos comparten anatomía, iluminación o trayectoria. No equivalen a sujetos independientes.
- `start` es el inicio programado de la retirada y `origin` el detectado. `valid` de la fila indica disponibilidad del perfil. Las variables de red de filas sin perfil válido se ignoran. `joint` de la fila indica la fracción de correcciones de luz con cruce simultáneamente plausible en ambas redes anteriores. No es una probabilidad calibrada.
- Los campos con sufijo `_side` indican −1 para menos de 8 s, 0 para lado incierto, 1 para al menos 8 s y vacío para abstención. `_t` es el tiempo interno y `_at` la hora de comprobación absoluta usada por la auditoría. La categoría prolongada puede carecer de cifra. base, principal, candidato, revisada y final designan 334R, 364, 370, 370R y 376. apertura, multi y mix designan A, M y M+C.
- En `Resultados376.json`, valid contabiliza cifras después de un cruce real, joint cuenta aciertos puntuales y useful acepta como útil un prolongado bien clasificado aunque carezca de cifra. La referencia de new_fp es 334R. Para contrastar cualquier otra base, consultar safety. Los resultados por grupo incluyen los casos sin lectura en los denominadores. Los resúmenes de error se limitan a los casos medidos.
- `Alertas376.csv` conserva falsas alarmas en controles, anticipaciones, subestimaciones de la categoría larga y sobreestimaciones de la corta. `Paridad376.json` informa el máximo desfase por intento verificado frente a inferencia individual. `Curvas376.json` guarda el déficit de color cada 0,25 s desde 0,50 hasta 9,75 s. Una curva visual y la decisión conjunta pueden diferir.
- Los intervalos son percentiles 2,5 y 97,5 de 10.000 diferencias al remuestrear manos completas en estratos de serie y duración. Se mantienen las condiciones de luz y casos de una misma mano juntos. La correlación interna y las pocas manos aconsejan cautela. Las tasas observadas no predicen el desempeño en pacientes.
