import json
import paho.mqtt.client as mqtt

from config import (
    BROKER_MQTT_LOCAL,
    PUERTO_MQTT,
    KEEPALIVE_MQTT,
    TOPIC_LCD,
    TOPIC_SIGNOS,
    TOPIC_VOZ,
    TOPIC_ESTADO,
    TOPIC_CONEXION
)


# Gestiona la conexion y realiza las suscripciones.
def al_conectar(cliente, cola_mensajes, flags, codigo_razon, propiedades):
    if codigo_razon == 0:
        print("Monitor conectado al broker MQTT")

        cliente.subscribe([
            (TOPIC_LCD, 1),
            (TOPIC_SIGNOS, 1),
            (TOPIC_VOZ, 1),
            (TOPIC_ESTADO, 1),
            (TOPIC_CONEXION, 1)
        ])

        cola_mensajes.put(("CONEXION_BROKER", True))

    else:
        print(f"Error de conexion MQTT: {codigo_razon}")


# Gestiona la perdida o cierre de la conexion.
def al_desconectar(cliente, cola_mensajes, flags, codigo_razon, propiedades):
    print(f"Monitor desconectado: {codigo_razon}")

    cola_mensajes.put(("CONEXION_BROKER", False))


# Interpreta los mensajes recibidos y los introduce en la cola.
def al_recibir_mensaje(cliente, cola_mensajes, mensaje):
    try:
        datos = json.loads(mensaje.payload.decode("utf-8"))

        cola_mensajes.put((mensaje.topic, datos))

    except (UnicodeDecodeError, json.JSONDecodeError):
        print(f"Mensaje MQTT no valido: {mensaje.topic}")


# Inicializa el cliente MQTT del monitor.
def inicializar_suscriptor(cola_mensajes):
    cliente = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        userdata=cola_mensajes
    )

    cliente.on_connect = al_conectar
    cliente.on_disconnect = al_desconectar
    cliente.on_message = al_recibir_mensaje

    return cliente


# Inicia la conexion MQTT en segundo plano.
def conectar_suscriptor(cliente):
    cliente.connect_async(
        BROKER_MQTT_LOCAL,
        PUERTO_MQTT,
        KEEPALIVE_MQTT
    )

    cliente.loop_start()


# Finaliza ordenadamente la conexion MQTT.
def cerrar_suscriptor(cliente):
    cliente.disconnect()
    cliente.loop_stop()