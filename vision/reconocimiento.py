import cv2
import mediapipe as mp

from time import monotonic
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

from config import DISPOSITIVO_CAMARA, ANCHO_CAMARA, ALTO_CAMARA, FPS_CAMARA, RUTA_MODELO_MANOS, ESPEJO_CAMARA

from vision.clasificador import cargar_clasificador, obtener_puntuaciones, suavizar_puntuaciones, obtener_prediccion

# Inicializa la cámara con los parámetros configurados.
def inicializar_camara():
    camara = cv2.VideoCapture(
        DISPOSITIVO_CAMARA,
        cv2.CAP_V4L2
    )

    if not camara.isOpened():
        camara.release()
        raise RuntimeError("No se ha podido abrir la camara")

    camara.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
    camara.set(cv2.CAP_PROP_FRAME_WIDTH, ANCHO_CAMARA)
    camara.set(cv2.CAP_PROP_FRAME_HEIGHT, ALTO_CAMARA)
    camara.set(cv2.CAP_PROP_FPS, FPS_CAMARA)

    return camara

# Inicializa el detector de manos de MediaPipe.
def inicializar_detector():
    opciones_base = python.BaseOptions(
        model_asset_path=RUTA_MODELO_MANOS
    )

    opciones = vision.HandLandmarkerOptions(
        base_options=opciones_base,
        running_mode=vision.RunningMode.VIDEO,
        num_hands=1,
        min_hand_detection_confidence=0.5,
        min_hand_presence_confidence=0.5,
        min_tracking_confidence=0.5
    )

    return vision.HandLandmarker.create_from_options(opciones)

# Detecta los puntos anatómicos de la mano en un fotograma.
def detectar_mano(detector, imagen, instante_ms):
    if ESPEJO_CAMARA:
        imagen = cv2.flip(imagen, 1)

    imagen_rgb = cv2.cvtColor(imagen, cv2.COLOR_BGR2RGB)

    imagen_mp = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=imagen_rgb
    )

    resultado = detector.detect_for_video(imagen_mp, instante_ms)

    if not resultado.hand_landmarks:
        return None

    return resultado.hand_landmarks[0]

# Reconoce una letra a partir de los puntos anatómicos de la mano.
def reconocer_letra(modelo, puntos, puntuaciones_anteriores):
    if puntos is None:
        return None, None, None

    puntuaciones = obtener_puntuaciones(modelo, puntos)

    if puntuaciones is None:
        return None, None, None

    puntuaciones_suavizadas = suavizar_puntuaciones(
        puntuaciones,
        puntuaciones_anteriores
    )

    letra, confianza = obtener_prediccion(
        modelo,
        puntuaciones_suavizadas
    )

    return letra, confianza, puntuaciones_suavizadas

# Gestiona el hilo independiente de reconocimiento visual.
def gestionar_reconocimiento_visual(
    cola_eventos,
    evento_inicio_vision,
    evento_vision,
    evento_fin
):

    camara = None
    detector = None
    
    try:
        modelo = cargar_clasificador()

        while not evento_fin.is_set():
            if not evento_inicio_vision.wait(0.1):
                continue

            evento_inicio_vision.clear()

            if evento_fin.is_set():
                break

            if not evento_vision.is_set():
                cola_eventos.put(("FIN_VISION", None))
                continue

            camara = inicializar_camara()
            detector = inicializar_detector()

            puntuaciones_anteriores = None
            letra_anterior = None
            instante_anterior = -1

            while evento_vision.is_set() and not evento_fin.is_set():
                correcto, imagen = camara.read()

                if not correcto:
                    raise RuntimeError("No se ha podido capturar el fotograma")

                # Garantizamos marcas temporales crecientes.
                instante_ms = max(
                    int(monotonic() * 1000),
                    instante_anterior + 1
                )
                instante_anterior = instante_ms

                puntos = detectar_mano(detector, imagen, instante_ms)

                letra, confianza, puntuaciones_anteriores = reconocer_letra(
                    modelo,
                    puntos,
                    puntuaciones_anteriores
                )

                if not evento_vision.is_set() or evento_fin.is_set():
                    break

                # Comunicamos únicamente los cambios de predicción.
                if letra != letra_anterior:
                    cola_eventos.put(
                        ("LETRA_RECONOCIDA", (letra, confianza))
                    )

                    letra_anterior = letra
            
            # Liberamos los recursos al desactivar el reconocimiento.
            camara.release()
            camara = None

            detector.close()
            detector = None

            cola_eventos.put(("FIN_VISION", None))

    except Exception as error:
        cola_eventos.put(("ERROR_VISION", str(error)))

    finally:
        if camara is not None:
            camara.release()

        if detector is not None:
            detector.close()