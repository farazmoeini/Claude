"""Short test: the Dancing Plague of 1518 – 16:9, English, Kokoro voice am_liam."""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from baukasten import *  # noqa: E402,F403

film = Film("tanzwut_test", format="16:9", sprecher="am_liam", musik="ruhig")
BODEN = 900
FRAU = (150, 50, 110)


def haeuser(b):
    """Fachwerkhäuser von Strassburg."""
    for i, x in enumerate(range(-40, 1960, 330)):
        h = 360 + 60 * (i % 3)
        wand = ((240, 225, 195), (230, 210, 180), (245, 235, 210))[i % 3]
        b.rechteck(x, BODEN - h, x + 300, BODEN, fuell=wand, rand="tinte", breite=5)
        for bx in (x, x + 100, x + 200, x + 300):
            b.linie([(bx, BODEN - h), (bx, BODEN)], (110, 70, 40), 12, rund=False)
        b.linie([(x, BODEN - h / 2), (x + 300, BODEN - h / 2)], (110, 70, 40), 12, rund=False)
        b.vieleck([(x - 20, BODEN - h), (x + 320, BODEN - h), (x + 150, BODEN - h - 170)], fuell=(170, 70, 50),
                  rand="tinte", breite=5)
        b.rechteck(x + 120, BODEN - 130, x + 180, BODEN, fuell=(110, 70, 40))
    b.rechteck(0, BODEN, b.B, b.H, fuell=(190, 180, 165))


def tanzen(b, x, y, t, groesse=300, f="tinte", versatz=0.0, **kw):
    tt = t + versatz
    return figur(b, x, y - 25 * abs(welle(tt, 1.2)), pose="jubeln", nach="gehen", mix=0.5 + welle(tt, 0.6, 0.5),
                 t=tt, groesse=groesse, blick=1 if welle(tt, 0.3) > 0 else -1, f=f, **kw)


@film.szene(text="Let's put on our time goggles and travel back to the year 1518.",
            toene=[(1.6, "glitzer"), (2.4, "pop")])
def zeitreise(b, t):
    papier_raster(b)
    aufsetzen = sanft(phase(t, 0.6, 0.7))
    figur(b, 960, BODEN, pose="stehen" if t < 1.6 else "jubeln", t=t, groesse=420, brille=aufsetzen)
    for i in range(3):
        ring_welle(b, t, 1.6 + i * 0.15, 960, BODEN - 330, f="violett", r_max=600, dauer=0.8)
    text_pop(b, "1518", t, start=2.4, x=960, y=230, groesse=210)


@film.szene(text="In the city of Strasbourg, a woman named Frau Troffea stepped into the street and began to dance.",
            toene=[(2.0, "pop")], uebergang="zoom")
def strassburg(b, t):
    himmel(b, "tag")
    haeuser(b)
    figur(b, 300, BODEN + 60, pose="staunen", t=t, groesse=300, brille="augen")
    if t > 2.0:
        tanzen(b, 1100, BODEN + 60, t, f=FRAU)
    else:
        figur(b, lerp(1500, 1100, phase(t, 0, 2)), BODEN + 60, pose="gehen", t=t, groesse=300, blick=-1, f=FRAU)
    text_pop(b, "STRASBOURG", t, start=0.3, x=960, y=120, groesse=110, f="weiss", ende=2.2)


@film.szene(text="She didn't stop. Not for hours. Not for days.", uebergang="blende")
def tage(b, t, s):
    k = (t / 2.0) % 1                                     # Tag und Nacht wechseln
    himmel_wechsel(b, "tag", "nacht", sanft(abs(1 - 2 * k)))
    haeuser(b)
    tanzen(b, 960, BODEN + 60, t, f=FRAU)
    tag = int(t / 2.0) + 1
    text_pop(b, f"DAY {tag}", t, start=(tag - 1) * 2.0, x=1550, y=180, groesse=120, ende=tag * 2.0 - 0.1)


@film.szene(text="Within a month, hundreds of people were dancing with her.", toene=[(0.6, "pop")],
            uebergang="blende", kamera=(1.12, 1.0))
def menge(b, t):
    himmel(b, "tag")
    haeuser(b)
    rnd = random.Random(4)
    anzahl = int(lerp(3, 22, raus(phase(t, 0.2, 2.5))))
    leute = [(rnd.uniform(80, 1840), rnd.uniform(0, 90), rnd.uniform(0, 3), rnd.choice(
        ("tinte", FRAU, (40, 90, 150), (60, 120, 60)))) for _ in range(22)]
    for x, dy, v, f in sorted(leute[:anzahl], key=lambda p: p[1]):
        tanzen(b, x, BODEN + 20 + dy, t, groesse=230 + dy, f=f, versatz=v)
    text_pop(b, "HUNDREDS!", t, start=0.6, y=170, groesse=130)


@film.szene(text="And to this day, nobody knows exactly why.", toene=[(0.8, "pop")], uebergang="blende")
def warum(b, t):
    papier_raster(b)
    figur(b, 860, BODEN, pose="denken", t=t, groesse=420, brille="augen")
    sprechblase(b, "???", t, 0.8, 990, 330, groesse=80, zipfel=(-40, 90))


@film.szene(dauer=2.5, uebergang="blende", toene=[(0.3, "glitzer")])
def tschuess(b, t):
    papier_raster(b)
    figur(b, 960, BODEN, pose="winken", t=t, groesse=440, brille="augen")
    text_pop(b, "See you in the past!", t, start=0.3, y=220, groesse=110)


if __name__ == "__main__":
    film.start()
