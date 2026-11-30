"""Kurzes Testvideo: Warum bricht ein Vulkan aus? (12 s) – zeigt, wie wenig Code ein neues Thema braucht."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from baukasten import *  # noqa: E402,F403

film = Film("vulkan", musik="spannung")
BODEN = 1420


@film.szene(dauer=4, text="Warum spuckt ein Vulkan eigentlich Feuer?", toene=[(1.5, "pop")])
def frage(b, t):
    himmel(b, "tag")
    vulkan(b, 700, BODEN, glut=0.2, t=t)
    boden(b, BODEN)
    figur(b, 260, BODEN, pose="denken", t=t, groesse=460, brille=sanft(phase(t, 0.6, 0.5)))
    sprechblase(b, "???", t, 1.5, 330, 760, groesse=70)


@film.szene(dauer=4.5, text="Tief unten ist es so heiss, dass Gestein schmilzt: Magma!",
            toene=[(0.5, "blubb"), (1.3, "blubb", 0.8), (2.1, "blubb"), (2.6, "pop")], uebergang="zoom")
def magma(b, t):
    himmel(b, ((120, 70, 50), (60, 25, 20)))
    for i in range(7):                                   # aufsteigende Magmablasen
        k = ((t * 0.35 + i / 7) % 1)
        b.leuchten(150 + i * 130, 1700 - k * 1300, 90, "lava", 0.8)
        b.kreis(150 + i * 130, 1700 - k * 1300, 40 + 10 * (i % 3), fuell="lava")
    figur(b, 540, 1150, pose="staunen", t=t, groesse=460, brille="augen", licht="orange")
    text_pop(b, "MAGMA!", t, start=2.6, y=420, f="lava")


@film.szene(dauer=3.5, text="Der Druck wird zu gross – und BUMM!", toene=[(0.2, "rumpeln"), (1.2, "stempel")])
def ausbruch(b, t):
    himmel(b, "abend")
    krater = vulkan(b, 640, BODEN, glut=1.0, t=t)
    for i in range(12):                                  # Lavafontäne, immer wieder neu
        if t > 1.2 + i * 0.09:
            k = ((t - 1.2 - i * 0.09) / 1.3) % 1
            x = krater[0] + (i % 6 - 2.5) * 130 * k
            lichtkugel(b, x, krater[1] - (1000 - 90 * (i % 4)) * k + 1100 * k * k, "lava", 26)
    boden(b, BODEN, "gras_dunkel")
    figur(b, 200, BODEN, pose="erschrecken" if t > 1.2 else "stehen", t=t, groesse=440, brille="augen",
          zucken=zuck(t, [1.2], 0.5), zuck_von=1)
    text_pop(b, "BUMM!", t, start=1.2, y=430, groesse=200, f="gelb")


if __name__ == "__main__":
    film.wackeln(9.7, 1.5)
    film.start()
