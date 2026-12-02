import cv2
import mediapipe as mp

from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# Configuramos la ruta del modelo preentrenado.
opciones_base = python.BaseOptions(
    model_asset_path="modelos/hand_landmarker.task"
)

# Configuramos el detector de manos.
opciones = vision.HandLandmarkerOptions(
    base_options=opciones_base,
    running_mode=vision.RunningMode.IMAGE,
    num_hands=1,
    min_hand_detection_confidence=0.5,
    min_hand_presence_confidence=0.5
)

# Cargamos el modelo preentrenado de detección de manos.
detector = vision.HandLandmarker.create_from_options(opciones)

# Abrimos la cámara y configuramos la captura.
camara = cv2.VideoCapture("/dev/video0", cv2.CAP_V4L2)

if not camara.isOpened():
    detector.close()
    raise RuntimeError("No se ha podido abrir la cámara")

camara.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
camara.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
camara.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
camara.set(cv2.CAP_PROP_FPS, 30)

# Capturamos varios fotogramas para permitir el autoenfoque.
for _ in range(60):
    correcto, imagen = camara.read()

# Liberamos la cámara.
camara.release()

if not correcto:
    detector.close()
    raise RuntimeError("No se ha podido capturar la imagen")

# Convertimos la imagen de BGR a RGB.
imagen_rgb = cv2.cvtColor(imagen, cv2.COLOR_BGR2RGB)

# Creamos una imagen compatible con MediaPipe.
imagen_mp = mp.Image(
    image_format=mp.ImageFormat.SRGB,
    data=imagen_rgb
)

# Detectamos las manos presentes en la imagen.
resultado = detector.detect(imagen_mp)

# Mostramos el número de manos detectadas.
print(f"Manos detectadas: {len(resultado.hand_landmarks)}")

# Mostramos las coordenadas de los puntos de la mano detectada.
if resultado.hand_landmarks:
    puntos = resultado.hand_landmarks[0]

    for indice, punto in enumerate(puntos):
        print(f"Punto {indice}: x={punto.x:.4f}, y={punto.y:.4f}, z={punto.z:.4f}")

        # Obtenemos las dimensiones de la imagen.
        alto, ancho = imagen.shape[:2]

    # Dibujamos los puntos detectados sobre la imagen.
    for punto in puntos:
        x = int(punto.x * ancho)
        y = int(punto.y * alto)

        cv2.circle(imagen, (x, y), 4, (0, 255, 0), -1)

else:
    print("No se ha detectado ninguna mano")

# Guardamos la imagen con los puntos detectados.
guardado = cv2.imwrite("prueba_mediapipe.jpg", imagen)

# Liberamos los recursos del detector.
detector.close()

if not guardado:
    raise RuntimeError("No se ha podido guardar la imagen")

print("Imagen guardada correctamente")