"""Short test: the Moon landing 1969 – 16:9, English, Kokoro voice am_fenrir."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from baukasten import *  # noqa: E402,F403

film = Film("mondlandung_test", format="16:9", sprecher="am_fenrir", musik="ruhig")
BODEN = 900


def rakete(b, x, y, h=520, flamme=0.0, t=0.0):
    """Saturn-V-artige Rakete; (x, y) = Unterkante Mitte."""
    w = h * 0.13
    if flamme > 0:
        b.leuchten(x, y + 60, h * 0.45 * flamme, "orange", 0.9)
        b.vieleck([(x - w * .8, y), (x + w * .8, y), (x, y + h * (0.35 + 0.05 * welle(t, 9)) * flamme)], fuell="gelb")
    b.rechteck(x - w, y - h * 0.8, x + w, y, fuell="weiss", rand="tinte", breite=6)
    for k in (0.25, 0.5):
        b.rechteck(x - w, y - h * 0.8 * k - 14, x + w, y - h * 0.8 * k, fuell="tinte")
    b.vieleck([(x - w, y - h * 0.8), (x + w, y - h * 0.8), (x, y - h)], fuell="rot", rand="tinte", breite=6)
    for s in (-1, 1):
        b.vieleck([(x + s * w, y - 90), (x + s * w * 1.9, y), (x + s * w, y)], fuell="rot", rand="tinte", breite=5)


def mond_boden(b, t):
    himmel(b, "nacht")
    stern_himmel(b, t)
    b.kreis(1580, 220, 110, fuell=(70, 130, 220))                       # Erde
    b.ellipse(1550, 200, 50, 35, fuell="gruen")
    boden(b, BODEN, (170, 170, 175))
    for x, r in ((300, 60), (900, 40), (1400, 75)):
        b.ellipse(x, BODEN + 80, r, r * 0.3, fuell=(140, 140, 145))


def astronaut(b, x, y, t, **kw):
    p = figur(b, x, y, t=t, groesse=380, brille="augen", kontur="weiss", **kw)
    b.kreis(*p["kopf"], p["kopf_r"] * 1.55, fuell="hellblau", alpha=55, rand="weiss", breite=6)
    return p


@film.szene(text="July, 1969. The whole world is holding its breath.", toene=[(0.8, "pop")])
def anfang(b, t):
    himmel(b, "nacht")
    stern_himmel(b, t)
    boden(b, BODEN, "gras_dunkel")
    figur(b, 520, BODEN, pose="staunen", t=t, groesse=380, brille=sanft(phase(t, 1.2, 0.6)), kontur="weiss")
    text_pop(b, "1969", t, start=0.8, x=1250, y=330, groesse=200)


@film.szene(text="Three astronauts sit on top of a giant rocket, taller than a thirty-story building.",
            uebergang="blende")
def rakete_steht(b, t, s):
    himmel(b, "tag")
    boden(b, BODEN)
    b.rechteck(1180, 280, 1230, BODEN, fuell="fels")                    # Startturm
    rakete(b, 1320, BODEN, 640)
    figur(b, 520, BODEN, pose="zeigen", t=t, groesse=300, brille="augen")
    pfeil(b, (700, 560), (1220, 420), k=raus(phase(t, 1.0, 0.6)), f="gelb", breite=14)


@film.szene(text="Then, ignition! Five huge engines roar, and the rocket climbs into the sky.",
            toene=[(0.6, "rumpeln"), (1.8, "stempel")], uebergang="zoom")
def start(b, t, s):
    k = rein(phase(t, 1.6, s.dauer - 1.6))
    himmel_wechsel(b, "tag", "nacht", k)
    boden(b, BODEN + 700 * k)
    rakete(b, 960, BODEN - 1400 * k + 6 * welle(t, 13), 560, flamme=sanft(phase(t, 0.5, 0.8)), t=t)
    figur(b, 300, BODEN + 700 * k, pose="erschrecken" if t > 1.6 else "staunen", t=t, groesse=300,
          brille="augen", zucken=zuck(t, [1.8], 0.5))
    text_pop(b, "LIFTOFF!", t, start=1.8, x=960, y=200, groesse=170)


@film.szene(text="Four days later, the lunar module gently touches down on the Moon.",
            toene=[(2.4, "klick")], uebergang="blende")
def landung(b, t, s):
    mond_boden(b, t)
    y = lerp(-200, BODEN, raus(phase(t, 0.3, 2.1)))
    b.vieleck([(880, y - 200), (1040, y - 200), (1080, y - 90), (840, y - 90)], fuell="gelb", rand="tinte", breite=6)
    b.rechteck(860, y - 90, 1060, y - 40, fuell=(200, 200, 205), rand="tinte", breite=6)
    for s_ in (-1, 1):
        b.linie([(960 + s_ * 80, y - 45), (960 + s_ * 140, y)], "tinte", 10)


@film.szene(text="Neil Armstrong steps outside and says: That's one small step for man, "
                 "one giant leap for mankind.", uebergang="blende")
def schritt(b, t, s):
    mond_boden(b, t)
    hops = huepfen(phase((t % 1.6), 0, 1.6))
    x = lerp(400, 1300, phase(t, 0.5, s.dauer - 1))
    astronaut(b, x, BODEN - 140 * (1 - hops), t, pose="gehen")
    for i in range(int(phase(t, 0.5, s.dauer - 1) * 8)):                 # Fussspuren
        b.ellipse(420 + i * 110, BODEN + 12, 22, 7, fuell=(120, 120, 125))


@film.szene(text="And our little scientist? He just wants to plant his own flag up there!",
            toene=[(1.2, "glitzer")], uebergang="blende")
def schluss(b, t, s):
    mond_boden(b, t)
    hoch = raus(phase(t, 0.8, 0.6))
    b.linie([(1150, BODEN), (1150, BODEN - 330 * hoch)], "tinte", 10)
    if hoch > 0.5:
        b.rechteck(1150, BODEN - 330 * hoch, 1420, BODEN - 330 * hoch + 120, fuell="gelb", rand="tinte", breite=5)
        b.text("SCIENCE!", 1285, BODEN - 330 * hoch + 60, 52, "tinte", None)
    astronaut(b, 900, BODEN, t, pose="winken" if t > 1.4 else "halten")


if __name__ == "__main__":
    film.dauer                                           # Stimmen erzeugen -> Startzeiten bekannt
    film.wackeln(film.szenen[2].start + 1.8, 1.2)
    film.start()
