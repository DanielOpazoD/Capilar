# Reproducción de Capilar 426–430

## Paquete independiente

Abrir Capilar430.html en el navegador sin conexión. Para recalcular las métricas y el laboratorio desde la tabla de predicciones se necesita Python 3.12 con NumPy. Ejecutar en una copia del paquete, manteniendo activas las aserciones.

```bash
python3 -B verificar426.py
python3 -B metricas430.py
python3 -B auditoria430.py
python3 -B factorial430.py
python3 -B pares430.py
python3 -B omisiones430.py
python3 -B panel430.py
python3 -B -m unittest pruebasPolitica430 pruebasEspecialista429 pruebas430 pruebasFactorial430
```

La verificación del navegador requiere Node, Playwright y Chrome. La variable SCREENSHOTS puede indicar un directorio existente.

```bash
node navegador430.cjs Capilar430.html
```

En Evaluacion430.csv, una fila corresponde a una película. T contiene el tiempo del simulador desde la retirada y queda vacío en controles. Las columnas con terminaciones _side, _t y _at son lado, cifra e instante de confirmación desde el inicio de la grabación. El lado −1 expresa menos de ocho segundos. El lado 1 expresa prolongado. El 0 aparece en lectores históricos con lado incierto. Una celda vacía en _side corresponde a una abstención. valid en la tabla significa disponibilidad de perfil, mientras que en el JSON de resultados cuenta cifras después del cruce. joint exige además lado correcto y error absoluto menor de 0,5 s. useful agrega las confirmaciones de prolongado correctas. fp incluye los controles respondidos y las confirmaciones prematuras.

Los nombres base, principal, revisada, anterior, previa, v388, ultima, referencia, prev406, prev412, prev418, prev424 y final corresponden a 334R, 364, 370R, 376, 382, 388, 394, 400, 406, 412, 418, 424 y 430. Los errores por grabación se pueden consultar en Alertas430.csv. Las diferencias por referencia aparecen en changes. Los errores de las cifras comunes se identifican con errors, primero la referencia y luego 430.

fijo426 es un reloj experimental condicionado a la existencia de cruce. cross429 es una puntuación de recuperación, shared423 es la del observador espacial anterior y loss417 estima el riesgo de perder la señal en los píxeles. Son salidas internas. Los campos gap8 y gapEnd estiman puntos porcentuales de déficit respecto al 10 % de color aún por recuperar. El signo negativo favorece un cruce.

Factorial430.json compara las cuatro combinaciones de pérdidas. Se promedian primero las variantes de cada mano. Se contrasta la media de los brazos con la intervención frente a los dos sin ella, con intervalos descriptivos de 10.000 remuestreos estratificados por serie y banda. El umbral 0,5 de ambosPositivos y separados es una prueba de puntuaciones de red. Las falsas alarmas finales se cuentan con la decisión completa. El error Brier menor indica mejor correspondencia entre puntuaciones y etiquetas en el simulador. No se deriva de estas cifras una probabilidad clínica.

## Repositorio de investigación

Para analizar videos individuales se necesita el árbol histórico del repositorio y los preparativos de [420–424](../Ciclos420/Reproducir.md). El ZIP no incluye los MP4 ni las matrices de desarrollo. Los pesos ya se incluyen. Repetir la auditoría no crea recursos en la nube.

```bash
cd Research/Ciclos426
source ./entorno.sh
mkdir -p "$ZZ/nube"
"$P" -B -c "from lector430 import verify; verify()"
"$P" -B lector430.py --video /ruta/video.mp4
```

Para reconstruir el ensayo con la misma versión de los códecs y dependencias, usar una copia limpia. El código verifica huellas antes de abrir el banco. Si difieren por plataforma o versión hay que investigar la causa y registrar un experimento nuevo.

```bash
"$P" -B datos426.py
"$P" -B historico426.py
"$P" -B ancla426.py
"$P" -B fuera426.py
"$P" -B entrenar429.py
"$P" -B desarrollo430.py prep
"$P" -B reloj429.py
"$P" -B desarrollo430.py fit combine eval
bash velocidad430.sh render
bash velocidad430.sh extract
bash simular430.sh render
"$P" -Bu pruebas430b.py --audit
"$P" -Bu pruebas430b.py --speed
uv run --with av==19.1.0 --with numpy python -Bu pruebas430b.py --full-yuv
uv run --with av==19.1.0 --with numpy python -Bu pixeles430b.py
bash simular430.sh capture
bash simular430.sh profiles
"$P" -B -c "from lector430 import verify; verify()"
"$P" -Bu diagnostico430.py
"$P" -Bu evaluar430.py
"$P" -B auditoria430.py
"$P" -B factorial430.py
"$P" -B panel430.py
"$P" -B -m unittest pruebas427 pruebasVelocidad430 pruebasAncla426 pruebasPolitica430 pruebasEspecialista429 pruebas430b pruebas430 pruebasFactorial430
```
