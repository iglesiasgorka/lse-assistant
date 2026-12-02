import numpy as np

from types import SimpleNamespace
from vision.caracteristicas import extraer_caracteristicas

generador = np.random.default_rng(42)
coordenadas = generador.random((21, 3))

puntos = [
    SimpleNamespace(x=x, y=y, z=z)
    for x, y, z in coordenadas
]

caracteristicas = extraer_caracteristicas(puntos)

# Comprobamos las dimensiones y la validez de los valores.
assert caracteristicas.shape == (91,)
assert np.all(np.isfinite(caracteristicas))
print("Dimensiones y valores correctos")

# Comprobamos que la muñeca está situada en el origen.
assert np.allclose(caracteristicas[:3], 0)
print("Centrado correcto")

# Comprobamos la invariancia respecto a la traslación.
puntos_trasladados = [
    SimpleNamespace(x=p.x + 0.1, y=p.y + 0.2, z=p.z + 0.3)
    for p in puntos
]

assert np.allclose(
    caracteristicas,
    extraer_caracteristicas(puntos_trasladados)
)
print("Invariancia respecto a la traslacion correcta")

# Comprobamos la invariancia respecto a la escala.
puntos_escalados = [
    SimpleNamespace(x=p.x * 0.5, y=p.y * 0.5, z=p.z * 0.5)
    for p in puntos
]

assert np.allclose(
    caracteristicas,
    extraer_caracteristicas(puntos_escalados)
)
print("Invariancia respecto a la escala correcta")

# Comprobamos el tratamiento de entradas no válidas.
assert extraer_caracteristicas([]) is None
assert extraer_caracteristicas(puntos[:20]) is None
assert extraer_caracteristicas([puntos[0]] * 21) is None
print("Entradas no validas gestionadas correctamente")

print("Todas las pruebas son correctas")