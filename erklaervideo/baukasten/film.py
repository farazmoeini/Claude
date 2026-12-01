"""Der Film: Szenen aneinanderreihen, Übergänge, Kamera, Untertitel, Ton, Rendern.

    film = Film("vulkan")

    @film.szene(dauer=4, text="Warum spuckt ein Vulkan Feuer?", toene=[(0.5, "pop")])
    def frage(b, t):
        himmel(b, "tag")
        figur(b, 540, 1500, pose="denken", t=t, brille="augen")

    film.start()      # liest die Kommandozeile: --vorschau, --bild 2.5, --entwurf
"""
import argparse
import math
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from . import audio
from .leinwand import Bild, schrift
from .werkzeuge import federn, klemm, lerp, phase, sanft

FORMATE = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080)}
QUALITAET = {
    # skala: logische Koordinaten -> Zeichenpixel; aus: Ausgabegrösse relativ zum Format
    "final": dict(skala=2.0, aus=1.0, fps=None),
    "entwurf": dict(skala=0.5, aus=0.5, fps=15),
}


@dataclass
class Szene:
    name: str
    dauer: float
    zeichne: object
    text: str = None
    toene: list = field(default_factory=list)
    kamera: object = None
    uebergang: str = "wisch"
    uebergang_dauer: float = 0.4
    start: float = 0.0
    stimme: object = None        # Sprach-Samples (44.1 kHz) dieser Szene
    sprech_dauer: float = 0.0
    feste_dauer: object = None


class Film:
    def __init__(self, name, format="9:16", fps=30, musik="beat", musik_lautstaerke=0.22,
                 stimme=None, stimme_start=0.3, untertitel=True, ausgabe=None, kamera_drift=True,
                 hintergrund="papier", sprecher=None, tempo=1.0, pause_vor=0.35, pause_nach=0.6):
        """
        format      "9:16" (Shorts), "16:9" (YouTube), "1:1"
        musik       "beat", "ruhig", "spannung" oder None
        sprecher    Kokoro-Stimme, z. B. "am_fenrir": jede Szene spricht ihren text=;
                    Szenen ohne dauer= dauern dann genau so lange wie ihr Sprechtext
        stimme      stattdessen eine fertige Aufnahme für den ganzen Film (wav/mp3) oder None
        untertitel  True = Szenen-Texte unten einblenden
        """
        self.name = name
        self.B, self.H = FORMATE[format]
        self.fps = fps
        self.musik = musik
        self.musik_lautstaerke = musik_lautstaerke
        self.stimme = stimme
        self.stimme_start = stimme_start
        self.untertitel_an = untertitel
        self.kamera_drift = kamera_drift
        self.hintergrund = hintergrund
        haupt = getattr(sys.modules.get("__main__"), "__file__", None)
        basis = Path(haupt).resolve().parent if haupt else Path.cwd()
        self.ausgabe = Path(ausgabe) if ausgabe else basis / "ausgabe"
        if self.stimme and not Path(self.stimme).is_absolute():
            self.stimme = basis / self.stimme
        self.sprecher = sprecher
        self.tempo = tempo
        self.pause_vor, self.pause_nach = pause_vor, pause_nach
        self._bereit = False
        self.szenen = []
        self.toene_global = []
        self.wackler = []
        self._untertitel = None

    # ------------------------------------------------------------ Aufbau
    def szene(self, dauer=None, text=None, toene=(), kamera=None, uebergang="wisch", uebergang_dauer=0.4):
        """Decorator für eine Szene. Die Funktion bekommt (b, t): Bild und Sekunden seit Szenenstart –
        oder (b, t, s): dann ist s.dauer die (ggf. automatisch berechnete) Szenenlänge.

        dauer     Sekunden; None = so lang wie der gesprochene text (nur mit sprecher=)

        toene     [(sekunde_in_szene, "name"), (sek, "name", lautstaerke), ...]
        kamera    (zoom_start, zoom_ende) oder dict(zoom=(a, b), ziel=(x, y))
        uebergang "wisch", "blende", "zoom" oder None (harter Schnitt)
        """
        def deko(fn):
            import inspect
            zeichne = fn
            if len(inspect.signature(fn).parameters) < 3:
                zeichne = lambda b, t, s, _f=fn: _f(b, t)  # noqa: E731
            self.szenen.append(Szene(fn.__name__, dauer or 0.0, zeichne, text, list(toene), kamera,
                                     uebergang if self.szenen else None, uebergang_dauer, 0.0,
                                     feste_dauer=dauer))
            self._bereit = False
            return fn
        return deko

    def ton(self, name, bei, lautstaerke=1.0, **parameter):
        """Effekt zu einer absoluten Zeit im Film."""
        self.toene_global.append((bei, name, lautstaerke, parameter))

    def wackeln(self, bei, staerke=1.0):
        """Kurzes Kamerawackeln (absolute Zeit)."""
        self.wackler.append((bei, staerke))

    def untertitel(self, liste):
        """Eigene Untertitel statt der Szenen-Texte: [(start, ende, "Text"), ...]."""
        self._untertitel = list(liste)

    def _vorbereiten(self):
        """Stimmen erzeugen (Kokoro, mit Cache), Szenenlängen und Startzeiten festlegen."""
        if self._bereit:
            return
        start = 0.0
        for n, s in enumerate(self.szenen, 1):
            if self.sprecher and s.text and s.stimme is None:
                from .stimme import sprich
                print(f"  Stimme Szene {n}/{len(self.szenen)} ({s.name}) …", flush=True)
                s.stimme = audio.lade_audio(sprich(s.text, self.sprecher, self.tempo, self.ausgabe / "stimme_cache"))
                s.sprech_dauer = len(s.stimme) / audio.SR
            noetig = self.pause_vor + s.sprech_dauer + self.pause_nach if s.stimme is not None else 0.0
            if s.feste_dauer is None and not noetig:
                raise ValueError(f"Szene „{s.name}“ braucht dauer= (oder text= mit sprecher=)")
            s.dauer = max(s.feste_dauer or 0.0, noetig)
            s.start = start
            start += s.dauer
        self._bereit = True

    @property
    def dauer(self):
        self._vorbereiten()
        return sum(s.dauer for s in self.szenen)

    # ------------------------------------------------------------ Bild
    def _finde(self, t):
        self._vorbereiten()
        for i, s in enumerate(self.szenen):
            if t < s.start + s.dauer or i == len(self.szenen) - 1:
                return i, t - s.start
        raise ValueError("Film hat keine Szenen")

    def _ausgabe_groesse(self, q):
        a = QUALITAET[q]["aus"]
        return int(self.B * a) // 2 * 2, int(self.H * a) // 2 * 2

    def _szene_bild(self, i, lt, q, t_global):
        s = self.szenen[i]
        b = Bild(self.B, self.H, QUALITAET[q]["skala"], self.hintergrund)
        s.zeichne(b, lt, s)
        img = b.ergebnis(*self._ausgabe_groesse(q))
        return self._kamera(img, s, lt, t_global)

    def _kamera(self, img, s, lt, t):
        w, h = img.size
        z, ziel = 1.0, (self.B / 2, self.H / 2)
        if s.kamera:
            k = s.kamera if isinstance(s.kamera, dict) else dict(zoom=s.kamera)
            z0, z1 = k.get("zoom", (1, 1))
            fort = sanft(lt / s.dauer) if k.get("sanft", True) else klemm(lt / s.dauer)
            z = lerp(z0, z1, fort)
            if "ziel" in k:
                ziel = (lerp(self.B / 2, k["ziel"][0], fort), lerp(self.H / 2, k["ziel"][1], fort))
        dx = dy = 0.0
        if self.kamera_drift:
            z *= 1.025 + 0.01 * math.sin(t * 0.5)
            dx += 7 * math.sin(t * 0.37)
            dy += 6 * math.sin(t * 0.29 + 1)
        for bei, staerke in self.wackler:
            d = t - bei
            if 0 <= d < 0.45:
                a = 22 * staerke * (1 - d / 0.45) ** 2
                dx += a * math.sin(d * 75)
                dy += a * math.cos(d * 61)
        z = max(z, 1.0)                     # herauszoomen über das Bild hinaus geht nicht
        if abs(z - 1) < 1e-3 and not dx and not dy:
            return img
        f = w / self.B
        cw, ch = w / z, h / z
        cx = min(max((ziel[0] + dx) * f, cw / 2), w - cw / 2)
        cy = min(max((ziel[1] + dy) * f, ch / 2), h - ch / 2)
        return img.resize((w, h), Image.BICUBIC, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))

    def bild(self, t, q="final"):
        """Fertiges Videobild zur Zeit t (Sekunden) als PIL-Bild."""
        i, lt = self._finde(t)
        s = self.szenen[i]
        img = self._szene_bild(i, lt, q, t)
        if s.uebergang and i > 0 and lt < s.uebergang_dauer:
            vor = self.szenen[i - 1]
            alt = self._szene_bild(i - 1, vor.dauer + lt, q, t)
            img = _uebergang(alt, img, sanft(lt / s.uebergang_dauer), s.uebergang)
        if self.untertitel_an:
            self._zeichne_untertitel(img, t)
        return img

    # ------------------------------------------------------------ Untertitel
    def _untertitel_liste(self):
        if self._untertitel is not None:
            return self._untertitel
        liste = []
        for s in self.szenen:
            if not s.text:
                continue
            stuecke = _zerlege(s.text, 44 if self.H > self.B else 72)
            gesamt = sum(len(x) for x in stuecke)
            if s.stimme is not None:   # Untertitel laufen mit der Stimme mit
                t = s.start + self.pause_vor
                verfuegbar = s.sprech_dauer + 0.2
            else:
                t = s.start + 0.15
                verfuegbar = s.dauer - 0.25
            for x in stuecke:
                d = verfuegbar * len(x) / gesamt
                liste.append((t, t + d, x))
                t += d
        return liste

    def _zeichne_untertitel(self, img, t):
        for start, ende, txt in self._untertitel_liste():
            if start <= t < ende:
                b = Bild.auf(img, self.B, self.H)
                s = 0.85 + 0.15 * federn(phase(t, start, 0.2))
                g = (64 if self.H > self.B else 56) * s
                zeilen = _umbrechen(b, txt, g, self.B * 0.86)
                y0 = self.H * (0.80 if self.H > self.B else 0.86) - (len(zeilen) - 1) * g * 0.6
                for j, z in enumerate(zeilen):
                    b.text(z, self.B / 2, y0 + j * g * 1.2, g, "weiss", "tinte", randbreite=g * 0.13)
                return

    # ------------------------------------------------------------ Ton
    def tonspur(self):
        self._vorbereiten()
        effekte = []
        for s in self.szenen:
            for eintrag in s.toene:
                sek, name, *rest = eintrag
                effekte.append((s.start + sek, audio.effekt(name), rest[0] if rest else 1.0))
            if s.uebergang:
                effekte.append((max(0, s.start - 0.15), audio.wusch(), 1.0))
        for bei, name, laut, par in self.toene_global:
            effekte.append((bei, audio.effekt(name, **par), laut))
        stimme, stimme_start = None, self.stimme_start
        if any(s.stimme is not None for s in self.szenen):
            stimme = np.zeros(int(self.dauer * audio.SR) + 1, dtype=np.float32)
            stimme_start = 0.0
            for s in self.szenen:
                if s.stimme is not None:
                    audio._setze(stimme, s.stimme, s.start + self.pause_vor)
        elif self.stimme:
            stimme = audio.lade_audio(self.stimme)
            ende = self.stimme_start + len(stimme) / audio.SR
            if ende > self.dauer:
                print(f"Achtung: Stimme ({ende:.1f} s) ist länger als der Film ({self.dauer:.1f} s).")
        musik = audio.musik(self.dauer, self.musik) if self.musik else None
        return audio.abmischen(self.dauer, stimme, stimme_start, musik, self.musik_lautstaerke, effekte)

    # ------------------------------------------------------------ Ausgabe
    def vorschau(self, anzahl=12, zeiten=None, spalten=6, pfad=None):
        """Kontaktbogen: viele kleine Bilder in EINER Datei (spart beim Anschauen Tokens)."""
        zeiten = zeiten or [self.dauer * (i + 0.5) / anzahl for i in range(anzahl)]
        bilder = [self.bild(t, "entwurf") for t in zeiten]
        w, h = bilder[0].size
        kw, kh = w // 2, h // 2
        zeilen = math.ceil(len(bilder) / spalten)
        bogen = Image.new("RGB", (kw * min(spalten, len(bilder)), kh * zeilen), "white")
        d = ImageDraw.Draw(bogen)
        font = schrift(22)
        for n, (t, img) in enumerate(zip(zeiten, bilder)):
            x, y = (n % spalten) * kw, (n // spalten) * kh
            bogen.paste(img.resize((kw, kh), Image.LANCZOS), (x, y))
            d.text((x + 6, y + 4), f"{t:.1f}s", font=font, fill="white", stroke_width=3, stroke_fill="black")
        pfad = Path(pfad) if pfad else self.ausgabe / f"{self.name}_vorschau.png"
        pfad.parent.mkdir(parents=True, exist_ok=True)
        bogen.save(pfad)
        return pfad

    def standbild(self, t, pfad=None, q="final"):
        pfad = Path(pfad) if pfad else self.ausgabe / f"{self.name}_{t:05.2f}s.png"
        pfad.parent.mkdir(parents=True, exist_ok=True)
        self.bild(t, q).save(pfad)
        return pfad

    def render(self, q="final", pfad=None):
        """Ganzes Video als MP4 (H.264 + AAC)."""
        fps = QUALITAET[q]["fps"] or self.fps
        w, h = self._ausgabe_groesse(q)
        self.ausgabe.mkdir(parents=True, exist_ok=True)
        pfad = Path(pfad) if pfad else self.ausgabe / f"{self.name}{'_entwurf' if q == 'entwurf' else ''}.mp4"
        ton = self.ausgabe / f"{self.name}_ton.wav"
        audio.schreibe_wav(ton, self.tonspur())
        n = int(round(self.dauer * fps))
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
               "-r", str(fps), "-i", "-", "-i", str(ton), "-c:v", "libx264", "-preset", "medium",
               "-crf", "18" if q == "final" else "26", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
               "-shortest", "-movflags", "+faststart", str(pfad)]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        t0 = time.time()
        try:
            for f in range(n):
                proc.stdin.write(self.bild(f / fps, q).tobytes())
                if f % max(1, n // 10) == 0 and f:
                    rest = (time.time() - t0) / f * (n - f)
                    print(f"  {100 * f // n:3d} %  (noch ca. {rest:.0f} s)", flush=True)
        finally:
            proc.stdin.close()
            proc.wait()
            ton.unlink(missing_ok=True)
        if proc.returncode:
            raise RuntimeError("ffmpeg ist fehlgeschlagen")
        print(f"Fertig: {pfad}  ({self.dauer:.1f} s, {time.time() - t0:.0f} s Renderzeit)")
        return pfad

    def start(self):
        """Kommandozeile:  (ohne) = fertiges Video | --entwurf | --vorschau [N] | --bild SEK [SEK …]"""
        ap = argparse.ArgumentParser(description=f"Erklärvideo „{self.name}“ rendern")
        ap.add_argument("--entwurf", action="store_true", help="schnell, halbe Grösse, 15 fps")
        ap.add_argument("--vorschau", type=int, nargs="?", const=12, help="Kontaktbogen mit N Bildern")
        ap.add_argument("--bild", type=float, nargs="+", help="Standbild(er) zu diesen Sekunden")
        a = ap.parse_args()
        print(f"„{self.name}“: {len(self.szenen)} Szenen, {self.dauer:.1f} s")
        if a.vorschau:
            print("Vorschau:", self.vorschau(a.vorschau))
        elif a.bild:
            for t in a.bild:
                print("Bild:", self.standbild(t))
        else:
            self.render("entwurf" if a.entwurf else "final")


# ------------------------------------------------------------ Hilfen
def _uebergang(alt, neu, k, art):
    if art == "blende":
        return Image.blend(alt, neu, k)
    w, h = neu.size
    if art == "zoom":
        z = 1 + 0.8 * k
        cw, ch = w / z, h / z
        alt = alt.resize((w, h), Image.BICUBIC, box=((w - cw) / 2, (h - ch) / 2, (w + cw) / 2, (h + ch) / 2))
        return Image.blend(alt, neu, k)
    # "wisch": weiche Kante läuft von links nach rechts
    band = w * 0.25
    kante = k * (w + band) - band
    x = np.arange(w, dtype=np.float32)
    zeile = np.clip((kante + band - x) / band, 0, 1)
    maske = Image.fromarray((np.repeat(zeile[None, :], h, axis=0) * 255).astype(np.uint8), "L")
    return Image.composite(neu, alt, maske)


def _zerlege(text, max_zeichen=44):
    """Sprechtext in Untertitel-Häppchen: erst nach Sätzen, lange Sätze in ausgewogene Teile."""
    import re
    saetze = [x.strip() for x in re.split(r"(?<=[.!?])\s+", text) if x.strip()]
    stuecke = []
    for satz in saetze:
        woerter = satz.split()
        teile = max(1, math.ceil(len(satz) / max_zeichen))
        ziel = len(satz) / teile
        akt = ""
        for w in woerter:
            probe = f"{akt} {w}".strip()
            if akt and len(probe) > ziel * 1.15:
                stuecke.append(akt)
                akt = w
            elif akt and akt[-1] == "," and len(akt) > ziel * 0.6:
                stuecke.append(akt)
                akt = w
            else:
                akt = probe
        if akt:
            stuecke.append(akt)
    return stuecke


def _umbrechen(b, text, groesse, max_breite):
    zeilen, akt = [], ""
    for wort in text.split():
        probe = f"{akt} {wort}".strip()
        if akt and b.textbreite(probe, groesse) > max_breite:
            zeilen.append(akt)
            akt = wort
        else:
            akt = probe
    return zeilen + [akt] if akt else zeilen
