from comunicaciones.mqtt import (
    inicializar_mqtt,
    conectar_mqtt,
    cerrar_mqtt
)


def main():
    cliente = inicializar_mqtt()

    try:
        conectar_mqtt(cliente)

        input("Pulsa Enter para finalizar la prueba...")

    finally:
        cerrar_mqtt(cliente)


if __name__ == "__main__":
    main()