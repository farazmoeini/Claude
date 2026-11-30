"""Soundeffekte und Musik – alles synthetisch erzeugt, keine Dateien nötig.

Lautstärken sind bewusst zurückhaltend: Das „Wusch“ bei Übergängen und beim
Pinsel ist ein dumpfes, leises Rauschen (Wunsch aus dem Himmel-Video v3).
"""
import subprocess
import wave

import numpy as np

SR = 44100


def _t(dauer):
    return np.arange(int(dauer * SR)) / SR


def _rauschen(dauer, seed=0):
    return np.random.default_rng(seed).uniform(-1, 1, int(dauer * SR))


def tiefpass(x, grenze):
    n = len(x)
    if n == 0:
        return x
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    X *= 1 / (1 + (f / grenze) ** 4)
    return np.fft.irfft(X, n)


def hochpass(x, grenze):
    return x - tiefpass(x, grenze)


def _norm(x, peak=1.0):
    m = np.max(np.abs(x)) or 1.0
    return (x / m * peak).astype(np.float32)


# ------------------------------------------------------------ Effekte
def treffer(hoehe=1.0):
    """Weiches „Bonk“, wenn eine Lichtkugel den Kopf trifft."""
    t = _t(0.2)
    f = 420 * hoehe * (0.55 + 0.45 * np.exp(-t * 30))
    ton = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 22)
    klick = tiefpass(_rauschen(0.2, 1), 2500) * np.exp(-t * 120) * 0.6
    return _norm(ton + klick, 0.55)


def wusch(dauer=0.45, seed=2):
    """Leises, dumpfes Rauschen für Übergänge und Pinselstriche."""
    k = np.linspace(0, 1, int(dauer * SR))
    x = tiefpass(_rauschen(dauer, seed), 700) * np.sin(np.pi * k) ** 2
    return _norm(x, 0.12)


def pop(hoehe=1.0):
    """Kurzes „Plopp“ für eingeblendete Texte."""
    t = _t(0.09)
    f = (480 + 500 * t / 0.09) * hoehe
    return _norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 35), 0.32)


def stempel():
    """Weicher, dumpfer Schlag (z. B. für das rote X)."""
    t = _t(0.35)
    f = 70 + 60 * np.exp(-t * 25)
    dumpf = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 13)
    filz = tiefpass(_rauschen(0.35, 3), 380) * np.exp(-t * 30) * 0.5
    return _norm(dumpf + filz, 0.45)


def ding():
    """Heller Glockenton (Aha-Moment, z. B. „PHYSICS!“)."""
    t = _t(1.1)
    x = (np.sin(2 * np.pi * 1046 * t) + 0.5 * np.sin(2 * np.pi * 1568 * t) + 0.25 * np.sin(2 * np.pi * 2093 * t))
    return _norm(x * np.exp(-t * 4.5) * (1 - np.exp(-t * 400)), 0.3)


def glitzer():
    """Aufsteigendes Funkeln (Regenbogen, Zauber, Erkenntnis)."""
    out = np.zeros(int(0.5 * SR))
    for i, f in enumerate((1318, 1568, 1976, 2349, 2637)):
        t = _t(0.18)
        s = np.sin(2 * np.pi * f * t) * np.exp(-t * 28)
        a = int(i * 0.06 * SR)
        out[a:a + len(s)] += s
    return _norm(out, 0.18)


def rumpeln(dauer=1.2):
    """Tiefes Grollen (Vulkan, Erdbeben, Gewitter)."""
    k = np.linspace(0, 1, int(dauer * SR))
    x = tiefpass(_rauschen(dauer, 4), 110) * np.sin(np.pi * k) ** 0.7
    return _norm(x, 0.5)


def blubb(hoehe=1.0):
    t = _t(0.14)
    f = (180 + 520 * (t / 0.14) ** 2) * hoehe
    return _norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.14), 0.3)


def klick():
    t = _t(0.03)
    return _norm(hochpass(_rauschen(0.03, 5), 2000) * np.exp(-t * 200), 0.2)


EFFEKTE = dict(treffer=treffer, wusch=wusch, pop=pop, stempel=stempel, ding=ding, glitzer=glitzer,
               rumpeln=rumpeln, blubb=blubb, klick=klick)


def effekt(name, **kw):
    return EFFEKTE[name](**kw)


# ------------------------------------------------------------ Musik
_AKKORDE = {  # Grundton (Hz, Bass-Oktave) und Akkordtöne (Oktave 4)
    "C": (65.41, (261.63, 329.63, 392.00)),
    "G": (98.00, (246.94, 293.66, 392.00)),
    "Am": (110.00, (261.63, 329.63, 440.00)),
    "F": (87.31, (261.63, 349.23, 440.00)),
    "Dm": (73.42, (293.66, 349.23, 440.00)),
    "Em": (82.41, (246.94, 329.63, 392.00)),
}
STILE = {
    "beat": dict(bpm=100, folge=("C", "G", "Am", "F"), kick=1.0, clap=0.35, hat=0.12, bass=0.35, arp=0.14),
    "ruhig": dict(bpm=84, folge=("F", "C", "G", "Am"), kick=0.5, clap=0.0, hat=0.06, bass=0.3, arp=0.18),
    "spannung": dict(bpm=112, folge=("Am", "F", "Dm", "Em"), kick=1.0, clap=0.3, hat=0.14, bass=0.4, arp=0.12),
}


def _setze(spur, klang, sek):
    a = int(sek * SR)
    if a >= len(spur):
        return
    e = min(len(spur), a + len(klang))
    spur[a:e] += klang[:e - a]


def musik(dauer, stil="beat", seed=0):
    """Fröhlicher Loop mit Beat (Kick, Clap, Hi-Hat, Bass, Arpeggio). Normiert auf 1."""
    s = STILE[stil]
    spur = np.zeros(int((dauer + 1) * SR), dtype=np.float64)
    beat = 60 / s["bpm"]
    t = _t(0.35)
    kick = np.sin(2 * np.pi * np.cumsum(50 + 90 * np.exp(-t * 30)) / SR) * np.exp(-t * 12)
    tc = _t(0.2)
    clap = hochpass(tiefpass(_rauschen(0.2, 11), 2400), 700) * np.exp(-tc * 28)
    th = _t(0.06)
    hat = hochpass(_rauschen(0.06, 12), 7000) * np.exp(-th * 70)
    takt = 4 * beat
    n_takte = int(dauer / takt) + 2
    for i in range(n_takte):
        akk = s["folge"][i % len(s["folge"])]
        grund, toene = _AKKORDE[akk]
        t0 = i * takt
        for b_ in range(4):
            if b_ in (0, 2):
                _setze(spur, kick * s["kick"], t0 + b_ * beat)
            if b_ in (1, 3) and s["clap"]:
                _setze(spur, clap * s["clap"], t0 + b_ * beat)
        for a in range(8):
            _setze(spur, hat * s["hat"] * (1.0 if a % 2 else 0.6), t0 + a * beat / 2)
            tb = _t(beat / 2)
            fb = grund * (2 if a in (3, 7) else 1)
            bass = (np.sin(2 * np.pi * fb * tb) + 0.3 * np.sin(2 * np.pi * 2 * fb * tb)) * np.exp(-tb * 5)
            _setze(spur, bass * s["bass"], t0 + a * beat / 2)
            ta = _t(beat)
            fa = toene[[0, 1, 2, 1, 0, 2, 1, 2][a]] * (2 if a >= 4 else 1)
            arp = (np.sin(2 * np.pi * fa * ta) + 0.2 * np.sin(2 * np.pi * 2 * fa * ta)) * np.exp(-ta * 7)
            _setze(spur, arp * s["arp"], t0 + a * beat / 2)
    spur = spur[:int(dauer * SR)]
    k = np.ones_like(spur)
    ein, aus = int(0.4 * SR), int(1.5 * SR)
    k[:ein] = np.linspace(0, 1, ein)
    k[-aus:] = np.linspace(1, 0, aus)
    return _norm(spur * k, 1.0)


# ------------------------------------------------------------ Dateien
def lade_audio(pfad):
    """Beliebige Audiodatei (wav, mp3, …) als Mono-Float-Array laden (über ffmpeg)."""
    roh = subprocess.run(["ffmpeg", "-v", "error", "-i", str(pfad), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(roh, dtype=np.float32).copy()


def schreibe_wav(pfad, daten):
    schreibe_wav_sr(pfad, daten, SR, kanaele=2)


def schreibe_wav_sr(pfad, daten, sr, kanaele=1):
    x = np.clip(np.asarray(daten, dtype=np.float64), -1, 1)
    pcm = (x * 32767).astype("<i2")
    if kanaele == 2:
        pcm = np.repeat(pcm[:, None], 2, axis=1)
    with wave.open(str(pfad), "wb") as w:
        w.setnchannels(kanaele)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def abmischen(dauer, stimme=None, stimme_start=0.0, musik_spur=None, musik_lautstaerke=0.22, effekte=()):
    """Alles zu einer Spur mischen. effekte = [(sekunde, klang_array, lautstaerke), ...].

    Die Musik wird automatisch leiser, solange die Stimme spricht.
    """
    n = int(dauer * SR)
    mix = np.zeros(n, dtype=np.float64)
    duck = np.ones(n)
    if stimme is not None and len(stimme):
        _setze(mix, stimme.astype(np.float64), stimme_start)
        spur = np.zeros(n)
        _setze(spur, np.abs(stimme.astype(np.float64)), stimme_start)
        fenster = int(0.25 * SR)
        glatt = np.convolve(spur, np.ones(fenster) / fenster, mode="same")
        duck = 1 - 0.5 * np.clip(glatt / 0.04, 0, 1)
    if musik_spur is not None:
        mix[:len(musik_spur)] += musik_spur[:n] * musik_lautstaerke * duck[:len(musik_spur)]
    for sek, klang, laut in effekte:
        _setze(mix, klang.astype(np.float64) * laut, sek)
    spitze = np.max(np.abs(mix)) if n else 0
    if spitze > 0.97:
        mix = np.tanh(mix / spitze * 1.6) / np.tanh(1.6) * 0.97
    return mix.astype(np.float32)
