import numpy as np

# Extrae las características de la mano para el MLP 91.
def extraer_caracteristicas(puntos):
    coordenadas = np.array([
        (punto.x, punto.y, punto.z)
        for punto in puntos
    ])

    # Comprobamos que tenemos 21 puntos tridimensionales válidos.
    if coordenadas.shape != (21, 3) or not np.all(np.isfinite(coordenadas)):
        return None

    # Centramos las coordenadas respecto a la muñeca.
    muneca = coordenadas[0]
    coordenadas_centradas = coordenadas - muneca

    # Calculamos la escala mediante el máximo valor absoluto.
    escala = np.max(np.abs(coordenadas_centradas))

    if escala <= 1e-12:
        return None

    # Normalizamos las coordenadas tridimensionales.
    coordenadas_normalizadas = coordenadas_centradas / escala

    # Identificamos las puntas y articulaciones de los dedos.
    puntas = [4, 8, 12, 16, 20]
    articulaciones = [3, 7, 11, 15, 19]
    bases = [2, 6, 10, 14, 18]

    # Calculamos la extensión de cada dedo.
    extension = []

    for punta, base in zip(puntas, bases):
        distancia_punta = np.linalg.norm(coordenadas_normalizadas[punta])
        distancia_base = np.linalg.norm(coordenadas_normalizadas[base])

        if distancia_base == 0:
            distancia_base = 1e-6

        extension.append(distancia_punta / distancia_base)

    # Calculamos la flexión de cada dedo.
    flexion = []

    for punta, articulacion, base in zip(puntas, articulaciones, bases):
        vector_1 = coordenadas_normalizadas[punta] - coordenadas_normalizadas[articulacion]
        vector_2 = coordenadas_normalizadas[base] - coordenadas_normalizadas[articulacion]

        denominador = np.linalg.norm(vector_1) * np.linalg.norm(vector_2)

        if denominador == 0:
            denominador = 1e-6

        coseno = np.dot(vector_1, vector_2) / denominador
        angulo = np.arccos(np.clip(coseno, -1.0, 1.0))

        flexion.append(angulo / np.pi)

    # Calculamos la distancia de referencia de la mano.
    escala_mano = np.linalg.norm(coordenadas_normalizadas[12])

    if escala_mano == 0:
        escala_mano = 1e-6

    # Calculamos las distancias entre el pulgar y los demás dedos.
    distancias_pulgar = []

    for punta in puntas[1:]:
        distancia = np.linalg.norm(
            coordenadas_normalizadas[4] - coordenadas_normalizadas[punta]
        )

        distancias_pulgar.append(distancia / escala_mano)

    # Calculamos las distancias entre otras parejas de dedos.
    parejas = [(8, 12), (12, 16), (16, 20), (8, 20)]
    distancias_dedos = []

    for punto_1, punto_2 in parejas:
        distancia = np.linalg.norm(
            coordenadas_normalizadas[punto_1] -
            coordenadas_normalizadas[punto_2]
        )

        distancias_dedos.append(distancia / escala_mano)

    # Construimos dos vectores sobre el plano de la palma.
    vector_1 = coordenadas_normalizadas[5]
    vector_2 = coordenadas_normalizadas[17]

    # Calculamos el vector perpendicular a la palma.
    normal = np.cross(vector_1, vector_2)

    # Convertimos el vector normal en un vector unitario.
    norma_normal = np.linalg.norm(normal)

    if norma_normal == 0:
        norma_normal = 1e-6

    normal = normal / norma_normal

    # Calculamos el centro de referencia de la palma.
    centro_palma = np.mean(
        coordenadas_normalizadas[[0, 5, 9, 13, 17]],
        axis=0
    )

    # Calculamos las alturas relativas de las puntas de los dedos.
    alturas = []

    for punta in puntas:
        vector = coordenadas_normalizadas[punta] - centro_palma
        altura = np.dot(vector, normal)

        alturas.append(altura / escala_mano)

    # Calculamos las distancias cruzadas entre dedos.
    distancias_cruzadas = []

    for punto_1, punto_2 in [(8, 16), (12, 20)]:
        distancia = np.linalg.norm(
            coordenadas_normalizadas[punto_1] -
            coordenadas_normalizadas[punto_2]
        )

        distancias_cruzadas.append(distancia / escala_mano)

    # Construimos el vector definitivo de 91 características.
    return np.concatenate([
        coordenadas_normalizadas.flatten(),
        extension,
        flexion,
        distancias_pulgar,
        distancias_dedos,
        normal,
        alturas,
        distancias_cruzadas
    ])