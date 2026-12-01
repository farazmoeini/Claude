---
name: erklaervideo
description: Englische Erklärvideos (YouTube 16:9, auch über 10 Min., oder Shorts 9:16) mit dem Strichmännchen-Forscher und Kokoro-Stimme „am_fenrir“ aus dem Baukasten in erklaervideo/ erstellen. Verwenden, wenn der Nutzer ein Erklär-, Wissens- oder Animationsvideo möchte, z. B. „Mach ein Video über Vulkane“, „Erklärvideo zu Regenbogen“ oder „neue Version vom Himmel-Video“.
---

# Erklärvideo mit dem Baukasten

Der Baukasten in `erklaervideo/baukasten/` enthält schon die Figur, Hintergründe, Effekte,
Untertitel, Sounds, Musik, Kamera und Übergänge. **Du schreibst nur die Szenen**, als ein
Skript in `erklaervideo/beispiele/<thema>.py` mit meist 50–100 Zeilen.

**Tokens sparen:** Den Quellcode des Baukastens nicht lesen. Diese Datei und
`erklaervideo/beispiele/vulkan.py` als Vorlage reichen. Erst bei einem Fehler gezielt mit grep
in die betroffene Funktion schauen.

## Vorgaben des Nutzers (immer)

- **Sprache Englisch**: Sprechtext, Untertitel, eingeblendete Texte. Mit dem Nutzer weiter Deutsch reden.
- **Stimme Kokoro `am_fenrir`** (Mann, US, tief): `Film(..., sprecher="am_fenrir")`.
- **Querformat für YouTube**, `format="16:9"`, Länge **über 10 Minuten**, z. B. Geschichte.
  Shorts (9:16) nur auf ausdrücklichen Wunsch.
- Lange Videos: 60–120 Szenen, eine Szene ist ein bis drei Sätze Sprechtext. Szenen **ohne `dauer=`**
  dauern automatisch so lange wie ihr gesprochener `text=`. Wenn die Zeichenfunktion die Länge braucht,
  bekommt sie drei Parameter: `def szene(b, t, s)` mit `s.dauer`.
- Vor dem Bauen den Sprechtext (Englisch) dem Nutzer zur Freigabe zeigen.
- Rechenzeit ≈ 6 s pro Videosekunde, also etwa 1 Stunde für 10 Minuten. Final-Render im Hintergrund starten.
- Kokoro braucht `pip install kokoro-onnx`. Modell (~330 MB) lädt beim ersten Mal von huggingface.co
  nach `erklaervideo/modelle/` (nicht committen). Probe: `python -m baukasten.stimme "Hello." probe.wav`.

## Ablauf

1. Sprechtext klären: Thema, Länge, Szenenliste.
2. 3–6 Szenen planen. Eine Szene ist eine Aussage. Die Figur **führt das Experiment selbst vor**
   und wird von den Effekten getroffen.
3. `beispiele/vulkan.py` nach `beispiele/<thema>.py` kopieren, Szenen schreiben.
4. `python beispiele/<thema>.py --vorschau` ausführen und **nur den Kontaktbogen** ansehen
   (`ausgabe/<name>_vorschau.png`, eine einzige Bilddatei). Einzelne Stellen prüfst du mit
   `--bild 12.5`. Das Bild vor dem Ansehen auf etwa 400 px Breite verkleinern.
5. Fertig rendern: `python beispiele/<thema>.py` (etwa 6 s Rechenzeit pro Videosekunde).
   Das Video `beispiele/ausgabe/<name>.mp4` mit SendUserFile schicken.
6. Bei Änderungswünschen nur die betroffene Szene ändern.
7. Committen: das Skript ja, `ausgabe/` und Audiodateien nein (stehen in .gitignore).

## Stil-Regeln (vom Nutzer so gewünscht)

- Die Figur trägt immer die **Forscherbrille** (`brille="augen"`), sie ist das Erkennungszeichen.
  Am Anfang darf sie sie aufsetzen (`brille=sanft(phase(t, 3.6, 0.6))`).
- Am Schluss winkt die Figur (`pose="winken"`).
- **Leise Übergänge:** Das „Wusch“ bleibt dumpf und leise, wie die Voreinstellung ist. Nicht lauter machen und keine zusätzlichen Rausch-Effekte setzen.
- Treffer: Lichtkugel → `zuck()` an der Figur + `treffer_sterne` + Ton `"treffer"`.
- Grosse Texte mit `text_pop` (gelb, Umriss), Untertitel kommen automatisch aus `text=`.
- Leichte Kamerabewegung ist automatisch an. Zoom nur gezielt (`kamera=(1.0, 1.08)`).

## Gerüst

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from baukasten import *

film = Film("thema", format="16:9", sprecher="am_fenrir", musik="ruhig")   # musik "beat"|"ruhig"|"spannung"|None
BODEN = 900                                        # 16:9: 1920 breit x 1080 hoch; 9:16: 1080 x 1920; (0,0) oben links

@film.szene(text="Spoken text of this scene, also used as subtitles.", toene=[(1.0, "pop"), (2.0, "treffer", 0.8)],
            kamera=None, uebergang="wisch")        # uebergang: "wisch" | "blende" | "zoom" | None
def szene1(b, t):                                  # t = Sekunden seit Szenenstart
    himmel(b, "tag"); boden(b, BODEN)
    figur(b, 960, BODEN, pose="staunen", t=t, groesse=380, brille="augen")

if __name__ == "__main__":
    film.start()                                   # --vorschau [N] | --bild SEK… | --entwurf | (ohne) final
```

Weitere `Film`-Methoden: `film.ton("ding", bei=SEK)` (absolute Zeit), `film.wackeln(SEK, staerke)`,
`film.untertitel([(start, ende, "Text"), …])` (statt automatischer Untertitel).

## Bausteine (alle mit `from baukasten import *`)

**Figur** – `figur(b, x, y, pose, t, groesse=420, blick=1, brille=None, werkzeug=None, zucken=0, zuck_von=1, licht=None, licht_staerke=1, mund=None, augen=None, nach=None, mix=0)`
- (x, y) ist der Boden zwischen den Füssen. Höhe ≈ `groesse`. `blick=-1` schaut nach links.
- Posen: stehen, winken, streichen, hochhalten, halten, zeigen, jubeln, staunen, denken,
  erschrecken, sitzen, gehen. Übergang zwischen Posen: `nach="jubeln", mix=sanft(phase(t, 2, .5))`.
- brille: None | "stirn" | "augen" | Zahl 0..1. werkzeug: "rolle" | "prisma" | "lupe" | "stab".
- mund: laecheln, grinsen, offen, au, neutral. augen: offen, gross, zu.
- `zucken=zuck(t, TREFFER)` mit der Liste der Trefferzeiten; `zuck_von` 1 = Treffer von rechts.
- `licht="orange"` leuchtet das Gesicht an.
- `kontur="weiss"` gibt einen hellen Umriss, nötig auf dunklen Hintergründen (Nacht, Weltall).
- Rückgabe: dict mit `kopf`, `kopf_r`, `hand_v`, `hand_h`, `werkzeug`, `augen`, `huefte`, `fuesse`. Das ist das Ziel für Lichtkugeln.

**Hintergrund** – `himmel(b, "tag"|"abend"|"nacht"|"papier"|"labor"|[farben])`,
`himmel_wechsel(b, "tag", "abend", k)`, `sonne(b, x, y, r, t, f)`, `wolken(b, t)`, `wolke(b, x, y, g)`,
`boden(b, y, f)`, `huegel(b, x, y, breite, hoehe, f)` (gibt die Kuppe zurück), `molekuele(b, t, anzahl, freiraum=(x,y,r))`
(gibt die Mittelpunkte zurück), `lichtstrahl(b, p, q)`, `regenbogen_faecher(b, start, richtung, laenge, k=)`,
`regenbogen_bogen(b, x, y, r, k=)`, `vulkan(b, x, y, glut=, t=)` (gibt den Krater zurück), `stern_himmel(b, t)`, `papier_raster(b)`.

**Effekte** – `lichtkugel(b, x, y, f, r)`, `lichtkugel_bahn(b, t, punkte, start, dauer, f, r)`,
`text_pop(b, "TEXT", t, start, x=, y=, groesse=150, f="gelb", ende=)`, `stempel_x(b, t, start, x, y, groesse, text=, ende=)`,
`treffer_sterne(b, t, start, x, y)`, `ring_welle(b, t, start, x, y)`, `pfeil(b, p, q, k=)`,
`sprechblase(b, "Text", t, start, x, y)`, `stern(b, x, y, r)`.

**Zeichnen frei** – `b.kreis(x, y, r, fuell=, rand=, breite=, alpha=)`, `b.linie(punkte, f, breite)`,
`b.vieleck(punkte, fuell=)`, `b.rechteck(x0, y0, x1, y1, fuell=, radius=)`, `b.ellipse`, `b.bogen`,
`b.text(txt, x, y, groesse, f, rand)`, `b.leuchten(x, y, r, f, staerke)`, `b.verlauf(f1, f2, …)`, `b.toenen(f, alpha)`.

**Zeit & Bewegung** – `phase(t, start, dauer)` → 0..1; Kurven `sanft`, `raus`, `rein`, `federn`, `huepfen`;
`ein_aus(t, start, ende)`; `lerp`, `lerp_punkt`; `bahn(punkte, k)`; `zickzack(start, ende, stationen, anzahl, seed)`
(Streu-Bahn über Moleküle); `welle(t, freq, amp)`; `zuck(t, zeiten, dauer)`.

**Farben** – tinte, papier, weiss, rot, orange, gelb, gruen, blau, hellblau, violett, gras, gras_dunkel,
fels, lava, himmel_*, abend_*, nacht_* – oder ein RGB-Tupel.

**Töne** – treffer, wusch, pop, stempel, ding, glitzer, rumpeln, blubb, klick.

## Stimme

Standard: `sprecher="am_fenrir"` (Kokoro, mit Cache in `ausgabe/stimme_cache/`, gleicher Text wird nicht neu berechnet).
Andere Kokoro-Stimmen stehen in `baukasten/stimme.py` (STIMMEN). Fertige Aufnahme für den ganzen Film: `Film(..., stimme="pfad.wav")`. Szenendauern so wählen, dass sie zur Aufnahme
passen (`ffprobe` zeigt die Länge). Chatterbox (Stimme „B1“) läuft nur lokal auf dem PC des Nutzers:
`python -m baukasten.stimme "Text" sprechtext.wav --referenz B1.wav --sprache de`. In der Cloud ohne
Aufnahme läuft das Video mit `stimme=None`, also mit Untertiteln, Musik und Effekten.

## Neue Stimme in Arbeit (Stand 1.12.2026, noch nicht gewählt)

Ziel: menschliche **Männerstimme**, die nur dieser Kanal hat. Videos 10–60 Min., historische Themen.
Weg: Kokoro-Mischung als Vorlage, Chatterbox (MIT, `pip install chatterbox-tts`, am besten auf dem PC des
Nutzers mit RTX 3080; CPU ≈ 5× langsamer als Echtzeit) klont daraus die Sprechweise.
- Mischung „eigene Stimme“: `0.5*am_liam + 0.3*am_michael + 0.2*am_onyx` (Kokoro-Stimmvektoren addieren).
- Vorlage: diese Mischung spricht ca. 11 s Text (Kokoro, en-us) → `referenz.wav`.
- Chatterbox: `generate(text, audio_prompt_path="referenz.wav", exaggeration=0.55, cfg_weight=0.45)`.
- Die frühere Nutzerstimme „B1“ ist ein Chatterbox-Klon von Kokoro `am_michael`.
- Chatterbox braucht torch 2.6 und numpy-Versionen, die mit dem Baukasten kollidieren können: in einer eigenen venv betreiben.

## Lokal auf dem PC des Nutzers (eingerichtet 1.12.2026)

- GPU: **RTX 3060 12 GB** (nicht 3080). Chatterbox braucht ca. 4 GB VRAM, Faktor ≈ 1,6× Echtzeit
  (10 s Sprache in 16 s, Modell laden 13 s) → 60 Min. Sprechtext ≈ 1,5–2 Std. Im Hintergrund starten.
- venv: `erklaervideo/venv-chatterbox` (torch 2.6.0+cu124, chatterbox-tts 0.1.7, in .gitignore).
  Baukasten und Kokoro laufen im System-Python: `py -3.12`.
- Vorlage `erklaervideo/referenz.wav` (Mischung oben, 11 s) ist erzeugt (nicht committet, *.wav).
- Aufruf: `venv-chatterbox\Scripts\python -m baukasten.stimme "Text" out.wav --chatterbox --referenz referenz.wav`
  (`--ausdruck 0.55 --cfg 0.45` sind Standard).
- **Ablage für den Nutzer: `C:\Users\moein\Videos\Erklaervideo\` (Stimmproben\, Videos\). Nichts in OneDrive
  speichern** (Desktop und OneDrive\Dokumente werden synchronisiert).
