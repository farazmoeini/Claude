"""Sprechtext -> Stimme.

Drei Wege, eine Stimme ins Video zu bringen:
1. Fertige Aufnahme:   Film(..., stimme="sprechtext.wav")   (wav, mp3, m4a … – alles, was ffmpeg liest)
2. Chatterbox lokal:   python -m baukasten.stimme "Text" sprechtext.wav --referenz B1.wav --sprache de
3. Ohne Stimme:        Film(..., stimme=None) – dann nur Musik, Effekte und Untertitel.

Chatterbox läuft nur auf dem eigenen PC (am besten mit NVIDIA-Grafikkarte) und
ist optional: ``pip install chatterbox-tts``. Mit ``--referenz`` klont es die
Stimme aus einer kurzen Beispielaufnahme (z. B. Eure Stimme „B1“).
"""
import argparse
from pathlib import Path


def chatterbox(text, ausgabe, referenz=None, sprache="de", geraet=None, ausdruck=0.5, cfg=0.5):
    """Erzeugt eine WAV-Datei mit Chatterbox. Gibt den Pfad zurück."""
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
    ap = argparse.ArgumentParser(description="Sprechtext mit Chatterbox vertonen")
    ap.add_argument("text", help="Sprechtext oder Pfad zu einer .txt-Datei")
    ap.add_argument("ausgabe", help="Ziel, z. B. stimme.wav")
    ap.add_argument("--referenz", help="Beispielaufnahme der Wunschstimme (wav, 5–15 s)")
    ap.add_argument("--sprache", default="de")
    ap.add_argument("--ausdruck", type=float, default=0.5, help="0.25 ruhig … 1.0 sehr lebhaft")
    a = ap.parse_args()
    text = Path(a.text).read_text(encoding="utf-8") if a.text.endswith(".txt") else a.text
    print("Fertig:", chatterbox(text, a.ausgabe, a.referenz, a.sprache, ausdruck=a.ausdruck))


if __name__ == "__main__":
    main()
