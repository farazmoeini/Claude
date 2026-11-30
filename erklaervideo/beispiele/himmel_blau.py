"""Warum ist der Himmel blau? – Vorlage, nachgebaut mit dem Baukasten (29 s, Hochformat).

    python beispiele/himmel_blau.py --vorschau     # Kontaktbogen
    python beispiele/himmel_blau.py                # fertiges Video
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from baukasten import *  # noqa: E402,F403

film = Film("himmel_blau", musik="beat", stimme=None)   # stimme="sprechtext.wav" für die Aufnahme
X, BODEN = 540, 1430


@film.szene(dauer=6, text="Warum ist der Himmel blau? Hat ihn jemand angemalt?",
            toene=[(0.4, "wusch"), (1.6, "wusch"), (2.6, "stempel"), (4.2, "pop"), (4.6, "ding")])
def einstieg(b, t):
    himmel(b, "tag")
    wolken(b, t)
    boden(b, BODEN)
    aufsetzen = sanft(phase(t, 3.6, 0.6))
    figur(b, X, BODEN, pose="streichen" if t < 3.4 else "stehen", t=t, groesse=520, werkzeug="rolle" if t < 3.4 else None,
          brille=aufsetzen, mund="offen" if 2.6 < t < 3.6 else None)
    stempel_x(b, t, 2.6, X, 640, groesse=420, text="NOT PAINT", ende=4.4)
    text_pop(b, "PHYSICS!", t, start=4.6, y=520, groesse=170)


@film.szene(dauer=5.5, text="Sonnenlicht sieht weiss aus, steckt aber voller Farben.",
            toene=[(1.4, "glitzer")])
def sonnenlicht(b, t):
    himmel(b, "tag")
    sonne(b, 170, 260, 120, t)
    boden(b, BODEN)
    p = figur(b, 330, BODEN, pose="hochhalten", t=t, groesse=520, brille="augen", werkzeug="prisma")
    k = raus(phase(t, 0.4, 0.8))
    lichtstrahl(b, (230, 330), lerp_punkt((230, 330), p["werkzeug"], k), breite=30)
    if k >= 1:
        regenbogen_faecher(b, p["werkzeug"], richtung=-10, laenge=780, k=raus(phase(t, 1.2, 1.0)))


TREFFER = [3.0, 4.1, 5.1, 6.0, 6.9]     # wann blaue Kugeln den Kopf treffen
STARTS = [(1120, 300), (-60, 600), (1120, 1150), (-60, 250), (1120, 800)]


@film.szene(dauer=9, text="Rotes Licht fliegt fast ungestört durch die Luft. Blaues Licht prallt an den "
                          "Luftteilchen ab. Blau kommt von überall zu deinen Augen!",
            toene=[(0.8, "wusch")] + [(z, "treffer", 0.9) for z in TREFFER],
            kamera=(1.0, 1.08), uebergang="zoom")
def luft(b, t):
    himmel(b, ((200, 225, 255), (235, 245, 255)))
    kopf_y = BODEN - 470
    m = molekuele(b, t, anzahl=16, freiraum=(X, BODEN - 260, 300))
    seite = 1
    for i, z in enumerate(TREFFER):
        if z - 1.3 <= t < z:
            start = STARTS[i]
            seite = 1 if start[0] > X else -1
    zucken = zuck(t, TREFFER)
    p = figur(b, X, BODEN, pose="staunen", t=t, groesse=520, brille="augen", zucken=zucken,
              zuck_von=seite, blick=-1 if t < 2.2 else 1)
    lichtkugel_bahn(b, t, [(-80, kopf_y - 40), (1160, kopf_y - 60)], 0.6, 1.6, "rot", 26)
    for i, z in enumerate(TREFFER):
        weg = zickzack(STARTS[i], p["kopf"], m, anzahl=2, seed=i)
        lichtkugel_bahn(b, t, weg, z - 1.3, 1.3, "blau", 24)
        treffer_sterne(b, t, z, *p["kopf"])


@film.szene(dauer=6, text="Abends muss das Licht einen viel längeren Weg gehen. Blau wird unterwegs "
                          "weggestossen, nur Rot und Orange kommen an.",
            toene=[(z, "treffer", 0.6) for z in (2.0, 3.4, 4.8)])
def sonnenuntergang(b, t):
    himmel_wechsel(b, "tag", "abend", sanft(phase(t, 0, 1.5)))
    sonne(b, 140, 1180, 110, t, f="orange")
    kuppe = huegel(b, 760, 1230, breite=1000, hoehe=240, f="gras_dunkel")
    boden(b, 1600, "gras_dunkel")
    p = figur(b, kuppe[0], kuppe[1] + 10, pose="sitzen", t=t, groesse=420, blick=-1, brille="augen",
              licht="orange", licht_staerke=sanft(phase(t, 1.0, 1.5)), zucken=zuck(t, (2.0, 3.4, 4.8), 0.25))
    for i, s in enumerate((0.4, 1.0, 1.6, 2.2)):        # blaue Kugeln werden weggestossen
        lichtkugel_bahn(b, t, [(200, 1170), (380 + 40 * i, 1080), (460 + 60 * i, 500 - 80 * i)], s, 1.2, "blau", 20)
    for z, f in ((2.0, "rot"), (3.4, "orange"), (4.8, "rot")):
        lichtkugel_bahn(b, t, [(200, 1180), p["kopf"]], z - 1.2, 1.2, f, 24)
        treffer_sterne(b, t, z, *p["kopf"], f="orange")


@film.szene(dauer=2.5, text="Darum ist der Himmel blau!", toene=[(0.3, "pop")])
def schluss(b, t):
    himmel(b, "tag")
    wolken(b, t + 6)
    boden(b, BODEN)
    figur(b, X, BODEN, pose="winken", t=t, groesse=560, brille="augen")
    text_pop(b, "Tschüss!", t, start=0.3, y=560, groesse=150, f="weiss")


if __name__ == "__main__":
    film.start()
