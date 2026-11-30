"""Kleine Helfer für Zeit, Bewegung und Farben.

Alle Zeiten sind Sekunden. ``k`` steht immer für einen Fortschritt 0..1.
"""
import math
import random

# ---------------------------------------------------------------- Farben
FARBEN = {
    "tinte": (34, 38, 52),        # Linien der Figur
    "papier": (250, 247, 240),
    "weiss": (255, 255, 255),
    "rot": (235, 64, 52),
    "orange": (255, 140, 40),
    "gelb": (255, 214, 64),
    "gruen": (80, 190, 100),
    "blau": (60, 130, 255),
    "hellblau": (140, 200, 255),
    "violett": (150, 90, 220),
    "himmel_oben": (70, 150, 240),
    "himmel_unten": (175, 220, 255),
    "abend_oben": (60, 50, 120),
    "abend_mitte": (230, 100, 80),
    "abend_unten": (255, 190, 90),
    "nacht_oben": (10, 14, 40),
    "nacht_unten": (40, 40, 90),
    "gras": (110, 180, 90),
    "gras_dunkel": (70, 130, 70),
    "fels": (110, 95, 90),
    "lava": (255, 90, 30),
}
REGENBOGEN = ["rot", "orange", "gelb", "gruen", "blau", "violett"]


def farbe(f, alpha=None):
    """Name oder Tupel -> RGB(A)-Tupel."""
    if isinstance(f, str):
        f = FARBEN[f]
    f = tuple(int(c) for c in f)
    if alpha is not None:
        return f[:3] + (int(alpha),)
    return f


def mische_farbe(a, b, k):
    a, b = farbe(a), farbe(b)
    return tuple(int(round(x + (y - x) * klemm(k))) for x, y in zip(a, b))


# ---------------------------------------------------------------- Zeit
def klemm(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def phase(t, start, dauer):
    """Fortschritt 0..1 einer Bewegung, die bei ``start`` beginnt."""
    if dauer <= 0:
        return 1.0 if t >= start else 0.0
    return klemm((t - start) / dauer)


def sanft(k):
    k = klemm(k)
    return k * k * (3 - 2 * k)


def raus(k):
    """Schnell los, weich ankommen."""
    k = klemm(k)
    return 1 - (1 - k) ** 3


def rein(k):
    k = klemm(k)
    return k ** 3


def federn(k):
    """Schiesst leicht über das Ziel hinaus und federt zurück (für Pop-ins)."""
    k = klemm(k)
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (k - 1) ** 3 + c1 * (k - 1) ** 2


def huepfen(k):
    """Ball-Aufprall 0..1."""
    k = klemm(k)
    n1, d1 = 7.5625, 2.75
    if k < 1 / d1:
        return n1 * k * k
    if k < 2 / d1:
        k -= 1.5 / d1
        return n1 * k * k + 0.75
    if k < 2.5 / d1:
        k -= 2.25 / d1
        return n1 * k * k + 0.9375
    k -= 2.625 / d1
    return n1 * k * k + 0.984375


def lerp(a, b, k):
    return a + (b - a) * k


def lerp_punkt(p, q, k):
    return (lerp(p[0], q[0], k), lerp(p[1], q[1], k))


def welle(t, freq=1.0, amp=1.0, versatz=0.0):
    return amp * math.sin(2 * math.pi * (freq * t + versatz))


def ein_aus(t, start, ende, rampe=0.3):
    """0 -> 1 -> 0: sichtbar zwischen start und ende, weich ein- und ausgeblendet."""
    return min(sanft(phase(t, start, rampe)), 1 - sanft(phase(t, ende - rampe, rampe)))


# ---------------------------------------------------------------- Bahnen
def bahn(punkte, k):
    """Punkt auf einem Linienzug bei Fortschritt k (gleichmässig nach Länge)."""
    if len(punkte) == 1:
        return punkte[0]
    laengen = [math.dist(a, b) for a, b in zip(punkte, punkte[1:])]
    gesamt = sum(laengen) or 1.0
    ziel = klemm(k) * gesamt
    for (a, b), l in zip(zip(punkte, punkte[1:]), laengen):
        if ziel <= l or l == laengen[-1]:
            return lerp_punkt(a, b, ziel / l if l else 1.0)
        ziel -= l
    return punkte[-1]


def bahn_schweif(punkte, k, laenge=0.08, schritte=6):
    """Punkte kurz vor k – für Leuchtspuren hinter Lichtkugeln."""
    return [bahn(punkte, klemm(k - laenge * i / schritte)) for i in range(schritte, -1, -1)]


def zickzack(start, ende, stationen, anzahl=3, seed=0):
    """Bahn von start über zufällige Stationen (z. B. Moleküle) zum ende."""
    rnd = random.Random(seed)
    wahl = rnd.sample(list(stationen), k=min(anzahl, len(stationen)))
    # grob in Richtung Ziel sortieren, damit es nicht wild hin und her springt
    wahl.sort(key=lambda p: math.dist(p, start))
    return [start, *wahl, ende]


def zuck(t, zeiten, dauer=0.35):
    """Wie stark jemand gerade zusammenzuckt (0..1), bei Treffern zu ``zeiten``."""
    v = 0.0
    for z in zeiten:
        d = t - z
        if 0 <= d < dauer:
            v = max(v, (1 - d / dauer) ** 2)
    return v
