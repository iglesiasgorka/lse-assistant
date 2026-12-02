import cv2

# Abrimos la cámara mediante la interfaz V4L2.
camara = cv2.VideoCapture("/dev/video0", cv2.CAP_V4L2)

# Comprobamos que la cámara se ha abierto correctamente.
if not camara.isOpened():
    raise RuntimeError("No se ha podido abrir la cámara")

# Configuramos el formato, la resolución y la frecuencia de captura.
camara.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
camara.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
camara.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
camara.set(cv2.CAP_PROP_FPS, 30)

# Consultamos la configuración efectiva de la cámara.
ancho = int(camara.get(cv2.CAP_PROP_FRAME_WIDTH))
alto = int(camara.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = camara.get(cv2.CAP_PROP_FPS)

print(f"Resolución: {ancho}x{alto}")
print(f"FPS configurados: {fps}")

# Permitimos que la cámara ajuste el enfoque.
for _ in range(60):
    correcto, imagen = camara.read()

if not correcto:
    camara.release()
    raise RuntimeError("No se ha podido capturar la imagen")

print(f"Dimensiones de la imagen: {imagen.shape}")

# Guardamos la imagen capturada en un archivo.
guardado = cv2.imwrite("prueba_camara.jpg", imagen)

# Liberamos los recursos de la cámara.
camara.release()

if not guardado:
    raise RuntimeError("No se ha podido guardar la imagen")

print("Imagen guardada correctamente")