"""Fertige Hintergründe und Kulissen. Alle Funktionen zeichnen auf ein Bild ``b``."""
import math
import random
from functools import lru_cache

from .werkzeuge import REGENBOGEN, mische_farbe, welle

HIMMEL = {
    "tag": ("himmel_oben", "himmel_unten"),
    "abend": ("abend_oben", "abend_mitte", "abend_unten"),
    "nacht": ("nacht_oben", "nacht_unten"),
    "papier": ("papier", "papier"),
    "labor": ((235, 240, 250), (210, 220, 240)),
}


def himmel(b, art="tag", y1=None):
    """Himmelsverlauf: "tag", "abend", "nacht", "papier", "labor" – oder Liste eigener Farben."""
    farben = HIMMEL.get(art, art) if isinstance(art, str) else art
    b.verlauf(*farben, y1=y1)


def himmel_wechsel(b, von, nach, k):
    """Himmel von einer Stimmung in die andere überblenden (k 0..1)."""
    a, c = HIMMEL[von], HIMMEL[nach]
    n = max(len(a), len(c))
    a = [a[min(i * len(a) // n, len(a) - 1)] for i in range(n)]
    c = [c[min(i * len(c) // n, len(c) - 1)] for i in range(n)]
    b.verlauf(*[mische_farbe(x, y, k) for x, y in zip(a, c)])


def papier_raster(b, abstand=90, alpha=28):
    """Karopapier – neutraler Hintergrund für Erklär-Szenen."""
    b.verlauf("papier", "papier")
    for x in range(0, int(b.B) + 1, abstand):
        b.linie([(x, 0), (x, b.H)], (120, 140, 180), 2, alpha=alpha, rund=False)
    for y in range(0, int(b.H) + 1, abstand):
        b.linie([(0, y), (b.B, y)], (120, 140, 180), 2, alpha=alpha, rund=False)


def sonne(b, x, y, r=110, t=0.0, f="gelb", strahlen=12, glanz=1.0):
    """Sonne mit langsam drehenden Strahlen und Lichtschein."""
    b.leuchten(x, y, r * 3.2, f, 0.6 * glanz)
    for i in range(strahlen):
        w = math.radians(i * 360 / strahlen + t * 12)
        l1, l2 = r * 1.25, r * (1.6 + 0.12 * math.sin(t * 3 + i))
        b.linie([(x + math.cos(w) * l1, y + math.sin(w) * l1), (x + math.cos(w) * l2, y + math.sin(w) * l2)],
                f, r * 0.12)
    b.kreis(x, y, r, fuell=f)
    b.kreis(x - r * 0.25, y - r * 0.25, r * 0.55, fuell="weiss", alpha=60)


def wolke(b, x, y, groesse=1.0, alpha=235):
    s = 60 * groesse
    for dx, dy, rr in ((-1.3, 0.25, 0.8), (-0.4, -0.25, 1.05), (0.6, 0, 0.9), (1.4, 0.3, 0.65)):
        b.kreis(x + dx * s, y + dy * s, rr * s, fuell="weiss", alpha=alpha)
    b.rechteck(x - 1.9 * s, y + 0.1 * s, x + 1.9 * s, y + 0.95 * s, fuell="weiss", radius=0.45 * s, alpha=alpha)


def wolken(b, t=0.0, anzahl=4, seed=1, y_bereich=(150, 700), tempo=25, groesse=1.0):
    rnd = random.Random(seed)
    for _ in range(anzahl):
        x0, y0, g = rnd.uniform(0, b.B), rnd.uniform(*y_bereich), rnd.uniform(0.7, 1.3) * groesse
        x = (x0 + t * tempo * g) % (b.B + 400) - 200
        wolke(b, x, y0, g)


def boden(b, y, f="gras", wellig=True):
    pts = [(xx, y + (welle(xx / b.B, 1.5, 18) if wellig else 0)) for xx in range(-20, int(b.B) + 41, 40)]
    b.vieleck([*pts, (b.B + 40, b.H + 10), (-20, b.H + 10)], fuell=f)


def huegel(b, x, y, breite=900, hoehe=260, f="gras"):
    """Runder Hügel; (x, y) ist die Kuppe. Gibt die Kuppe zurück (dort sitzt die Figur)."""
    b.ellipse(x, y + hoehe * 1.6, breite / 2, hoehe * 1.6, fuell=f)
    return (x, y)


def stern_himmel(b, t=0.0, anzahl=60, seed=3):
    rnd = random.Random(seed)
    for _ in range(anzahl):
        x, y, s = rnd.uniform(0, b.B), rnd.uniform(0, b.H * 0.7), rnd.uniform(2, 5)
        b.kreis(x, y, s * (0.7 + 0.3 * math.sin(t * 3 + x)), fuell="weiss", alpha=200)


@lru_cache(maxsize=16)
def _molekuel_plan(breite, hoehe, anzahl, seed, rand):
    rnd = random.Random(seed)
    pts = []
    versuche = 0
    while len(pts) < anzahl and versuche < anzahl * 200:
        versuche += 1
        p = (rnd.uniform(rand, breite - rand), rnd.uniform(rand, hoehe - rand))
        if all(math.dist(p, q) > 150 for q, *_ in pts):
            pts.append((p, rnd.uniform(0, 360), rnd.uniform(0, 1), rnd.choice(("N2", "N2", "N2", "O2"))))
    return tuple(pts)


def molekuele(b, t=0.0, anzahl=14, seed=7, groesse=34, freiraum=None, alpha=255):
    """Luftmoleküle (N₂ und O₂), die leicht zittern. Gibt ihre Mittelpunkte zurück.

    freiraum = (x, y, radius): dort keine Moleküle (z. B. wo die Figur steht).
    """
    mittel = []
    for (px, py), w0, ph, art in _molekuel_plan(int(b.B), int(b.H), anzahl, seed, 80):
        if freiraum and math.dist((px, py), freiraum[:2]) < freiraum[2]:
            continue
        x = px + welle(t, 0.7, 8, ph)
        y = py + welle(t, 0.9, 8, ph + .3)
        w = math.radians(w0 + t * 40 * (1 if ph > .5 else -1))
        dx, dy = math.cos(w) * groesse * 0.55, math.sin(w) * groesse * 0.55
        f = (110, 140, 200) if art == "N2" else (210, 110, 110)
        for sx in (-1, 1):
            b.kreis(x + sx * dx, y + sx * dy, groesse * 0.6, fuell=f, rand="tinte", breite=4, alpha=alpha)
        mittel.append((x, y))
    return mittel


def lichtstrahl(b, p, q, breite=40, f="weiss", alpha=170):
    b.linie([p, q], f, breite * 1.8, alpha=int(alpha * 0.35))
    b.linie([p, q], f, breite, alpha=alpha)


def regenbogen_faecher(b, start, richtung=0.0, laenge=600, spreizung=34, k=1.0, breite=26, alpha=220):
    """Farbfächer aus einem Punkt (z. B. nach dem Prisma). richtung in Grad (0 = rechts).

    k 0..1 lässt den Fächer herauswachsen.
    """
    n = len(REGENBOGEN)
    for i, name in enumerate(REGENBOGEN):
        w = math.radians(richtung - spreizung / 2 + spreizung * i / (n - 1))
        ende = (start[0] + math.cos(w) * laenge * k, start[1] + math.sin(w) * laenge * k)
        b.linie([start, ende], name, breite, alpha=alpha)
    return start


def regenbogen_bogen(b, x, y, r=420, breite=34, k=1.0, alpha=200):
    """Klassischer Regenbogen-Halbkreis (k lässt ihn von links aufbauen)."""
    for i, name in enumerate(REGENBOGEN):
        b.bogen(x, y, r - i * breite, 180, 180 + 180 * k, name, breite)


def vulkan(b, x, y, breite=700, hoehe=520, glut=0.0, t=0.0):
    """Vulkankegel; (x, y) = Fuss in der Mitte. glut 0..1 lässt den Krater glühen."""
    krater = breite * 0.16
    top = y - hoehe
    b.vieleck([(x - breite / 2, y), (x - krater, top), (x + krater, top), (x + breite / 2, y)], fuell="fels")
    b.vieleck([(x - krater, top), (x + krater, top), (x + krater * 0.6, top + 40), (x - krater * 0.6, top + 40)],
              fuell=mische_farbe("fels", "lava", glut))
    if glut > 0:
        b.leuchten(x, top, krater * 3, "lava", glut * (0.8 + 0.2 * math.sin(t * 9)))
    return (x, top)

