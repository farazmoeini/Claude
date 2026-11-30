"""Das Strichmännchen – der kleine Forscher.

    punkte = figur(b, x=540, y=1500, pose="winken", t=t, brille="augen")

``x, y`` ist der Punkt zwischen den Füssen (Boden). Winkel in Posen sind absolut:
0 = senkrecht nach unten, 90 = nach vorne (Blickrichtung), 180 = nach oben,
-90 = nach hinten. Je Arm/Bein: (oberer Teil, unterer Teil).
"""
import math

from .werkzeuge import klemm, lerp, mische_farbe, welle

_STEHEN = dict(koerper=0, kopf=0, arm_v=(12, 5), arm_h=(-12, -5), bein_v=(13, 5), bein_h=(-13, -5),
               mund="laecheln", augen="offen")


def _pose(**aend):
    p = dict(_STEHEN)
    p.update(aend)
    return p


POSEN = {
    "stehen": lambda t: _pose(arm_v=(12 + welle(t, .4, 2), 5), arm_h=(-12 - welle(t, .4, 2), -5)),
    "winken": lambda t: _pose(arm_v=(150, 180 + welle(t, 2.2, 28)), mund="grinsen", kopf=welle(t, 1.1, 4)),
    "streichen": lambda t: _pose(arm_v=(140 + welle(t, 1.4, 12), 165 + welle(t, 1.4, 14)), arm_h=(-20, -10),
                                 koerper=-6, kopf=-18),
    "hochhalten": lambda t: _pose(arm_v=(128, 145), kopf=-12, mund="offen"),
    "halten": lambda t: _pose(arm_v=(62, 95)),
    "zeigen": lambda t: _pose(arm_v=(95, 98), mund="offen"),
    "jubeln": lambda t: _pose(arm_v=(155, 170 + welle(t, 2, 10)), arm_h=(-155, -170 - welle(t, 2, 10)),
                              mund="grinsen"),
    "staunen": lambda t: _pose(arm_v=(48, 72), arm_h=(-48, -72), mund="offen", augen="gross", kopf=-4),
    "denken": lambda t: _pose(arm_v=(25, 168), arm_h=(-5, 70), mund="neutral", kopf=-8 + welle(t, .5, 3)),
    "erschrecken": lambda t: _pose(arm_v=(140, 160), arm_h=(-140, -160), mund="au", augen="gross", koerper=-8),
    "sitzen": lambda t: _pose(bein_v=(100, 8), bein_h=(96, 4), arm_v=(40, 85), arm_h=(30, 80),
                              kopf=welle(t, .3, 3)),
    "gehen": lambda t: _pose(bein_v=(welle(t, 1.6, 24), welle(t, 1.6, 24, -.15) - 8),
                             bein_h=(-welle(t, 1.6, 24), -welle(t, 1.6, 24, -.15) - 8),
                             arm_v=(-welle(t, 1.6, 22), -welle(t, 1.6, 22) + 15),
                             arm_h=(welle(t, 1.6, 22), welle(t, 1.6, 22) + 15)),
}


def pose_daten(name, t=0.0):
    p = POSEN[name]
    return p(t) if callable(p) else dict(p)


def mische_posen(a, b, k):
    """Weicher Übergang zwischen zwei Pose-Dicts (k = 0 -> a, 1 -> b)."""
    out = {}
    for key, va in a.items():
        vb = b[key]
        if isinstance(va, tuple):
            out[key] = tuple(lerp(x, y, k) for x, y in zip(va, vb))
        elif isinstance(va, (int, float)):
            out[key] = lerp(va, vb, k)
        else:
            out[key] = vb if k >= 0.5 else va
    return out


def _dir(a, blick):
    r = math.radians(a)
    return (math.sin(r) * blick, math.cos(r))


def _plus(p, d, laenge):
    return (p[0] + d[0] * laenge, p[1] + d[1] * laenge)


def figur(b, x, y, pose="stehen", t=0.0, groesse=420, blick=1, brille=None, werkzeug=None,
          zucken=0.0, zuck_von=1, licht=None, licht_staerke=1.0, mund=None, augen=None,
          nach=None, mix=0.0, f="tinte", werkzeug_farbe="blau", kontur=None):
    """Zeichnet die Figur und gibt wichtige Punkte zurück.

    pose      Name aus POSEN oder fertiges Pose-Dict
    nach, mix weicher Übergang zu einer zweiten Pose (mix 0..1)
    blick     1 = schaut nach rechts, -1 = nach links
    brille    None, "stirn", "augen" oder Zahl 0..1 (0 = Stirn, 1 = Augen: Aufsetz-Animation)
    werkzeug  None, "rolle", "prisma", "lupe", "stab"
    zucken    0..1 (siehe werkzeuge.zuck); zuck_von = Seite, von der der Treffer kommt (1 = rechts)
    licht     Farbe, mit der das Gesicht angeleuchtet wird (z. B. "orange")
    kontur    heller Umriss für dunkle Hintergründe (z. B. "weiss" bei Nacht/Weltall)
    Rückgabe  dict mit kopf, kopf_r, hand_v, hand_h, augen, werkzeug, huefte
    """
    p = pose_daten(pose, t) if isinstance(pose, str) else dict(pose)
    if nach is not None and mix > 0:
        q = pose_daten(nach, t) if isinstance(nach, str) else dict(nach)
        p = mische_posen(p, q, klemm(mix))
    u = groesse / 10
    lw = 0.34 * u
    z = klemm(zucken)

    # Gelenke relativ zur Hüfte (0, 0)
    def glied(winkel, l1, l2, start):
        a = _plus(start, _dir(winkel[0], blick), l1)
        return a, _plus(a, _dir(winkel[1], blick), l2)

    huefte = (0.0, 0.0)
    knie_v, fuss_v = glied(p["bein_v"], 2.1 * u, 2.0 * u, huefte)
    knie_h, fuss_h = glied(p["bein_h"], 2.1 * u, 2.0 * u, huefte)
    tiefste = max(fuss_v[1], fuss_h[1], 0.0)

    k = p["koerper"] + z * 10 * zuck_von * blick * -1
    hoch = (math.sin(math.radians(k)) * blick, -math.cos(math.radians(k)))
    hals = _plus(huefte, hoch, 3.0 * u)
    schulter = _plus(huefte, hoch, 2.55 * u)
    kw = k + p["kopf"]
    kopf_r = 1.3 * u
    kopf = _plus(hals, (math.sin(math.radians(kw)) * blick, -math.cos(math.radians(kw))), 0.35 * u + kopf_r)
    kopf = (kopf[0] - zuck_von * z * 0.55 * u, kopf[1] + z * 0.25 * u)  # Kopf wird weggestossen
    ell_v, hand_v = glied(p["arm_v"], 1.75 * u, 1.65 * u, schulter)
    ell_h, hand_h = glied(p["arm_h"], 1.75 * u, 1.65 * u, schulter)

    # in Weltkoordinaten (mit leichtem Stauchen beim Zucken)
    stauch = 1 - 0.1 * z

    def W(pt):
        return (x + pt[0], y - (tiefste - pt[1]) * stauch)

    huefte, knie_v, fuss_v, knie_h, fuss_h, hals, schulter, kopf, ell_v, hand_v, ell_h, hand_h = map(
        W, (huefte, knie_v, fuss_v, knie_h, fuss_h, hals, schulter, kopf, ell_v, hand_v, ell_h, hand_h))

    if licht:
        b.leuchten(kopf[0], kopf[1], kopf_r * 3.2, licht, 0.55 * licht_staerke)

    if kontur:
        kw_ = lw * 2.0
        for zug in ([schulter, ell_h, hand_h], [huefte, knie_h, fuss_h], [huefte, hals],
                    [huefte, knie_v, fuss_v], [schulter, ell_v, hand_v]):
            b.linie(zug, kontur, kw_)
        b.kreis(kopf[0], kopf[1], kopf_r + lw * 0.7, fuell=kontur)
    hinten = mische_farbe(f, "weiss", 0.18)
    b.linie([schulter, ell_h, hand_h], hinten, lw)
    b.linie([huefte, knie_h, fuss_h], hinten, lw)
    b.linie([huefte, hals], f, lw)
    b.linie([huefte, knie_v, fuss_v], f, lw)

    # Kopf
    b.kreis(kopf[0], kopf[1], kopf_r, fuell="papier", rand=f, breite=lw * 0.8)
    if licht:
        b.kreis(kopf[0], kopf[1], kopf_r - lw * 0.4, fuell=licht, alpha=int(110 * licht_staerke))
    augen_pos = _gesicht(b, kopf, kopf_r, u, blick, mund or p["mund"], augen or p["augen"], z, f)

    werkzeug_punkt = None
    if werkzeug:
        werkzeug_punkt = _werkzeug(b, werkzeug, ell_v, hand_v, u, lw, f, werkzeug_farbe)
    b.linie([schulter, ell_v, hand_v], f, lw)
    if brille is not None:
        stufe = {"stirn": 0.0, "augen": 1.0}.get(brille, brille)
        _brille(b, kopf, kopf_r, u, blick, klemm(float(stufe)), f, augen_pos)

    return dict(kopf=kopf, kopf_r=kopf_r, hand_v=hand_v, hand_h=hand_h, augen=augen_pos,
                werkzeug=werkzeug_punkt or hand_v, huefte=huefte, schulter=schulter,
                fuesse=(fuss_v, fuss_h))


def _gesicht(b, kopf, r, u, blick, mund, augen, z, f):
    kx, ky = kopf
    vx = kx + blick * 0.28 * u
    aug = [(vx - 0.38 * u, ky - 0.12 * u), (vx + 0.38 * u, ky - 0.12 * u)]
    if z > 0.25:
        augen, mund = "zu_fest", "au"
    for ax, ay in aug:
        if augen == "zu_fest":   # >  <
            s = 0.16 * u
            b.linie([(ax - s, ay - s), (ax + s * 0.6, ay), (ax - s, ay + s)] if ax < vx else
                    [(ax + s, ay - s), (ax - s * 0.6, ay), (ax + s, ay + s)], f, 0.1 * u)
        elif augen == "zu":
            b.bogen(ax, ay - 0.05 * u, 0.15 * u, 20, 160, f, 0.1 * u)
        else:
            rr = 0.17 * u if augen == "gross" else 0.13 * u
            b.kreis(ax, ay, rr, fuell=f)
            b.kreis(ax + 0.05 * u, ay - 0.05 * u, rr * 0.35, fuell="weiss")
    mx, my = vx, ky + 0.45 * u
    if mund == "laecheln":
        b.bogen(mx, my - 0.25 * u, 0.32 * u, 25, 155, f, 0.11 * u)
    elif mund == "grinsen":
        b.vieleck([(mx - 0.4 * u, my - 0.08 * u), (mx + 0.4 * u, my - 0.08 * u), (mx, my + 0.28 * u)], fuell=f)
    elif mund == "offen":
        b.ellipse(mx, my + 0.02 * u, 0.17 * u, 0.22 * u, fuell=f)
    elif mund == "au":
        pts = [(mx - 0.35 * u + i * 0.14 * u, my + (0.07 * u if i % 2 else -0.07 * u)) for i in range(6)]
        b.linie(pts, f, 0.09 * u)
    else:  # neutral
        b.linie([(mx - 0.25 * u, my), (mx + 0.25 * u, my)], f, 0.1 * u)
    return aug


def _brille(b, kopf, r, u, blick, k, f, augen_pos):
    kx, ky = kopf
    gy = lerp(ky - 0.78 * u, augen_pos[0][1], k)
    dy = gy - ky
    halb = math.sqrt(max(r * r - dy * dy, 1))
    b.linie([(kx - halb, gy), (kx + halb, gy)], f, 0.16 * u)           # Gummiband
    for ax, _ in augen_pos:
        b.kreis(ax, gy, 0.34 * u, fuell="hellblau", alpha=150, rand=f, breite=0.15 * u)
        b.bogen(ax, gy, 0.22 * u, 200, 260, "weiss", 0.07 * u)          # Glanz


def _werkzeug(b, art, ell, hand, u, lw, f, wf):
    dx, dy = hand[0] - ell[0], hand[1] - ell[1]
    n = math.hypot(dx, dy) or 1
    d = (dx / n, dy / n)
    quer = (-d[1], d[0])
    if art == "rolle":
        spitze = _plus(hand, d, 1.5 * u)
        b.linie([hand, spitze], f, lw * 0.6)
        a, c = _plus(spitze, quer, -0.9 * u), _plus(spitze, quer, 0.9 * u)
        b.linie([a, c], f, 0.75 * u)
        b.linie([a, c], wf, 0.5 * u)
        return spitze
    if art == "prisma":
        m = _plus(hand, d, 0.6 * u)
        s = 0.95 * u
        pts = [(m[0] + s * math.sin(math.radians(w)), m[1] - s * math.cos(math.radians(w))) for w in (0, 120, 240)]
        b.vieleck(pts, fuell="hellblau", alpha=170, rand=f, breite=0.12 * u)
        return m
    if art == "lupe":
        m = _plus(hand, d, 1.5 * u)
        b.linie([hand, _plus(hand, d, 0.8 * u)], f, lw * 0.7)
        b.kreis(m[0], m[1], 0.7 * u, fuell="hellblau", alpha=110, rand=f, breite=0.18 * u)
        return m
    if art == "stab":
        spitze = _plus(hand, d, 2.6 * u)
        b.linie([hand, spitze], "fels", lw * 0.45)
        return spitze
    raise ValueError(f"Unbekanntes Werkzeug: {art}")
