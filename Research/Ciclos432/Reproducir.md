# Reproducción de Capilar 432–436

## Paquete independiente

Abrir Capilar436.html sin conexión. Para verificar los pesos y recalcular los informes a partir de las predicciones se necesita Python 3.12 con NumPy. Usar una copia del paquete con aserciones activas.

```bash
python3 -B verificar432.py
python3 -B metricas436.py
python3 -B auditoria436.py
python3 -B panel436.py
python3 -B -m unittest pruebasPolitica436 pruebas436
```

El navegador se puede comprobar con Node, Playwright y Chrome mediante `node navegador436.cjs Capilar436.html`. El CSV tiene una fila por archivo y los sufijos de cada lector son `_side` (−1 antes de 8, 1 desde 8), `_at` (tiempo de decisión dentro del archivo) y `_t` (tiempo estimado desde la retirada). Los tres campos vacíos indican abstención. La columna T es la referencia simulada. Se usa únicamente al evaluar. La serie examen y la réplica tienen 24 manos cada una. Conservar unidas las veinte filas de cada mano al calcular incertidumbre. Los diagnósticos por pares incluyen a ambos miembros sin dar acceso a la pareja durante la lectura.

## Repositorio de investigación

El análisis individual y la reconstrucción completa requieren el repositorio histórico, los códecs y los preparativos de [426–430](../Ciclos426/Reproducir.md). El ZIP omite los videos y las matrices de trabajo. Las redes ya están entrenadas. Estos comandos no habilitan recursos de nube.

```bash
cd Research/Ciclos432
source ./entorno.sh
mkdir -p "$Z6/nube"
"$P" -B -c "from lector436 import verify; verify()"
"$P" -B lector436.py --video /ruta/video.mp4
```

Para regenerar el ensayo en una copia limpia, comprobar primero que los perfiles históricos y videos de los seis bancos están presentes. Las huellas del sello se comprobarán antes de leer la evaluación. Si una versión de plataforma o códec las modifica, investigar la diferencia y registrar un experimento aparte.

```bash
"$P" -Bu historico432.py
"$P" -Bu datos432.py
"$P" -Bu inferir432.py
uv run --with av==19.1.0 --with numpy python -Bu etiquetas434.py
"$P" -Bu entrenar433.py
"$P" -Bu contrastes433.py
"$P" -Bu reloj435.py
"$P" -Bu desarrollo436.py
bash simular436.sh render
"$P" -Bu pruebas436b.py --audit
uv run --with av==19.1.0 --with numpy python -Bu pruebas436b.py --full-yuv
uv run --with av==19.1.0 --with numpy python -Bu pixeles436b.py
bash simular436.sh capture
bash simular436.sh profiles
"$P" -Bu pruebas436b.py --profiles
"$P" -B -c "from lector436 import verify; verify()"
"$P" -Bu evaluar436.py
"$P" -B auditoria436.py
"$P" -B testigo436.py
"$P" -B panel436.py
"$P" -B -m unittest pruebas432 pruebasEspacio433 pruebasReloj435 pruebasPolitica436 pruebas436b pruebas436
```

## Comprobación independiente y diagnóstico

La comparación entre estudios y la revisión de los fallos se regeneran desde el paquete sin PyTorch. Para el ensayo secundario, el programa confirma la huella de los archivos y reproduce la decisión desde los argumentos conservados en cada fila. El comando sin opciones no lanza la lectura de los videos.

```bash
python3 -B limites436.py
python3 -B confirmar436r.py
python3 -B comparar436.py
python3 -B -m unittest pruebas436r
node navegadorComparacion.cjs Comparar.html
```

Para reconstruir desde los videos sintéticos en el repositorio completo, después de preparar el ensayo inicial, se usan estos comandos. Mantener el generador, los archivos de sello y los pesos originales. No volver a sellar después de ver un resultado.

```bash
"$P" -Bu ajustar436r.py
bash simular436r.sh render
bash simular436r.sh capture
bash simular436r.sh profiles
"$P" -B verificarBanco436r.py --profiles
"$P" -Bu confirmar436r.py --evaluar
"$P" -B limites436.py
"$P" -B comparar436.py
"$P" -B -m unittest pruebas436r
```

En la primera tabla, el lector 430 usa el prefijo prev430 y 436 usa final. En la segunda tabla, 430 mantiene prev430, 436 usa primario y 436R usa final. El segundo ensayo reproduce las decisiones desde los argumentos guardados. El contraste adicional entre lectura de píxeles individuales y por lotes corresponde al primero.
