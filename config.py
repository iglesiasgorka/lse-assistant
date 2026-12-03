# Configuración de la pantalla LCD
DIRECCION_LCD = 0x3E
BUS_I2C = 1
COLUMNAS_LCD = 16
FILAS_LCD = 2
INTERVALO_DESPLAZAMIENTO_LCD = 0.4

# Configuración de los pulsadores
GPIO_PULSADOR_1 = 17
GPIO_PULSADOR_2 = 27
TIEMPO_ANTIRREBOTE = 0.05
TIEMPO_PULSACION_LARGA = 1.0
INTERVALO_LECTURA_PULSADORES = 0.01
VENTANA_PULSACION_SIMULTANEA = 0.15

# Configuración de los LEDs
GPIO_LED_ROJO = 22
GPIO_LED_VERDE = 23

# Configuración de la cámara
DISPOSITIVO_CAMARA = "/dev/video0"
ANCHO_CAMARA = 640
ALTO_CAMARA = 480
FPS_CAMARA = 30

# Configuración del audio
FRECUENCIA_MUESTREO = 16000
CANALES_AUDIO = 1

# Configuración del reconocimiento de voz.
RUTA_MODELO_VOSK = "modelos/vosk-model-small-es-0.42"
FORMATO_AUDIO = "s16"
TAMANO_BLOQUE_AUDIO = 8000
INTERVALO_LECTURA_AUDIO = 0.1
TIEMPO_CIERRE_AUDIO = 2.0

# Configuración del reconocimiento de manos
RUTA_MODELO_MANOS = "modelos/hand_landmarker.task"

# Configuración del clasificador
RUTA_MODELO_LSE = "modelos/mlp_91.joblib"
ALFA_SUAVIZADO = 0.35

ESPEJO_CAMARA = True

# Configuracion de la comunicacion MQTT.
BROKER_MQTT = "10.42.0.1"
PUERTO_MQTT = 1883
KEEPALIVE_MQTT = 60
BROKER_MQTT_LOCAL = "127.0.0.1"

# Topics de publicacion MQTT.
TOPIC_LCD = "lse-assistant/lcd/estado"
TOPIC_SIGNOS = "lse-assistant/signos/texto"
TOPIC_VOZ = "lse-assistant/voz/texto"
TOPIC_ESTADO = "lse-assistant/sistema/estado"
TOPIC_CONEXION = "lse-assistant/sistema/conexion"
