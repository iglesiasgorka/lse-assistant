import numpy as np

from types import SimpleNamespace
from vision.clasificador import (
    cargar_clasificador,
    obtener_puntuaciones,
    suavizar_puntuaciones,
    obtener_prediccion
)

# Comprobamos la carga del modelo.
modelo = cargar_clasificador()

assert modelo.n_features_in_ == 91
assert len(modelo.classes_) == 22
print("Modelo cargado correctamente")

# Generamos puntos tridimensionales de prueba.
generador = np.random.default_rng(42)
coordenadas = generador.random((21, 3))

puntos = [
    SimpleNamespace(x=x, y=y, z=z)
    for x, y, z in coordenadas
]

# Comprobamos las puntuaciones del clasificador.
puntuaciones = obtener_puntuaciones(modelo, puntos)

assert puntuaciones.shape == (22,)
assert np.all(np.isfinite(puntuaciones))
assert np.all(puntuaciones >= 0)
assert np.all(puntuaciones <= 1)
assert np.isclose(np.sum(puntuaciones), 1.0)
print("Puntuaciones correctas")

# Comprobamos el suavizado.
anteriores = np.full(22, 1 / 22)

suavizadas = suavizar_puntuaciones(puntuaciones, anteriores)

assert np.allclose(
    suavizar_puntuaciones(puntuaciones, None),
    puntuaciones
)
assert np.allclose(
    suavizadas,
    0.35 * puntuaciones + 0.65 * anteriores
)
print("Suavizado correcto")

# Comprobamos la obtención de la predicción.
letra, confianza = obtener_prediccion(modelo, suavizadas)

assert letra == modelo.classes_[np.argmax(suavizadas)]
assert np.isclose(confianza, np.max(suavizadas))

print("Letra:", letra)
print("Confianza:", confianza)

# Comprobamos el tratamiento de entradas no válidas.
assert obtener_puntuaciones(modelo, []) is None
print("Entradas no validas gestionadas correctamente")

print("Todas las pruebas son correctas")