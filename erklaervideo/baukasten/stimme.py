"""Sprechtext -> Stimme.

Standard: **Kokoro**, eine freie, menschlich klingende Vorlese-Stimme. Sie läuft
ohne Grafikkarte in der Cloud und lokal. Gewählte Stimme: ``am_fenrir`` (Mann,
amerikanisch, tief). Modell (~330 MB) und Stimme werden beim ersten Aufruf von
huggingface.co nach ``erklaervideo/modelle/`` geladen.

Wege, eine Stimme ins Video zu bringen:
1. Kokoro automatisch:  Film(..., sprecher="am_fenrir") – jede Szene spricht ihren ``text=``
2. Fertige Aufnahme:    Film(..., stimme="sprechtext.wav")
3. Chatterbox lokal:    python -m baukasten.stimme "Text" out.wav --chatterbox --referenz B1.wav

Kommandozeile (Kokoro):  python -m baukasten.stimme "Hello there." probe.wav --stimme am_fenrir
"""
import argparse
import hashlib
import urllib.request
from functools import lru_cache
from pathlib import Path

import numpy as np

STANDARD_STIMME = "am_fenrir"
MODELL_ORDNER = Path(__file__).resolve().parents[1] / "modelle"
_HF = "https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main"
STIMMEN = {  # Auswahl guter englischer Kokoro-Stimmen
    "am_fenrir": "Mann, US, tief (gewählt)", "am_michael": "Mann, US, ruhig", "am_puck": "Mann, US, lebhaft",
    "bm_george": "Mann, UK, Doku-Erzähler", "bm_fable": "Mann, UK", "af_heart": "Frau, US, warm",
    "af_bella": "Frau, US, lebhaft", "bf_emma": "Frau, UK",
}


def _hole(url, ziel):
    if not ziel.exists():
        ziel.parent.mkdir(parents=True, exist_ok=True)
        print(f"Lade {ziel.name} … (einmalig)", flush=True)
        tmp = ziel.with_suffix(ziel.suffix + ".teil")
        urllib.request.urlretrieve(url, tmp)
        tmp.replace(ziel)
    return ziel


@lru_cache(maxsize=1)
def _kokoro_modell():
    try:
        from kokoro_onnx import Kokoro
    except ImportError as e:
        raise RuntimeError("Für die Stimme zuerst installieren:  python -m pip install kokoro-onnx") from e
    modell = _hole(f"{_HF}/onnx/model.onnx", MODELL_ORDNER / "kokoro-v1.0.onnx")
    leer = MODELL_ORDNER / "leer.npz"            # Kokoro verlangt eine Stimmen-Datei; Stimmen geben wir direkt
    if not leer.exists():
        np.savez(leer, x=np.zeros((510, 1, 256), np.float32))
    return Kokoro(str(modell), str(leer))


@lru_cache(maxsize=16)
def _kokoro_stimme(name):
    pfad = _hole(f"{_HF}/voices/{name}.bin", MODELL_ORDNER / f"{name}.bin")
    return np.fromfile(pfad, dtype=np.float32).reshape(-1, 1, 256)


def kokoro(text, stimme=STANDARD_STIMME, tempo=1.0, sprache=None):
    """Text mit Kokoro sprechen. Gibt (samples float32, samplerate) zurück."""
    sprache = sprache or ("en-gb" if stimme.startswith("b") else "en-us")
    return _kokoro_modell().create(text, voice=_kokoro_stimme(stimme), speed=tempo, lang=sprache)


def sprich(text, stimme=STANDARD_STIMME, tempo=1.0, cache=None):
    """Text sprechen und als WAV im Cache ablegen (gleicher Text = keine neue Berechnung). Gibt den Pfad zurück."""
    from .audio import schreibe_wav_sr
    schluessel = hashlib.sha1(f"{stimme}|{tempo}|{text}".encode()).hexdigest()[:16]
    cache = Path(cache) if cache else MODELL_ORDNER / "cache"
    pfad = cache / f"{stimme}_{schluessel}.wav"
    if not pfad.exists():
        cache.mkdir(parents=True, exist_ok=True)
        samples, sr = kokoro(text, stimme, tempo)
        schreibe_wav_sr(pfad, samples, sr)
    return pfad


def chatterbox(text, ausgabe, referenz=None, sprache="en", geraet=None, ausdruck=0.5, cfg=0.5):
    """Erzeugt eine WAV-Datei mit Chatterbox (nur lokal, am besten mit NVIDIA-Grafikkarte)."""
    try:
        import torch
        import torchaudio
    except ImportError as e:
        raise RuntimeError("Für Chatterbox zuerst installieren:  pip install chatterbox-tts") from e
    geraet = geraet or ("cuda" if torch.cuda.is_available() else "cpu")
    if sprache == "en":
        from chatterbox.tts import ChatterboxTTS
        modell = ChatterboxTTS.from_pretrained(device=geraet)
        wav = modell.generate(text, audio_prompt_path=referenz, exaggeration=ausdruck, cfg_weight=cfg)
    else:
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        modell = ChatterboxMultilingualTTS.from_pretrained(device=geraet)
        wav = modell.generate(text, language_id=sprache, audio_prompt_path=referenz,
                              exaggeration=ausdruck, cfg_weight=cfg)
    ausgabe = Path(ausgabe)
    ausgabe.parent.mkdir(parents=True, exist_ok=True)
    torchaudio.save(str(ausgabe), wav, modell.sr)
    return ausgabe


def main():
    ap = argparse.ArgumentParser(description="Sprechtext vertonen (Standard: Kokoro, Stimme am_fenrir)")
    ap.add_argument("text", help="Sprechtext oder Pfad zu einer .txt-Datei")
    ap.add_argument("ausgabe", help="Ziel, z. B. stimme.wav")
    ap.add_argument("--stimme", default=STANDARD_STIMME, help=", ".join(STIMMEN))
    ap.add_argument("--tempo", type=float, default=1.0)
    ap.add_argument("--chatterbox", action="store_true", help="Chatterbox statt Kokoro (nur lokal)")
    ap.add_argument("--referenz", help="Chatterbox: Beispielaufnahme der Wunschstimme (wav, 5–15 s)")
    ap.add_argument("--sprache", default="en")
    ap.add_argument("--ausdruck", type=float, default=0.55, help="Chatterbox exaggeration")
    ap.add_argument("--cfg", type=float, default=0.45, help="Chatterbox cfg_weight")
    a = ap.parse_args()
    text = Path(a.text).read_text(encoding="utf-8") if a.text.endswith(".txt") else a.text
    if a.chatterbox:
        print("Fertig:", chatterbox(text, a.ausgabe, a.referenz, a.sprache, ausdruck=a.ausdruck, cfg=a.cfg))
    else:
        from .audio import schreibe_wav_sr
        samples, sr = kokoro(text, a.stimme, a.tempo)
        schreibe_wav_sr(a.ausgabe, samples, sr)
        print(f"Fertig: {a.ausgabe} ({len(samples) / sr:.1f} s)")


if __name__ == "__main__":
    main()
