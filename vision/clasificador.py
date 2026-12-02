import joblib
import numpy as np

from config import RUTA_MODELO_LSE, ALFA_SUAVIZADO
from vision.caracteristicas import extraer_caracteristicas

# Carga el modelo de clasificación del alfabeto dactilológico.
def cargar_clasificador():
    datos = joblib.load(RUTA_MODELO_LSE)

    if datos["candidate"] != "mlp_91":
        raise ValueError("Modelo de clasificacion incorrecto")

    if datos["dimensions"] != 91:
        raise ValueError("Numero de caracteristicas incompatible")

    if datos["feature_version"] != "oscar-compatible-v1":
        raise ValueError("Version de caracteristicas incompatible")

    return datos["model"]

# Obtiene las puntuaciones de las letras a partir de los puntos de la mano.
def obtener_puntuaciones(modelo, puntos):
    caracteristicas = extraer_caracteristicas(puntos)

    if caracteristicas is None:
        return None

    puntuaciones = modelo.predict_proba([caracteristicas])[0]

    return puntuaciones

# Suaviza las puntuaciones mediante una media móvil exponencial.
def suavizar_puntuaciones(puntuaciones, puntuaciones_anteriores):
    if puntuaciones_anteriores is None:
        return puntuaciones

    return (
        ALFA_SUAVIZADO * puntuaciones +
        (1 - ALFA_SUAVIZADO) * puntuaciones_anteriores
    )

# Obtiene la letra con mayor puntuación.
def obtener_prediccion(modelo, puntuaciones):
    indice = np.argmax(puntuaciones)

    letra = str(modelo.classes_[indice])
    confianza = float(puntuaciones[indice])

    return letra, confianza
    