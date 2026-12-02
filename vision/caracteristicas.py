import numpy as np

# Extrae las características de la mano para el clasificador de LSE.
def extraer_caracteristicas(puntos):
    coordenadas = np.array([(punto.x, punto.y) for punto in puntos])

    # Centramos las coordenadas respecto a la muñeca.
    muneca = coordenadas[0]
    coordenadas_centradas = coordenadas - muneca

    # Calculamos la distancia entre la muñeca y el nudillo central.
    escala = np.linalg.norm(coordenadas_centradas[9])

    if escala == 0:
        return None

    # Normalizamos el tamaño de la mano.
    coordenadas_normalizadas = coordenadas_centradas / escala

    # Convertimos la matriz en un vector de 42 características.
    return coordenadas_normalizadas.flatten()