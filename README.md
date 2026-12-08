# 🐱 Tamagotchi Wilson Goku

## Información académica

- **Universidad:** Universidad Nacional de Loja
- **Facultad:** Facultad de la Energía, las Industrias y los Recursos Naturales No Renovables (en la propuesta: Recursos No Renovables).
- **Carrera:** Computación
- **Asignatura:** Arquitectura de Ordenadores
- **Proyecto:** Diseño e implementación de una mascota virtual portátil mediante un microcontrolador ESP32-C6 SuperMini con arquitectura RISC-V.

### Integrantes

- Emily Salas
- Sherman Abarca
- Diyer Torres
- Jefferson Sarango
- Irvin Armijos

## Objetivo

Implementar una mascota virtual portátil mediante un microcontrolador ESP32-C6 SuperMini, integrando el procesamiento de instrucciones, la gestión de memoria y la comunicación con periféricos de entrada y salida para garantizar su funcionamiento e interacción con el usuario.

## Descripción y alcance

Wilson Goku es un sistema embebido que permite visualizar y cuidar una mascota virtual mediante una pantalla OLED y pulsadores físicos. El proyecto aplica conceptos de arquitectura de ordenadores a un dispositivo interactivo autónomo, sin servicios en la nube ni aplicaciones móviles.

El alcance final incluye una interfaz gráfica, controles físicos, actividades de cuidado, minijuegos y almacenamiento persistente. El prototipo actual implementa la lógica básica de cuidado y navegación; los minijuegos reales y el montaje definitivo quedan pendientes.

### Procesos principales

1. Visualizar el estado y las necesidades de la mascota virtual.
2. Navegar por los menús y seleccionar actividades mediante controles físicos.
3. Realizar actividades de cuidado para mantener el bienestar de la mascota.
4. Actualizar el estado y comportamiento según las interacciones del usuario.
5. Guardar y recuperar el progreso después de apagar o reiniciar el dispositivo.

## Funcionalidades

| Funcionalidad | Descripción |
| --- | --- |
| Interfaz gráfica | Nombre Wilson Goku, gato y barras de necesidades. |
| Animación | Parpadeo y movimiento de la cola. |
| Alimentación | Disminuye el hambre. |
| Descanso | Recupera energía. |
| Juego básico | Aumenta felicidad y consume energía; todavía no es un minijuego. |
| Higiene | Permite limpiar a la mascota. |
| Caricias | Aumentan la felicidad. |
| Menús | Navegación principal, contextual y pantalla de estadísticas. |
| Persistencia | Guardado manual y recuperación de estadísticas mediante `wilson.json`. |
| Necesidades dinámicas | Actualización periódica de hambre, energía, felicidad e higiene. |

## Materiales y herramientas

| Hardware | Cantidad |
| --- | ---: |
| ESP32-C6 SuperMini | 1 |
| Pantalla OLED SSD1306 I2C, 128 × 64 | 1 |
| Pulsadores normalmente abiertos de dos patas | 8 |
| Protoboard | 1 |
| Cables Dupont | 30|
| Cable USB-C de datos | 1 |
| Placa perforada (montaje definitivo) | 1 |

Herramientas previstas: cautín, estaño y multímetro.

### Software utilizado en el prototipo

- MicroPython: ejecución de la lógica en el microcontrolador.
- `mpremote`: consola, pruebas y transferencia de archivos.
- `esptool`: instalación y respaldo del firmware.
- `ssd1306`: controlador de la pantalla OLED.
- Git y GitHub: control de versiones.
- CachyOS Linux: entorno de desarrollo utilizado.

**Nota sobre la propuesta académica:** inicialmente se planteó Rust, Cargo, espflash y SDL2. Para el prototipo actual se eligió MicroPython; la emulación SDL2 no forma parte de esta implementación.

## Arquitectura del sistema

```mermaid
flowchart TD
    B[8 pulsadores] -->|GPIO| C[ESP32-C6 / CPU RISC-V]
    C <-->|Datos temporales| R[SRAM]
    C <-->|Programa y progreso| F[Memoria flash]
    C -->|Bus I2C| O[OLED SSD1306]
    U[USB-C] --> C
```

| Componente | Función |
| --- | --- |
| CPU RISC-V de 32 bits, 160 MHz | Ejecuta instrucciones y procesa las interacciones. |
| SRAM | Almacena variables, objetos y búfer gráfico durante la ejecución. |
| Flash de 4 MiB | Conserva firmware, programa y datos guardados. |
| GPIO | Recibe las entradas digitales de los pulsadores. |
| I2C | Transmite datos gráficos a la pantalla OLED. |

El búfer monocromático de la pantalla requiere `128 × 64 / 8 = 1024 bytes` (1 KiB), sin contar la memoria adicional del controlador y del intérprete.

## Conexiones eléctricas

### Pantalla OLED

| OLED | ESP32-C6 |
| --- | --- |
| VCC | 3V3 |
| GND | GND |
| SDA | GPIO4 |
| SCL | GPIO7 |

Bus I2C configurado a 100 kHz; el programa detecta las direcciones `0x3C` y `0x3D`.

### Pulsadores

| Control | GPIO | Función |
| --- | ---: | --- |
| Arriba | 14 | Subir / consultar estado |
| Abajo | 18 | Bajar / abrir acciones |
| Izquierda | 20 | Navegar / mover mascota |
| Derecha | 19 | Navegar / mover mascota |
| A | 1 | Confirmar / acariciar |
| B | 0 | Regresar |
| Menú 1 | 3 | Menú principal |
| Menú 2 | 2 | Menú contextual |

Cada pulsador conecta su GPIO a GND al presionarlo. Se utiliza `Pin.PULL_UP`: liberado = 1, presionado = 0. Todos comparten GND. Desconectar la alimentación antes de modificar el cableado. No mantener pulsadores presionados durante el arranque.

La asignación corresponde al código del prototipo. Actualmente se han conectado cuatro pulsadores; falta verificar el conjunto completo. Los restantes pueden añadirse sin modificar el código si se respeta esta distribución.

## Estructura del repositorio

```text
Tamagotchi_WilsonGoku/
├── prototipo/
│   ├── main.py          # Programa principal
│   └── test_botones.py  # Prueba de entradas GPIO
├── .gitignore
└── README.md
```

El controlador SSD1306 se instala en la ESP32. El archivo `wilson.json` se genera al guardar el progreso y no debe versionarse.

## Instalación y ejecución

### 1. Preparar el entorno (CachyOS / Arch Linux)

```bash
sudo pacman -S --needed python python-pipx git
pipx ensurepath
pipx install mpremote
pipx install esptool
sudo usermod -aG uucp "$USER"
```

Cerrar sesión y volver a entrar para aplicar los permisos y cambios de PATH. Se requiere tener instalado el [firmware MicroPython para ESP32-C6](https://micropython.org/download/ESP32_GENERIC_C6/). Si ya funciona la consola REPL, no es necesario reinstalarlo.

### 2. Clonar el repositorio

```bash
git clone https://github.com/shermanabarca2008-source/Tamagotchi_WilsonGoku.git
cd Tamagotchi_WilsonGoku
```

### 3. Detectar la placa e instalar el controlador

```bash
find /dev -maxdepth 1 -name 'ttyACM*'
mpremote connect /dev/ttyACM0 mip install ssd1306
```

Sustituir `/dev/ttyACM0` si el puerto detectado es diferente.

### 4. Probar los pulsadores

```bash
mpremote connect /dev/ttyACM0 run prototipo/test_botones.py
```

Presionar y liberar cada botón. Finalizar con `Ctrl+C`.

### 5. Ejecutar la mascota

```bash
mpremote connect /dev/ttyACM0 run prototipo/main.py
```

### 6. Instalar el programa para arranque automático

Detener la prueba con `Ctrl+C` y ejecutar:

```bash
mpremote connect /dev/ttyACM0 fs cp prototipo/main.py :main.py
mpremote connect /dev/ttyACM0 reset
```

## Pruebas previstas

| Prueba | Resultado esperado |
| --- | --- |
| Comunicación I2C | Detectar y visualizar información en la OLED. |
| Entrada GPIO | Identificar cada pulsación correctamente. |
| Navegación | Seleccionar opciones y regresar a la pantalla principal. |
| Cuidados | Actualizar las necesidades dentro del rango 0–100. |
| Persistencia | Recuperar las estadísticas guardadas tras reiniciar. |
| Arranque | Ejecutar automáticamente `main.py` desde flash. |
