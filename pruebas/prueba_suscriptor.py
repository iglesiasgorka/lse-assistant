from queue import Queue, Empty

from monitor.suscriptor import (
    inicializar_suscriptor,
    conectar_suscriptor,
    cerrar_suscriptor
)


# Comprueba la recepcion de mensajes mediante MQTT.
def main():
    cola_mensajes = Queue()
    cliente = inicializar_suscriptor(cola_mensajes)

    try:
        conectar_suscriptor(cliente)

        while True:
            try:
                topic, datos = cola_mensajes.get(timeout=0.1)
            except Empty:
                continue

            print(topic, datos)

    except KeyboardInterrupt:
        print("Finalizando prueba...")

    finally:
        cerrar_suscriptor(cliente)


if __name__ == "__main__":
    main()