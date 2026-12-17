# Uso y reproducción

## Abrir en este Mac

En la carpeta de entrega, abre **Gradientes.html** para comparar densidades y **Explorar.html** para ver los videos emparejados. Los dos visores son autónomos, sin servidor ni conexión. Selecciona un ejemplo, mueve el cursor y cambia los puntos de muestreo. Las gráficas describen la trayectoria retrospectiva de un prefijo. El resultado de cada lector utiliza su propio corte.

**Medir-57.command** solicita un video autorizado de hasta 40 s. El ejemplo incluido es simulado y tiene T90 programado de 4,116 s. Capilar 56 se abstuvo y 57 recuperó 3,877 s. La retirada estimada fue a los 4,45 s del archivo y la emisión 9,80 s después.

**Perfil-57.command** lee un video por separado e informa el apoyo a la presencia de un cambio de tejido en cada malla. La clasificación incluye respuestas parciales. Una puntuación alta no confirma que se alcanzara el 90 %. Un archivo sin un mapa continuo cerca del final puede quedar sin perfil aunque el cronómetro haya encontrado una lectura anterior.

Ambos programas procesan localmente. El prototipo está diseñado para estudiar el pulpejo, con el dedo del operador y su retirada visibles. El tiempo se cuenta desde el inicio estimado del movimiento de retirada. El lector usa hasta diez segundos posteriores. Los puntos de la cámara solo ofrecen estimaciones ópticas. La selección del dedo, la iluminación, la compresión de video y los cuadros ocultos pueden invalidar la lectura. No se ha probado esta ronda en personas.

## Trasladar el paquete

Extrae el ZIP completo antes de usar los lectores. Se probaron en Apple Silicon con Python 3.12 y FFmpeg con ffprobe. Desde la raíz extraída, con FFmpeg instalado, se puede preparar un entorno con los siguientes comandos.

```sh
shasum -a 256 --status -c archivos.sha256
python3.12 -m venv .venv
.venv/bin/python -m pip install -r outputs/Capilar-57/requisitos.txt
zsh outputs/Capilar-57/Medir-57.command outputs/Capilar-57/Ejemplo-simulado.mp4
zsh outputs/Capilar-57/Perfil-57.command outputs/Capilar-57/Ejemplo-simulado.mp4
```

El ZIP incluye los pesos para inferencia, código, tablas, visores y el ejemplo. No incluye el entorno Python ni los bancos históricos de entrenamiento. Los ficheros de pesos van en la entrega local. Git conserva su SHA-256. La aplicación Swift de macOS y el proyecto de iPhone no se modificaron.

## Reproducir en el laboratorio

La evaluación requiere el entorno histórico y los bancos de 55 y 56, incluidas las cachés de registro de las manos anteriores. Ejecutar desde Research/Contrafactual57 con el entorno del proyecto. Para verificar los pesos entregados basta con la última prueba de unidad. Reentrenar en otra plataforma puede modificar las firmas y requiere una línea de trabajo separada.

```sh
source ./entorno.sh
"$PYTHON" pares57.py
"$PYTHON" espectro57.py
for i in 0 1
do
  "$PYTHON" reconstruir57.py "$i"
done
"$PYTHON" reconstruir57.py pack
"$PYTHON" senal57.py
for reloj in tejido observado
do
  for i in 0 1
  do
    "$PYTHON" tiempo57.py "$reloj" "$i"
  done
done
"$PYTHON" tiempo57.py pack
"$PYTHON" observacion57.py datos
"$PYTHON" observacion57.py predice
"$PYTHON" calibrar57.py todos
"$PYTHON" contraste57.py antes
"$PYTHON" desarrollo57.py
"$PYTHON" banco57.py
"$PYTHON" previa57.py
"$PYTHON" examen57.py piloto ensayo
"$PYTHON" verificar57.py piloto ensayo
"$PYTHON" examen57.py
"$PYTHON" resumen57.py
cp datos/Resultados.json datos/Sellado.json
"$PYTHON" verificar57.py transferencia limite desafio luz doble
"$PYTHON" orden57.py verificar final
"$PYTHON" contraste57.py final
"$PYTHON" panel57.py
"$PYTHON" banco_gradiente57.py
"$PYTHON" malla57.py entreno reserva
"$PYTHON" gradiente57.py entreno reserva
"$PYTHON" patrones57.py entrenar
"$PYTHON" patrones57.py evaluar
"$PYTHON" auditar_malla57.py
"$PYTHON" mapas57.py
"$PYTHON" pruebas57.py -v
```

La revisión de orden reaplica la política sellada a la oportunidad físicamente anterior. Los demás bancos se verifican por la ruta original ya que no presentan ese conflicto. El archivo codigo.sha256 identifica el experimento original, orden.sha256 el adaptador cronológico y gradientes.sha256 el experimento añadido. Las firmas protegen contra cambios accidentales. La separación de manos y las reglas anteriores a cada prueba se documentan en Plan.md y Gradientes.md.

En **Por-video.csv** las columnas de los relojes internos son propuestas de tiempo, incluidas las rechazadas. En **Gradientes.csv**, las tomas 1 y 2 corresponden a una recuperación completa, las 4 y 5 a un control de solo luz y las 6 y 7 a recuperación parcial. Los espacios vacíos indican falta de registro. Las pruebas de navegador requieren Chrome y playwright-core, con sus archivos panel57.cjs y mapas57.cjs. El empaquetador entregar57.py parte del ZIP verificado de la ronda 56.
