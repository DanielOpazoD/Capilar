# Capilar Observador

Aplicación independiente para un piloto individual en macOS. Compara el conteo mental y el cronómetro manual visible con Capilar 2.1.8 sobre vídeos del simulador. El [protocolo](Protocolo.md) define el orden, las referencias y el análisis antes de generar el banco. Conviene leer los detalles técnicos después de participar para evitar pistas.

## Participación

1. Abre la aplicación. Practica con los dos primeros vídeos y después intenta un bloque de diez. Cada vídeo empieza cuando eliges **Ver vídeo**. Trabaja sin relojes externos, distracciones ni cambios de velocidad.
2. Sigue el pulpejo presionado desde antes del contacto. Empieza al primer movimiento de retirada del dedo que presiona. Estima cuándo se ha recuperado el 90 % del cambio hacia el color inicial.
3. En **Conteo mental** cuenta para ti. Pulsa espacio al terminar y escribe los segundos que tú estimaste. La app no toma esa pulsación como tu estimación.
4. En **Cronómetro visible** pulsa espacio al empezar la retirada y otra vez al estimar la recuperación. Confirma la lectura. Usa siempre el mismo mecanismo de pulsación.
5. Puedes elegir **Sin cambio de color**, **No evaluable** o señalar una pulsación fallida. No introduzcas cero para una escena que no puedes medir. Las respuestas confirmadas son definitivas.
6. Haz pausas cuando las necesites. Hay dos sesiones de diez bloques que alternan los métodos. Cada una tiene 110 presentaciones puntuables, incluidas las de repetibilidad. Se recomiendan unas 48 horas entre sesiones. Puedes cerrar la app y continuar con el mismo paquete.

El informe se abre al completar las dos sesiones. Describe a un observador en estas simulaciones. No demuestra superioridad sobre otras personas ni rendimiento en pacientes.

## Privacidad y reproducibilidad

El ejecutable es local. No solicita nombre, cámara ni micrófono. No envía respuestas. El avance y, al final, Informe.txt y Lecturas.csv quedan en el directorio privado de la cuenta de macOS bajo `~/Library/Application Support/Capilar Observador/<banco>/`. Se registran fecha, método, posición, pulsaciones, reintentos y respuestas. Eliminar el directorio correspondiente elimina ese avance. No usar dos instancias a la vez.

Los vídeos, la semilla y las claves se generan en `build/observador`, fuera de Git. El paquete contiene todo lo necesario para abrir el informe sin internet. El sellado protege contra una consulta accidental desde la interfaz. Quien tenga acceso a los archivos y al código podría extraer la clave. No inspecciones esos archivos antes de acabar y no compartas el paquete del piloto ni el directorio de resultados.

## Compilar y probar

Se necesitan macOS 14 o posterior, Swift, Git con el historial de la revisión congelada, FFmpeg y ffprobe, Python con NumPy y OpenCV. Ejecutar desde la raíz del repositorio.

```sh
PYTHON=python3 bash Research/Observador/compilar.sh
bash Research/Observador/probar.sh
open build/observador/Capilar-Observador.app
```

La primera compilación extrae el motor de la revisión fijada y crea el banco una sola vez. Si existe, vuelve a verificarlo. Para conservar una app y compilar otra copia del mismo banco, especifica otra ruta de destino a compilar.sh. La firma local no está notarizada. Las pruebas de integración usan un directorio temporal, una clave de prueba y lecturas ficticias. No modifican los registros de la cuenta. Para otro banco independiente se debe usar una copia limpia del repositorio.
