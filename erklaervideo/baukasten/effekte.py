"""Effekte: Lichtkugeln, Text-Pops, rotes X, Treffer-Sterne, Pfeile …

Alle Effekte bekommen die Zeit ``t`` (Sekunden in der Szene) und einen
``start``. Vor dem Start zeichnen sie nichts.
"""
import math

from .werkzeuge import bahn, bahn_schweif, federn, klemm, phase, raus, sanft, welle


def lichtkugel(b, x, y, f="blau", r=24, schweif=None):
    """Leuchtende Lichtkugel. schweif = Liste früherer Punkte (siehe werkzeuge.bahn_schweif)."""
    if schweif:
        n = len(schweif)
        for i, (sx, sy) in enumerate(schweif[:-1]):
            k = (i + 1) / n
            b.kreis(sx, sy, r * 0.75 * k, fuell=f, alpha=int(120 * k))
    b.leuchten(x, y, r * 3.2, f, 0.9)
    b.kreis(x, y, r, fuell=f)
    b.kreis(x - r * 0.3, y - r * 0.3, r * 0.4, fuell="weiss", alpha=200)


def lichtkugel_bahn(b, t, punkte, start, dauer, f="blau", r=24, bleibt=False):
    """Kugel fliegt in ``dauer`` Sekunden entlang ``punkte``. Gibt True zurück, solange sie fliegt."""
    if t < start:
        return False
    k = phase(t, start, dauer)
    if k >= 1 and not bleibt:
        return False
    x, y = bahn(punkte, k)
    lichtkugel(b, x, y, f, r, bahn_schweif(punkte, k, 0.12))
    return True


def text_pop(b, text, t, start=0.0, x=None, y=None, groesse=150, f="gelb", rand="tinte",
             ende=None, drehung=-4, wackeln=True):
    """Grosser Text, der mit einem Federn hereinpoppt (und optional bis ``ende`` bleibt)."""
    if t < start or (ende is not None and t > ende + 0.25):
        return
    x = b.B / 2 if x is None else x
    y = b.H * 0.3 if y is None else y
    s = federn(phase(t, start, 0.45))
    alpha = 255
    if ende is not None and t > ende:
        k = phase(t, ende, 0.25)
        s *= 1 + 0.3 * k
        alpha = int(255 * (1 - k))
    dreh = drehung + (welle(t - start, 1.3, 2.5) if wackeln else 0)
    b.text(text, x, y, groesse * max(s, 0.01), f, rand, randbreite=groesse * 0.1, drehung=dreh, alpha=alpha)


def stempel_x(b, t, start, x, y, groesse=320, text=None, f="rot", ende=None):
    """Rotes X, das in zwei Strichen hingemalt wird – optional mit Beschriftung.

    ende: ab dieser Zeit schrumpft das X in 0.3 s weg.
    """
    if t < start:
        return
    if ende is not None:
        if t > ende + 0.3:
            return
        groesse *= 1 - raus(phase(t, ende, 0.3))
        if groesse < 2:
            return
    h = groesse / 2
    k1 = raus(phase(t, start, 0.18))
    k2 = raus(phase(t, start + 0.15, 0.18))
    w = groesse * 0.16
    if k1 > 0:
        b.linie([(x - h, y - h), (x - h + 2 * h * k1, y - h + 2 * h * k1)], f, w)
    if k2 > 0:
        b.linie([(x + h, y - h), (x + h - 2 * h * k2, y - h + 2 * h * k2)], f, w)
    if text and t > start + 0.3:
        s = federn(phase(t, start + 0.3, 0.35))
        b.text(text, x, y + h + groesse * 0.22, groesse * 0.26 * s, "weiss", f, randbreite=groesse * 0.035,
               drehung=-6)


def treffer_sterne(b, t, start, x, y, f="gelb", groesse=60, anzahl=6):
    """Kleine Sterne, die bei einem Treffer auseinanderfliegen (0.4 s)."""
    if not (start <= t < start + 0.45):
        return
    k = raus(phase(t, start, 0.45))
    for i in range(anzahl):
        w = math.radians(i * 360 / anzahl + 15)
        d = groesse * (0.3 + 1.2 * k)
        stern(b, x + math.cos(w) * d, y + math.sin(w) * d, groesse * 0.28 * (1 - k * 0.7), f)


def stern(b, x, y, r, f="gelb", zacken=5, drehung=0.0):
    pts = []
    for i in range(zacken * 2):
        rr = r if i % 2 == 0 else r * 0.45
        w = math.radians(drehung + i * 180 / zacken - 90)
        pts.append((x + math.cos(w) * rr, y + math.sin(w) * rr))
    b.vieleck(pts, fuell=f)


def ring_welle(b, t, start, x, y, f="weiss", r_max=160, dauer=0.5, breite=10):
    if not (start <= t < start + dauer):
        return
    k = raus(phase(t, start, dauer))
    b.kreis(x, y, r_max * k, rand=f, breite=breite * (1 - k) + 1)


def pfeil(b, p, q, f="tinte", breite=12, k=1.0, spitze=40):
    """Pfeil von p nach q; k lässt ihn wachsen."""
    if k <= 0:
        return
    e = (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)
    b.linie([p, e], f, breite)
    w = math.atan2(e[1] - p[1], e[0] - p[0])
    for s in (-1, 1):
        a = w + math.pi + s * 0.45
        b.linie([e, (e[0] + math.cos(a) * spitze, e[1] + math.sin(a) * spitze)], f, breite)


def sprechblase(b, text, t, start, x, y, groesse=56, ende=None, zipfel=(0, 80)):
    """Sprechblase über (x, y); zipfel = Versatz der Spitze relativ zur Blase."""
    if t < start or (ende is not None and t > ende):
        return
    s = federn(phase(t, start, 0.35))
    w = (b.textbreite(text, groesse) + groesse * 1.2) * s
    h = groesse * 1.7 * s
    b.vieleck([(x - 25 * s, y + h / 2 - 5), (x + 25 * s, y + h / 2 - 5), (x + zipfel[0], y + zipfel[1] * s)],
              fuell="weiss", rand="tinte", breite=5)
    b.rechteck(x - w / 2, y - h / 2, x + w / 2, y + h / 2, fuell="weiss", rand="tinte", breite=6, radius=h / 2)
    b.text(text, x, y, groesse * s, "tinte", None)


def einblenden(t, start, dauer=0.3):
    """Hilfswert 0..1 für sanftes Einblenden."""
    return sanft(phase(t, start, dauer))


def ausblenden(t, start, dauer=0.3):
    return 1 - sanft(phase(t, start, dauer))


def klemm_alpha(k):
    return int(255 * klemm(k))
