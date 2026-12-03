import json
import paho.mqtt.client as mqtt

from threading import Lock
from config import (
    BROKER_MQTT,
    PUERTO_MQTT,
    KEEPALIVE_MQTT,
    TOPIC_LCD,
    TOPIC_SIGNOS,
    TOPIC_VOZ,
    TOPIC_ESTADO,
    TOPIC_CONEXION
)

# Gestiona el resultado de la conexion con el broker MQTT.
def al_conectar(cliente, datos_usuario, flags, codigo_razon, propiedades):
    if codigo_razon == 0:
        print("Conexion MQTT establecida")

        # Recuperamos los ultimos mensajes almacenados.
        with datos_usuario["bloqueo"]:
            for topic, mensaje in datos_usuario["mensajes"].items():
                cliente.publish(
                    topic,
                    mensaje,
                    qos=1,
                    retain=True
                )

            cliente.publish(
                TOPIC_CONEXION,
                json.dumps({"conectado": True}),
                qos=1,
                retain=True
            )
    else:
        print(f"Error de conexion MQTT: {codigo_razon}")

# Inicializa el cliente encargado de la comunicacion MQTT.
def inicializar_mqtt():
    cliente = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        userdata={
            "mensajes": {},
            "bloqueo": Lock()
        }
    )

    cliente.on_connect = al_conectar
    cliente.on_disconnect = al_desconectar

    # Informa de una desconexion inesperada de la aplicacion.
    cliente.will_set(
        TOPIC_CONEXION,
        json.dumps({"conectado": False}),
        qos=1,
        retain=True
    )

    return cliente

# Inicia la conexion con el broker MQTT en segundo plano.
def conectar_mqtt(cliente):
    cliente.connect_async(
        BROKER_MQTT,
        PUERTO_MQTT,
        KEEPALIVE_MQTT
    )

    cliente.loop_start()

# Publica informacion en formato JSON mediante MQTT.
def publicar_mqtt(cliente, topic, datos):
    mensaje = json.dumps(datos, ensure_ascii=False)
    datos_usuario = cliente.user_data_get()

    with datos_usuario["bloqueo"]:
        datos_usuario["mensajes"][topic] = mensaje

        if cliente.is_connected():
            cliente.publish(
                topic,
                mensaje,
                qos=1,
                retain=True
            )

# Publica el contenido de las dos filas del LCD.
def publicar_lcd(cliente, fila_1, fila_2):
    datos = {
        "fila_1": fila_1,
        "fila_2": fila_2
    }

    publicar_mqtt(cliente, TOPIC_LCD, datos)

# Publica el mensaje completo construido mediante signos.
def publicar_texto_signos(cliente, texto):
    publicar_mqtt(cliente, TOPIC_SIGNOS, {"texto": texto})


# Publica el mensaje completo del reconocimiento de voz.
def publicar_texto_voz(cliente, texto):
    publicar_mqtt(cliente, TOPIC_VOZ, {"texto": texto})

# Publica el modo y el estado de funcionamiento de la aplicacion.
def publicar_estado(cliente, modo, estado):
    datos = {
        "modo": modo,
        "estado": estado
    }

    publicar_mqtt(cliente, TOPIC_ESTADO, datos)

# Finaliza ordenadamente la comunicacion MQTT.
def cerrar_mqtt(cliente):
    if cliente.is_connected():
        mensaje = cliente.publish(
            TOPIC_CONEXION,
            json.dumps({"conectado": False}),
            qos=1,
            retain=True
        )

        mensaje.wait_for_publish(timeout=2.0)

    cliente.disconnect()
    cliente.loop_stop()

# Informa de la perdida o cierre de la conexion MQTT.
def al_desconectar(cliente, datos_usuario, flags, codigo_razon, propiedades):
    print(f"Conexion MQTT cerrada: {codigo_razon}")