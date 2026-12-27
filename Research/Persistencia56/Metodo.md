# Cómo usar y reproducir Capilar 56

## Uso local en macOS

En la carpeta de resultados, abre **Explorar.html** en un navegador con soporte de MP4. No necesita conexión ni servidor. Elige una mano y cambia la iluminación o el estado del tejido. El cursor desplaza las grabaciones desde la retirada programada. La malla muestra los 25 parches de la estimación de contacto. El gráfico usa retrospectivamente un prefijo de hasta 9,8 s y la tabla mantiene siempre la decisión final del lector.

Para medir un archivo autorizado, usa **Medir-56.command** o pasa una ruta como argumento. Elige un video de hasta 40 s con pulpejo descubierto antes de la presión y retirada visible. Se observan hasta diez segundos posteriores. Una abstención no demuestra un T90 superior a diez segundos.

Al trasladar el proyecto, extrae el ZIP completo. Se probó en Apple Silicon con Python 3.12. Instala FFmpeg con ffprobe y prepara el entorno desde la raíz extraída.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r outputs/Capilar-56/requisitos.txt
shasum -a 256 --status -c archivos.sha256
zsh outputs/Capilar-56/Medir-56.command outputs/Capilar-56/Ejemplo-simulado.mp4
```

El ejemplo recuperado de una abstención tiene T90 programado de 3,411 s. Se obtuvo 3,263 s. La retirada estimada fue a los 4,90 s del archivo y la emisión, 9,80 s después de esa retirada. El lector vuelve a analizar recortes físicos antes de comunicar un tiempo. En un archivo incompatible o con cronología no reproducible puede abstenerse.

## Método del lector

Se heredan la identificación del pulpejo, el movimiento del operador y los relojes de 55. Dentro de cada prefijo se usan 46 instantes desde 0,60 s hasta 0,14 s antes del corte. Se toma la mediana de tres cuadros elegibles cercanos. Hay 25 parches principales, 25 en la malla alternativa y 36 en dos grupos sobre la falange. Un dedo mal identificado puede contaminar las mediciones de ambas redes.

La red de persistencia conserva los 54 canales anteriores y añade 39 medidas de duración y reversibilidad y diez de proyección. Se analiza el exceso de rojo respecto a la propia historia de cada parche, el cambio compartido y la retención a 0,46, 1,32 y 2,25 s. Se pondera más el cambio conservado con luz comparable. Se estima una dirección de luz a partir de los excesos positivos de RGB con contracción hacia una fuente neutra, tras una linealización aproximada con exponente 2,2. Se proyecta el color en el plano perpendicular y se calcula una tendencia decreciente con regresión isotónica. El espectro real de la fuente, la respuesta de la cámara y la cantidad de sangre no son observables directos.

Dos inicializaciones por brazo estiman una distribución temporal y salidas auxiliares para cruce, reanudación, iluminación y fracción pendiente. Las puntuaciones internas no son probabilidades calibradas de que una persona haya recuperado el color. Las redes se entrenaron con 50.100 prefijos de 4.415 manos históricas. Se añadieron 2.199 asociaciones de tomas con y sin brillo, coincidentes por mano, duración, familia y modo automático. Los objetivos auxiliares de curva y luz se aplican donde existe una etiqueta. Las etiquetas del simulador quedan fuera de la inferencia.

En 896 manos de la ronda 55 se extrajeron 4.798 observaciones históricas y se calibró el sesgo sobre 2.931 observaciones con cruce ya ocurrido en 650 manos. Los cinco pliegues conservaron cada mano intacta. El color previo y los votos de admisión se excluyen de la corrección del reloj. La auditoría confirmó esa independencia en las 3.418 observaciones disponibles, condicionada a la misma visita y decisión previa.

La [regla cerrada](Decision.md) fija tanto el ajuste como la comprobación de parches alternos. El desacuerdo máximo entre las dos mitades es de 0,25 s. En los 14 permisos nuevos, 13 usaron un mapa refinado y uno recurrió a la malla primaria por centro inestable. El ajuste no añade oportunidades para emitir una cifra prematura en los videos ya aceptados. Los controles de seguridad originales siguen pudiendo equivocarse.

## Reproducción del experimento

El paquete contiene el código y los pesos de inferencia. Los archivos grandes de entrenamiento y evaluación histórica se mantienen en el entorno de investigación local. Se necesitan para repetir el entrenamiento desde cero. Los datos de 56 se generan desde sus semillas. No se abrieron la reserva 2.1.5, 48C ni grabaciones personales.

Desde la raíz del repositorio, con la estructura histórica ya preparada, las siguientes órdenes reproducen la secuencia. Las etapas de entrenamiento y las firmas nuevas requieren un directorio de trabajo independiente si se desea conservar la versión sellada. El lector local usa los pesos entregados.

```sh
cd Research/Persistencia56
source ./entorno.sh
"$PYTHON" banco56.py
"$PYTHON" previa56.py
"$PYTHON" objetivos56.py
"$PYTHON" persistencia56.py
"$PYTHON" reflejo56.py
for red in memoria testigo
do
  "$PYTHON" aprender56.py "$red" 0
  "$PYTHON" aprender56.py "$red" 1
done
"$PYTHON" aprender56.py pack 2
"$PYTHON" muestras56.py
"$PYTHON" memoria56.py
"$PYTHON" calibrar56.py
"$PYTHON" respaldo56.py
"$PYTHON" examen56.py piloto ensayo
"$PYTHON" verificar56.py piloto ensayo
"$PYTHON" examen56.py
"$PYTHON" verificar56.py
"$PYTHON" resumen56.py final
"$PYTHON" optica56.py
"$PYTHON" auditoria56.py
"$PYTHON" controles56.py
"$PYTHON" panel56.py
"$PYTHON" pruebas56.py -v
```

La evaluación congelada exige las firmas de código y pesos. No mezclar cachés de versiones distintas. Los resultados pueden variar con bibliotecas, códecs y plataforma. Se probó el visor con Chrome y playwright-core mediante panel56.cjs. El empaquetador entregar56.py usa el ZIP verificado de 55. En los CSV de la evaluación, la hora de emisión se refiere a la retirada del simulador. Los relojes internos sin autorización de Optica.csv solo sirven para estudiar la representación.
