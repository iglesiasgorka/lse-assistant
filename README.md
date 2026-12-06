# LSE Assistant

Proyecto final de Arquitectura de Computadores - Universidad de Deusto, curso 2026–2027.

Asistente bidireccional de comunicación basado en el reconocimiento de letras estáticas del alfabeto dactilológico de la Lengua de Signos Española (LSE) y el reconocimiento de voz en castellano. Se ejecuta localmente en una Raspberry Pi 5 y dispone de un monitor gráfico remoto conectado mediante MQTT.

## Índice

1. [Guía rápida de ejecución y defensa](#1-guía-rápida-de-ejecución-y-defensa)
2. [Funcionamiento e interacciones](#2-funcionamiento-e-interacciones)
3. [Hardware y conexiones](#3-hardware-y-conexiones)
4. [Arquitectura y concurrencia](#4-arquitectura-y-concurrencia)
5. [Comunicación MQTT](#5-comunicación-mqtt)
6. [Estructura del repositorio](#6-estructura-del-repositorio)
7. [Instalación y configuración inicial](#7-instalación-y-configuración-inicial)
8. [Resolución de problemas](#8-resolución-de-problemas)
9. [Parámetros y mantenimiento](#9-parámetros-y-mantenimiento)
10. [Modelos y referencias](#10-modelos-y-referencias)
11. [Validación y limitaciones](#11-validación-y-limitaciones)

## 1. Guía rápida de ejecución y defensa

Esta sección presupone que los equipos ya están configurados según el apartado 7 y que contienen la misma versión definitiva del repositorio. No es necesario reinstalar bibliotecas ni descargar modelos para cada ejecución. El reconocimiento se realiza sin conexión a Internet; el monitor necesita la red Ethernet local y el broker MQTT.

### 1.1. Preparación física

- Conectar la cámara USB y comprobar el cableado del LCD, los pulsadores y los LEDs con la Raspberry Pi apagada.
- Conectar el cable Ethernet directamente entre el portátil y la Raspberry Pi.
- Encender la Raspberry Pi con su fuente de alimentación oficial y esperar a que arranque.
- Sacar los auriculares CMF Buds 2 del estuche y comprobar que tienen batería. Evitar que se conecten a otro equipo.
- Colocar la cámara de forma estable, con iluminación suficiente y la mano enfocada.

### 1.2. Terminal 1 — Portátil (CachyOS): red y broker MQTT

Comprobar el enlace Ethernet y la dirección IP del portátil:

```bash
nmcli device status
ip -4 addr show dev enp62s0
ping -c 4 10.42.0.20
```

Resultado esperado: interfaz Ethernet conectada, dirección `10.42.0.1/24` en el portátil y respuesta de la Raspberry Pi. `10.42.0.20` es la dirección utilizada durante las pruebas; si DHCP asigna otra, consultar el apartado 8.1 antes de continuar.

Iniciar Mosquitto **después** de establecer el enlace Ethernet:

```bash
sudo systemctl start mosquitto
systemctl is-active mosquitto
ss -ltn | grep ':1883'
```

Resultado esperado: `active` y dos escuchas TCP, `127.0.0.1:1883` y `10.42.0.1:1883`.

### 1.3. Terminal 2 — Portátil: acceso SSH a la Raspberry Pi

```bash
ssh -4 pi@arqui-rpi.local
```

Alternativa si no se resuelve el hostname y la IP coincide con la del montaje validado:

```bash
ssh pi@10.42.0.20
```

**A partir de este punto, los comandos de esta terminal se ejecutan en la Raspberry Pi, no en el portátil.**

### 1.4. Terminal 2 — Raspberry Pi: comprobar los periféricos

Conectar los auriculares previamente emparejados:

```bash
bluetoothctl connect 3C:B0:ED:F4:4A:E1
wpctl status
```

En `wpctl status`, comprobar que aparece una fuente de entrada Bluetooth de los CMF Buds 2 y que está seleccionada como fuente predeterminada (asterisco en `Sources`). Si no es así, seguir el apartado 8.3. El micrófono USB de la cámara no es el seleccionado para este montaje.

Comprobar la cámara y el bus I²C:

```bash
ls -l /dev/video*
ls -l /dev/i2c-1
```

Deben existir `/dev/video0` y `/dev/i2c-1`. Si existe otro índice de cámara o no responde el LCD, consultar el apartado 8.4. Como comprobación adicional, con la aplicación todavía detenida, puede ejecutarse `v4l2-ctl --list-devices` y, si se necesita diagnosticar el LCD, `i2cdetect -y 1`.

### 1.5. Terminal 2 — Raspberry Pi: ejecutar la aplicación principal

```bash
cd ~/Proyectos/lse-assistant
source .venv/bin/activate
python main.py
```

La aplicación arranca en modo signos a texto. El LED verde se enciende y el LCD muestra inicialmente `Signos a texto` y `Muestra la mano`. Cuando se establece MQTT, la terminal muestra `Conexion MQTT establecida`. Pueden aparecer mensajes informativos de Vosk y MediaPipe durante la carga de los modelos.

Mantener esta terminal abierta durante la demostración. En ella se muestran los eventos de los hilos y los posibles errores.

### 1.6. Terminal 3 — Portátil: ejecutar el monitor gráfico

Abrir otra terminal en la sesión gráfica de CachyOS:

```fish
cd ~/Projects/lse-assistant
source .venv_monitor/bin/activate.fish
python -m monitor.interfaz
```

Alternativa sin activar el entorno:

```bash
cd ~/Projects/lse-assistant
.venv_monitor/bin/python -m monitor.interfaz
```

Resultado esperado: se abre el monitor, aparece `Monitor conectado al broker MQTT` en la terminal y los indicadores de MQTT y Raspberry Pi muestran conexión. La pantalla virtual reproduce las dos filas del LCD físico y los paneles inferiores muestran los mensajes completos de ambos modos.

El monitor puede abrirse antes o después de la aplicación de la Raspberry Pi. Los mensajes retenidos del broker permiten recuperar el último estado publicado. No confundir los datos retenidos de una sesión anterior con el estado de una sesión activa.

### 1.7. Secuencia recomendada de demostración

1. Mostrar el montaje físico, el LCD y el monitor conectados.
2. Mostrar una letra estática, esperar a que se estabilice la predicción y confirmarla con B1.
3. Construir un mensaje sencillo, por ejemplo `HOLA`, y demostrar el espacio, el borrado de un carácter y el borrado completo.
4. Pulsar B1 y B2 simultáneamente para pasar al modo voz a texto. Soltar ambos y esperar a que termine la transición.
5. Pulsar B1 para comenzar a escuchar. Hablar con claridad, por ejemplo: «Hola, estamos realizando la demostración del proyecto».
6. Pulsar B1 para detener la escucha y esperar a que se recupere el texto final. Mostrar su desplazamiento en el LCD y su versión completa en el monitor.
7. Borrar el texto de voz con B2 cuando el sistema esté en reposo y volver al modo signos.
8. Explicar la separación de hilos, las colas, los eventos y la comunicación MQTT. La prueba de desconexión del broker es opcional; no es necesaria para la demostración básica.

### 1.8. Finalización ordenada

1. En la terminal SSH donde se ejecuta `main.py`, pulsar `Ctrl+C` y esperar a que el programa termine. Debe mostrar `Finalizando programa...`, liberar los recursos, apagar los LEDs y desconectar MQTT. El monitor debe indicar que la aplicación de la Raspberry Pi se ha desconectado si la conexión MQTT sigue disponible.
2. Cerrar el monitor mediante la X de su ventana o pulsar `Ctrl+C` en su terminal. La desconexión normal de MQTT no es un error.
3. Si se ha terminado definitivamente la sesión, apagar la Raspberry Pi desde la terminal SSH:

```bash
sudo poweroff
```

Esperar al apagado completo antes de retirar la alimentación. Si solo se quiere repetir la demostración, no apagar el equipo: basta con volver a ejecutar `python main.py`.

4. Si ya no se necesita el broker y no lo utilizan otras aplicaciones, detenerlo desde el portátil:

```bash
sudo systemctl stop mosquitto
```

## 2. Funcionamiento e interacciones

### 2.1. Modo signos a texto

La cámara captura imágenes y MediaPipe obtiene los 21 puntos anatómicos tridimensionales de una mano. A partir de ellos se calculan 91 características que alimentan un clasificador MLP. Se suavizan las puntuaciones de predicción para reducir cambios bruscos.

El sistema muestra la letra candidata, pero no la añade automáticamente al mensaje: el usuario debe confirmarla mediante un pulsador. Cuando no se detecta una mano válida, no se puede confirmar ninguna letra. El clasificador reconoce 22 letras estáticas; no interpreta frases completas ni signos dinámicos.

### 2.2. Modo voz a texto

El usuario inicia y detiene manualmente una sesión de escucha. `pw-record` captura audio del micrófono Bluetooth mediante PipeWire. Vosk procesa los bloques de audio y devuelve los fragmentos de texto reconocidos. Al detener la sesión se recupera también el resultado final pendiente.

El texto se acumula entre sesiones hasta que el usuario lo borra. La cámara no permanece capturando mientras se utiliza el modo de voz. No se implementa síntesis de voz ni reproducción automática del texto construido mediante signos.

### 2.3. Pulsadores

| Acción | Modo signos a texto | Modo voz a texto |
|---|---|---|
| B1 corta | Confirmar la letra candidata, si existe | Iniciar o detener la escucha |
| B1 larga | Introducir un espacio | Sin función |
| B2 corta | Borrar el último carácter | Borrar el texto completo, solo en reposo |
| B2 larga | Borrar el texto completo de signos | Sin función |
| B1 + B2 | Cambiar al modo voz | Cambiar al modo signos |

- Pulsación corta: duración inferior a 1 segundo.
- Pulsación larga: duración igual o superior a 1 segundo.
- Pulsación simultánea: diferencia entre inicios de pulsación de hasta 0,15 segundos, con ambos pulsadores activos. Tiene prioridad sobre las individuales.
- Antirrebote: 0,05 segundos. Intervalo de lectura: 0,01 segundos.

Las pulsaciones individuales se interpretan al soltar el botón. Durante la transición de modo se ignoran las acciones que requieren un modo activo. Los textos de ambos modos se conservan independientemente mientras el programa está en ejecución; no se guardan en disco.

### 2.4. LEDs

| Estado | LED verde | LED rojo |
|---|---|---|
| Sistema preparado o reconocimiento visual | Fijo | Apagado |
| Escucha de voz activa | Parpadeando | Apagado |
| Finalización de la escucha | Mantiene el parpadeo hasta terminar la sesión | Apagado |
| Error crítico comunicado al coordinador | Se apaga | Se enciende |
| Aplicación finalizada | Apagado | Apagado |

El LED rojo puede verse durante un intervalo muy breve, ya que el error crítico desencadena el cierre de la aplicación y ambos LEDs se apagan al liberar el hardware. No existe un parpadeo rojo para pulsaciones no válidas.

### 2.5. LCD físico y monitor gráfico

- **Signos:** primera fila con la letra candidata o el estado; segunda fila con los últimos 16 caracteres del mensaje.
- **Voz:** ambas filas muestran el texto reconocido; los mensajes de más de 32 caracteres se desplazan automáticamente, avanzando un carácter cada 0,4 segundos cuando no llegan nuevas instrucciones de pantalla.
- **Monitor:** reproduce las dos filas del LCD, muestra los textos completos de signos y voz, el modo, el estado y los indicadores de conexión.

La representación virtual reproduce deliberadamente el contenido del LCD físico, incluyendo su desplazamiento. Los paneles de texto completo permiten consultar la información sin la limitación de 16×2 caracteres. El monitor es de solo lectura y no controla los pulsadores ni los actuadores.

## 3. Hardware y conexiones

### 3.1. Componentes

| Componente | Configuración |
|---|---|
| Raspberry Pi 5 | 4 GB RAM, ARM64, Raspberry Pi OS de 64 bits, microSD de 32 GB |
| Alimentación | Fuente oficial USB-C de 27 W |
| Cámara USB | NexiGo N960E, `/dev/video0`, 640×480, 30 FPS solicitados, MJPEG |
| LCD | Grove 16×2 White on Blue V2.0, I²C, dirección `0x3E`, bus 1 |
| Pulsadores | Dos Grove Button, alimentación 3,3 V |
| LEDs | Uno rojo y uno verde |
| Audio | CMF Buds 2 por Bluetooth; captura mediante PipeWire |
| Portátil | CachyOS, NetworkManager, Mosquitto y monitor Tkinter |
| Red | Ethernet directa entre portátil y Raspberry Pi |

### 3.2. Cableado GPIO

El código utiliza numeración BCM; los pines físicos corresponden al conector de 40 pines de la Raspberry Pi.

| Componente | Señal | GPIO BCM | Pin físico |
|---|---|---:|---:|
| LCD | VCC 5 V | — | 2 |
| LCD | SDA | 2 | 3 |
| LCD | SCL | 3 | 5 |
| LCD | GND | — | 6 |
| B1 | VCC 3,3 V | — | 17 |
| B1 | Señal | 17 | 11 |
| B1 | GND | — | 9 |
| B2 | VCC 3,3 V | — | 1 |
| B2 | Señal | 27 | 13 |
| B2 | GND | — | 14 |
| LED rojo | Ánodo (con limitación de corriente) | 22 | 15 |
| LED rojo | Cátodo / GND | — | 20 |
| LED verde | Ánodo (con limitación de corriente) | 23 | 16 |
| LED verde | Cátodo / GND | — | 25 |

Los pulsadores utilizan `pull_up=False`; el cable blanco de cada Grove Button queda sin conectar. El LCD se controla con `smbus2` y los pulsadores y LEDs con `gpiozero` y `lgpio`.

La tabla documenta el montaje utilizado por el equipo, no una certificación eléctrica. Antes de reproducir el circuito, verificar que SDA y SCL respetan los niveles de 3,3 V de la Raspberry Pi (usar adaptación de nivel si el módulo eleva esas líneas a 5 V) y que cada LED dispone de limitación de corriente adecuada. No conectar ni modificar el cableado con la placa alimentada. No se han documentado mediciones eléctricas independientes de este montaje.

## 4. Arquitectura y concurrencia

### 4.1. Procesos y flujos de comunicación

```mermaid
flowchart TD
    subgraph PI["Raspberry Pi 5"]
        subgraph APP["Proceso Python: main.py"]
            P["Hilo pulsadores"] --> E["cola_eventos: Queue"]
            V["Hilo visión"] --> E
            A["Hilo voz"] --> E
            E --> M["Hilo principal: coordinador"]
            M --> Q["cola_lcd: Queue"]
            Q --> L["Hilo LCD"]
            L -->|Errores| E
            M -.->|Event| V
            M -.->|Event| A
            M -.->|evento_fin| P
            M -.->|evento_fin| L
            M --> C["Últimos mensajes MQTT: diccionario + Lock"]
            L --> C
            C <--> N["Hilo de red Paho MQTT"]
        end
        R["Proceso hijo: pw-record"] -->|Tubería stdout: PCM| A
    end
    subgraph PC["Portátil"]
        B["Proceso Mosquitto: broker"]
        subgraph GUI["Proceso Python: monitor.interfaz"]
            S["Hilo de red Paho MQTT"] --> U["cola_mensajes: Queue"]
            U --> T["Hilo principal Tkinter"]
        end
        B -->|MQTT TCP local| S
    end
    N <-->|MQTT TCP / Ethernet| B
```

La aplicación principal se ejecuta en un proceso Python. En el portátil se ejecutan otros dos procesos principales: el broker Mosquitto y el monitor gráfico. Durante una sesión de escucha se crea además el proceso auxiliar `pw-record`, que se detiene al finalizar la captura.

No se utilizan objetos de memoria compartida entre procesos. La comunicación entre la Raspberry Pi y el portátil se realiza mediante MQTT sobre TCP. La comunicación del proceso hijo `pw-record` con Python se realiza mediante una tubería. Las colas, eventos y el bloqueo son objetos compartidos **entre hilos del mismo proceso**.

### 4.2. Hilos de la aplicación principal

| Hilo | Responsabilidad |
|---|---|
| Principal (`main.py`) | Coordinar eventos, gestionar el modo y los mensajes, controlar los LEDs y ordenar actualizaciones del LCD |
| `hilo_pulsadores` | Leer los GPIO y detectar pulsaciones cortas, largas y simultáneas |
| `hilo_lcd` | Escribir en el LCD, gestionar el desplazamiento del texto y publicar sus filas |
| `hilo_vision` | Capturar fotogramas, detectar la mano y clasificar letras |
| `hilo_voz` | Gestionar el proceso de captura y reconocer voz con Vosk |
| Hilo interno de Paho | Gestionar la conexión, envío de mensajes y reconexión MQTT |

Hay cinco hilos de aplicación (principal y cuatro trabajadores explícitos), además del hilo de red de Paho. Las bibliotecas y el parpadeo de `gpiozero` pueden utilizar hilos internos adicionales; el número anterior no es un recuento de todos los hilos del sistema operativo.

### 4.3. Colas

| Cola | Productores | Consumidor | Contenido |
|---|---|---|---|
| `cola_eventos` | Pulsadores, visión, voz, LCD (errores); también el coordinador en una transición | Hilo principal | Tuplas `(tipo_evento, dato)` |
| `cola_lcd` | Hilo principal | Hilo LCD | Tuplas `("ESTATICO", (fila_1, fila_2))` o `("DESPLAZAMIENTO", texto)` |
| `cola_mensajes` | Hilo de red Paho del monitor | Hilo principal Tkinter | Tuplas `(topic, datos)` y avisos de conexión al broker |

Las colas de `queue.Queue` proporcionan la sincronización necesaria para entregar mensajes entre hilos sin acceder directamente al estado del consumidor. Ejemplos de eventos: `PULSACION_CORTA`, `PULSACION_LARGA`, `PULSACION_SIMULTANEA`, `LETRA_RECONOCIDA`, `TEXTO_RECONOCIDO`, `FIN_VISION`, `FIN_ESCUCHA`, `ERROR_VISION`, `ERROR_VOZ`, `ERROR_PULSADORES` y `ERROR_LCD`.

### 4.4. Eventos de sincronización

| Objeto `threading.Event` | Función |
|---|---|
| `evento_fin` | Solicitar la finalización de los cuatro trabajadores |
| `evento_inicio_vision` | Solicitar el inicio de una sesión de reconocimiento visual |
| `evento_vision` | Mantener activa o detener la sesión de visión |
| `evento_inicio_escucha` | Solicitar el inicio de una sesión de reconocimiento de voz |
| `evento_escucha` | Mantener activa o detener la sesión de escucha |

Los eventos de inicio indican que hay una nueva solicitud, mientras que los de actividad indican si la sesión debe continuar. Los hilos de visión y voz permanecen en espera cuando no están activos. No es necesario crear un hilo nuevo cada vez que se cambia de modo.

En una transición, el coordinador desactiva el trabajador correspondiente y espera `FIN_VISION` o `FIN_ESCUCHA` antes de activar el siguiente modo. Esto evita que ambos reconocimientos queden activos simultáneamente durante un cambio normal de modo.

### 4.5. Estado compartido y exclusión mutua

- `modo`, `letra_actual`, `texto_signos`, `estado_escucha` y `texto_voz` pertenecen al hilo principal. Los trabajadores envían resultados mediante `cola_eventos` en lugar de modificar estas variables directamente.
- El cliente MQTT y su diccionario `datos_usuario["mensajes"]` se utilizan desde el coordinador, el hilo LCD y las funciones de conexión de Paho. El `Lock` almacenado en `datos_usuario["bloqueo"]` protege el acceso al diccionario de últimos mensajes, incluida su republicación al reconectar.
- El bus I²C se inicializa antes de arrancar los trabajadores y, durante la ejecución, es el hilo LCD quien escribe en él. El coordinador lo cierra después de esperar al trabajador.
- En el monitor, los callbacks de MQTT introducen mensajes en `cola_mensajes`; solo el hilo principal de Tkinter actualiza sus widgets y su diccionario de estado. `ventana.after()` procesa hasta 100 mensajes cada 100 ms.

### 4.6. Justificación de las decisiones

Las operaciones de cámara, audio, GPIO, pantalla y red pueden implicar esperas de entrada/salida. Separarlas en hilos mantiene disponible el coordinador para recibir eventos y gestionar las interacciones. Las colas evitan que los trabajadores necesiten modificar el estado central; los eventos coordinan las sesiones y el cierre. La pantalla dispone de su propio hilo para que el desplazamiento no bloquee los pulsadores.

La arquitectura utiliza hilos por su adecuación a estas operaciones y por simplicidad. No se ha implementado `multiprocessing` para el reconocimiento ni se afirma que los hilos garanticen paralelismo de CPU en Python. El procesamiento de bibliotecas nativas puede utilizar sus propios recursos. El monitor se ejecuta en un proceso independiente del dispositivo físico.

### 4.7. Gestión de errores y cierre

Los trabajadores notifican los errores críticos al coordinador mediante `cola_eventos`. Ante un error crítico, el hilo principal informa del estado, detiene las sesiones y solicita la finalización. Ante `Ctrl+C` se inicia igualmente el cierre coordinado.

El bloque `finally` activa `evento_fin`, desactiva los reconocimientos, espera a los trabajadores con `join()` e intenta liberar los pulsadores, LEDs, bus I²C y cliente MQTT. Se han añadido protecciones de cierre en los módulos de audio, LCD, visión y MQTT.

La inicialización general de los recursos y el arranque de los hilos se realizan antes del bloque de gestión del bucle principal. Por diseño no se cubren exhaustivamente todos los fallos parciales de arranque ni posibles bloqueos indefinidos de dispositivos físicos. Esta limitación debe tenerse en cuenta en el diagnóstico.

## 5. Comunicación MQTT

Mosquitto se ejecuta en el portátil. La Raspberry Pi publica en `10.42.0.1:1883` y el monitor se suscribe al broker local `127.0.0.1:1883`. El cliente de Paho emplea `connect_async()` y `loop_start()` para gestionar la red en segundo plano.

| Topic | Datos JSON | Finalidad |
|---|---|---|
| `lse-assistant/lcd/estado` | `{"fila_1":"...","fila_2":"..."}` | Contenido real del LCD |
| `lse-assistant/signos/texto` | `{"texto":"HOLA"}` | Mensaje completo de signos |
| `lse-assistant/voz/texto` | `{"texto":"hola"}` | Mensaje completo de voz |
| `lse-assistant/sistema/estado` | `{"modo":"SIGNOS","estado":"RECONOCIENDO"}` | Modo y estado del sistema |
| `lse-assistant/sistema/conexion` | `{"conectado":true}` | Estado de conexión de la aplicación |

Los mensajes se publican con QoS 1 (entrega al menos una vez, con posibles duplicados) y `retain=True` (el broker conserva el último mensaje de cada topic mientras esté disponible según su configuración). Los mensajes contienen estados, no órdenes de control; volver a recibir el mismo estado no añade caracteres al texto.

El Last Will permite que el broker anuncie una desconexión inesperada de la Raspberry Pi una vez detectada. En un cierre normal la propia aplicación publica `{"conectado":false}` e intenta esperar su confirmación. Si el broker no está disponible, la aplicación continúa funcionando localmente, conserva en memoria el último mensaje de cada topic y trata de republicarlos al reconectar. No se trata de un registro persistente de todos los mensajes ni de una garantía de entrega ante cualquier fallo de red.

El monitor distingue la conexión con el broker de la conexión de la aplicación. Si se pierde la comunicación, conserva los últimos datos recibidos y avisa de que pueden estar desactualizados. La configuración de red es de laboratorio, sin TLS ni autenticación, y está limitada a las interfaces y el cortafuegos descritos más adelante.

## 6. Estructura del repositorio

```text
lse-assistant/
├── audio/
│   └── reconocimiento_voz.py
├── comunicaciones/
│   └── mqtt.py
├── hardware/
│   ├── lcd.py
│   ├── leds.py
│   └── pulsadores.py
├── modelos/
│   ├── hand_landmarker.task
│   ├── LICENSE_hand_landmarker.txt
│   ├── mlp_91.joblib
│   └── vosk-model-small-es-0.42/
├── monitor/
│   ├── interfaz.py
│   └── suscriptor.py
├── vision/
│   ├── caracteristicas.py
│   ├── clasificador.py
│   └── reconocimiento.py
├── .gitignore
├── config.py
├── main.py
├── README.md
└── requirements.txt
```

`main.py` contiene el coordinador; `config.py` centraliza los parámetros. Los entornos `.venv/` y `.venv_monitor/` se crean localmente y no se versionan. Los scripts de pruebas individuales y los documentos internos de desarrollo se conservan en copias previas o en el historial Git, no forman parte de la estructura de entrega prevista. La memoria académica de 2–3 páginas se entrega por separado.

## 7. Instalación y configuración inicial

Este apartado se utiliza para preparar los equipos desde cero o recuperar una instalación. **No repetir la instalación ni actualizar Python, el sistema operativo o las bibliotecas justo antes de la defensa si el entorno ya funciona.** Los comandos de instalación requieren conexión a Internet.

### 7.1. Raspberry Pi OS

Entorno validado durante el desarrollo: Raspberry Pi OS de 64 bits, Python 3.13.5 y acceso a los paquetes del sistema para `lgpio`.

En la Raspberry Pi, comprobar o instalar los componentes de sistema necesarios:

```bash
sudo apt update
sudo apt install git python3-venv python3-lgpio python3-gpiozero i2c-tools v4l-utils mosquitto-clients
```

El sistema debe disponer además de Bluetooth, PipeWire, WirePlumber y `pw-record` (`pipewire-bin`). Si faltan, instalarlos según la configuración de Raspberry Pi OS; en una instalación de tipo escritorio suelen estar disponibles. Verificar:

```bash
command -v bluetoothctl wpctl pw-record
python3 --version
python3 -c "import lgpio; print('lgpio disponible')"
```

Habilitar I²C desde `sudo raspi-config` → Interface Options → I2C. Si se solicita reinicio, realizarlo antes de la demostración. Habilitar SSH de forma análoga si no está activo y se dispone de acceso local a la placa.

Obtener el repositorio en `~/Proyectos/lse-assistant` (solo si no existe):

```bash
mkdir -p ~/Proyectos
cd ~/Proyectos
git clone https://github.com/iglesiasgorka/lse-assistant.git
cd lse-assistant
```

También puede utilizarse una copia local del código y los modelos de la entrega. Desde la raíz del proyecto, crear el entorno virtual y activar el acceso a `lgpio` del sistema:

```bash
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
```

Comprobación de importaciones, sin inicializar el hardware:

```bash
python -c "import gpiozero, lgpio, smbus2, vosk, cv2, mediapipe, numpy, sklearn, joblib, paho.mqtt.client; print('Dependencias disponibles')"
```

Las versiones fijadas para el clasificador y MQTT son `scikit-learn==1.9.1`, `joblib==1.6.0` y `paho-mqtt==2.2.0`. El resto de dependencias figura en `requirements.txt` sin fijar versión; una reinstalación futura puede necesitar comprobaciones de compatibilidad. No sustituir el clasificador ni actualizar estas versiones sin validar nuevamente el reconocimiento.

### 7.2. Portátil con CachyOS: monitor gráfico

El monitor se ha utilizado con Python del sistema 3.14.10, Tkinter y Paho MQTT 2.2.0. No necesita instalar Vosk, OpenCV, MediaPipe ni las dependencias GPIO. Se utiliza un entorno separado para evitar los problemas de renderizado de Tk observados con otro intérprete.

Instalar Mosquitto, Tk y la fuente utilizada si faltan (se presupone que Python y `uv` ya están instalados):

```bash
sudo pacman -S --needed mosquitto tk ttf-liberation
```

Si es necesario, instalar `uv` mediante el gestor de paquetes. Obtener el repositorio en `~/Projects/lse-assistant` si aún no existe:

```bash
mkdir -p ~/Projects
cd ~/Projects
git clone https://github.com/iglesiasgorka/lse-assistant.git
cd lse-assistant
```

Crear el entorno del monitor desde el Python del sistema:

```bash
uv venv --python /usr/bin/python .venv_monitor
uv pip install --python .venv_monitor/bin/python paho-mqtt==2.2.0
.venv_monitor/bin/python -c "import tkinter; import paho.mqtt.client; print('Monitor preparado')"
```

La prueba gráfica `.venv_monitor/bin/python -m tkinter` debe abrir una ventana de demostración de Tk; cerrarla antes de ejecutar el monitor. Estos comandos se ejecutan en el portátil dentro de la sesión gráfica, no por SSH en la Raspberry Pi.

### 7.3. Conexión Ethernet directa

Configuración utilizada durante las pruebas:

| Equipo / servicio | Valor |
|---|---|
| Interfaz Ethernet del portátil | `enp62s0` |
| Perfil de NetworkManager | IPv4 compartida (`shared`) |
| IP del portátil | `10.42.0.1/24` |
| IP de la Raspberry Pi durante las pruebas | `10.42.0.20` |
| Hostname de la Raspberry Pi | `arqui-rpi.local` |
| Usuario SSH | `pi` |
| Puerto MQTT | `1883/TCP` |

NetworkManager comparte la conexión del portátil y asigna una IP a la Raspberry Pi por DHCP. La conexión local puede funcionar sin acceso a Internet. Para verificar el perfil existente:

```bash
nmcli connection show --active
nmcli -g GENERAL.CONNECTION device show enp62s0
```

Si hay que reconstruir la conexión, identificar primero el perfil Ethernet existente y configurar su método IPv4 como `shared` desde `nmtui` (Edit a connection → perfil Ethernet → IPv4 CONFIGURATION → Shared). No crear un perfil duplicado si ya existe uno funcional.

Solo si no existe un perfil adecuado, puede crearse uno nuevo en el portátil:

```bash
sudo nmcli connection add type ethernet ifname enp62s0 con-name RPi-Directa ipv4.method shared
sudo nmcli connection up RPi-Directa
```

Después verificar la IP del portátil, la dirección asignada a la Pi y el acceso SSH. Si el nombre de la interfaz o la subred cambia, adaptar los comandos, las direcciones de Mosquitto y `BROKER_MQTT` de `config.py` según corresponda.

### 7.4. Configuración de Mosquitto en el portátil

La instalación validada utiliza Mosquitto 2.1.2. En `/etc/mosquitto/mosquitto.conf` se añadieron dos listeners, uno local y otro en la interfaz Ethernet. No añadirlos por duplicado si ya están definidos.

Para una configuración nueva, guardar primero una copia del archivo y editarlo:

```bash
sudo cp -n /etc/mosquitto/mosquitto.conf /etc/mosquitto/mosquitto.conf.bak
sudoedit /etc/mosquitto/mosquitto.conf
```

Configuración de laboratorio para la versión utilizada:

```conf
# Conexion local del monitor MQTT
listener 1883 127.0.0.1
listener_allow_anonymous true

# Conexion Ethernet con la Raspberry Pi
listener 1883 10.42.0.1
listener_allow_anonymous true
```

Verificar que no existan otros listeners incompatibles. En otras versiones de Mosquitto puede variar la sintaxis de las opciones por listener; consultar `man mosquitto.conf` si el servicio rechaza la configuración. La IP `10.42.0.1` debe existir antes de arrancar el servicio.

En el portátil con UFW activo, la regla utilizada para autorizar exclusivamente la Pi en la interfaz Ethernet es:

```bash
sudo ufw allow in on enp62s0 from 10.42.0.20 to 10.42.0.1 port 1883 proto tcp
sudo ufw status numbered
```

Esta regla ya está creada en el portátil del proyecto. No desactivar el cortafuegos ni abrir el puerto a toda la red. Si DHCP cambia la IP de la Pi, ajustar la regla a la nueva dirección comprobada y retirar la antigua si ya no es necesaria.

Con la red Ethernet activa:

```bash
sudo systemctl restart mosquitto
systemctl is-active mosquitto
ss -ltn | grep ':1883'
```

Prueba MQTT opcional, con la aplicación principal detenida:

En una terminal del portátil:

```bash
mosquitto_sub -h 127.0.0.1 -t 'lse-assistant/prueba' -q 1 -v
```

En la Raspberry Pi por SSH:

```bash
mosquitto_pub -h 10.42.0.1 -t 'lse-assistant/prueba' -q 1 -m 'Conexion correcta'
```

La terminal del portátil debe recibir `lse-assistant/prueba Conexion correcta`. Cerrar el suscriptor de prueba con `Ctrl+C`. El topic de diagnóstico no modifica ninguno de los cinco topics de estado de la aplicación.

### 7.5. Bluetooth y audio

Los auriculares ya están emparejados en la Raspberry Pi utilizada para la defensa. Para recuperar un emparejamiento, colocar los auriculares en modo de emparejamiento y utilizar `bluetoothctl`:

```text
bluetoothctl
power on
agent on
default-agent
scan on
```

Cuando aparezcan los CMF Buds 2, identificar su dirección. Para los auriculares del montaje:

```text
pair 3C:B0:ED:F4:4A:E1
trust 3C:B0:ED:F4:4A:E1
connect 3C:B0:ED:F4:4A:E1
scan off
quit
```

Si ya están emparejados, basta con `bluetoothctl connect 3C:B0:ED:F4:4A:E1`. Si se utilizan otros auriculares, sustituir esta dirección por la correspondiente; no es un parámetro del código Python.

Comprobar el micrófono mediante `wpctl status`. El audio de reconocimiento se captura a 16000 Hz, mono, PCM de 16 bits (`s16`). La aplicación usa la fuente predeterminada de PipeWire.

## 8. Resolución de problemas

Utilizar los diagnósticos de este apartado únicamente cuando aparezca una incidencia. No cambiar una configuración funcional durante la defensa sin necesidad. Los comandos de hardware que abren dispositivos deben ejecutarse con la aplicación detenida.

### 8.1. SSH o red Ethernet no funcionan

En el portátil:

```bash
nmcli device status
ip -4 addr show dev enp62s0
ip neigh show dev enp62s0
ping -c 4 10.42.0.20
```

Comprobar que la Pi está encendida, que el cable está conectado y que el perfil IPv4 compartido está activo. Si no responde el hostname pero se conoce su IP, utilizar `ssh pi@10.42.0.20` (o la dirección actual comprobada). Si se dispone de acceso local a la Pi, `hostname -I` permite confirmar su IP y `systemctl status ssh` permite comprobar el servicio SSH.

Si la Pi cambia de IP, revisar la regla UFW de MQTT. No aceptar una clave SSH cambiada sin verificar primero la identidad del equipo. Si el cambio se debe a una reinstalación confirmada, gestionar la clave anterior en `known_hosts` antes de reconectar.

### 8.2. Mosquitto no arranca o el monitor no recibe información

En el portátil:

```bash
systemctl status mosquitto --no-pager
sudo journalctl -u mosquitto -n 50 --no-pager
ss -ltn | grep ':1883'
sudo ufw status numbered
```

Comprobar que el portátil tiene `10.42.0.1`, que las dos escuchas están activas y que el cortafuegos permite el tráfico de la Pi. Si se inició Mosquitto antes de conectar Ethernet, activar la red y reiniciar el servicio.

Para observar los mensajes reales de la aplicación desde una terminal adicional del portátil:

```bash
mosquitto_sub -h 127.0.0.1 -t 'lse-assistant/#' -q 1 -v
```

Cerrar esta comprobación con `Ctrl+C`. Si el monitor se conecta pero no recibe estados nuevos, verificar que la Raspberry Pi muestra `Conexion MQTT establecida`. Si el broker está caído, el reconocimiento y el LCD físico pueden seguir funcionando. Al recuperar el broker, Paho intenta reconectar y se republican los últimos estados.

No interpretar un mensaje retenido como una prueba de conexión actual: comprobar los indicadores y provocar una actualización real, por ejemplo confirmando una letra.

### 8.3. Vosk no recibe audio o se usa el micrófono equivocado

En la Raspberry Pi:

```bash
bluetoothctl info 3C:B0:ED:F4:4A:E1
bluetoothctl connect 3C:B0:ED:F4:4A:E1
wpctl status
```

Comprobar que `Connected` es `yes` y que la fuente predeterminada pertenece a los auriculares. Si es necesario cambiarla, utilizar el identificador real que aparece en `Sources`:

```bash
wpctl set-default ID_DE_LA_FUENTE
```

`ID_DE_LA_FUENTE` es un marcador: sustituirlo por el número mostrado por `wpctl status`; no es un ID fijo entre sesiones.

Si la fuente está silenciada, puede reactivarse con `wpctl set-mute @DEFAULT_AUDIO_SOURCE@ 0`. Si solo existe una salida de audio Bluetooth, revisar el perfil de los auriculares y seleccionar uno que permita micrófono (HFP/HSP), además de comprobar que WirePlumber y PipeWire están activos:

```bash
systemctl --user status pipewire wireplumber --no-pager
```

Para comprobar la captura sin Vosk, con `main.py` detenido:

```bash
pw-record --rate=16000 --channels=1 --format=s16 /tmp/lse-audio.wav
```

Hablar unos segundos y pulsar `Ctrl+C`. Puede escucharse la grabación mediante `pw-play /tmp/lse-audio.wav` y eliminarse después con `rm /tmp/lse-audio.wav`. Si el audio no se oye, solucionar primero el problema de captura o reproducción. No es necesario reinstalar el modelo Vosk.

### 8.4. Cámara o LCD no disponibles

**Cámara — Raspberry Pi:**

```bash
lsusb
v4l2-ctl --list-devices
ls -l /dev/video*
```

Si no aparece la cámara, comprobar su conexión USB. Si cambia el índice de vídeo, comprobar qué dispositivo corresponde a la captura de la NexiGo antes de modificar `DISPOSITIVO_CAMARA` en `config.py`. No abrir la cámara con otras aplicaciones mientras el reconocimiento visual está activo.

Si la detección de letras es deficiente, comprobar primero la iluminación, el enfoque, la posición de la mano y que se está mostrando una de las 22 letras admitidas. Esperar a que se estabilice la predicción antes de confirmarla.

**LCD — Raspberry Pi:**

```bash
ls -l /dev/i2c-1
i2cdetect -y 1
```

Ejecutar el escaneo solo con la aplicación detenida y sobre el bus del montaje conocido. La pantalla debe aparecer en `0x3E`. Si no aparece, comprobar I²C, alimentación y cableado con la placa apagada antes de manipular las conexiones. No probar direcciones al azar ni conectar señales de 5 V directamente a GPIO de 3,3 V.

### 8.5. Python, entornos virtuales y monitor

| Incidencia | Acción |
|---|---|
| `ModuleNotFoundError: config` al lanzar el monitor | Ejecutar desde la raíz con `python -m monitor.interfaz`, no `python monitor/interfaz.py` |
| No se encuentra `lgpio` | Usar `.venv` de la Raspberry Pi con `--system-site-packages` y el paquete de sistema instalado |
| No se encuentra un modelo | Ejecutar desde la raíz del repositorio y comprobar que `modelos/` contiene los archivos requeridos |
| Problemas con Tkinter, XCB o fuentes | Usar `.venv_monitor` creado con `/usr/bin/python` y comprobar que `tk` y Liberation Sans están disponibles |
| Error de terminal `xterm-kitty` por SSH | Si el terminal remoto no reconoce ese tipo, ejecutar `export TERM=xterm-256color` en la sesión SSH |
| Error al cerrar con `Ctrl+C` | Esperar el cierre normal; consultar la salida para distinguir una interrupción de un fallo real |

Para comprobar el intérprete activo:

```bash
python --version
python -c "import sys; print(sys.executable)"
```

En la Raspberry Pi debe apuntar al entorno `.venv`; en el monitor, a `.venv_monitor`.

### 8.6. Reiniciar la aplicación o investigar un cierre inesperado

Consultar el error mostrado en la terminal SSH. Si aparece `ERROR_VISION`, `ERROR_VOZ`, `ERROR_PULSADORES` o `ERROR_LCD`, revisar el componente correspondiente antes de volver a ejecutar la aplicación. El LED rojo puede apagarse rápidamente por el cierre de recursos.

Si una ejecución anterior parece seguir activa, comprobar los procesos en la Pi:

```bash
pgrep -af 'main.py|pw-record'
```

Identificar el proceso correcto y finalizarlo normalmente desde su terminal antes de iniciar una nueva instancia. No ejecutar dos coordinadores simultáneamente: podrían competir por la cámara, GPIO, micrófono y LCD. Evitar el cierre forzado salvo como último recurso, porque omite la limpieza normal.

## 9. Parámetros y mantenimiento

Los principales valores configurables están en `config.py`:

| Parámetro | Valor actual | Finalidad |
|---|---:|---|
| `DIRECCION_LCD` / `BUS_I2C` | `0x3E` / `1` | Dirección y bus del LCD |
| `COLUMNAS_LCD` / `FILAS_LCD` | `16` / `2` | Dimensiones de pantalla |
| `INTERVALO_DESPLAZAMIENTO_LCD` | `0.4` s | Velocidad del desplazamiento |
| `TIEMPO_ANTIRREBOTE` | `0.05` s | Filtrado de rebotes |
| `TIEMPO_PULSACION_LARGA` | `1.0` s | Umbral de pulsación larga |
| `INTERVALO_LECTURA_PULSADORES` | `0.01` s | Periodo de lectura |
| `VENTANA_PULSACION_SIMULTANEA` | `0.15` s | Detección conjunta de B1 y B2 |
| `DISPOSITIVO_CAMARA` | `/dev/video0` | Dispositivo de captura |
| `ANCHO_CAMARA` / `ALTO_CAMARA` | `640` / `480` | Resolución solicitada |
| `FPS_CAMARA` | `30` | FPS solicitados a la cámara |
| `ESPEJO_CAMARA` | `True` | Inversión horizontal de la imagen |
| `ALFA_SUAVIZADO` | `0.35` | Peso de la predicción nueva en el suavizado |
| `FRECUENCIA_MUESTREO` / `CANALES_AUDIO` | `16000` / `1` | Formato de captura de voz |
| `FORMATO_AUDIO` | `s16` | PCM de 16 bits |
| `TAMANO_BLOQUE_AUDIO` | `8000` bytes | Máximo de bytes por lectura de audio |
| `INTERVALO_LECTURA_AUDIO` | `0.1` s | Espera máxima de `select` |
| `TIEMPO_CIERRE_AUDIO` | `2.0` s | Espera antes de forzar el cierre de `pw-record` |
| `BROKER_MQTT` | `10.42.0.1` | Dirección del broker desde la Pi |
| `BROKER_MQTT_LOCAL` | `127.0.0.1` | Dirección desde el monitor |
| `PUERTO_MQTT` / `KEEPALIVE_MQTT` | `1883` / `60` s | Parámetros de conexión |

### 9.1. Dónde realizar modificaciones durante la defensa

| Cambio solicitado | Archivo |
|---|---|
| Duración de pulsaciones, velocidad del LCD, cámara o broker | `config.py` |
| Acción de un pulsador, cambio de modo o estado de los LEDs | `main.py` |
| Detección de pulsaciones | `hardware/pulsadores.py` |
| Formato de escritura o desplazamiento del LCD | `hardware/lcd.py` |
| Procesamiento de voz y captura de audio | `audio/reconocimiento_voz.py` |
| Captura y detección de la mano | `vision/reconocimiento.py` |
| Suavizado y selección de la predicción | `vision/clasificador.py` |
| Características de entrada al modelo | `vision/caracteristicas.py` (no modificar sin verificar la compatibilidad con el entrenamiento) |
| Formato de mensajes y publicación | `comunicaciones/mqtt.py` |
| Suscripciones MQTT | `monitor/suscriptor.py` |
| Apariencia e intervalo de actualización del monitor | `monitor/interfaz.py` |

### 9.2. Comprobación de la versión y sincronización

Antes de la defensa, verificar en ambos repositorios, desde sus respectivas raíces:

```bash
git status --short
git rev-parse --short HEAD
```

El estado debe estar limpio y el identificador del commit debe coincidir entre portátil y Raspberry Pi. Si la versión final aún no está sincronizada y los cambios locales están guardados, actualizar desde la Raspberry Pi con la aplicación detenida:

```bash
cd ~/Proyectos/lse-assistant
git pull --ff-only
```

No ejecutar `git pull` justo antes de la defensa si ya se está utilizando la versión comprobada.

Para revisar la sintaxis sin ejecutar los módulos ni crear archivos `.pyc`, desde el repositorio:

```bash
.venv/bin/python -c "import ast; from pathlib import Path; [ast.parse(p.read_text(), filename=str(p)) for p in Path('.').rglob('*.py') if not any(d.startswith('.') for d in p.parts)]; print('Sintaxis correcta')"
git diff HEAD --check
```

Esta comprobación no valida importaciones, hardware, concurrencia ni funcionamiento real; debe complementarse con la demostración funcional. Si no se dispone del entorno `.venv` en el portátil, puede utilizarse el intérprete de `.venv_monitor` para esta comprobación estática.

## 10. Modelos y referencias

### 10.1. MediaPipe Hand Landmarker

- Desarrollador: Google.
- Modelo preentrenado de detección de manos, versión 1, formato TASK Float16.
- Archivo: `modelos/hand_landmarker.task`.
- Licencia: Apache 2.0; se incluye `modelos/LICENSE_hand_landmarker.txt`.
- Documentación: <https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker>.
- Descarga original: <https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task>.

El modelo proporciona 21 puntos tridimensionales de la mano. No realiza por sí mismo el reconocimiento de letras LSE.

### 10.2. Clasificador del alfabeto dactilológico

- Modelo MLP propio, entrenado durante la fase experimental mediante scikit-learn.
- 91 características de entrada, capas ocultas de 64 y 32 neuronas y 22 clases de salida.
- Características: 63 coordenadas normalizadas, 5 medidas de extensión, 5 de flexión, 4 distancias del pulgar, 4 distancias entre otros dedos, 3 componentes de la normal de la palma, 5 alturas respecto al plano de la palma y 2 distancias adicionales entre dedos.
- Letras admitidas: **A, B, C, D, E, F, G, H, I, K, L, M, N, O, P, Q, R, S, T, U, W, X**.
- Archivo: `modelos/mlp_91.joblib`.
- Dataset de origen: `landmarks.csv` v1.0, autor Oscar de Simone Benítez, repositorio <https://github.com/Oscar-DSB/lse-vision-artificial>.
- Entrenamiento realizado a partir de 14.690 muestras tras la curación de datos. Se distribuye el clasificador entrenado, no el CSV original.

El proyecto original del dataset declara licencia MIT; no se ha confirmado el alcance específico de esa licencia sobre el dataset ni los permisos aplicables al modelo derivado. La atribución no sustituye a la comprobación de dichos permisos antes de redistribuirlo fuera del ámbito autorizado.

Las puntuaciones del clasificador se suavizan mediante una media exponencial de peso `0.35` para el resultado nuevo. No se aplica un umbral adicional de confianza para aceptar automáticamente una letra: el usuario confirma manualmente la candidata. Las puntuaciones no deben interpretarse como una garantía de acierto.

### 10.3. Vosk

- Modelo: `vosk-model-small-es-0.42`.
- Autor: AC Technologies LLC.
- Versión 0.42, modelo ligero de reconocimiento de voz en castellano.
- Licencia: Apache 2.0. Se conservan el README y la licencia originales.
- Ubicación: `modelos/vosk-model-small-es-0.42/`.
- Fuente: <https://alphacephei.com/vosk/models>.

Los tres modelos se incluyen en el repositorio para facilitar la ejecución local. No es necesario descargarlos en cada arranque.

### 10.4. Tecnologías y material de referencia

Python (`threading`, `queue`, `subprocess` y `select`), GPIO Zero, SMBus2, OpenCV, MediaPipe, NumPy, scikit-learn, Joblib, Vosk, PipeWire, Paho MQTT, Mosquitto y Tkinter. Se han utilizado como referencia los materiales de concurrencia, Raspberry Pi y MQTT de la asignatura, así como la documentación de las bibliotecas.

Se ha empleado IA generativa como apoyo al diseño, programación, experimentación, revisión y resolución de problemas. La memoria académica identificará las herramientas de IA utilizadas por el equipo y detallará su aportación real, diferenciándolas de los modelos de reconocimiento integrados en la aplicación.

## 11. Validación y limitaciones

Durante el desarrollo se han realizado pruebas individuales y de integración de la cámara, el clasificador, la captura y reconocimiento de voz, pulsadores, LEDs, LCD, comunicación entre hilos y MQTT. También se ha comprobado el funcionamiento conjunto de los componentes, la recepción de mensajes retenidos y la recuperación tras detener y reiniciar el broker. Las pruebas individuales se conservan en versiones anteriores del repositorio.

Se ha revisado el código para reducir duplicidades, unificar la notificación de errores de los trabajadores y mejorar la liberación de recursos. La comprobación de sintaxis es independiente de las pruebas físicas. Se recomienda repetir la secuencia completa del apartado 1 con el commit definitivo en ambos dispositivos antes de la defensa.

Limitaciones del proyecto:

- Solo reconoce 22 letras estáticas; no reconoce J, Ñ, V, Y ni Z en el modelo actual y no traduce la LSE completa.
- La precisión depende de las condiciones de iluminación, posición, enfoque y de la similitud entre letras. No se ha demostrado una generalización exhaustiva a distintos usuarios.
- El reconocimiento de voz puede cometer errores, especialmente con ruido ambiental o una fuente de audio inadecuada.
- La pantalla física tiene 16×2 caracteres y su representación virtual conserva esa misma limitación; el monitor muestra además los textos completos.
- El monitor requiere una sesión gráfica de escritorio y el broker local. No es una interfaz web.
- La comunicación MQTT de laboratorio no utiliza autenticación ni cifrado; los mensajes se mantienen en memoria y pueden permanecer retenidos en el broker. No está destinada a redes públicas ni a información sensible.
- No se garantiza la recuperación automática ante todos los fallos físicos, bloqueos del hardware o errores durante la inicialización.

El proyecto prioriza la integración funcional, la arquitectura concurrente, la comunicación entre dispositivos y la comprensión del código, dentro del alcance definido para la asignatura.
