# Banco independiente para la ronda 79

La cohorte reservada se llama `replica78` porque se había definido en el generador de la ronda anterior. Se creó para esta prueba en un directorio nuevo. No se reutilizaron las 200 manos de `ciega78`. Los dos bloques de semillas de la réplica van de 3.610.001 a 3.610.100 y de 3.611.001 a 3.611.100, inclusive. Cada mano genera seis películas originales. La réplica incluye además dos variantes luminosas tempranas por mano y dieciséis variantes tardías en una de cada cinco manos. Las 2.240 filas corresponden a 1.200 originales y 1.040 variantes. La unidad de independencia sigue siendo la mano.

## Reproducción

Usar el árbol completo del repositorio y las dependencias de las rondas 77 y 78. Desde `Research/Observacion78` con zsh ejecutar en una copia con espacio de trabajo limpio y sin el directorio de la réplica. No se requieren GPU remotas. La variable P debe apuntar a Python 3.11 o posterior con las dependencias del proyecto.

```sh
set -e
export P="${P:-$PWD/../../build/r63/verificar/.venv/bin/python}"
. ./entorno.sh
test ! -e ../../build/r78/replica78
"$P" -Bu ../Temporal79/banco79.py --semillas
zsh banco.sh replica78
"$P" -Bu ../Temporal79/banco79.py --workers 6
```

La comprobación inicial compara identificadores de mano con los archivos de semillas de otros conjuntos de examen, réplica, entrenamiento y verificación presentes, además de comparar los rangos declarados en banco78.py. Usar Python sin `-O` para preservar las aserciones.

## Paralelismo opcional usado en la ejecución local

En la ejecución original, en lugar de esperar al final de `zsh banco.sh replica78`, se iniciaron dos comandos en procesos separados con el mismo entorno, tras observar las primeras películas de la cámara de examen.

```sh
"$P" -Bu ../Temporal79/banco79.py --esperar 3600 --workers 6
WORKERS=5 "$P" -Bu ../Temporal79/banco79.py examen
```

El segundo comando llama al mismo extractor de 72 sobre la cámara de examen en un directorio temporal separado. Espera cada película y verifica su huella. La carpeta completa de puntos se mueve dentro de la réplica solo si la lectura estándar todavía no comenzó. El lector normal reutiliza los puntos ya disponibles. Omitir este paso solo cambia la planificación del trabajo.

Cuando la primera cámara ya terminó de generarse y el paso anterior dejó el enlace de la cámara, también se adelantaron sus 320 controles tardíos con `"$P" -Bu ../Temporal79/banco79.py luces`. Se usa la misma función de generación, en otra carpeta temporal. Solo se publica el lote completo si la etapa ordinaria aún no comenzó. La ejecución secuencial del primer bloque no necesita ninguno de estos adelantos.

El primer comando espera hasta que se encuentre lista la referencia de 76. Entonces ejecuta entrada78.py mientras el banco original termina las fases restantes. Las entradas carecen de la etiqueta de tiempo y mantienen el inicio estimado por el lector. Para la referencia conservadora de 77 el script llama a `referencia78.test_baseline()` con una sustitución temporal de `EXAM` en memoria. No se modifican archivos de código de 78. La preparación no fija umbrales ni compara rendimiento de modelos.

## Archivos

Bajo `build/r78/` se esperan `replica78/sello.json`, `replica78.json`, `replica78.0.npy`, `replica78.1.npy` y `entrada/replica78.npz`. El registro de integridad `replica78/intermedios79.json` registra sus SHA-256. Las observaciones sin señal no tienen fila sensorial y se deben mantener como abstenciones en la evaluación de cobertura. Para materializar la referencia completa mediante `referencia78.get` o `referencia78.match`, usar el mismo contexto temporal `with patch.object(referencia78, "EXAM", "replica78")`. No sustituir los archivos de `ciega78`.
