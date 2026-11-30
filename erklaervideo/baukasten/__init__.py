"""Baukasten für Erklärvideos mit dem Strichmännchen-Forscher.

    from baukasten import *

Damit sind alle Bausteine direkt verfügbar (Film, figur, himmel, sonne,
lichtkugel, text_pop, phase, sanft …). Übersicht: ../README.md
"""
from .effekte import (ausblenden, einblenden, lichtkugel, lichtkugel_bahn, pfeil, ring_welle, sprechblase,
                      stempel_x, stern, text_pop, treffer_sterne)
from .figur import POSEN, figur, mische_posen
from .film import Film
from .hintergrund import (boden, huegel, himmel, himmel_wechsel, lichtstrahl, molekuele, papier_raster,
                          regenbogen_bogen, regenbogen_faecher, sonne, stern_himmel, vulkan, wolke, wolken)
from .leinwand import Bild
from .werkzeuge import (FARBEN, REGENBOGEN, bahn, bahn_schweif, ein_aus, farbe, federn, huepfen, klemm, lerp,
                        lerp_punkt, mische_farbe, phase, raus, rein, sanft, welle, zickzack, zuck)

__all__ = [n for n in dir() if not n.startswith("_")]
