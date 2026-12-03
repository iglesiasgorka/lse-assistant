from comunicaciones.mqtt import (
    inicializar_mqtt,
    conectar_mqtt,
    publicar_lcd,
    publicar_texto_signos,
    publicar_texto_voz,
    publicar_estado,
    cerrar_mqtt
)


def main():
    cliente = inicializar_mqtt()

    try:
        conectar_mqtt(cliente)

        input("Espera a que se establezca la conexion y pulsa Enter...")

        publicar_lcd(cliente, "Letra: A", "HOLA")
        publicar_texto_signos(cliente, "HOLA")
        publicar_texto_voz(cliente, "Hola, esto es una prueba.")
        publicar_estado(cliente, "SIGNOS", "RECONOCIENDO")

        input("Deten el broker MQTT y pulsa Enter...")

        publicar_lcd(cliente, "Letra: O", "HOLA MUNDO")
        publicar_texto_signos(cliente, "HOLA MUNDO")

        input("Reinicia el broker MQTT y pulsa Enter para finalizar...")

    finally:
        cerrar_mqtt(cliente)


if __name__ == "__main__":
    main()