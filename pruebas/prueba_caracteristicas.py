import numpy as np
from types import SimpleNamespace
from vision.caracteristicas import extraer_caracteristicas

# Simulamos los 21 puntos anatómicos de una mano.
puntos = [
    SimpleNamespace(x=0.3 + i * 0.01, y=0.7 - i * 0.02)
    for i in range(21)
]

# Extraemos las características.
caracteristicas = extraer_caracteristicas(puntos)

print(f"Dimensiones: {caracteristicas.shape}")
print(f"Número de características: {caracteristicas.size}")
print(f"Coordenadas de la muñeca: {caracteristicas[:2]}")

# Comprobamos la distancia normalizada entre los puntos 0 y 9.
distancia = np.linalg.norm(caracteristicas[18:20])
print(f"Distancia normalizada: {distancia:.4f}")

# Simulamos un desplazamiento de la mano.
puntos_desplazados = [
    SimpleNamespace(x=punto.x + 0.1, y=punto.y + 0.2)
    for punto in puntos
]

caracteristicas_desplazadas = extraer_caracteristicas(puntos_desplazados)

print(f"Invariante al desplazamiento: {np.allclose(caracteristicas, caracteristicas_desplazadas)}")

# Simulamos un cambio de tamaño de la mano.
puntos_escalados = [
    SimpleNamespace(x=punto.x * 0.5, y=punto.y * 0.5)
    for punto in puntos
]

caracteristicas_escaladas = extraer_caracteristicas(puntos_escalados)

print(f"Invariante al tamaño: {np.allclose(caracteristicas, caracteristicas_escaladas)}")

# Simulamos una mano con todos los puntos en la misma posición.
puntos_invalidos = [
    SimpleNamespace(x=0.5, y=0.5)
    for _ in range(21)
]

caracteristicas_invalidas = extraer_caracteristicas(puntos_invalidos)

print(f"Escala cero controlada: {caracteristicas_invalidas is None}")