# ==========================================
# WILSON GOKU - Mascota virtual v0.2
# ESP32-C6 SuperMini
# MicroPython - SSD1306 128x64
# ==========================================

from machine import Pin, SoftI2C
from time import sleep_ms, ticks_ms, ticks_diff
import ssd1306
import json
import gc

# 1. CONFIGURACION DE PANTALLA

i2c = SoftI2C(
    sda=Pin(4),
    scl=Pin(7),
    freq=100000
)

direcciones = i2c.scan()

if 0x3C in direcciones:
    direccion = 0x3C
elif 0x3D in direcciones:
    direccion = 0x3D
else:
    raise RuntimeError("OLED no detectada")

oled = ssd1306.SSD1306_I2C(
    128, 64, i2c, addr=direccion
)

# 2. CONFIGURACION DE BOTONES

botones = {
    "UP": Pin(14, Pin.IN, Pin.PULL_UP),
    "DOWN": Pin(18, Pin.IN, Pin.PULL_UP),
    "LEFT": Pin(20, Pin.IN, Pin.PULL_UP),
    "RIGHT": Pin(19, Pin.IN, Pin.PULL_UP),
    "A": Pin(1, Pin.IN, Pin.PULL_UP),
    "B": Pin(0, Pin.IN, Pin.PULL_UP),
    "MENU1": Pin(3, Pin.IN, Pin.PULL_UP),
    "MENU2": Pin(2, Pin.IN, Pin.PULL_UP)
}

# Variables para eliminar rebotes mecanicos
estables = {}
lecturas = {}
cambios = {}

for nombre, pin in botones.items():
    estables[nombre] = pin.value()
    lecturas[nombre] = pin.value()
    cambios[nombre] = ticks_ms()

# 3. ESTADO DE LA MASCOTA

mascota = {
    "hambre": 20,
    "energia": 100,
    "felicidad": 80,
    "higiene": 90
}

pantalla = "inicio"
seleccion = 0
fotograma = 0
posicion = 0

mensaje = "Estoy feliz!"
inicio_mensaje = ticks_ms()

menu_principal = [
    "Alimentar",
    "Dormir",
    "Jugar",
    "Limpiar",
    "Acariciar",
    "Estado",
    "Guardar",
    "Volver"
]

menu_contextual = [
    "Acariciar",
    "Limpiar",
    "Volver"
]

# 4. PERSISTENCIA DE DATOS

def limitar(valor):
    return max(0, min(100, valor))


def cargar_estado():
    try:
        with open("wilson.json", "r") as archivo:
            datos = json.load(archivo)

        for clave in mascota:
            mascota[clave] = limitar(
                int(datos.get(clave, mascota[clave]))
            )

    except (OSError, ValueError, TypeError):
        pass


def guardar_estado():
    try:
        with open("wilson.json", "w") as archivo:
            json.dump(mascota, archivo)

        return True

    except OSError:
        return False


def notificar(texto):
    global mensaje, inicio_mensaje

    mensaje = texto
    inicio_mensaje = ticks_ms()


# 5. ACCIONES DE CUIDADO

def realizar_accion(accion):

    global pantalla

    if accion == "Alimentar":

        mascota["hambre"] = limitar(
            mascota["hambre"] - 25
        )

        notificar("Que rico!")

    elif accion == "Dormir":

        mascota["energia"] = limitar(
            mascota["energia"] + 30
        )

        notificar("Descanse bien!")

    elif accion == "Jugar":

        if mascota["energia"] < 10:
            notificar("Estoy cansado!")
        else:
            mascota["felicidad"] = limitar(
                mascota["felicidad"] + 20
            )

            mascota["energia"] = limitar(
                mascota["energia"] - 10
            )

            mascota["hambre"] = limitar(
                mascota["hambre"] + 5
            )

            notificar("Que divertido!")

    elif accion == "Limpiar":

        mascota["higiene"] = limitar(
            mascota["higiene"] + 30
        )

        notificar("Estoy limpio!")

    elif accion == "Acariciar":

        mascota["felicidad"] = limitar(
            mascota["felicidad"] + 10
        )

        notificar("Miau!")

    elif accion == "Estado":

        pantalla = "estado"
        return

    elif accion == "Guardar":

        if guardar_estado():
            notificar("Datos guardados")
        else:
            notificar("Error al guardar")

    pantalla = "inicio"


# 6. LECTURA DE BOTONES CON ANTIRREBOTE

def leer_botones():

    ahora = ticks_ms()

    for nombre, pin in botones.items():

        valor = pin.value()

        if valor != lecturas[nombre]:
            lecturas[nombre] = valor
            cambios[nombre] = ahora

        if ticks_diff(ahora, cambios[nombre]) >= 30:

            if valor != estables[nombre]:

                estables[nombre] = valor

                if valor == 0:
                    return nombre

    return None


# 7. NAVEGACION ENTRE PANTALLAS

def controlar(boton):

    global pantalla, seleccion, posicion

    if boton is None:
        return

    if boton == "MENU1":
        pantalla = "menu"
        seleccion = 0
        return

    if boton == "MENU2":
        pantalla = "contexto"
        seleccion = 0
        return

    if boton == "B":
        pantalla = "inicio"
        return

    if pantalla in ("menu", "contexto"):

        opciones = (
            menu_principal
            if pantalla == "menu"
            else menu_contextual
        )

        if boton in ("UP", "LEFT"):

            seleccion = (
                seleccion - 1
            ) % len(opciones)

        elif boton in ("DOWN", "RIGHT"):

            seleccion = (
                seleccion + 1
            ) % len(opciones)

        elif boton == "A":

            realizar_accion(opciones[seleccion])

    elif pantalla == "inicio":

        if boton == "A":
            realizar_accion("Acariciar")

        elif boton == "LEFT":
            posicion = max(-8, posicion - 3)

        elif boton == "RIGHT":
            posicion = min(8, posicion + 3)

        elif boton == "UP":
            pantalla = "estado"

        elif boton == "DOWN":
            pantalla = "contexto"
            seleccion = 0


# 8. FUNCIONES GRAFICAS

def centrar(texto, y):

    x = max(0, (128 - len(texto) * 8) // 2)
    oled.text(texto, x, y)


def barra(x, y, valor, ancho=28):

    valor = limitar(valor)

    oled.rect(x, y, ancho, 5, 1)

    relleno = (ancho - 2) * valor // 100

    if relleno > 0:
        oled.fill_rect(
            x + 1, y + 1, relleno, 3, 1
        )


def dibujar_gato():

    x = 45 + posicion
    y = 14

    # Orejas
    oled.line(x, y, x, y + 11, 1)
    oled.line(x, y, x + 9, y + 7, 1)

    oled.line(
        x + 9, y + 7, x + 28, y + 7, 1
    )

    oled.line(x + 28, y + 7, x + 37, y, 1)
    oled.line(x + 37, y, x + 37, y + 11, 1)

    # Cabeza
    oled.line(x, y + 11, x, y + 21, 1)

    oled.line(
        x + 37, y + 11, x + 37, y + 21, 1
    )

    oled.line(x, y + 21, x + 6, y + 27, 1)

    oled.line(
        x + 37, y + 21, x + 31, y + 27, 1
    )

    oled.hline(x + 6, y + 27, 26, 1)

    # Ojos y parpadeo
    if fotograma % 20 == 0:

        oled.hline(x + 7, y + 14, 5, 1)
        oled.hline(x + 26, y + 14, 5, 1)

    else:

        oled.fill_rect(x + 8, y + 12, 3, 5, 1)
        oled.fill_rect(x + 27, y + 12, 3, 5, 1)

    # Nariz y boca
    oled.fill_rect(x + 17, y + 18, 3, 2, 1)

    oled.line(
        x + 18, y + 20, x + 15, y + 23, 1
    )

    oled.line(
        x + 18, y + 20, x + 21, y + 23, 1
    )

    # Bigotes
    oled.hline(x - 4, y + 16, 8, 1)
    oled.hline(x - 4, y + 20, 8, 1)
    oled.hline(x + 33, y + 16, 8, 1)
    oled.hline(x + 33, y + 20, 8, 1)

    # Cuerpo y patas
    oled.rect(x + 9, y + 27, 20, 10, 1)

    oled.hline(x + 6, y + 37, 10, 1)
    oled.hline(x + 22, y + 37, 10, 1)

    # Animacion de la cola
    if fotograma % 4 < 2:

        oled.line(
            x + 29, y + 32, x + 37, y + 32, 1
        )

        oled.line(
            x + 37, y + 32, x + 41, y + 25, 1
        )

    else:

        oled.line(
            x + 29, y + 32, x + 41, y + 35, 1
        )


# 9. PANTALLA PRINCIPAL

def mostrar_inicio():

    centrar("WILSON GOKU", 0)
    oled.hline(0, 10, 128, 1)

    oled.text("HAM", 1, 15)
    barra(1, 24, mascota["hambre"])

    oled.text("ENE", 1, 36)
    barra(1, 45, mascota["energia"])

    oled.text("FEL", 103, 15)
    barra(101, 24, mascota["felicidad"], 26)

    oled.text("HIG", 103, 36)
    barra(101, 45, mascota["higiene"], 26)

    dibujar_gato()

    oled.hline(0, 54, 128, 1)

    if ticks_diff(ticks_ms(), inicio_mensaje) < 3000:

        centrar(mensaje, 56)

    elif mascota["hambre"] >= 70:

        centrar("Tengo hambre!", 56)

    elif mascota["energia"] <= 20:

        centrar("Tengo sueno!", 56)

    elif mascota["higiene"] <= 20:

        centrar("Necesito aseo", 56)

    else:

        centrar("Estoy feliz!", 56)


# 10. MENUS INTERACTIVOS

def mostrar_menu(opciones, titulo):

    centrar(titulo, 0)
    oled.hline(0, 10, 128, 1)

    inicio = (seleccion // 4) * 4

    for fila in range(4):

        indice = inicio + fila

        if indice >= len(opciones):
            break

        y = 13 + fila * 10

        if indice == seleccion:

            oled.fill_rect(0, y - 1, 128, 10, 1)

            oled.text(
                "> " + opciones[indice],
                2, y, 0
            )

        else:

            oled.text(
                "  " + opciones[indice],
                2, y, 1
            )

    oled.text("A:OK B:Volver", 0, 56)


# 11. PANTALLA DE ESTADISTICAS

def mostrar_estado():

    centrar("ESTADO", 0)
    oled.hline(0, 10, 128, 1)

    datos = [
        ("HAM", mascota["hambre"]),
        ("ENE", mascota["energia"]),
        ("FEL", mascota["felicidad"]),
        ("HIG", mascota["higiene"])
    ]

    for i, (nombre, valor) in enumerate(datos):

        y = 14 + i * 10

        oled.text(nombre, 0, y)

        barra(30, y + 1, valor, 60)

        oled.text(str(valor), 98, y)

    oled.text("B:Volver", 0, 56)


# 12. ACTUALIZACION DE PANTALLA

def actualizar_pantalla():

    oled.fill(0)

    if pantalla == "inicio":

        mostrar_inicio()

    elif pantalla == "menu":

        mostrar_menu(
            menu_principal, "MENU PRINCIPAL"
        )

    elif pantalla == "contexto":

        mostrar_menu(
            menu_contextual, "ACCIONES"
        )

    elif pantalla == "estado":

        mostrar_estado()

    oled.show()


# 13. NECESIDADES DINAMICAS

def actualizar_necesidades():

    mascota["hambre"] = limitar(
        mascota["hambre"] + 2
    )

    mascota["energia"] = limitar(
        mascota["energia"] - 1
    )

    mascota["felicidad"] = limitar(
        mascota["felicidad"] - 1
    )

    mascota["higiene"] = limitar(
        mascota["higiene"] - 1
    )


# 14. BUCLE PRINCIPAL

cargar_estado()
gc.collect()

ultimo_estado = ticks_ms()
ultimo_dibujo = ticks_ms()

actualizar_pantalla()

while True:

    boton = leer_botones()

    if boton is not None:
        controlar(boton)
        actualizar_pantalla()

    ahora = ticks_ms()

    # Animacion cada 250 milisegundos
    if ticks_diff(ahora, ultimo_dibujo) >= 250:

        fotograma += 1
        actualizar_pantalla()

        ultimo_dibujo = ahora

    # Cambios de necesidades cada 15 segundos
    if ticks_diff(ahora, ultimo_estado) >= 15000:

        actualizar_necesidades()

        ultimo_estado = ahora

    sleep_ms(10)

