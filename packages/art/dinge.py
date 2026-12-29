"""Spielmaterial, Spielplanteile, Wirkungen, Kapitänsporträts und Bedienelemente."""
from pinsel import *
from requisiten import *
import zeichen as z
import motive as m
from motive import truhe, blitz, schaedel, piratenschiff
from figuren import S, HUEB

FARBEN = {'rot': 'rote', 'blau': 'blaue', 'gelb': 'gelbe', 'gruen': 'grüne', 'weiss': 'weiße'}
CREME = '#f6ead2'


# --- Waren: 1er-Stein und 5er-Kiste

WAREN = {'perle': 'P', 'diamant': 'D', 'elfenbein': 'E', 'ambra': 'A'}


def ware_einzeln(b, art):
    x, y = b.w / 2, b.h / 2
    {'P': lambda: perle(b, x, y, 16), 'D': lambda: diamant(b, x, y + 1, 1.95), 'E': lambda: stosszahn(b, x + 1, y + 1, 1.25), 'A': lambda: krug(b, x, y, 1.18)}[art]()


def ware_kiste(b, art):
    """Offene Kiste mit fünf Waren."""
    x, y = b.w / 2, b.h - 6
    b.form(eckig([(x - 27, y - 26), (x - 20, y - 36), (x + 20, y - 36), (x + 27, y - 26)]), '#3a2430', tief=0, w=1.2)
    if art == 'P':
        for i, (dx, dy) in enumerate(((-12, -34), (1, -36), (14, -34), (-6, -27), (8, -27))):
            perle(b, x + dx, y + dy, 7)
    elif art == 'D':
        for dx, dy, d in ((-13, -36, -10), (0, -40, 0), (13, -36, 10), (-7, -29, -6), (8, -29, 8)):
            diamant(b, x + dx, y + dy, .95, d)
    elif art == 'E':
        for dx, dy, sp in ((-12, -36, 0), (-2, -40, 0), (8, -36, 0), (-6, -31, 1), (6, -31, 1)):
            stosszahn(b, x + dx, y + dy, .95, -12, bool(sp))
    else:
        for dx, dy in ((-14, -34), (0, -37), (14, -34), (-7, -29), (8, -29)):
            krug(b, x + dx, y + dy, .72)
    b.form(eckig([(x - 27, y - 26), (x + 27, y - 26), (x + 25, y), (x - 25, y)]), '#b27a45', tief=5, schraff=2.8, w=1.4)
    for k in (9, 17):
        b.linie([(x - 26, y - 26 + k), (x + 26, y - 26 + k)], .9, spitz=False)
    for q in (-22, 22):
        b.form(rechteck(x + q - 3, y - 26, 6, 26), hell('#b27a45', .2), tief=1.4, w=1)
        b.flaeche(kreis(x + q, y - 21, 1), INK), b.flaeche(kreis(x + q, y - 5, 1), INK)
    b.form(kreis(x, y - 12, 8.5), CREME, tief=0, w=1)
    b.text(x, y - 7.2, '5', 14)


# --- Geld

SCHEINE = {1000: ('#c99a62', 'feluke'), 5000: ('#6fa8a6', 'krug'), 10000: ('#d9b04a', 'kamel'), 50000: ('#c4604e', 'stadt'), 250000: ('#5f8f62', 'roch')}


def schein(b, wert):
    f, motiv = SCHEINE[wert]
    w, h = b.w, b.h
    b.form(rechteck(2, 2, w - 4, h - 4), hell(f, .5), tief=0, licht=0, w=1.3)
    b.form(rechteck(6, 6, w - 12, h - 12), f, tief=0, licht=0, w=.9)
    for i in range(int((w - 12) / 8)):       # Zinnenmuster als Rand
        for y in (6, h - 11):
            b.form(eckig([(8 + i * 8, y + 5), (11.5 + i * 8, y), (15 + i * 8, y + 5)]), dunkel(f, .4), tief=0, licht=0, ink=None)
    k = rechteck(12, 14, 62, h - 28)
    b.form(k, '#a9d3cf', tief=0, licht=0)
    with b.maske(k):
        x, y = 43, h - 14
        b.flaeche(rechteck(12, y - 14, 62, 14), MEER if motiv == 'feluke' else SAND)
        if motiv == 'feluke':
            feluke(b, x, y - 8, .52, 'weiss')
        elif motiv == 'krug':
            krug(b, x, y - 16, 1), krug(b, x - 17, y - 11, .7), krug(b, x + 17, y - 11, .7)
        elif motiv == 'kamel':
            kamel(b, x - 5, y - 2, .5)
        elif motiv == 'stadt':
            stadt(b, x, y - 2, 60, 28, 5)
        else:
            roch(b, x, y - 18, .42)
    b.form(k, f, tief=0, licht=0, deck=0)
    b.text((w + 74) / 2 - 2, h / 2 + 3, format(wert, ',').replace(',', '.'), 20 if wert < 250000 else 18)
    b.text((w + 74) / 2 - 2, h / 2 + 16, 'MISKHALS', 9.5)


# --- Würfel

def wuerfel_vorn(b, n):
    g = b.w / 2
    b.form([(5, 9), (9, 5), (g * 2 - 9, 5), (g * 2 - 5, 9), (g * 2 - 5, g * 2 - 9), (g * 2 - 9, g * 2 - 5), (9, g * 2 - 5), (5, g * 2 - 9)], '#f6ecd6', tief=3.4, licht=2, w=1.5)
    for x, y in z.AUGEN[n]:
        b.flaeche(kreis(g + x * g * .42, g + y * g * .42, g * .135), INK)


def wuerfel_wurf(b, t):
    """Echter Würfel im Raum: dreht sich, springt und wird ruhiger. Danach zeigt das Spiel wuerfel/augen-n.svg."""
    sprung = abs(math.sin(t * math.pi * 2.5)) * (1 - t) ** 1.2
    d = (1 - t) ** 1.4
    a, c, e = d * 9.5 + .5, d * 7.2 + .62, d * 4
    def rot(p):
        x, y, q = p
        x, y = x * math.cos(e) - y * math.sin(e), x * math.sin(e) + y * math.cos(e)
        x, q = x * math.cos(c) + q * math.sin(c), -x * math.sin(c) + q * math.cos(c)
        y, q = y * math.cos(a) - q * math.sin(a), y * math.sin(a) + q * math.cos(a)
        return x, y, q
    cx, cy, g = b.w / 2, b.h - 27 - sprung * 34, 15
    b.flaeche(kreis(cx, b.h - 7, 19 - sprung * 8, 4.6 - sprung * 2), '#1d1620', .45)
    seiten = [((0, 0, 1), (1, 0, 0), (0, 1, 0), 1), ((0, 0, -1), (-1, 0, 0), (0, 1, 0), 6), ((1, 0, 0), (0, 0, -1), (0, 1, 0), 3),
              ((-1, 0, 0), (0, 0, 1), (0, 1, 0), 4), ((0, -1, 0), (1, 0, 0), (0, 0, 1), 2), ((0, 1, 0), (1, 0, 0), (0, 0, -1), 5)]
    for n, u, v, augen in seiten:
        rn, ru, rv = rot(n), rot(u), rot(v)
        if rn[2] <= .03:
            continue
        P = lambda i, j: (cx + g * (rn[0] + i * ru[0] + j * rv[0]), cy + g * (rn[1] + i * ru[1] + j * rv[1]))
        hell_ = max(0, min(1, .5 - rn[1] * .4 - rn[0] * .25))
        b.form(eckig([P(-1, -1), P(1, -1), P(1, 1), P(-1, 1)]), mix('#b79a86', '#fbf2de', hell_ * .8 + .2), tief=0, licht=0, w=1.4)
        for x, y in z.AUGEN[augen]:
            b.flaeche([(P(x * .5 + .2 * math.cos(k), y * .5 + .2 * math.sin(k))) for k in (0, .9, 1.8, 2.7, 3.6, 4.5, 5.4)], INK)


# --- Spielsteine: rot = Ungeheuer, schwarz = Piraten; besiegt sind sie zugleich die Trophäe

STEINE = {'spinne': '#c8402f', 'riese': '#c8402f', 'geist': '#c8402f', 'seeschlange': '#c8402f', 'pirat': '#3b3542'}


def spielstein(b, art):
    f, x, y = STEINE[art], b.w / 2, b.h / 2
    b.form(kreis(x, y + 4, 23, 21, 20), dunkel(f, .5), tief=0, w=1.4)
    b.form(kreis(x, y - 1, 23, 21, 20), f, tief=3.4, w=1.4)
    b.form(kreis(x, y - 1, 18, 16, 18), hell(f, .14), tief=0, licht=0, ink=dunkel(f, .5), w=1)
    c = '#f8ead0'
    with b.bei(x, y - 1):
        if art == 'spinne':
            for s in (-1, 1):
                for i in range(4):
                    b.linie([(0, 0), (s * 7, -7 + i * 3), (s * 12, -3 + i * 5)], 1.5, c, spitz=False)
            b.flaeche(kreis(0, 3, 5, 6), c), b.flaeche(kreis(0, -5, 3.4), c)
        elif art == 'riese':
            b.form([(-13, 0, 1), (-6, -7), (0, -8.5), (6, -7), (13, 0, 1), (6, 7), (0, 8.5), (-6, 7)], c, tief=0, w=1)
            b.form(kreis(0, 0, 5), '#c98a2a', tief=0, w=1), b.flaeche(kreis(0, 0, 2.3), INK)
        elif art == 'geist':
            b.form([(-8, 8, 1), (-11, 2), (-4, -2), (6, 0), (13, -4, 1), (10, 3), (5, 8, 1)], c, tief=0, w=1)
            b.linie([(12, -5), (8, -8), (11, -11), (7, -13)], 1.8, c, spitz=False), b.linie([(-10, 2), (-13, 0), (-12, 5)], 1.3, c, spitz=False)
        elif art == 'seeschlange':
            b.linie([(-13, 7), (-9, 0), (-5, 7), (0, 0), (4, 7), (8, -2), (4, -9), (12, -9)], 3.2, c, spitz=False)
            b.flaeche(eckig([(9, -12), (15, -8.5), (9, -5.5)]), c)
        else:
            b.linie([(-11, 0), (11, 9)], 2.4, c, spitz=False), b.linie([(11, 0), (-11, 9)], 2.4, c, spitz=False)
            b.form([(-8, -4), (-5, -11), (0, -12), (5, -11), (8, -4), (5, 1, 1), (4, 6, 1), (-4, 6, 1), (-5, 1, 1)], c, tief=0, w=1)
            b.flaeche(kreis(-3, -4, 2.2), INK), b.flaeche(kreis(3, -4, 2.2), INK), b.linie([(0, 3), (0, 6)], .9), b.linie([(-2.4, 3), (-2.4, 6)], .8), b.linie([(2.4, 3), (2.4, 6)], .8)


# --- Spielplan

def _strand(b, w, h, sand, seed):
    r = random.Random(seed)
    p = [(math.cos(a / 13 * 6.283) * w * r.uniform(.9, 1.06), math.sin(a / 13 * 6.283) * h * r.uniform(.9, 1.06)) for a in range(13)]
    b.form([(x * 1.13, y * 1.2 + 1) for x, y in p], '#a9ddd0', tief=0, licht=0, ink=None)
    b.form([(x * 1.06, y * 1.1 + 1) for x, y in p], '#e4f4ea', tief=0, licht=0, ink=None)
    b.form([(x, y + 3) for x, y in p], dunkel(sand, .35), tief=0, licht=0)
    b.form(p, sand, tief=0, licht=2)
    b.punkte(-w * .7, -h * .5, w * 1.4, h, 12, dunkel(sand, .45), .7)


def insel_gruen(b, n):
    with b.bei(b.w / 2, b.h - 27):
        _strand(b, 45, 19, '#cfc27c', n)
        b.form([(-36, 4), (-30, -8), (-8, -13), (20, -12), (36, -2), (30, 9), (0, 13), (-26, 11)], '#6fae55', tief=4, schraff=2.6)
        if n == 1:
            palme(b, -14, 2, 42, -8, .85), palme(b, 8, 5, 48, 8, .85), busch(b, 22, 6, .7)
        elif n == 2:
            fels(b, 4, 4, 48, 42, '#8f8a78', 3), busch(b, -20, 7, .8), busch(b, 24, 8, .7, '#4f8f4c'), palme(b, -26, 2, 26, -5, .7)
        elif n == 3:
            for x, y, g in ((-22, 1, .95), (0, -4, 1.15), (22, 1, .95), (-10, 8, .9), (12, 8, .95)):
                busch(b, x, y, g, '#4f8f4c' if g < 1 else '#5fa04e')
        elif n == 4:      # Vulkan
            b.form([(-26, 4, 1), (-14, -22), (-7, -38, 1), (0, -35), (8, -39, 1), (16, -20), (30, 4, 1)], '#7d6a62', tief=7, schraff=2.8)
            b.form([(-7, -38, 1), (0, -35), (8, -39, 1), (6, -28), (3, -20, 1), (0, -28), (-4, -24, 1)], '#e0603a', tief=0)
            wolke(b, 3, -47, .5, '#cfc4bc'), busch(b, -24, 9, .7), busch(b, 24, 9, .75)
        elif n == 5:      # Ruine
            for x, h in ((-18, 30), (-4, 38), (12, 22)):
                b.form(rechteck(x - 4, 2 - h, 8, h), '#d4c6a2', tief=2.4, schraff=2.4)
                b.form(rechteck(x - 6, -h, 12, 4), '#e4d8b8', tief=0)
            b.form(rechteck(-24, -40, 26, 5), '#e4d8b8', tief=1.4), palme(b, 26, 6, 34, 6, .8), busch(b, -26, 9, .6)
        else:             # Lagune
            b.form([(-18, 0), (-4, -6), (14, -4), (18, 3), (2, 8), (-14, 6)], '#5fb9b4', tief=2)
            palme(b, -26, 4, 40, 12, .85), palme(b, 28, 3, 34, -10, .8), gras(b, 4, 12, .8)


def insel_gelb(b, n):
    with b.bei(b.w / 2, b.h - 27):
        _strand(b, 45, 19, '#ecc05a', n + 20)
        b.form([(-34, 4), (-26, -8), (-4, -13), (22, -11), (34, 0), (26, 9), (0, 12), (-24, 10)], '#f2d27c', tief=4)
        if n == 1:
            palme(b, -12, 4, 42, 8, .85)
            b.form(eckig([(6, 6), (18, -16), (32, 6)]), '#c9503e', tief=4), b.form(eckig([(14, 6), (18, -8), (23, 6)]), '#4a3040', tief=0)
        elif n == 2:
            b.form([(-30, 6, 1), (-14, -18), (0, -24, 1), (12, -10), (30, 6, 1)], '#e0a850', tief=6), gras(b, -16, 10, .7, '#9a8a3a'), palme(b, 24, 6, 28, 6, .7)
        elif n == 3:
            haus(b, -8, 5, 26, 20, PUTZ[0], '#3f8fa8'), haus(b, 14, 7, 18, 14, PUTZ[2], 'zinnen'), palme(b, -28, 6, 32, -4, .75)
        else:
            kamel(b, -2, 6, .42), palme(b, 26, 6, 38, 6, .8), palme(b, -30, 4, 30, -6, .7)


def hafen_klein(b, n):
    with b.bei(b.w / 2, b.h - 27):
        _strand(b, 46, 19, '#ecc05a', n + 40)
        stadt(b, -2, 5, 68, [34, 38, 32][n - 1], n * 7, tuerme=1)
        b.form(eckig([(10, 9), (44, 14), (44, 19), (10, 14)]), '#a5774a', tief=1.6)
        for x in (20, 32, 42):
            b.linie([(x, 15), (x, 23)], 2.4, '#7d5230', spitz=False)
        feluke(b, -28 if n % 2 else 26, 21 if n % 2 else 6, .28, ['weiss', 'gelb', 'rot'][n - 1])


def insel_pirat(b, n=1):
    with b.bei(b.w / 2, b.h - 27):
        _strand(b, 45, 19, '#b8ae8a', 60 + n)
        b.form([(-34, 4), (-28, -8), (-4, -13), (20, -12), (34, 0), (28, 9), (0, 12), (-24, 10)], '#5f8f58', tief=4, schraff=2.6)
        for x, h, s in (((-20, 30, 4), (24, 22, 6)), ((-24, 22, 8), (20, 34, 3)), ((-22, 40, 11), (28, 18, 2)), ((-28, 18, 5), (-14, 26, 9)))[n - 1]:
            fels(b, x, 4, 28, h, '#7d727a', s)
        if n in (2, 4):
            palme(b, -30 if n == 2 else 18, 6, 34, -5 if n == 2 else 4, .75)
        schaedel(b, 0, 2, 1.7), b.linie([(-14, 14), (16, 7)], 3.6, INK, spitz=False), b.linie([(-14, 7), (16, 14)], 3.6, INK, spitz=False)
        b.linie([(-14, 14), (16, 7)], 1.8, '#efe4c8', spitz=False), b.linie([(-14, 7), (16, 14)], 1.8, '#efe4c8', spitz=False)
        b.linie([(27, 2), (27, -36)], 2, spitz=False), b.form([(27, -36, 1), (42, -32), (50, -34, 1), (47, -24, 1), (36, -23), (27, -24, 1)], '#2b2430', tief=1.6)


def insel_ungeheuer(b, art):
    with b.bei(b.w / 2, b.h - 30):
        _strand(b, 56, 22, '#b9ad72' if art != 'seeschlange' else '#8fb0a0', len(art) + 80)
        if art != 'seeschlange':
            b.form([(-44, 4), (-36, -10), (-6, -16), (28, -14), (44, 0), (36, 11), (0, 15), (-32, 12)], '#5a9650', tief=5, schraff=2.6)
        if art == 'spinne':
            schlauch(b, [(-32, 6), (-28, -20), (-34, -48)], 9, 4, '#6d5140', tief=2), schlauch(b, [(-30, -20), (-14, -38), (2, -44)], 5, 2, '#6d5140', tief=1)
            schlauch(b, [(34, 6), (30, -20), (36, -46)], 9, 4, '#6d5140', tief=2), schlauch(b, [(32, -20), (18, -40), (4, -46)], 5, 2, '#6d5140', tief=1)
            for i in range(8):
                e = polar((1, -24), i * 45, 27)
                b.linie([(1, -24), e], 1, '#f4f0e6', spitz=False)
            for r in (9, 17, 24):
                b.linie([polar((1, -24), i * 45, r * (1 if i % 2 else .9)) for i in range(9)], 1, '#f4f0e6', spitz=False)
            with b.bei(1, 6, .3):
                from figuren import spinne
                spinne(b, 0, 'ruhe')
        elif art == 'riese':
            fels(b, 12, 4, 66, 50, '#93806e', 8), b.form([(0, 5, 1), (0, -14), (12, -24), (24, -14), (25, 5, 1)], '#2a1c26', tief=0)
            b.form(kreis(12, -9, 6, 5), '#fff6e0', tief=0), b.flaeche(kreis(12, -9, 2.4), INK)
            m.knochen(b, -36, 8, 14, -14), m.schaedel(b, -28, 0, .7), busch(b, 40, 8, .7)
        elif art == 'geist':
            for x in (-30, 32):
                b.form(rechteck(x - 5, -34, 10, 38), '#d9c69a', tief=3, schraff=2.4), b.form(rechteck(x - 8, -38, 16, 5), '#e8dab6', tief=1.4)
            wolke(b, 4, -30, .9, '#8fc8d6'), wolke(b, 12, -44, .6, '#8fc8d6')
            with b.bei(-26, 6, .9):
                b.form([(14, 0, 1), (12, -4), (4, -8), (10, -16), (26, -18), (44, -15), (60, -26, 1), (58, -16), (48, -8), (38, -4), (36, 0, 1)], '#dba93a', tief=4)
                b.form([(18, -17, 1), (26, -24), (34, -17, 1)], '#dba93a', tief=1.6), b.linie([(9, -14), (0, -13), (0, -6), (8, -7)], 2, spitz=False)
        else:
            fels(b, -30, 6, 34, 34, '#6f8a86', 2), fels(b, 34, 6, 30, 26, '#6f8a86', 5)
            with b.bei(14, 6, .55):
                from figuren import seeschlange
                seeschlange(b, 0, 'ruhe')


def hafen_gross(b, name):
    """Die fünf großen Hafenstädte; jede hat ein eigenes Wahrzeichen und die Ware der Stadt am Kai."""
    with b.bei(b.w / 2, b.h - 42):
        sand = {'nhill': '#c99a6c', 'souan': '#d4b48a'}.get(name, '#e8c27a')
        r = random.Random(len(name) + 5)
        _strand(b, 84, 30, sand, len(name) * 3)
        if name == 'basra':
            stadt(b, 0, 6, 150, 62, 5, tuerme=4)
            haus(b, 0, 9, 40, 34, '#f4e4c0'), kuppel(b, 0, -25, 19, '#e0ac3a'), minarett(b, -28, 10, 74, '#f4e4c0', '#e0ac3a'), minarett(b, 28, 10, 74, '#f4e4c0', '#e0ac3a')
            b.form([(-8, 9, 1), (-8, -8), (0, -16, 1), (8, -8), (8, 9, 1)], '#4a3040', tief=0)
        elif name == 'nhill':
            b.form([(-76, 10, 1), (-66, -12), (-58, -26), (-20, -30), (34, -28), (62, -24), (72, -6), (78, 10, 1), (0, 18)], '#b98a68', tief=9, schraff=3)
            stadt(b, 0, -24, 116, 48, 12, dach=['#3f8fa8', '#5a9ac0'], tuerme=2)
            for i in range(6):
                b.linie([(-6 + i * 5, -20 + i * 5), (8 + i * 5, -20 + i * 5)], 1.4, '#f3e2bb', spitz=False)
        elif name == 'ayr':
            stadt(b, 6, 6, 128, 50, 33, ['#e8b48a', '#d99a78', '#f1d2b0'], ['#5a9a6a', '#7ab06a'], 1)
            palme(b, -66, 12, 56, -8, 1), palme(b, 68, 12, 50, 10, 1), palme(b, -50, 14, 38, 8, .8)
        elif name == 'souan':
            stadt(b, 0, 6, 136, 54, 21, ['#cbb4c8', '#e0cfd8', '#b8a0b8'], ['#5a4f98', '#a85a78'], 5)
        else:
            b.form(rechteck(-68, -16, 136, 24), '#cfa070', tief=5, schraff=3)
            for i in range(14):
                b.form(rechteck(-68 + i * 10, -21, 6, 5), '#cfa070', tief=0)
            stadt(b, 0, -14, 104, 44, 40, dach=['#c9573f', '#d9a63a'], tuerme=2)
            for x in (-60, 60):
                b.form(rechteck(x - 9, -34, 18, 43), '#dcb080', tief=4, schraff=2.6), kuppel(b, x, -34, 9, '#c9573f')
            b.form([(-10, 9, 1), (-10, -6), (0, -14, 1), (10, -6), (10, 9, 1)], '#4a3040', tief=0)
        b.form(eckig([(-52, 14), (46, 16), (50, 24), (-56, 22)]), '#a5774a', tief=2.4, schraff=2.6)
        for x in (-46, -22, 4, 28, 44):
            b.linie([(x, 23), (x, 31)], 3, '#7d5230', spitz=False)
        w = {'nhill': 'EEE', 'ayr': 'AAA', 'souan': 'DDD', 'bur': 'EAD', 'basra': 'PEAD'}[name]
        for i, a in enumerate(w):
            ware(b, a, -34 + i * 19, 12 if a != 'P' else 14, .72)
        feluke(b, 58, 30, .42, 'weiss', spiegel=True)


def hoehle(b, art):
    with b.bei(b.w / 2, b.h - 34):
        _strand(b, 76, 24, '#a89a82' if art == 'diebe' else '#a8a48c', 7)
        (hand_fels if art == 'diebe' else schaedel_fels)(b, 0, 6, 1)


def wasser(b, t, seed=5):
    """Nahtlos kachelbar: jeder Strich wird über die Ränder hinweg wiederholt."""
    w = b.w
    b.flaeche(rechteck(-2, -2, w + 4, w + 4), '#46aaa6')
    r = random.Random(seed)
    b.z = 0
    for i in range(30):
        x, y, l, ph, art = r.random() * w, r.random() * w, r.uniform(6, 15), r.random(), i % 5
        a = HUEB((t + ph) % 1)
        if a < .12:
            continue
        dx = 5 * ((t + ph) % 1)
        ll = l * a
        for ox in (-w, 0, w):
            for oy in (-w, 0, w):
                X, Y = x + dx + ox, y + oy
                if -20 < X < w + 20 and -6 < Y < w + 6:
                    alt, b.r = b.r, random.Random(i)
                    b.linie([(X - ll, Y + .8), (X - ll * .3, Y - 1.4), (X + ll * .35, Y + .6), (X + ll, Y - .8)], 1.5 if art else 1.9, ['#e2f5ec', '#2f8a8c', '#7fcac2', '#2f8a8c', '#7fcac2'][art])
                    b.r = alt


def seepfeil(b, winkel):
    with b.bei(b.w / 2, b.h / 2, 1, winkel):
        b.form(eckig([(-9, -3.4), (1, -3.4), (1, -9), (11, 0), (1, 9), (1, 3.4), (-9, 3.4)]), CREME, tief=0, w=1.6)


def seepunkt(b):
    b.form(kreis(b.w / 2, b.h / 2, 4, 3.4), CREME, tief=0, w=1.4)


def kompass(b):
    with b.bei(b.w / 2, b.h / 2 + 4):
        b.form(kreis(0, 0, 40, n=26), '#ecd9ac', tief=0, w=1.4), b.form(kreis(0, 0, 33, n=24), '#d8bf88', tief=0, w=1)
        for k, (l, br, f) in enumerate(((26, 5, '#3f7f8a'), (44, 8, '#c4503e'))):
            for i in range(4):
                a = i * 90 + (45 if k == 0 else 0)
                p, q1, q2 = polar((0, 0), a, l), polar((0, 0), a + 45, br), polar((0, 0), a - 45, br)
                b.form(eckig([(0, 0), q1, p]), f, tief=0, licht=0, w=1), b.form(eckig([(0, 0), q2, p]), '#f6ead2', tief=0, licht=0, w=1)
        b.form(kreis(0, 0, 4), '#e0ac3a', tief=1, w=1)
        b.text(0, -45, 'N', 12)


def markierung(b, t, farbe='#ffe45a'):
    """Pulsierender Ring um ein erreichbares Feld."""
    p = .5 + .5 * math.sin(t * 2 * math.pi)
    x, y = b.w / 2, b.h / 2
    for i in range(16):
        a0 = i * 22.5 + t * 22.5
        P = kreis(x, y, 52 + 4 * p, 24 + 2 * p, 4, a0, a0 + 13)
        b.linie(P, 4.4, INK, spitz=False)
        b.linie(P, 2.4, farbe, spitz=False)


# --- Wirkungen (96 x 96, 8 Bilder)

def w_gischt(b, t):
    for i in range(11):
        a = -78 + i * 15.6
        v = 46 * (.7 + .3 * math.sin(i * 2.4))
        x = 48 + math.sin(math.radians(a)) * v * t * 1.05
        y = 76 - math.cos(math.radians(a)) * v * 2.6 * t + 118 * t * t
        r = 5.4 * (1 - t * .75)
        if y < 84:
            b.form(kreis(x, y, r, r * 1.2, 9), '#dff3ec', tief=1, ink=dunkel(MEER, .45), w=1)
    b.form(kreis(48, 80, 14 + 30 * t, 4 + 5 * t, 18), '#dff3ec', tief=0, ink=dunkel(MEER, .45), w=1, deck=1 if t < .7 else 0)


def w_treffer(b, t):
    t *= .9
    k = min(1, t * 2.2)
    if t < .8:
        d = 1 - max(0, (t - .3) / .5)
        b.form([(12, 84, 1), (30 + 8 * k, 44), (12 + 74 * k, 84 - 74 * k, 1), (44 + 6 * k, 56)], '#fff6d0', tief=0, ink='#c4402f', w=2 * d + .4)
    if t > .2:
        r = (t - .2) * 58
        for i in range(8):
            a = i * 45 + 12
            b.linie([polar((48, 48), a, r * .55 + 5), polar((48, 48), a, r + 9 * (1 - t))], 3.4 * (1.1 - t), '#f0a030' if i % 2 else '#fff0a0')


def w_goldregen(b, t):
    r = random.Random(3)
    for i in range(16):
        x, ph, v = 10 + r.random() * 76, r.random() * .5, r.uniform(.9, 1.2)
        u = t * 1.5 - ph
        if u < 0:
            continue
        y = min(84 - (i % 4) * 4, -8 + 100 * u * u * v)
        with b.bei(x, y):
            b.form(kreis(0, 0, max(1.6, 6 * abs(math.cos(t * 12 + i))) if y < 70 else 6, 6 if y < 70 else 3.6), '#f0c040', tief=1.4, w=1.2)
    for i in range(4):
        if (int(t * 8) + i) % 3 == 0:
            x, y = 16 + i * 21, 30 + (i * 37) % 40
            b.form(eckig([(x - 6, y), (x - 1.5, y - 1.5), (x, y - 6), (x + 1.5, y - 1.5), (x + 6, y), (x + 1.5, y + 1.5), (x, y + 6), (x - 1.5, y + 1.5)]), '#fff6c0', tief=0, licht=0, ink='#c98a2a', w=.8)


def w_tod(b, t):
    y = 66 - 34 * t
    g = 1 + .7 * HUEB(min(1, t * .8 + .1))
    for i in range(6):
        a = i * 60 + t * 50
        p = polar((48, 74 - 18 * t), a, 12 + 24 * t)
        wolke(b, p[0], p[1], .62 * (1.15 - t), '#6d6478')
    schaedel(b, 47, y + 8, 1.5 * g)


def w_blitz(b, t):
    i = round(t * 7)
    if i in (1, 2, 4):
        blitz(b, 46 if i != 4 else 58, 4, 80), b.schein(46, 82, 26, '#fdf6c8', .9)
    elif i in (0, 3):
        blitz(b, 44, 4, 40 if i == 0 else 66)
    if i >= 2:
        b.form(kreis(46, 86, 4 + i * 3, 1.6 + i * .7, 12), '#4a3a44', tief=0, ink=None)
        for k in range(5):
            p = polar((46, 84), 180 - 60 + k * 30, 5 + (i - 2) * 6)
            b.linie([p, polar(p, 180 - 60 + k * 30, 6)], 3 * (1.35 - t), '#f0a030', spitz=False)


def w_rauch(b, t):
    for i in range(7):
        a = i * 51
        p = polar((48, 56 - 16 * t), a, 26 * t + 3)
        wolke(b, p[0], p[1], (.95 - .7 * t) * (1 if i % 2 else 1.2), '#d8d0c8' if i % 2 else '#bdb2b0')


def w_taube(b, t):
    taube(b, 48, 52 + 3 * math.sin(t * 2 * math.pi + 1), 1.45, t, zweig=True)


def w_sanduhr(b, t):
    dreh = 0 if t < .74 else 180 * (t - .74) / .26
    u = min(1, t / .74)
    with b.bei(48, 48, 1.7, dreh):
        b.form([(-9, -18, 1), (-9, -9), (-1.6, 0), (-9, 9), (-9, 18, 1), (9, 18, 1), (9, 9), (1.6, 0), (9, -9), (9, -18, 1)], '#dcebe4', tief=2, w=1.3)
        s = '#e0a848'
        o, un = 15 * (1 - u), 15 * u
        if o > 1.5:
            ww = 8 * min(1, o / 9)
            b.flaeche([(-ww, -o, 1), (ww, -o, 1), (max(1, ww * .3), -2), (0, 0, 1), (-max(1, ww * .3), -2)], s)
        if un > 1:
            b.flaeche([(-8, 18, 1), (-6, 18 - un * .55), (0, 18 - un), (6, 18 - un * .55), (8, 18, 1)], s)
        if 0 < u < 1:
            b.linie([(0, -1), (0, 17 - un)], 1.2, s, spitz=False)
        b.form(rechteck(-12, -22, 24, 5), HOLZ, tief=1.4), b.form(rechteck(-12, 17, 24, 5), HOLZ, tief=1.4)


def w_wind(b, t):
    for i, (y, l) in enumerate(((26, 52), (46, 66), (66, 46))):
        x = -30 + 130 * ((t + i * .13) % 1)
        p = [(x - l * .5, y + 2), (x - l * .1, y - 4), (x + l * .25, y + 1), (x + l * .45, y - 6), (x + l * .36, y - 13), (x + l * .24, y - 9)]
        b.linie(p, 5, '#4a7f8c'), b.linie(p, 3, '#f4f8f0')


def w_duell(b, t):
    """Zwei Säbel schlagen gegeneinander."""
    zu = min(1, t * 2) if t < .5 else 1 - (t - .5) * .9
    for q in (-1, 1):
        with b.bei(48 + q * (38 - 14 * zu), 78, 1, 0, q > 0):
            saebel(b, 180 + 6 + 34 * zu, 1.5)
    if .3 < t < .85:
        r = 6 + 24 * (t - .3)
        for i in range(10):
            a = i * 36
            b.linie([polar((48, 38), a, r * .4 + 2), polar((48, 38), a, r + (3 if i % 2 else 8))], 2.2, '#ffe45a' if i % 2 else '#fff8d8')


def w_schatz(b, t):
    """Verlorener Schatz wird gefunden: Die Truhe springt auf."""
    o = max(0, min(1, (t - .15) * 2.2))
    r = 3 * math.sin(t * 40) if t < .15 else 0
    with b.bei(48, 74, 1, r):
        truhe(b, 0, 0, 1.55, o if o > .05 else 0)
    if t > .5:
        for i in range(6):
            p = polar((48, 48), 120 + i * 24, 14 + 40 * (t - .5))
            muenze(b, p[0], p[1], 4.4) if i % 2 else diamant(b, p[0], p[1], .5, i * 20)


WIRKUNGEN = {
    'gischt': (w_gischt, False, 12, 'Aufspritzendes Wasser: Ankunft an einer Insel, Seeschlange, Untergang'),
    'treffer': (w_treffer, False, 14, 'Schlag im Kampf gegen Ungeheuer oder Piraten'),
    'goldregen': (w_goldregen, False, 12, 'Miskhals erhalten: Karte 1e, 12, 13, Verkauf, Trophäe eintauschen'),
    'tod': (w_tod, False, 10, 'Tod des Abenteurers (Wurf 1 bei Karte 21 oder gegen ein Ungeheuer)'),
    'blitz': (w_blitz, False, 12, 'Unglück: Karte 2 und andere Verluste'),
    'rauch': (w_rauch, False, 12, 'Etwas verschwindet: besiegte Figur, abgelegte Karten'),
    'taube': (w_taube, True, 10, 'Erzählung: Taubenkarte in Nhill, Ayr oder Souan vorzeigen'),
    'sanduhr': (w_sanduhr, True, 6, 'Karte 4: eine Runde aussetzen; auch als Warteanzeige'),
    'wind': (w_wind, True, 10, 'Karte 5: sofort noch einmal am Zug'),
    'duell': (w_duell, False, 12, 'Zweikampf: Karten werden ausgelegt'),
    'schatz': (w_schatz, False, 10, 'Verlorenen Schatz oder Höhleninhalt nehmen'),
}


# --- Kapitäne: je Spielerfarbe ein Porträt

KAPITAENE = {
    'rot': dict(haut=0, turban='#cc4636', hemd='#f0e6cc', weste='#7a3038', bart='#2b1c1c', feder=True),
    'blau': dict(haut=2, turban='#3a6fb8', hemd='#d9c79a', weste='#2f4f80', bart='#3a3038'),
    'gelb': dict(haut=3, turban='#e6b437', hemd='#8a5a3a', weste='#c98a2a', bart='#e6dccb'),
    'gruen': dict(haut=1, turban='#3f9257', hemd='#e6d8b4', weste=None, bart=None, tuch=True),
    'weiss': dict(haut=1, turban='#efe6d2', hemd='#6a7f98', weste='#4a4458', bart='#6a4a2a', feder=True),
}


def portraet(b, farbe):
    b.verlauf([(0, '#6fbcd0'), (.62, '#cfe6d2'), (.63, '#46a09c'), (1, '#2f7f82')])
    wolke(b, 22, 24, .7), wolke(b, 82, 36, .5)
    k = dict(KAPITAENE[farbe])
    figur(b, 46, 226, 1.72, arme=((8, 20), (-8, -10)), **k)
    if farbe == 'gruen':       # Ohrring der Kapitänin
        b.linie(kreis(37, 71, 3.4, n=8), 1.8, '#e8bd4a', spitz=False)
    if farbe == 'blau':        # Narbe
        b.linie([(56, 53), (60, 65)], 1.4, '#c98a7a', spitz=False)
    b.linie(eckig([(1, 1), (95, 1), (95, 95), (1, 95), (1, 1)]), 4.6, INK, spitz=False)
    b.linie(eckig([(2, 2), (94, 2), (94, 94), (2, 94), (2, 2)]), 2.4, SEGEL[farbe], spitz=False)


# --- Bedienelemente

def tafel(b):
    """Pergament für Dialoge, als border-image mit 24 Pixeln Randbreite schneidbar."""
    w, h = b.w, b.h
    b.form(rechteck(3, 3, w - 6, h - 6), '#8a5a34', tief=0, licht=2, w=1.6)
    b.form(rechteck(9, 9, w - 18, h - 18), '#f3e3bd', tief=0, licht=0, w=1.2)
    b.linie(eckig([(13, 13), (w - 13, 13), (w - 13, h - 13), (13, h - 13), (13, 13)]), 1, '#c09a5c', spitz=False)
    for x in (9, w - 9):
        for y in (9, h - 9):
            b.form(eckig([(x - 7, y), (x, y - 7), (x + 7, y), (x, y + 7)]), '#e0ac3a', tief=2, w=1.2), b.flaeche(kreis(x, y, 1.6), INK)


def knopf(b, zustand):
    f = {'normal': '#c4503e', 'aktiv': '#dc6a4c', 'gedrueckt': '#9a3a34', 'gesperrt': '#a59a90'}[zustand]
    d = 2 if zustand == 'gedrueckt' else 0
    w, h = b.w, b.h
    b.form([(8, 3 + d, 1), (w - 8, 3 + d, 1), (w - 3, 8 + d, 1), (w - 3, h - 8, 1), (w - 8, h - 3, 1), (8, h - 3, 1), (3, h - 8, 1), (3, 8 + d, 1)], dunkel(f, .45), tief=0, licht=0, w=1.6)
    b.form([(8, 3 + d, 1), (w - 8, 3 + d, 1), (w - 3, 8 + d, 1), (w - 3, h - 12 + d, 1), (w - 8, h - 7 + d, 1), (8, h - 7 + d, 1), (3, h - 12 + d, 1), (3, 8 + d, 1)], f, tief=0, licht=2, w=1.4)
    b.linie([(9, h - 10 + d), (w - 9, h - 10 + d)], 1, dunkel(f, .4), spitz=False)
    for x in (10, w - 10):
        b.flaeche(eckig([(x - 3, h / 2 - 2 + d), (x, h / 2 - 5 + d), (x + 3, h / 2 - 2 + d), (x, h / 2 + 1 + d)]), '#f0c45a')


def logo(b):
    w, h = b.w, b.h
    b.text(w / 2, 88, 'SINDBAD', 88, '#7a2a2a', schrift='Nimbus Roman', rand=(INK, 9))
    b.text(w / 2, 85, 'SINDBAD', 88, '#eeb63c', schrift='Nimbus Roman', rand=('#7a2a2a', 3))
    k = [(0, 0), (w, 0), (w, 56), (0, 56)]
    with b.maske(eckig(k)):
        b.text(w / 2, 85, 'SINDBAD', 88, '#fbdc7c', schrift='Nimbus Roman')
    b.linie([(40, 102), (w / 2, 106), (w - 40, 102)], 3, INK), b.linie([(44, 102), (w / 2, 106), (w - 44, 102)], 1.5, '#eeb63c')


def kartenruecken(b, farbe):
    """Grün: unerforschte Welt mit Seeungeheuer. Gelb: bekannte Welt mit Hafenstadt."""
    from karten import rund, X0, Y0, X1, Y1, PAPIER, BREITE, HOEHE
    f, tiefe = ('#3f9e6c', '#1f6a4c') if farbe == 'gruen' else ('#e6b437', '#b9762a')
    b.flaeche(rund(0, 0, BREITE, HOEHE, 17), PAPIER)
    innen = rund(X0, Y0, X1 - X0, Y1 - Y0, 12)
    with b.maske(innen):
        b.flaeche(rechteck(0, 0, BREITE, HOEHE), f)
        for i in range(-2, 13):
            for j in range(-2, 19):
                x, y = 24 + i * 24 + (j % 2) * 12, 20 + j * 21
                b.form(eckig([(x - 8, y), (x, y - 8), (x + 8, y), (x, y + 8)]), mix(f, tiefe, .35), tief=0, licht=0, ink=mix(f, tiefe, .8), w=.8)
        b.form(kreis(120, 188, 88, 118, 30), tiefe, tief=0, licht=0, w=1.6), b.form(kreis(120, 188, 82, 111, 30), '#f3dfae', tief=0, licht=0, w=1.2)
        k = kreis(120, 188, 76, 105, 30)
        with b.maske(k):
            with b.bei(40, 80):
                if farbe == 'gruen':
                    himmel(b, 'nacht', 160, 130), b.flaeche(kreis(112, 40, 13), '#f6eed0')
                    meer(b, 124, 160, 100, '#2f7f7a')
                    from figuren import seeschlange
                    with b.bei(82, 176, 1.05):
                        seeschlange(b, 0, 'ruhe')
                    feluke(b, 116, 132, .4, 'weiss')
                else:
                    himmel(b, 'abend', 160, 130, 2), stadt(b, 82, 134, 160, 66, 5, tuerme=2)
                    meer(b, 130, 160, 100), feluke(b, 82, 182, .95, 'rot')
        b.form(k, f, tief=0, licht=0, deck=0, w=1.4)
        for y in (46, 330):
            b.form(kreis(120, y, 15), '#f3dfae', tief=0, w=1.4)
            with b.bei(120, y, .52):
                z.totenkopf(b, '#f3dfae') if farbe == 'gruen' else z.waage(b, '#f3dfae')
    b.linie(innen + [innen[0]], 1.6, spitz=False)
