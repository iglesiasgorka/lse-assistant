from time import monotonic

from vision.reconocimiento import (
    inicializar_camara,
    inicializar_detector,
    detectar_mano,
    reconocer_letra
)

from vision.clasificador import cargar_clasificador

modelo = cargar_clasificador()
detector = inicializar_detector()
camara = inicializar_camara()

puntuaciones_anteriores = None
letra_anterior = None

instante_anterior = -1

print("Reconocimiento iniciado. Pulsa Ctrl+C para terminar.")

fotogramas = 0
inicio_medicion = monotonic()

try:
    while True:
        correcto, imagen = camara.read()

        if not correcto:
            raise RuntimeError("No se ha podido capturar el fotograma")

        # Garantizamos marcas temporales estrictamente crecientes.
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

        # Mostramos únicamente los cambios de predicción.
        if letra != letra_anterior:
            if letra is None:
                print("Sin prediccion")
            else:
                print(f"Letra: {letra} | Confianza: {confianza:.2%}")

            letra_anterior = letra

        # Medimos los fotogramas procesados por segundo.
        fotogramas += 1
        tiempo_transcurrido = monotonic() - inicio_medicion

        if tiempo_transcurrido >= 1.0:
            fps = fotogramas / tiempo_transcurrido

            if letra is not None:
                print(f"FPS: {fps:.2f} | Letra: {letra} | Confianza: {confianza:.2%}")
            else:
                print(f"FPS: {fps:.2f} | Sin prediccion")

            fotogramas = 0
            inicio_medicion = monotonic()

except KeyboardInterrupt:
    print("Finalizando reconocimiento...")

finally:
    camara.release()
    detector.close()