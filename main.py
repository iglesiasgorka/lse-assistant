from threading import Thread, Event
from queue import Queue, Empty

from hardware.leds import inicializar_leds, cerrar_leds
from vision.reconocimiento import gestionar_reconocimiento_visual

from hardware.pulsadores import (
    inicializar_pulsadores,
    detectar_pulsaciones,
    cerrar_pulsadores
)

from hardware.lcd import (
    inicializar_lcd,
    gestionar_lcd,
    cerrar_lcd
)

from audio.reconocimiento_voz import (
    cargar_modelo,
    gestionar_reconocimiento_voz
)

from comunicaciones.mqtt import (
    inicializar_mqtt,
    conectar_mqtt,
    publicar_texto_signos,
    publicar_texto_voz,
    publicar_estado,
    cerrar_mqtt
)

# Coordina el funcionamiento de los distintos módulos del sistema.
def main():
    evento_fin = Event()
    evento_inicio_escucha = Event()
    evento_escucha = Event()
    evento_inicio_vision = Event()
    evento_vision = Event()

    cola_eventos = Queue()
    cola_lcd = Queue()

    # Modo de funcionamiento de la aplicación.
    modo = "SIGNOS"

    # Estado del reconocimiento visual.
    letra_actual = None
    texto_signos = ""

    # Estado del reconocimiento de voz.
    estado_escucha = "REPOSO"
    texto_voz = ""

    # Cargamos el modelo de reconocimiento de voz.
    modelo_voz = cargar_modelo()

    # Inicialización de los dispositivos físicos.
    led_rojo, led_verde = inicializar_leds()
    pulsador_1, pulsador_2 = inicializar_pulsadores()
    bus_lcd = inicializar_lcd()

    # Inicializacion del cliente MQTT.
    cliente_mqtt = inicializar_mqtt()

    # Creación del hilo encargado de detectar las pulsaciones.
    hilo_pulsadores = Thread(
        target=detectar_pulsaciones,
        args=(pulsador_1, pulsador_2, cola_eventos, evento_fin)
    )

    # Creación del hilo encargado de gestionar la pantalla LCD.
    hilo_lcd = Thread(
        target=gestionar_lcd,
        args=(bus_lcd, cola_lcd, evento_fin, cliente_mqtt)
    )

    # Creamos el hilo independiente de reconocimiento de voz.
    hilo_voz = Thread(
        target=gestionar_reconocimiento_voz,
        args=(
            modelo_voz,
            cola_eventos,
            evento_inicio_escucha,
            evento_escucha,
            evento_fin
        )
    )

    # Creamos el hilo independiente de reconocimiento visual.
    hilo_vision = Thread(
        target=gestionar_reconocimiento_visual,
        args=(
            cola_eventos,
            evento_inicio_vision,
            evento_vision,
            evento_fin
        )
    )

    # Inicia la ejecución de los hilos secundarios.
    hilo_pulsadores.start()
    hilo_lcd.start()
    hilo_voz.start()
    hilo_vision.start()

    # Bucle principal de recepción de eventos.
    try:
        # Iniciamos la comunicacion MQTT en segundo plano.
        conectar_mqtt(cliente_mqtt)

        # Publicamos el estado inicial de la aplicacion.
        publicar_texto_signos(cliente_mqtt, texto_signos)
        publicar_texto_voz(cliente_mqtt, texto_voz)
        publicar_estado(cliente_mqtt, modo, "RECONOCIENDO")
        
        # Activamos el reconocimiento visual al iniciar la aplicación.
        evento_vision.set()
        evento_inicio_vision.set()

        led_verde.on()

        cola_lcd.put(
            ("ESTATICO", ("Signos a texto", "Muestra la mano"))
        )

        while not evento_fin.is_set():
            try:
                tipo_evento, dato = cola_eventos.get(timeout=0.1)
            except Empty:
                continue

            print(tipo_evento, dato)

            # Gestionamos las pulsaciones durante el modo voz a texto.
            if tipo_evento == "PULSACION_CORTA" and modo == "VOZ":
                if dato == 1:
                    if estado_escucha == "REPOSO":
                        estado_escucha = "ESCUCHANDO"

                        publicar_estado(cliente_mqtt, modo, estado_escucha)

                        evento_escucha.set()
                        evento_inicio_escucha.set()

                        led_verde.blink(on_time=0.3, off_time=0.3)

                        cola_lcd.put(
                            ("ESTATICO", ("Escuchando...", "Pulsa para parar"))
                        )

                    elif estado_escucha == "ESCUCHANDO":
                        estado_escucha = "FINALIZANDO"

                        publicar_estado(cliente_mqtt, modo, estado_escucha)

                        evento_escucha.clear()

                        cola_lcd.put(
                            ("ESTATICO", ("Finalizando...", ""))
                        )

                elif dato == 2:
                    if estado_escucha == "REPOSO":
                        texto_voz = ""

                        publicar_texto_voz(cliente_mqtt, texto_voz)

                        cola_lcd.put(
                            ("ESTATICO", ("Texto borrado", "Pulsa boton 1"))
                        )

            # Gestionamos las pulsaciones cortas en el modo de signos.
            elif tipo_evento == "PULSACION_CORTA" and modo == "SIGNOS":
                if dato == 1:
                    if letra_actual is not None:
                        texto_signos += letra_actual

                elif dato == 2:
                    texto_signos = texto_signos[:-1]

                publicar_texto_signos(cliente_mqtt, texto_signos)

                if letra_actual is None:
                    fila_1 = "Muestra la mano"
                else:
                    fila_1 = f"Letra: {letra_actual}"

                cola_lcd.put(
                    ("ESTATICO", (fila_1, texto_signos[-16:]))
                )

            # Gestionamos el cambio de modo.
            elif tipo_evento == "PULSACION_SIMULTANEA":
                if modo == "SIGNOS":
                    modo = "TRANSICION"

                    publicar_estado(cliente_mqtt, modo, "CAMBIANDO_MODO")

                    letra_actual = None

                    evento_vision.clear()

                    cola_lcd.put(
                        ("ESTATICO", ("Cambiando modo", "Voz a texto"))
                    )

                elif modo == "VOZ":
                    modo = "TRANSICION"

                    publicar_estado(cliente_mqtt, modo, "CAMBIANDO_MODO")
                    
                    cola_lcd.put(
                        ("ESTATICO", ("Cambiando modo", "Signos a texto"))
                    )

                    if estado_escucha == "REPOSO":
                        cola_eventos.put(("FIN_ESCUCHA", None))

                    elif estado_escucha == "ESCUCHANDO":
                        estado_escucha = "FINALIZANDO"
                        evento_escucha.clear()

            # Confirmamos la finalización del reconocimiento visual.
            elif tipo_evento == "FIN_VISION":
                if modo == "TRANSICION":
                    modo = "VOZ"

                    publicar_estado(cliente_mqtt, modo, estado_escucha)

                    led_verde.on()

                    if texto_voz:
                        cola_lcd.put(
                            ("DESPLAZAMIENTO", texto_voz)
                        )
                    else:
                        cola_lcd.put(
                            ("ESTATICO", ("Voz a texto", "Pulsa boton 1"))
                        )

            # Gestionamos las predicciones del reconocimiento visual.
            elif tipo_evento == "LETRA_RECONOCIDA":
                if modo == "SIGNOS":
                    letra_actual, confianza = dato

                    if letra_actual is None:
                        fila_1 = "Muestra la mano"
                    else:
                        fila_1 = f"Letra: {letra_actual}"

                    cola_lcd.put(
                        ("ESTATICO", (fila_1, texto_signos[-16:]))
                    )

            # Gestionamos las pulsaciones largas en el modo de signos.
            elif tipo_evento == "PULSACION_LARGA" and modo == "SIGNOS":
                if dato == 1:
                    texto_signos += " "

                elif dato == 2:
                    texto_signos = ""

                publicar_texto_signos(cliente_mqtt, texto_signos)
                
                if letra_actual is None:
                    fila_1 = "Muestra la mano"
                else:
                    fila_1 = f"Letra: {letra_actual}"

                cola_lcd.put(
                    ("ESTATICO", (fila_1, texto_signos[-16:]))
                )

            # Gestionamos los resultados del reconocimiento de voz.
            elif tipo_evento == "TEXTO_RECONOCIDO":
                if estado_escucha in ("ESCUCHANDO", "FINALIZANDO"):
                    if texto_voz:
                        texto_voz += " "

                    texto_voz += dato

                    publicar_texto_voz(cliente_mqtt, texto_voz)

                    if modo == "VOZ":
                        cola_lcd.put(("DESPLAZAMIENTO", texto_voz))

            # Confirmamos la finalización de la sesión de escucha.
            elif tipo_evento == "FIN_ESCUCHA":
                estado_escucha = "REPOSO"
                led_verde.on()

                if modo == "TRANSICION":
                    modo = "SIGNOS"
                    letra_actual = None

                    publicar_estado(cliente_mqtt, modo, "RECONOCIENDO")


                    evento_vision.set()
                    evento_inicio_vision.set()

                    cola_lcd.put(
                        ("ESTATICO", ("Muestra la mano", texto_signos[-16:]))
                    )

                elif modo == "VOZ":
                    publicar_estado(cliente_mqtt, modo, estado_escucha)


                    if texto_voz:
                        cola_lcd.put(("DESPLAZAMIENTO", texto_voz))
                    else:
                        cola_lcd.put(
                            ("ESTATICO", ("Sin texto", "Pulsa boton 1"))
                        )

            # Gestionamos los errores de los hilos de reconocimiento.
            elif tipo_evento in ("ERROR_VOZ", "ERROR_VISION"):
                print(f"{tipo_evento}: {dato}")

                publicar_estado(cliente_mqtt, modo, tipo_evento)

                evento_escucha.clear()
                evento_vision.clear()

                led_verde.off()
                led_rojo.on()

                evento_fin.set()

    except KeyboardInterrupt:
        print("Finalizando programa...")

    finally:
        # Señaliza a los hilos secundarios que deben finalizar.
        evento_fin.set()
        evento_vision.clear()
        evento_escucha.clear()

        # Espera a que terminen los hilos secundarios.
        hilo_pulsadores.join()
        hilo_lcd.join()
        hilo_voz.join()
        hilo_vision.join()

        # Libera los recursos del hardware.
        cerrar_pulsadores(pulsador_1, pulsador_2)
        cerrar_leds(led_rojo, led_verde)
        cerrar_lcd(bus_lcd)

        # Finaliza la comunicacion MQTT.
        cerrar_mqtt(cliente_mqtt)


if __name__ == "__main__":
    main()