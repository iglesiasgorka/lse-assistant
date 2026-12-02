import cv2
from time import monotonic

# Abrimos la cámara mediante la interfaz V4L2.
camara = cv2.VideoCapture("/dev/video0", cv2.CAP_V4L2)

if not camara.isOpened():
    raise RuntimeError("No se ha podido abrir la cámara")

# Configuramos la cámara.
camara.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
camara.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
camara.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
camara.set(cv2.CAP_PROP_FPS, 30)

# Variables para medir los FPS reales de captura.
fotogramas = 0
instante_inicio = monotonic()

try:
    while True:
        correcto, imagen = camara.read()

        if not correcto:
            raise RuntimeError("No se ha podido capturar un fotograma")

        fotogramas += 1

        # Calculamos los FPS reales cada segundo.
        instante_actual = monotonic()
        tiempo_transcurrido = instante_actual - instante_inicio

        if tiempo_transcurrido >= 1.0:
            fps = fotogramas / tiempo_transcurrido
            print(f"FPS reales: {fps:.2f}")

            fotogramas = 0
            instante_inicio = instante_actual

except KeyboardInterrupt:
    print("Finalizando captura...")

finally:
    camara.release()