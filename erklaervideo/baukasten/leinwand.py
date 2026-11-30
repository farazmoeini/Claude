"""Zeichenfläche mit festem Koordinatensystem.

Szenen zeichnen immer in *logischen* Koordinaten (Hochformat 1080 x 1920,
Querformat 1920 x 1080). Die Fläche rechnet intern in eine höhere Auflösung
um und verkleinert am Ende – so werden Kanten glatt.
"""
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .werkzeuge import farbe

SCHRIFT_ORDNER = Path(__file__).parent / "schrift"
_SCHRIFT_KANDIDATEN = {
    "fett": [SCHRIFT_ORDNER / "Inter-Black.otf", "C:/Windows/Fonts/ariblk.ttf",
             "C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
    "normal": [SCHRIFT_ORDNER / "Inter-Bold.otf", "C:/Windows/Fonts/arialbd.ttf",
               "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
}


@lru_cache(maxsize=256)
def schrift(groesse, art="fett"):
    for pfad in _SCHRIFT_KANDIDATEN[art]:
        if Path(pfad).exists():
            return ImageFont.truetype(str(pfad), max(4, int(groesse)))
    return ImageFont.load_default(size=max(4, int(groesse)))


@lru_cache(maxsize=64)
def _leucht_maske(r):
    """Weicher runder Lichtfleck als Graustufen-Maske (Durchmesser 2r)."""
    g = np.linspace(-1, 1, 2 * r)
    xx, yy = np.meshgrid(g, g)
    d = np.sqrt(xx * xx + yy * yy)
    a = np.clip(1 - d, 0, 1) ** 2
    return Image.fromarray((a * 255).astype(np.uint8), "L")


@lru_cache(maxsize=32)
def _verlauf(breite, hoehe, stopps):
    """Senkrechter Farbverlauf. stopps = ((pos, (r,g,b)), ...)"""
    ys = np.linspace(0, 1, hoehe)
    pos = [s[0] for s in stopps]
    kanal = [np.interp(ys, pos, [s[1][i] for s in stopps]) for i in range(3)]
    spalte = np.stack(kanal, axis=1).astype(np.uint8)  # hoehe x 3
    arr = np.repeat(spalte[:, None, :], breite, axis=1)
    return Image.fromarray(arr, "RGB")


class Bild:
    """Eine Zeichenfläche für genau ein Videobild."""

    def __init__(self, breite, hoehe, skala=1.0, grund="papier"):
        self.B, self.H = breite, hoehe          # logische Grösse
        self.s = skala                          # logisch -> Pixel
        self.img = Image.new("RGB", (round(breite * skala), round(hoehe * skala)), farbe(grund))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    @classmethod
    def auf(cls, img, breite, hoehe):
        """Auf einem vorhandenen Bild weiterzeichnen (z. B. Untertitel)."""
        b = cls.__new__(cls)
        b.B, b.H, b.s = breite, hoehe, img.width / breite
        b.img, b.d = img, ImageDraw.Draw(img, "RGBA")
        return b

    # ------------------------------------------------------------ Basis
    def _p(self, x, y):
        return (x * self.s, y * self.s)

    def _ps(self, punkte):
        return [self._p(x, y) for x, y in punkte]

    @property
    def mitte(self):
        return (self.B / 2, self.H / 2)

    def linie(self, punkte, f="tinte", breite=8, alpha=None, rund=True):
        if len(punkte) < 2:
            return
        c = farbe(f, alpha)
        w = max(1, round(breite * self.s))
        self.d.line(self._ps(punkte), fill=c, width=w, joint="curve")
        if rund:
            for x, y in (punkte[0], punkte[-1]):
                self.kreis(x, y, breite / 2, fuell=c)

    def kreis(self, x, y, r, fuell=None, rand=None, breite=0, alpha=None):
        if r <= 0:
            return
        box = [self._p(x - r, y - r), self._p(x + r, y + r)]
        self.d.ellipse(box, fill=None if fuell is None else farbe(fuell, alpha),
                       outline=None if rand is None else farbe(rand),
                       width=max(0, round(breite * self.s)))

    def ellipse(self, x, y, rx, ry, fuell=None, rand=None, breite=0, alpha=None):
        box = [self._p(x - rx, y - ry), self._p(x + rx, y + ry)]
        self.d.ellipse(box, fill=None if fuell is None else farbe(fuell, alpha),
                       outline=None if rand is None else farbe(rand),
                       width=max(0, round(breite * self.s)))

    def bogen(self, x, y, r, von, bis, f="tinte", breite=6):
        """Kreisbogen, Winkel in Grad (0 = rechts, im Uhrzeigersinn)."""
        box = [self._p(x - r, y - r), self._p(x + r, y + r)]
        self.d.arc(box, von, bis, fill=farbe(f), width=max(1, round(breite * self.s)))

    def vieleck(self, punkte, fuell=None, rand=None, breite=0, alpha=None):
        self.d.polygon(self._ps(punkte), fill=None if fuell is None else farbe(fuell, alpha),
                       outline=None if rand is None else farbe(rand),
                       width=max(0, round(breite * self.s)))

    def rechteck(self, x0, y0, x1, y1, fuell=None, rand=None, breite=0, radius=0, alpha=None):
        self.d.rounded_rectangle([self._p(x0, y0), self._p(x1, y1)], radius=radius * self.s,
                                 fill=None if fuell is None else farbe(fuell, alpha),
                                 outline=None if rand is None else farbe(rand),
                                 width=max(0, round(breite * self.s)))

    # ------------------------------------------------------------ Flächen
    def verlauf(self, *farben, y0=0, y1=None):
        """Senkrechter Verlauf über die ganze Breite: verlauf("himmel_oben", "himmel_unten")."""
        y1 = self.H if y1 is None else y1
        n = len(farben)
        stopps = tuple((i / (n - 1), farbe(f)[:3]) for i, f in enumerate(farben))
        w, h = self.img.width, max(1, round((y1 - y0) * self.s))
        self.img.paste(_verlauf(w, h, stopps), (0, round(y0 * self.s)))

    def toenen(self, f, alpha):
        """Ganzes Bild mit einer Farbe überziehen (z. B. Abendstimmung)."""
        if alpha <= 0:
            return
        self.d.rectangle([0, 0, self.img.width, self.img.height], fill=farbe(f, alpha))

    def leuchten(self, x, y, r, f="gelb", staerke=1.0):
        """Weicher Lichtschein (Glow)."""
        if r <= 1 or staerke <= 0:
            return
        rp = max(2, int(round(r * self.s / 4)) * 4)  # in Stufen cachen
        maske = _leucht_maske(rp)
        if staerke < 1:
            maske = maske.point(lambda v: int(v * staerke))
        fl = Image.new("RGB", maske.size, farbe(f)[:3])
        self.img.paste(fl, (round(x * self.s - rp), round(y * self.s - rp)), maske)

    # ------------------------------------------------------------ Text
    def text(self, txt, x, y, groesse=80, f="weiss", rand="tinte", randbreite=None,
             anker="mm", art="fett", drehung=0.0, alpha=255):
        """Text mit Umriss. drehung in Grad, alpha 0..255."""
        if not txt or groesse < 2 or alpha <= 0:
            return
        rb = groesse * 0.09 if randbreite is None else randbreite
        font = schrift(round(groesse * self.s), art)
        sw = round(rb * self.s) if rand else 0
        if drehung == 0 and alpha >= 255:
            self.d.text(self._p(x, y), txt, font=font, fill=farbe(f), anchor=anker,
                        stroke_width=sw, stroke_fill=farbe(rand) if rand else None)
            return
        # gedreht oder halbtransparent: erst auf eigene Ebene
        l, o, r_, u = font.getbbox(txt, stroke_width=sw, anchor="mm")
        rand_px = sw + 4
        w, h = r_ - l + 2 * rand_px, u - o + 2 * rand_px
        ebene = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(ebene).text((w / 2, h / 2), txt, font=font, fill=farbe(f), anchor="mm",
                                   stroke_width=sw, stroke_fill=farbe(rand) if rand else None)
        if alpha < 255:
            a = ebene.getchannel("A").point(lambda v: v * alpha // 255)
            ebene.putalpha(a)
        if drehung:
            ebene = ebene.rotate(drehung, resample=Image.BICUBIC, expand=True)
        px, py = self._p(x, y)
        self.img.paste(ebene, (round(px - ebene.width / 2), round(py - ebene.height / 2)), ebene)

    def textbreite(self, txt, groesse, art="fett"):
        font = schrift(round(groesse * self.s), art)
        l, _, r, _ = font.getbbox(txt)
        return (r - l) / self.s

    # ------------------------------------------------------------ Fertig
    def unschaerfe(self, radius):
        self.img = self.img.filter(ImageFilter.GaussianBlur(radius * self.s))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def ergebnis(self, breite_px, hoehe_px):
        if self.img.size == (breite_px, hoehe_px):
            return self.img
        return self.img.resize((breite_px, hoehe_px), Image.LANCZOS)


def drehe(p, winkel_grad, um=(0, 0)):
    w = math.radians(winkel_grad)
    x, y = p[0] - um[0], p[1] - um[1]
    return (um[0] + x * math.cos(w) - y * math.sin(w), um[1] + x * math.sin(w) + y * math.cos(w))
