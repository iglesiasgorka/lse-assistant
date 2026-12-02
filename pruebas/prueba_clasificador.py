import cv2
import mediapipe as mp
import pickle
import numpy as np

from mediapipe.tasks import python
from mediapipe.tasks.python import vision

from vision.caracteristicas import extraer_caracteristicas

# Cargamos el clasificador preentrenado de SignIA.
with open("/modelo.pkl", "rb") as archivo:
    modelo = pickle.load(archivo)

# Configuramos el detector de manos.
opciones_base = python.BaseOptions(
    model_asset_path="modelos/hand_landmarker.task"
)

opciones = vision.HandLandmarkerOptions(
    base_options=opciones_base,
    running_mode=vision.RunningMode.IMAGE,
    num_hands=1,
    min_hand_detection_confidence=0.5,
    min_hand_presence_confidence=0.5
)

# Cargamos el detector de manos.
detector = vision.HandLandmarker.create_from_options(opciones)

# Cargamos la imagen capturada previamente.
imagen = cv2.imread("/entrada.jpg")

if imagen is None:
    detector.close()
    raise RuntimeError("No se ha podido cargar la imagen")

# Invertimos horizontalmente la imagen.
imagen = cv2.flip(imagen, 1)

# Convertimos la imagen al formato de MediaPipe.
imagen_rgb = cv2.cvtColor(imagen, cv2.COLOR_BGR2RGB)

imagen_mp = mp.Image(
    image_format=mp.ImageFormat.SRGB,
    data=imagen_rgb
)

# Detectamos la mano.
resultado = detector.detect(imagen_mp)

# Liberamos los recursos del detector.
detector.close()

if resultado.hand_landmarks:
    puntos = resultado.hand_landmarks[0]
    caracteristicas = extraer_caracteristicas(puntos)
else:
    caracteristicas = None
    print("No se ha detectado ninguna mano")

# Realizamos la predicción de la letra.
if caracteristicas is not None:
    probabilidades = modelo.predict_proba([caracteristicas])[0]

    indice = np.argmax(probabilidades)
    letra = modelo.classes_[indice]
    confianza = probabilidades[indice]

    print(f"Letra reconocida: {letra}")
    print(f"Confianza: {confianza:.2%}")