# Erklärvideo-Baukasten

Englische Erklärvideos (YouTube 16:9, auch über 10 Minuten, oder Shorts 9:16) mit dem
Strichmännchen-Forscher. Er hat eine Brille als Erkennungszeichen und führt die
Experimente selbst vor. Ein neues Video braucht nur noch die Szenen, meist 50 bis 100 Zeilen.
Figur, Hintergründe, Effekte, Untertitel, Soundeffekte, Musik, Kamera und
Übergänge liefert der Baukasten.

Er braucht nur **Python und ffmpeg** und läuft in der Cloud genauso wie lokal unter Windows,
macOS und Linux.

## Installation unter Windows

PowerShell öffnen und einmalig ausführen:

```powershell
winget install Python.Python.3.12
winget install Gyan.FFmpeg
```

Danach PowerShell **neu öffnen**, damit `python` und `ffmpeg` gefunden werden, und im Ordner
`erklaervideo` die Pakete installieren:

```powershell
cd Pfad\zu\Claude\erklaervideo
python -m pip install -r requirements.txt
```

Test: `python beispiele\vulkan.py --entwurf` erzeugt nach wenigen Sekunden
`beispiele\ausgabe\vulkan_entwurf.mp4`.

## Benutzung

```powershell
python beispiele\himmel_blau.py --vorschau     # Kontaktbogen: 12 kleine Bilder in einer PNG
python beispiele\himmel_blau.py --bild 5 15.3  # einzelne Standbilder in voller Grösse
python beispiele\himmel_blau.py --entwurf      # schnelles Video (halbe Grösse, 15 fps)
python beispiele\himmel_blau.py                # fertiges Video, 1080x1920, 30 fps
```

Alles landet im Ordner `ausgabe` neben dem Skript. Renderzeit für das fertige Video: etwa
6 Sekunden pro Videosekunde. Der Entwurf geht etwa 20-mal schneller.

## Ein neues Video

`beispiele/vulkan.py` kopieren und die Szenen ersetzen:

```python
film = Film("vulkan", musik="spannung", stimme="sprechtext.wav")

@film.szene(dauer=4, text="Warum spuckt ein Vulkan Feuer?", toene=[(1.5, "pop")])
def frage(b, t):                       # b = Bild, t = Sekunden seit Szenenstart
    himmel(b, "tag")
    vulkan(b, 700, 1420, glut=0.2, t=t)
    boden(b, 1420)
    figur(b, 260, 1420, pose="denken", t=t, brille="augen")
    sprechblase(b, "???", t, 1.5, 330, 760)

if __name__ == "__main__":
    film.start()
```

Koordinaten: Hochformat 1080 × 1920, Querformat (`format="16:9"`) 1920 × 1080; (0, 0) ist oben links. Die Liste aller Bausteine steht in
`../.claude/skills/erklaervideo/SKILL.md`.

## Stimme

- **Kokoro (Standard, Stimme „am_fenrir“):** `Film(..., sprecher="am_fenrir")`. Jede Szene spricht ihren
  `text=`, und Szenen ohne `dauer=` dauern genau so lange wie der Text. Beim ersten Mal lädt das Modell
  (~330 MB) von huggingface.co nach `modelle/`. Probe: `python -m baukasten.stimme "Hello." probe.wav`
- **Fertige Aufnahme:** `Film(..., stimme="sprechtext.wav")`. Jedes Format, das ffmpeg liest,
  funktioniert. Die Musik wird automatisch leiser, solange gesprochen wird.
- **Chatterbox lokal** (eigene Stimme, z. B. „B1“): einmalig `python -m pip install chatterbox-tts`,
  dann

  ```powershell
  python -m baukasten.stimme "Why is the sky blue? ..." sprechtext.wav --chatterbox --referenz B1.wav
  ```

  `--referenz` ist eine kurze Aufnahme (5–15 s) der gewünschten Stimme. Mit NVIDIA-Grafikkarte
  geht es deutlich schneller.
- **Ohne Stimme:** `stimme=None`. Dann laufen nur Musik, Effekte und Untertitel.

## Aufbau

| Datei | Inhalt |
|---|---|
| `baukasten/film.py` | `Film`: Szenen, Übergänge, Kamera, Untertitel, Tonspur, Rendern, Kommandozeile |
| `baukasten/figur.py` | Strichmännchen: Posen, Brille, Werkzeuge, Zucken, Gesichtslicht |
| `baukasten/hintergrund.py` | Himmel, Sonne, Wolken, Boden, Hügel, Luftmoleküle, Lichtstrahl, Regenbogen, Vulkan |
| `baukasten/effekte.py` | Lichtkugeln, Text-Pops, rotes X, Treffer-Sterne, Pfeile, Sprechblasen |
| `baukasten/audio.py` | Soundeffekte und Musik (synthetisch, keine Dateien nötig), Abmischung |
| `baukasten/stimme.py` | Chatterbox-Anbindung |
| `baukasten/werkzeuge.py` | Zeit- und Bewegungshelfer (`phase`, `sanft`, `federn`, `bahn`, `zuck` …), Farben |
| `baukasten/schrift/` | Schrift Inter (SIL Open Font License, siehe `OFL.txt`) |
| `beispiele/` | `himmel_blau.py` (29 s, Vorlage), `vulkan.py` (12 s, kurzes Testvideo) |
