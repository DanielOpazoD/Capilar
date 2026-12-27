# Reproducir Fuentes 19

En Apple Silicon con Xcode, FFmpeg con x264 y x265 y Python 3.12 con OpenCV, NumPy, SciPy y scikit-learn. La prueba usó FFmpeg 9.1, NumPy 2.5.5, SciPy 1.18.1 y scikit-learn 1.10.0. No requiere datos clínicos ni credenciales. Desde la raíz del repositorio en bash o zsh y con el entorno Python activo, ejecutar lo siguiente en un directorio de trabajo nuevo.

```bash
set -euo pipefail
R=$PWD
D="$R/Research/Fuentes19"
P=$(python3 -c 'import sys;print(sys.executable)')
W=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 THREADS=5
unset CAPILAR_REFERENCE_215 PULP_DIAG CAPILAR_PAUSAS FUENTES_ALTA
bash "$D/compilar.sh" "$W"
bash iPhone/prueba-mac.sh
cd "$W"
"$P" "$D/generar.py"
"$P" "$D/lote.py"
"$P" "$D/evaluar.py" > resultado.json
"$P" "$D/verificar.py" "$W/Fuentes.app/Contents/MacOS/Fuentes"
"$P" "$D/alta.py"
"$P" "$D/lote.py" alta
"$P" "$D/evaluar_alta.py" > alta.json
printf '%s\n' "$W"
```

El modelo congelado está en Resources/SourceRisk.json. Para volver a entrenar en una copia del repositorio, ejecutar entrenar.py antes de compilar. Este paso sobrescribe el modelo de esa copia. La función de paridad de evaluar.py entrena una réplica en memoria y verifica el puntaje Swift frente al de Python. Cada lote se mide a ciegas antes de cruzarlo con su CSV. Las semillas de prueba se comprobaron también frente a las etiquetas de desarrollo locales de Cifras17. Las seis variantes a 1080p y la grabación privada son comprobaciones adicionales fuera de estos comandos.
