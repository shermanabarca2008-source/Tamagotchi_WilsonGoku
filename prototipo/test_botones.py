
from machine import Pin
from time import sleep_ms

# Configuracion de los ocho pulsadores
botones = {
    "ARRIBA": Pin(14, Pin.IN, Pin.PULL_UP),
    "ABAJO": Pin(18, Pin.IN, Pin.PULL_UP),
    "IZQUIERDA": Pin(20, Pin.IN, Pin.PULL_UP),
    "DERECHA": Pin(19, Pin.IN, Pin.PULL_UP),
    "A": Pin(1, Pin.IN, Pin.PULL_UP),
    "B": Pin(0, Pin.IN, Pin.PULL_UP),
    "MENU1": Pin(3, Pin.IN, Pin.PULL_UP),
    "MENU2": Pin(2, Pin.IN, Pin.PULL_UP)
}

anteriores = {
    nombre: pin.value()
    for nombre, pin in botones.items()
}

print("==========================")
print("WILSON GOKU")
print("Prueba de pulsadores")
print("==========================")

while True:

    for nombre, pin in botones.items():

        actual = pin.value()

        if actual == 0 and anteriores[nombre] == 1:
            print("PRESIONADO:", nombre)

        elif actual == 1 and anteriores[nombre] == 0:
            print("LIBERADO:", nombre)

        anteriores[nombre] = actual

    sleep_ms(30)
