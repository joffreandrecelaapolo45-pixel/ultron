#!/usr/bin/env python3
"""Renueva Ultron solo, en el iPhone y en el Apple Watch. Hecho para Andre Cela. Lo corre a-Shell desde un atajo diario.
BariStore ya renueva la app del iPhone; la del reloj no. Esto le pide que, cuando a la del reloj le queden pocos días, la firme y la mande otra vez."""
import os
import sys
import time

CASA = os.path.expanduser("~/Documents")
MARCA = os.path.join(CASA, ".ultron-reloj")  # cuándo se puso por última vez en el reloj
CADA = 4 * 86400                             # dura 7 días: con 4 quedan 3 días para volver a intentar

sys.path.insert(0, os.path.join(CASA, ".baristore", "app"))
from baristore import install, main          # noqa: E402
from baristore.device import watch           # noqa: E402


def toca():
    try:
        return time.time() - os.path.getmtime(MARCA) > CADA
    except OSError:
        return True


perfiles, poner = install.fetch_profiles, watch.install


def con_reloj(portal, team, entries, sh, status):
    """A las apps que van en el reloj les niega la renovación rápida: así BariStore las firma e instala enteras."""
    van = [e for e in entries if e.options.watch_app] if toca() else []
    cert, planes, listos = perfiles(portal, team, [e for e in entries if e not in van], sh, status)
    planes = iter(planes)
    return cert, [("la del reloj hay que ponerla otra vez", "") if e in van else next(planes) for e in entries], listos


def al_reloj(*a, **k):
    r = poner(*a, **k)
    with open(MARCA, "w"):
        pass
    return r


install.fetch_profiles, watch.install = con_reloj, al_reloj

if __name__ == "__main__":
    codigo = main.main(["refresh", "--wait-wifi=60"], False, {})
    print("Reloj: listo." if not toca() else "Reloj: falta. Cierra BariStore, ponte el reloj desbloqueado y corre esto otra vez.")
    sys.exit(codigo)
