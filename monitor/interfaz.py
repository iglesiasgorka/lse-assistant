
import tkinter as tk

from tkinter import font
from queue import Queue, Empty

from config import (
    COLUMNAS_LCD,
    TOPIC_LCD,
    TOPIC_SIGNOS,
    TOPIC_VOZ,
    TOPIC_ESTADO,
    TOPIC_CONEXION
)

from monitor.suscriptor import (
    inicializar_suscriptor,
    conectar_suscriptor,
    cerrar_suscriptor
)


# Colores de la interfaz.
COLOR_FONDO = "#10151d"
COLOR_BORDE = "#2b3441"
COLOR_TEXTO = "#f1f5f9"
COLOR_SECUNDARIO = "#94a3b8"
COLOR_AZUL = "#8fb9e8"
COLOR_VERDE = "#5dd6a7"
COLOR_ROJO = "#f87171"
COLOR_AMARILLO = "#fbbf24"

COLOR_MARCO_LCD = "#293545"
COLOR_LCD = "#a8dcca"
COLOR_TEXTO_LCD = "#16392f"

INTERVALO_ACTUALIZACION = 100


# Selecciona la fuente de la interfaz.
def seleccionar_fuente(ventana):
    return "Liberation Sans"


# Dibuja un rectangulo con esquinas redondeadas.
def rectangulo_redondeado(canvas, x1, y1, x2, y2, radio, color):
    puntos = [
        x1 + radio, y1,
        x2 - radio, y1,
        x2, y1,
        x2, y1 + radio,
        x2, y2 - radio,
        x2, y2,
        x2 - radio, y2,
        x1 + radio, y2,
        x1, y2,
        x1, y2 - radio,
        x1, y1 + radio,
        x1, y1
    ]

    canvas.create_polygon(
        puntos,
        smooth=True,
        splinesteps=36,
        fill=color,
        outline=""
    )


# Dibuja las dos filas del LCD.
def dibujar_lcd(canvas, fuente_lcd, filas):
    canvas.delete("all")

    ancho = canvas.winfo_width()
    alto = canvas.winfo_height()

    if ancho < 80 or alto < 80:
        return

    rectangulo_redondeado(
        canvas,
        2, 2,
        ancho - 2, alto - 2,
        28,
        COLOR_MARCO_LCD
    )

    rectangulo_redondeado(
        canvas,
        12, 12,
        ancho - 12, alto - 12,
        20,
        COLOR_LCD
    )

    # Ajusta la fuente para que quepan los 16 caracteres.
    tamano = 64

    fuente_lcd.configure(size=-tamano)

    while (
        fuente_lcd.measure("W" * COLUMNAS_LCD) > ancho - 80
        and tamano > 12
    ):
        tamano -= 1
        fuente_lcd.configure(size=-tamano)

    canvas.create_text(
        36,
        alto * 0.32,
        text=filas[0],
        font=fuente_lcd,
        fill=COLOR_TEXTO_LCD,
        anchor="w"
    )

    canvas.create_text(
        36,
        alto * 0.70,
        text=filas[1],
        font=fuente_lcd,
        fill=COLOR_TEXTO_LCD,
        anchor="w"
    )


# Crea un indicador de modo o estado.
def crear_indicador(padre, titulo, fuente):
    contenedor = tk.Frame(padre, bg=COLOR_FONDO)

    tk.Label(
        contenedor,
        text=titulo,
        font=(fuente, 11),
        bg=COLOR_FONDO,
        fg=COLOR_SECUNDARIO
    ).pack(anchor="w")

    valor = tk.Label(
        contenedor,
        text="Desconocido",
        font=(fuente, 19, "bold"),
        bg=COLOR_FONDO,
        fg=COLOR_TEXTO
    )

    valor.pack(anchor="w", pady=(5, 0))

    return contenedor, valor


# Crea un panel para mostrar un mensaje completo.
def crear_panel_texto(padre, titulo, fuente):
    panel = tk.Frame(padre, bg=COLOR_FONDO)

    tk.Label(
        panel,
        text=titulo,
        font=(fuente, 15, "bold"),
        bg=COLOR_FONDO,
        fg=COLOR_AZUL
    ).pack(anchor="w")

    tk.Frame(
        panel,
        bg=COLOR_BORDE,
        height=1
    ).pack(fill="x", pady=12)

    texto = tk.Text(
        panel,
        font=(fuente, 23),
        bg=COLOR_FONDO,
        fg=COLOR_TEXTO,
        selectbackground="#334d70",
        selectforeground=COLOR_TEXTO,
        relief="flat",
        borderwidth=0,
        highlightthickness=0,
        wrap="word",
        width=1,
        height=4,
        padx=0,
        pady=4
    )

    texto.pack(fill="both", expand=True)

    texto.insert("1.0", "Sin texto")
    texto.configure(state="disabled", fg=COLOR_SECUNDARIO)

    return panel, texto


# Construye la interfaz grafica.
def crear_interfaz(ventana, estado):
    ventana.title("LSE Assistant")
    ventana.geometry("1000x720")
    ventana.minsize(720, 570)
    ventana.configure(bg=COLOR_FONDO)

    fuente = seleccionar_fuente(ventana)

    fuente_lcd = font.Font(
        root=ventana,
        family=fuente,
        size=-46
    )

    componentes = {}

    principal = tk.Frame(
        ventana,
        bg=COLOR_FONDO,
        padx=32,
        pady=24
    )

    principal.pack(fill="both", expand=True)

    principal.columnconfigure(0, weight=1)
    principal.rowconfigure(4, weight=1)

    # Cabecera.
    cabecera = tk.Frame(principal, bg=COLOR_FONDO)

    cabecera.grid(
        row=0, column=0,
        sticky="ew",
        pady=(0, 20)
    )

    titulo = tk.Frame(cabecera, bg=COLOR_FONDO)
    titulo.pack(side="left")

    tk.Label(
        titulo,
        text="LSE Assistant",
        font=(fuente, 30, "bold"),
        bg=COLOR_FONDO,
        fg=COLOR_TEXTO
    ).pack(anchor="w")

    tk.Label(
        titulo,
        text="Monitor en tiempo real",
        font=(fuente, 12),
        bg=COLOR_FONDO,
        fg=COLOR_SECUNDARIO
    ).pack(anchor="w")

    conexiones = tk.Frame(cabecera, bg=COLOR_FONDO)
    conexiones.pack(side="right")

    componentes["broker"] = tk.Label(
        conexiones,
        font=(fuente, 11),
        bg=COLOR_FONDO
    )

    componentes["broker"].pack(anchor="e", pady=3)

    componentes["pi"] = tk.Label(
        conexiones,
        font=(fuente, 11),
        bg=COLOR_FONDO
    )

    componentes["pi"].pack(anchor="e", pady=3)

    # Separador de la cabecera.
    tk.Frame(
        principal,
        bg=COLOR_BORDE,
        height=1
    ).grid(row=1, column=0, sticky="ew")

    # Modo y estado del sistema.
    indicadores = tk.Frame(principal, bg=COLOR_FONDO)

    indicadores.grid(
        row=2, column=0,
        sticky="ew",
        pady=20
    )

    indicadores.columnconfigure(0, weight=1)
    indicadores.columnconfigure(1, weight=1)

    panel_modo, componentes["modo"] = crear_indicador(
        indicadores,
        "Modo actual",
        fuente
    )

    panel_estado, componentes["estado"] = crear_indicador(
        indicadores,
        "Estado del sistema",
        fuente
    )

    panel_modo.grid(row=0, column=0, sticky="w")
    panel_estado.grid(row=0, column=1, sticky="w")

    # Pantalla LCD.
    panel_lcd = tk.Frame(principal, bg=COLOR_FONDO)

    panel_lcd.grid(
        row=3, column=0,
        sticky="ew",
        pady=(0, 24)
    )

    cabecera_lcd = tk.Frame(panel_lcd, bg=COLOR_FONDO)
    cabecera_lcd.pack(fill="x", pady=(0, 10))

    tk.Label(
        cabecera_lcd,
        text="Pantalla LCD",
        font=(fuente, 12),
        bg=COLOR_FONDO,
        fg=COLOR_SECUNDARIO
    ).pack(side="left")

    tk.Label(
        cabecera_lcd,
        text="16 × 2",
        font=(fuente, 11),
        bg=COLOR_FONDO,
        fg=COLOR_SECUNDARIO
    ).pack(side="right")

    lcd = tk.Canvas(
        panel_lcd,
        height=260,
        bg=COLOR_FONDO,
        highlightthickness=0
    )

    lcd.pack(fill="x")

    componentes["lcd"] = lcd
    componentes["fuente_lcd"] = fuente_lcd

    # Redibuja el LCD cuando cambia el tamano de la ventana.
    lcd.bind(
        "<Configure>",
        lambda evento: dibujar_lcd(
            lcd,
            fuente_lcd,
            estado["filas_lcd"]
        )
    )

    # Mensajes completos de signos y voz.
    paneles = tk.Frame(principal, bg=COLOR_FONDO)

    paneles.grid(row=4, column=0, sticky="nsew")

    paneles.columnconfigure(0, weight=1, uniform="textos")
    paneles.columnconfigure(1, weight=1, uniform="textos")
    paneles.rowconfigure(0, weight=1)

    panel_signos, componentes["signos"] = crear_panel_texto(
        paneles,
        "Signos a texto",
        fuente
    )

    panel_voz, componentes["voz"] = crear_panel_texto(
        paneles,
        "Voz a texto",
        fuente
    )

    panel_signos.grid(
        row=0, column=0,
        sticky="nsew",
        padx=(0, 18)
    )

    panel_voz.grid(
        row=0, column=1,
        sticky="nsew",
        padx=(18, 0)
    )

    # Aviso sobre la validez de los datos mostrados.
    componentes["aviso"] = tk.Label(
        principal,
        text="",
        font=(fuente, 10),
        bg=COLOR_FONDO,
        fg=COLOR_AMARILLO
    )

    componentes["aviso"].grid(
        row=5, column=0,
        sticky="w",
        pady=(14, 0)
    )

    return componentes


# Actualiza un mensaje de solo lectura.
def actualizar_texto(componente, texto):
    componente.configure(state="normal")
    componente.delete("1.0", "end")

    if texto:
        componente.insert("1.0", texto)
        componente.configure(fg=COLOR_TEXTO)

    else:
        componente.insert("1.0", "Sin texto")
        componente.configure(fg=COLOR_SECUNDARIO)

    componente.see("end")
    componente.configure(state="disabled")


# Traduce los nombres internos de los modos.
def formatear_modo(modo):
    nombres = {
        "SIGNOS": "Signos a texto",
        "VOZ": "Voz a texto",
        "TRANSICION": "Cambiando modo",
        "REPOSO": "Reposo"
    }

    return nombres.get(modo, modo)


# Actualiza el estado de las conexiones y del sistema.
def actualizar_indicadores(componentes, estado):
    if estado["broker"] is True:
        componentes["broker"].configure(
            text="●  MQTT conectado",
            fg=COLOR_VERDE
        )

    elif estado["broker"] is False:
        componentes["broker"].configure(
            text="●  MQTT desconectado",
            fg=COLOR_ROJO
        )

    else:
        componentes["broker"].configure(
            text="●  Conectando con MQTT",
            fg=COLOR_AMARILLO
        )

    if estado["broker"] is True and estado["pi"] is True:
        componentes["pi"].configure(
            text="●  Raspberry Pi conectada",
            fg=COLOR_VERDE
        )

        componentes["aviso"].configure(text="")

        color_modo = COLOR_TEXTO
        color_estado = COLOR_VERDE

        if estado["estado"].startswith("ERROR"):
            color_estado = COLOR_ROJO

    else:
        color_modo = COLOR_SECUNDARIO
        color_estado = COLOR_SECUNDARIO

        if estado["broker"] is True and estado["pi"] is False:
            componentes["pi"].configure(
                text="●  Raspberry Pi desconectada",
                fg=COLOR_ROJO
            )

            componentes["aviso"].configure(
                text="Mostrando los últimos datos recibidos."
            )

        else:
            componentes["pi"].configure(
                text="●  Raspberry Pi: desconocido",
                fg=COLOR_SECUNDARIO
            )

            componentes["aviso"].configure(
                text="Esperando conexión. Los datos pueden estar desactualizados."
            )

    componentes["modo"].configure(
        text=formatear_modo(estado["modo"]),
        fg=color_modo
    )

    componentes["estado"].configure(
        text=estado["estado"].replace("_", " ").capitalize(),
        fg=color_estado
    )


# Gestiona los mensajes recibidos mediante MQTT.
def gestionar_mensaje(topic, datos, componentes, estado):
    if topic == "CONEXION_BROKER":
        estado["broker"] = datos
        estado["pi"] = None

    elif not isinstance(datos, dict):
        return

    elif topic == TOPIC_LCD:
        fila_1 = datos.get("fila_1")
        fila_2 = datos.get("fila_2")

        if not isinstance(fila_1, str) or not isinstance(fila_2, str):
            return

        estado["filas_lcd"] = (
            fila_1[:COLUMNAS_LCD],
            fila_2[:COLUMNAS_LCD]
        )

        dibujar_lcd(
            componentes["lcd"],
            componentes["fuente_lcd"],
            estado["filas_lcd"]
        )

    elif topic == TOPIC_SIGNOS:
        texto = datos.get("texto")

        if isinstance(texto, str):
            actualizar_texto(componentes["signos"], texto)

    elif topic == TOPIC_VOZ:
        texto = datos.get("texto")

        if isinstance(texto, str):
            actualizar_texto(componentes["voz"], texto)

    elif topic == TOPIC_ESTADO:
        modo = datos.get("modo")
        estado_sistema = datos.get("estado")

        if isinstance(modo, str) and isinstance(estado_sistema, str):
            estado["modo"] = modo
            estado["estado"] = estado_sistema

    elif topic == TOPIC_CONEXION:
        conectado = datos.get("conectado")

        if isinstance(conectado, bool):
            estado["pi"] = conectado

    actualizar_indicadores(componentes, estado)


# Procesa la cola desde el hilo principal de Tkinter.
def procesar_mensajes(ventana, cola_mensajes, componentes, estado):
    for _ in range(100):
        try:
            topic, datos = cola_mensajes.get_nowait()

        except Empty:
            break

        gestionar_mensaje(
            topic,
            datos,
            componentes,
            estado
        )

    ventana.after(
        INTERVALO_ACTUALIZACION,
        procesar_mensajes,
        ventana,
        cola_mensajes,
        componentes,
        estado
    )


# Funcion principal del monitor.
def main():
    cola_mensajes = Queue()

    estado = {
        "broker": None,
        "pi": None,
        "modo": "Desconocido",
        "estado": "Desconocido",
        "filas_lcd": ("", "")
    }

    ventana = tk.Tk()

    componentes = crear_interfaz(ventana, estado)

    actualizar_indicadores(componentes, estado)

    cliente = inicializar_suscriptor(cola_mensajes)

    ventana.protocol("WM_DELETE_WINDOW", ventana.destroy)

    try:
        conectar_suscriptor(cliente)

        ventana.after(
            INTERVALO_ACTUALIZACION,
            procesar_mensajes,
            ventana,
            cola_mensajes,
            componentes,
            estado
        )

        ventana.mainloop()

        ventana.mainloop()

    except KeyboardInterrupt:
        print("Finalizando monitor...")
        ventana.destroy()

    finally:
        cerrar_suscriptor(cliente)


if __name__ == "__main__":
    main()
