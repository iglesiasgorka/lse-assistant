from threading import Thread, Event
from queue import Queue, Empty

from vision.reconocimiento import gestionar_reconocimiento_visual

evento_fin = Event()
evento_inicio_vision = Event()
evento_vision = Event()
cola_eventos = Queue()

hilo_vision = Thread(
    target=gestionar_reconocimiento_visual,
    args=(
        cola_eventos,
        evento_inicio_vision,
        evento_vision,
        evento_fin
    )
)

hilo_vision.start()

try:
    evento_vision.set()
    evento_inicio_vision.set()

    print("Reconocimiento iniciado. Pulsa Ctrl+C para terminar.")

    while not evento_fin.is_set():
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

except KeyboardInterrupt:
    print("Finalizando reconocimiento visual...")

finally:
    evento_vision.clear()
    evento_fin.set()

    hilo_vision.join()

    print("Hilo de vision finalizado correctamente")