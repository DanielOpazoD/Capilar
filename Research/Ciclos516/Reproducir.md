# Reproducir Capilar 516–520

El paquete contiene pesos entrenados, imágenes de entrada reducidas a series de señales, referencias sintéticas y resultados. No incluye archivos de video, claves, datos de pacientes ni las herramientas privadas de administración de Google Cloud. El informe [Capilar520.html](Capilar520.html) funciona localmente sin conexión.

## Desde el ZIP

Entrar en `Research/Ciclos516`. Se usaron Python 3.12, NumPy, OpenCV y PyTorch sobre CPU. Mantener las aserciones de Python activas. El recálculo no contrata recursos externos.

```bash
export PYTHONPATH=../Ciclos510:../Ciclos504:../Ciclos498:../Ciclos492:../Ciclos444:../Ciclos456:../Ciclos462:../Ciclos468:../Ciclos474:../Ciclos480:../Ciclos486
python3 -B evaluar520.py --recalcular --red
python3 -B evaluar520r.py
python3 -B replica520.py
python3 -B huella520.py
python3 -B restaurar519.py
python3 -B pares520.py
python3 -B diagnostico520.py
python3 -B auditoriaFinal520.py
python3 -B -m unittest pruebasZonas516 pruebas517 pruebasComun518 pruebas519 pruebas520
python3 -B panel520.py
```

La opción `--red` comprueba las redes de la cadena desde las señales archivadas. La comparación con los MP4 originales se realizó en 38 tomas antes de empaquetar. Los sellos SHA-256 permiten detectar cambios locales. No certifican la fecha ante terceros. Las variaciones de implementación numérica entre plataformas pueden afectar la reproducibilidad.

## Desde el proyecto completo

Con los entornos históricos del laboratorio instalados, seguir [Banco520.md](Banco520.md). El banco de datos de entrenamiento reutiliza la matriz verificada de 512. El código del modelo y su entrada a Google Cloud están en [train517.py](train517.py) y [nube/entrenar517.py](nube/entrenar517.py). Para leer una película de investigación o repetir la réplica en un espacio de trabajo nuevo se dispone de estos comandos.

```bash
source entorno.sh
"$P" -B lector520.py --video ruta.mp4
"$P" -B lector520r.py --video ruta.mp4

bash lotes520.sh
"$P" -B preparar520.py base
"$P" -B preparar520.py red
"$P" -B series520.py
"$P" -B evaluar520.py --red
"$P" -B paridad520.py

bash simular520r.sh render
"$P" -B extraer520r.py
"$P" -B evaluar520r.py --extraer
```

La selección de reglas se realizó antes de abrir el examen con `series520.py --historia` y `desarrollo520.py` sobre los bancos de desarrollo originales. No volver a seleccionar reglas sobre estos exámenes. Las propuestas futuras requieren datos independientes. Los archivos de resultados son de investigación y no sirven para tomar decisiones clínicas.
