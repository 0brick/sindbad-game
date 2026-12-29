"""Die Symbole der Anleitung S. 11/12 als Strichzeichnung, jeweils um den Nullpunkt, etwa 40 Pixel groß.

`f` ist die Füllfarbe; auf der Karte ist es der farbige Untergrund (wie im Original), einzeln Creme.
"""
from pinsel import *

CREME = '#f6ead2'


def perle(b, f=CREME):
    b.form(kreis(0, 0, 14.5), f, tief=0, w=1.2)
    b.linie([(-7.5, -4.5, 1), (-5, -8.5, 1), (-1.5, -8, 1), (-4, -4, 1), (-7.5, -4.5, 1)], .9, spitz=False)


def diamant(b, f=CREME):
    o, u, l, r = (0, -20), (0, 20), (-13, -2), (13, -3)
    v1, v2, h1, h2 = (-5, 4), (6, 3), (-5, -6), (7, -7)
    b.form(eckig([o, r, u, l]), f, tief=0, w=1.2)
    for a, c in ((o, v1), (o, v2), (u, v1), (u, v2), (l, v1), (v1, v2), (v2, r)):
        b.linie([a, c], .95, spitz=False)
    for a, c in ((o, h1), (o, h2), (l, h1), (h1, h2), (h2, r), (h1, u)):
        b.linie([a, c], .55, spitz=False)


def elfenbein(b, f=CREME):
    b.form([(-21, 17, 1), (-6, 9), (4, -2), (10, -18, 1), (14, -20), (19, -13, 1), (13, 2), (2, 13), (-10, 17)], f, tief=0, w=1.2)
    b.linie([(10, -18), (13, -15), (15, -16), (17, -12), (19, -13)], .9, spitz=False)
    b.linie([(12, -8), (6, 4), (-3, 11)], .6)


def ambra(b, f=CREME):
    for q in (-1, 1):
        b.linie([(q * 5, -14), (q * 12, -13), (q * 13, -6), (q * 9, -1)], 1.1, spitz=False)
        b.linie([(q * 5, -11), (q * 9.5, -10), (q * 10, -6), (q * 8, -3)], .7, spitz=False)
    b.form([(-6, -12, 1), (-9, -4), (-10, 4), (-6, 16), (-3, 19, 1), (4, 19, 1), (7, 15), (10, 4), (9, -4), (6, -12, 1)], f, tief=0, w=1.2)
    b.form(kreis(0, -16, 8, 2.4), f, tief=0, w=1)
    b.form(kreis(0, -13, 6, 1.6), f, tief=0, w=.8)
    b.linie([(3, 2), (6, -1)], .7)
    b.linie([(3, 5), (7, 1)], .7)
    b.linie([(-3, 9), (-2, 11)], .7)


def feluke(b, f=CREME):
    b.form([(-20, 8, 1), (-14, 10), (6, 10), (17, 6), (22, 3, 1), (18, 12), (13, 18, 1), (-12, 18, 1), (-17, 14)], INK, tief=0)
    b.linie([(-2, 10), (1, -8)], 1.4, spitz=False)
    b.form([(-12, -21, 1), (0, -6), (16, 5, 1), (4, 5), (-10, 6, 1), (-9, -6)], f, tief=0, w=1)
    b.linie([(-15, -23), (0, -7), (19, 7)], 1.2, spitz=False)
    b.linie([(-6, -8), (-4, 5)], .6)
    b.linie([(1, -3), (4, 4)], .6)
    b.linie([(-23, 20), (-10, 19), (0, 21), (12, 19), (24, 20)], .8)


def geldbeutel(b, f=CREME):
    b.form([(-4, -8, 1), (-12, -1), (-16, 8), (-11, 17), (0, 19), (11, 17), (16, 8), (12, -1), (4, -8, 1)], f, tief=0, w=1.25)
    b.form([(-4, -9, 1), (-9, -15), (-5, -18), (-1, -15), (3, -19), (8, -16), (5, -12), (4, -9, 1)], f, tief=0, w=1.1)
    b.linie([(-5, -9), (0, -7.5), (5, -9)], 1.8, spitz=False)
    for x in (-8, -3, 3, 8):
        b.linie([(x * .45, -6), (x, 1), (x * 1.15, 8)], .8)


def sanduhr(b, f=CREME):
    b.form(rechteck(-11, -21, 22, 42), f, tief=0, w=1.1)
    b.form(rechteck(-13, -22, 26, 4), f, tief=0, w=1.1)
    b.form(rechteck(-13, 18, 26, 4), f, tief=0, w=1.1)
    b.form([(-8, -18, 1), (-8, -9), (-1, 0), (-8, 9), (-8, 18, 1), (8, 18, 1), (8, 9), (1, 0), (8, -9), (8, -18, 1)], f, tief=0, w=1)
    b.flaeche([(-7, -9, 1), (0, -8), (7, -9, 1), (0, 0, 1)], INK)
    b.flaeche([(-8, 18, 1), (-7, 12), (0, 8), (7, 12), (8, 18, 1)], INK)
    b.linie([(0, 0), (0, 9)], .9, spitz=False)


def totenkopf(b, f=CREME):
    for q in (-1, 1):
        b.linie([(-13 * q, 1), (13 * q, 13)], 2.8, spitz=False)
        for x, y in ((-14 * q, -1), (-15 * q, 2), (14 * q, 12), (13 * q, 15)):
            b.flaeche(kreis(x, y, 2.2), INK)
    b.form([(-10, -7), (-7, -14), (0, -16), (7, -14), (10, -7), (8, 0), (5, 2, 1), (5, 7, 1), (-5, 7, 1), (-5, 2, 1), (-8, 0)], INK, tief=0)
    b.flaeche(kreis(-4, -4, 2.7, 3), f)
    b.flaeche(kreis(4, -4, 2.7, 3), f)
    b.flaeche(eckig([(0, -1), (1.6, 2), (-1.6, 2)]), f)
    for x in (-3, 0, 3):
        b.linie([(x, 4), (x, 7)], .8, f, spitz=False)


AUGEN = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
         5: [(-1, -1), (1, -1), (-1, 1), (1, 1), (0, 0)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}


def wuerfel(b, n, f=CREME, g=9):
    b.form(rechteck(-g, -g, 2 * g, 2 * g), f, tief=0, w=1.1)
    for x, y in AUGEN[n]:
        b.flaeche(kreis(x * g * .52, y * g * .52, g * .17), INK)


def wuerfel_schraeg(b, f=CREME):
    b.form(eckig([(-10, -5), (-5, -11), (12, -11), (12, 5), (7, 11), (-10, 11)]), f, tief=0, w=1.1)
    b.linie([(-10, -5), (7, -5), (12, -11)], .9, spitz=False)
    b.linie([(7, -5), (7, 11)], .9, spitz=False)
    b.flaeche(kreis(-1.5, 3, 1.8), INK)
    for x in (-3, 2, 6):
        b.flaeche(kreis(x, -8, 1.2, .8), INK)
    for y in (-3, 3):
        b.flaeche(kreis(9.5, y, .8, 1.2), INK)


def karte(b, n=None, f=CREME, g=1):
    with b.bei(0, 0, g):
        b.form(rechteck(-7, -10, 14, 20), f, tief=0, w=1)
        if n:
            b.text(0, 5.2, n, 15)


def karten(b, n, zahl, f=CREME):
    if zahl == 2:
        for x in (-9, 9):
            with b.bei(x, 0):
                karte(b, n, f)
    else:
        for x, d in ((-18, -24), (0, 0), (18, 20)):
            with b.bei(x, 1 if d else -1, 1, d):
                karte(b, None, f)
                b.text(0, 5.2, n, 15)


def karten_verboten(b, f=CREME):
    b.form(rechteck(-11, -15, 22, 30), f, tief=0, w=1.2)
    b.linie([(-19, -16), (19, 17)], 1.7, spitz=False)
    b.linie([(19, -16), (-19, 17)], 1.7, spitz=False)


def taube(b, f=CREME):
    """Taube verlässt den leicht geöffneten Mund."""
    b.form([(20, 0, 1), (14, -9), (7, -13), (3, -10), (-1, -12), (-5, -6, 1), (6, -3), (12, 1, 1), (4, 6), (-3, 7, 1), (1, 13), (8, 13), (15, 7)], INK, tief=0)
    b.form([(12, 2, 1), (4, -2), (-2, -3, 1), (-9, -13), (-17, -14, 1), (-13, -7), (-10, -2, 1), (-17, -1), (-23, 3, 1), (-16, 5), (-6, 6), (3, 6)], f, tief=0, w=1)
    b.linie([(-15, -12), (-9, -6), (-5, -1)], .7)
    b.linie([(-18, 2), (-10, 2), (-3, 3)], .7)


def wurfhand(b, f=CREME):
    b.form([(16, -22, 1), (8, -8), (0, 0), (-5, 9), (-3, 11), (2, 4, 1), (-2, 14), (0, 16), (5, 6, 1), (3, 17), (6, 18), (9, 7, 1), (9, 15), (12, 15), (13, 4), (17, 8), (19, 6), (16, -3), (23, -18, 1)], f, tief=0, w=1.1)
    b.linie([(8, -5), (12, -2)], .7)
    with b.bei(-13, 15, .42, 20):
        wuerfel_schraeg(b, f)
    b.linie([(-15, 4), (-11, 8)], .8)
    b.linie([(-20, 9), (-17, 11)], .8)


def waage(b, f=CREME):
    b.linie([(0, -20), (0, -8)], 1.4, spitz=False)
    b.linie([(-17, -7), (0, -11), (17, -15)], 1.7, spitz=False)
    b.flaeche(kreis(0, -11, 2.4), INK)
    for x, y in ((-16, -7), (16, -14)):
        b.linie([(x - 7, y + 20), (x, y), (x + 7, y + 20)], .9, spitz=False)
        b.form([(x - 9, y + 20, 1), (x + 9, y + 20, 1), (x + 5, y + 25), (x - 5, y + 25)], f, tief=0, w=1.1)
        b.flaeche([(x - 5, y + 20, 1), (x - 3, y + 15), (x + 1, y + 14), (x + 5, y + 20, 1)], INK)


def truhe(b, f=CREME):
    b.form(eckig([(-20, -3), (14, -3), (14, 15), (-20, 15)]), f, tief=0, w=1.1)
    b.form(eckig([(14, -3), (21, -7), (21, 10), (14, 15)]), f, tief=0, w=1.1)
    b.form([(-20, -3, 1), (-19, -10), (-13, -14), (13, -14), (19, -13), (21, -7, 1), (14, -3, 1)], f, tief=0, w=1.1)
    b.linie([(14, -3), (13, -9), (8, -14)], 1, spitz=False)
    for y in (-8, 3, 9):
        b.linie([(-18, y), (-6, y + .6), (12, y)], .6)
    for x in (-11, 4):
        b.form(rechteck(x - 2.5, -5, 5, 6), f, tief=0, w=1)
        b.flaeche(kreis(x, -1, 1), INK)
    b.linie([(17, -2), (17, 6)], .8, spitz=False)


def wellen(b, f=None):
    for k in range(6):
        y = -12.5 + k * 5
        b.linie([(-24 + i * 1.5, y + 1.5 * math.sin(i * math.pi / 2.6)) for i in range(33)], 1.7, spitz=False)


def pfeil(b, f=None, farbe=INK):
    b.flaeche(eckig([(-9, -3.5), (0, -3.5), (0, -8.5), (9, 0), (0, 8.5), (0, 3.5), (-9, 3.5)]), farbe)


def pfeil_zurueck(b, f=None, farbe=INK):
    b.flaeche([(-1, -15, 1), (8, -12), (12, -3), (8, 7), (-1, 12, 1), (-1, 16, 1), (-12, 9, 1), (-1, 2, 1), (-1, 6, 1), (4, 2), (6, -4), (4, -10)], farbe)


def fragezeichen(b, f=None, farbe=INK):
    b.text(0, 13, '?', 36, farbe)


def hoehle_diebe(b, f=CREME):
    """Zupackende Felsenhand über dem Höhleneingang."""
    b.form([(-24, 13, 1), (-17, 6), (-9, -6), (0, -14), (10, -15), (19, -9), (23, 0), (21, 8), (23, 13, 1)], f, tief=0, w=1.2)
    b.flaeche([(4, -4), (13, -8), (19, -2), (19, 7), (10, 10), (3, 5)], INK)
    for x, y, d in ((5, -6, 12), (10, -8, 4), (15, -7, -6)):
        with b.bei(x, y, 1, d):
            b.form([(-2.6, -3, 1), (-2.6, 5), (0, 8), (2.4, 5), (2.4, -3, 1)], f, tief=0, w=.9)
    b.linie([(-15, 7), (-7, -1), (2, -9)], .8)
    b.linie([(-10, 9), (-4, 2)], .7)
    b.linie([(-27, 15), (-12, 13), (2, 15), (14, 13), (27, 15)], .9)
    b.linie([(-16, 18), (-4, 17), (10, 19)], .7)


def hoehle_piraten(b, f=CREME):
    """Riesiger Schädel im Wasser, flankiert von Rippen."""
    for q in (-1, 1):
        for x, h in ((22, 20), (17, 13)):
            b.form([(q * (x - 5), 12, 1), (q * x, 4), (q * (x + 1), -h, 1), (q * (x + 4), 2), (q * (x - 1), 12, 1)], f, tief=0, w=.9)
    b.form([(-13, -2), (-10, -13), (0, -18), (10, -13), (13, -2), (10, 5), (7, 7, 1), (7, 14, 1), (-7, 14, 1), (-7, 7, 1), (-10, 5)], f, tief=0, w=1.2)
    b.flaeche(kreis(-5.5, 0, 3.6, 3.2), INK)
    b.flaeche(kreis(5.5, 0, 3.6, 3.2), INK)
    b.flaeche(eckig([(0, 3), (2, 7), (-2, 7)]), INK)
    b.linie([(-7, 10), (7, 10)], .9, spitz=False)
    for x in (-4, -1.3, 1.3, 4):
        b.linie([(x, 8.5), (x, 13)], .8, spitz=False)
    b.linie([(2, -16), (4, -11), (2, -8)], .7)
    b.linie([(-26, 16), (-12, 14), (0, 16), (12, 14), (26, 16)], .9)
