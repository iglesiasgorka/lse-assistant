from threading import Thread, Event
from queue import Queue, Empty
from time import monotonic

from vision.reconocimiento import gestionar_reconocimiento_visual

evento_fin = Event()
evento_vision = Event()
cola_eventos = Queue()

hilo_vision = Thread(
    target=gestionar_reconocimiento_visual,
    args=(cola_eventos, evento_vision, evento_fin)
)

hilo_vision.start()

try:
    for sesion in range(1, 3):
        input(f"\nPulsa ENTER para iniciar la sesion {sesion}")

        print("Activando reconocimiento visual...")
        evento_vision.set()

        inicio = monotonic()

        # Mantenemos el reconocimiento activo durante 15 segundos.
        while monotonic() - inicio < 15:
            try:
                tipo_evento, dato = cola_eventos.get(timeout=0.1)
            except Empty:
                continue

            if tipo_evento == "LETRA_RECONOCIDA":
                letra, confianza = dato

                if letra is None:
                    print("Sin prediccion")
                else:
                    print(f"Letra: {letra} | Confianza: {confianza:.2%}")

            elif tipo_evento == "ERROR_VISION":
                raise RuntimeError(dato)

        print("Desactivando reconocimiento visual...")
        evento_vision.clear()

        # Esperamos la confirmación de la liberación de recursos.
        inicio = monotonic()

        while True:
            if monotonic() - inicio > 10:
                raise RuntimeError("Tiempo de cierre de vision superado")

            try:
                tipo_evento, dato = cola_eventos.get(timeout=0.1)
            except Empty:
                continue

            if tipo_evento == "FIN_VISION":
                print("Sesion finalizada correctamente")
                break

            elif tipo_evento == "ERROR_VISION":
                raise RuntimeError(dato)

        assert hilo_vision.is_alive()
        print("El hilo permanece activo")

except KeyboardInterrupt:
    print("Prueba interrumpida")

finally:
    evento_vision.clear()
    evento_fin.set()

    hilo_vision.join(timeout=10)

    if hilo_vision.is_alive():
        print("ERROR: El hilo no ha finalizado")
    else:
        print("Hilo de vision finalizado correctamente")