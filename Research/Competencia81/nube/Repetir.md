# Reproducir los doce entrenamientos de Capilar 81

La verificación local emplea Python 3.10 o posterior. No accede a la nube. Desde esta carpeta, con el banco sintético reconstruido y los resultados descargados del piloto, se ejecuta así.

    python3 repetir81.py --codigo .. --banco ../../../build/r81/banco81.npz --verificar ../../../build/r81/gpu

Si se omite `--verificar` se revisan únicamente los tres archivos de entrada. El programa comprueba las huellas SHA-256, la distribución en grupos y tareas, el modelo de GPU informado y la identidad de cada red. Los resultados de entrenamientos independientes pueden variar con el entorno de cálculo.

## Réplica de pago opcional

Se necesita un proyecto de Google Cloud con facturación activa, acceso a Artifact Registry, Cloud Run Jobs y Cloud Storage, y cuota para tres L4 en us-east4 y otras tres en us-central1. La imagen privada linux/amd64 se construye usando el Dockerfile adjunto, sin otras fuentes en el contexto. Especificar el digest de la imagen en us-central1-docker.pkg.dev. Usar un bucket exclusivo, vacío, con acceso uniforme y prevención de acceso público. La identidad de ejecución debe tener lectura del bucket y creación de objetos solo en resultado/. El operador necesita permisos para usar esa identidad, administrar los trabajos y leer y escribir los objetos.

    python3 repetir81.py --codigo .. --banco ../../../build/r81/banco81.npz \
      --proyecto "$PROJECT" --cuenta "$WORKER" --imagen "$IMAGE_DIGEST" \
      --bucket "$BUCKET" --salida ./nueva-corrida --ejecutar

Indicar el nombre del bucket sin el prefijo gs://. Cada tarea recibe una L4, cuatro vCPU y 16 GiB de memoria. Entrena dos redes en serie, con un máximo de 900 segundos por tarea y cero reintentos automáticos. Las tareas de cada grupo pueden empezar en momentos distintos. El pico de concurrencia se mide con los tiempos de inicio y fin de los entrenamientos de cada tarea.

El programa de réplica intenta retirar los trabajos tras la ejecución. Quien prepara los recursos debe retirar también la imagen, las identidades, el bucket y sus objetos, y revisar el estado de los trabajos si la ejecución se interrumpe. Consultar [tarifas de Cloud Run](https://cloud.google.com/run/pricing) y [Cloud Build](https://cloud.google.com/build/pricing). Las estimaciones del piloto solo cubren cómputo y compilación. No incluyen transferencia, almacenamiento, impuestos, descuentos ni confirmación de los créditos.
