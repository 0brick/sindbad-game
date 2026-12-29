"""Kartenmotive. Jede Szene füllt 204 x 270 Pixel; die Ecken oben sind für Wert und Taube/Fragezeichen frei gehalten."""
from pinsel import *
from requisiten import *

W, H = 204, 270
L = lambda *a, **k: (lambda b: a[0](b, *a[1:], **k))      # Gegenstand in die Hand geben


def boden(b, y, farbe=SAND, steine=8):
    b.form([(-8, y + 4, 1), (30, y - 1), (80, y + 2), (130, y - 2), (180, y + 1), (W + 8, y - 1, 1), (W + 8, H + 8, 1), (-8, H + 8, 1)], farbe, tief=0, licht=2)
    b.verlauf([(0, farbe), (1, dunkel(farbe, .3))], 0, y + 6, W, H - y, deck=.55)
    for _ in range(steine):
        x, yy = b.r.random() * W, y + 8 + b.r.random() * (H - y - 12)
        b.linie([(x, yy), (x + 6, yy - 1.4), (x + 13, yy + .6)], .8, dunkel(farbe, .55))
    b.punkte(0, y + 5, W, H - y - 6, 26, dunkel(farbe, .5), .7)


def pflaster(b, y, farbe='#cfa878'):
    b.verlauf([(0, farbe), (1, dunkel(farbe, .35))], 0, y, W, H - y)
    b.linie([(0, y), (W, y)], 1.2, spitz=False)
    yy, k = y, 0
    while yy < H:
        h = 7 + k * 2.4
        b.linie([(0, yy + h), (W / 2, yy + h + .8), (W, yy + h)], .8, dunkel(farbe, .55), spitz=False)
        for i in range(-1, 8 - k // 2):
            x = i * (28 + k * 5) + (k % 2) * 13 + b.r.uniform(-2, 2)
            b.linie([(x, yy + 1), (x + (x - W / 2) * .05, yy + h)], .8, dunkel(farbe, .55), spitz=False)
        yy += h
        k += 1


def mauer(b, farbe='#d3a97a', bis=200, ziegel=16):
    b.verlauf([(0, dunkel(farbe, .3)), (1, farbe)], 0, 0, W, bis)
    for _ in range(ziegel):
        x, y = b.r.random() * W, b.r.random() * bis
        for q in range(b.r.choice([1, 2])):
            b.form(rechteck(x + q * 13, y, 12, 6), hell(farbe, b.r.uniform(-.0, .22)), tief=0, licht=0, ink=dunkel(farbe, .45), w=.7)


def bogen(b, x, y, w, h, innen, rand='#e6cda0'):
    """Hufeisenbogen als Fenster oder Durchgang; `innen` malt, was dahinter liegt."""
    def f(e):
        return [(x - w / 2 - e, y, 1), (x - w / 2 - e, y - h * .5), (x - w * .52 - e, y - h * .68), (x - w * .28, y - h * .9 - e * .6), (x, y - h - e, 1),
                (x + w * .28, y - h * .9 - e * .6), (x + w * .52 + e, y - h * .68), (x + w / 2 + e, y - h * .5), (x + w / 2 + e, y, 1)]
    b.form(f(6), rand, tief=3)
    with b.maske(f(0)):
        innen(b)
    b.form(f(0), rand, tief=0, licht=0, deck=0)
    for i in range(7):
        a = 200 + i * 23
        p = (x + math.cos(math.radians(a)) * w * .53, y - h * .64 + math.sin(math.radians(a)) * h * .34)
        b.linie([p, (x + (p[0] - x) * 1.12, y - h * .64 + (p[1] - y + h * .64) * 1.12)], .9)


def markise(b, x, y, w, farbe='#c9503e', t=20):
    n = max(3, int(w / 13))
    for i in range(n):
        xx = x - w / 2 + w * i / n
        ww = w / n
        b.form([(xx + 4, y - t, 1), (xx + ww + 4 * (1 - 2 * i / n), y - t, 1), (xx + ww, y, 1), (xx + ww / 2, y + 6), (xx, y, 1)], farbe if i % 2 == 0 else '#f0e2c4', tief=1.6, w=1)


def teppich(b, x, y, w, h, farbe='#a83a3a', muster='#e3b04b'):
    b.form(eckig([(x - w / 2 + h * .5, y), (x + w / 2 - h * .5, y), (x + w / 2, y + h), (x - w / 2, y + h)]), farbe, tief=2)
    b.linie(eckig([(x - w / 2 + h * .5 + 1, y + 4), (x + w / 2 - h * .5 - 1, y + 4), (x + w / 2 - 7, y + h - 4), (x - w / 2 + 7, y + h - 4), (x - w / 2 + h * .5 + 1, y + 4)]), 1.6, muster, spitz=False)
    for i in range(int((w - 34) / 16)):
        xx = x - w / 2 + 14 + i * 16
        b.form(eckig([(xx, y + h / 2), (xx + 5, y + h / 2 - 5), (xx + 10, y + h / 2), (xx + 5, y + h / 2 + 5)]), muster if i % 2 else '#3a7a86', tief=0, w=.7)
    for i in range(int(w / 5)):
        xx = x - w / 2 + i * 5 + 2
        b.linie([(xx, y + h), (xx - 1, y + h + 4)], .8)


def lampe(b, x, y, l=30, an=True):
    b.linie([(x, y - l), (x, y)], .9, spitz=False)
    if an:
        b.schein(x, y + 9, 34, '#ffd880', .7)
    b.form([(x - 3, y, 1), (x - 7, y + 7), (x - 5, y + 15), (x, y + 19, 1), (x + 5, y + 15), (x + 7, y + 7), (x + 3, y, 1)], '#f0c45a', tief=2)
    b.linie([(x - 6, y + 9), (x + 6, y + 9)], .9, spitz=False)
    b.linie([(x, y + 1), (x, y + 18)], .7, spitz=False)


def blitz(b, x, y, h):
    b.schein(x, y + h * .5, h * .7, '#dfe8ff', .5)
    b.form(eckig([(x, y), (x + 12, y), (x + 3, y + h * .36), (x + 12, y + h * .34), (x - 8, y + h), (x - 1, y + h * .5), (x - 10, y + h * .52)]), '#fdf6c8', tief=0, w=.9)


def welle(b, x, y, w, h, farbe=MEER):
    """Brecher, der nach rechts überkippt."""
    b.form([(x - w * .6, y, 1), (x - w * .3, y - h * .5), (x - w * .05, y - h * .95), (x + w * .25, y - h), (x + w * .42, y - h * .75), (x + w * .38, y - h * .55, 1),
            (x + w * .26, y - h * .68), (x + w * .16, y - h * .5), (x + w * .24, y - h * .2), (x + w * .55, y, 1)], farbe, tief=9, schraff=3, w=1.4)
    for i in range(3):
        k = .8 - i * .2
        b.linie([(x - w * .42 * k, y - 4 - i * 6), (x - w * .1 * k, y - h * .7 * k - 4), (x + w * .14 * k, y - h * .82 * k - 4)], 1, hell(farbe, .5))
    for i in range(8):
        b.form(kreis(x + w * (-.08 + .066 * i), y - h * (.93 + .08 * math.sin(i * .45)) + max(0, i - 4) * h * .07, 5 - abs(i - 4) * .4, n=8), '#eef7ee', tief=1, w=.8)


def knochen(b, x, y, l, dreh=0):
    with b.bei(x, y, 1, dreh):
        b.linie([(0, 0), (l, 0)], 4.4, spitz=False)
        for q in (0, l):
            for d in (-2, 2):
                b.form(kreis(q, d, 2.6, n=8), '#efe4c8', tief=0, w=.9)
        b.linie([(0, 0), (l, 0)], 2.4, '#efe4c8', spitz=False)


def schaedel(b, x, y, g=1, dreh=0):
    with b.bei(x, y, g, dreh):
        b.form([(-8, -6), (-6, -14), (1, -17), (8, -14), (10, -5), (6, 0, 1), (6, 5, 1), (-3, 5, 1), (-4, 0, 1)], '#efe4c8', tief=2.4)
        for q in (-2, 5):
            b.flaeche(kreis(q, -5, 2.2, 2.6, 8), INK)
        b.linie([(1.6, -1), (2, 1)], 1.2)
        for q in (-1, 1.5, 4):
            b.linie([(q, 2), (q, 5)], .7)


def tisch(b, x, y, w, h=22, farbe=HOLZ, tuch=None):
    for q in (-1, 1):
        b.form(rechteck(x + q * (w / 2 - 6) - 2.5, y, 5, h), dunkel(farbe, .2), tief=1.4)
    if tuch:
        b.form([(x - w / 2, y - 2, 1), (x + w / 2, y - 2, 1), (x + w / 2, y + h * .6, 1), (x + w * .25, y + h * .7), (x, y + h * .58), (x - w * .25, y + h * .7), (x - w / 2, y + h * .6, 1)], tuch, tief=4, schraff=3)
    b.form(rechteck(x - w / 2 - 3, y - 4, w + 6, 5), farbe if not tuch else hell(tuch, .15), tief=1.4)


def waage(b, x, y, g=1):
    with b.bei(x, y, g):
        b.linie([(0, 0), (0, -34)], 2.6, '#8c5e1c', spitz=False)
        b.form(kreis(0, 0, 9, 2.6), '#d9a63a', tief=1)
        b.linie([(-20, -28), (0, -34), (20, -38)], 2.4, INK, spitz=False)
        b.linie([(-20, -28), (0, -34), (20, -38)], 1.1, '#e3b04b', spitz=False)
        for q, yy in ((-20, -28), (20, -38)):
            b.linie([(q - 7, yy + 18), (q, yy), (q + 7, yy + 18)], .8, spitz=False)
            b.form([(q - 9, yy + 18, 1), (q + 9, yy + 18, 1), (q + 4, yy + 23), (q - 4, yy + 23)], '#e3b04b', tief=1.4)


# ---------------------------------------------------------------- grün: unerforschte Welt

def g01a(b):  # Tal der Diamanten
    himmel(b, 'wueste', W, 150, 2)
    for x, h, f in ((20, 150, '#b98f7c'), (182, 165, '#b98f7c'), (70, 90, '#cfa88c')):
        fels(b, x, 200, 90, h, f)
    b.flaeche(rechteck(-4, 176, W + 8, 40), '#c79a6e')
    roch(b, 112, 56, .5, t=.2)
    boden(b, 196, '#c79a6e')
    fels(b, -2, 262, 100, 190, '#8f6656', 4)
    fels(b, 208, 266, 96, 170, '#8f6656', 9)
    b.schein(104, 196, 62, '#ffffff', .85)
    fels(b, 104, 246, 70, 26, '#a07562', 2)
    diamant(b, 104, 196, 2.9)
    for x, y, g, d in ((62, 246, .6, 12), (146, 252, .7, -16), (84, 260, .45, 30), (124, 262, .5, 0)):
        diamant(b, x, y, g, d)


def g01b(b):  # Elefantenfriedhof
    himmel(b, 'abend', W, 170, 3)
    sonne(b, 150, 118, 17)
    for x, w, h in ((30, 100, 46), (170, 110, 36)):
        fels(b, x, 160, w, h, '#a87a78')
    boden(b, 156, '#d9a866')
    for i in range(5):
        x = 26 + i * 15
        schlauch(b, [(x + 10, 190), (x - 6, 168), (x + 2, 138 + i * 3), (x + 20, 132 + i * 4)], 6, 2.5, '#efe2c2', tief=1.6)
    with b.bei(134, 214, 1.15):
        b.form([(-36, -16), (-34, -46), (-12, -60), (16, -54), (32, -34), (28, -14), (12, -4), (4, 10), (-10, 10), (-16, -4)], '#efe2c2', tief=9, schraff=3, w=1.4)
        b.form([(-22, -26), (-14, -34), (-5, -26), (-12, -17)], INK, tief=0)
        b.form([(12, -26), (20, -30), (23, -20), (15, -16)], INK, tief=0)
        b.form([(-3, -20), (2, -30), (6, -18), (2, -10)], '#5a3f3a', tief=0)
        schlauch(b, [(-14, 4), (-30, 20), (-58, 24), (-78, 10)], 13, 2, '#fbf4e0', tief=3, schatten='#cdb48c')
        schlauch(b, [(12, 4), (24, 24), (44, 28), (62, 10)], 13, 2, '#fbf4e0', tief=3, schatten='#cdb48c')
    schaedel(b, 30, 244, .9, -20)
    knochen(b, 52, 256, 26, -12)
    moewe(b, 70, 74, 1, 0), moewe(b, 92, 62, .8, .3)
    gras(b, 184, 262, 1.2, '#8a8a44')


def g01c(b):  # Strandgut
    himmel(b, 'tag', W, 120, 3)
    meer(b, 116, W, 80)
    fels(b, 156, 122, 70, 26, '#7f9a86')
    feluke(b, 62, 128, .42, 'gelb')
    b.form([(-8, 190, 1), (40, 178), (90, 184), (150, 168), (212, 172, 1), (212, 280, 1), (-8, 280, 1)], SAND, tief=0, licht=3)
    b.linie([(0, 186), (40, 174), (92, 180), (150, 164), (204, 168)], 2.4, '#f3f7ea')
    palme(b, 168, 226, 132, -26, 1.15)
    b.form(kreis(84, 246, 44, 9), dunkel(SAND, .25), tief=0, ink=None)
    krug(b, 82, 216, 2.5, 24)
    b.form([(40, 262, 1), (52, 246), (84, 240), (116, 250), (126, 262, 1)], hell(SAND, .12), tief=0, ink=dunkel(SAND, .5))
    for x, y in ((26, 214), (146, 252)):      # Muscheln
        b.form([(x - 8, y, 1), (x - 6, y - 8), (x, y - 11), (x + 6, y - 8), (x + 8, y, 1), (x, y + 3)], '#e8a98c', tief=2)
        for q in (-3, 0, 3):
            b.linie([(x, y + 1), (x + q, y - 9)], .7)
    b.punkte(4, 200, 196, 66, 50, dunkel(SAND, .45), .8)


def g01d(b):  # Rochen vor der Höhle, nach dem Original
    b.verlauf([(0, '#86bfca'), (1, '#9fd0cf')], 0, 0, W, H)
    b.form([(-6, 124, 1), (6, 108), (20, 100), (28, 102), (34, 111, 1), (44, 98), (58, 90), (76, 88), (84, 94), (84, 190), (76, 214, 1), (-6, 214, 1)], '#93c7a4', tief=0, licht=2)
    b.form([(100, 142), (94, 128), (110, 122), (150, 110), (176, 94), (212, 90, 1), (212, 214, 1), (128, 208, 1), (112, 184), (106, 164), (100, 158, 1), (108, 150)], '#71808a', tief=0, schraff=0)
    for i in range(16):
        x = 108 + i * 6
        b.linie([(x, 126 - i * 1.4), (x - 4, 170)], .45, '#5b6873')
    for x, y, w, d in ((126, 152, 10, 14), (144, 132, 11, 12), (162, 130, 12, 9)):
        b.form([(x - w / 2, y + 6), (x, y - 2), (x + w / 2, y + 4), (x + w / 2 + d, 214, 1), (x - w / 2 + d * .4, 210, 1)], '#1a1418', tief=0, licht=2.6)
    b.form([(182, 154, 1), (210, 152, 1), (210, 204, 1), (194, 200), (186, 190), (188, 172)], '#1a1418', tief=0, licht=2)
    b.punkte(86, 106, 18, 14, 13, INK, .9)
    b.form([(-6, 210, 1), (70, 208), (212, 200, 1), (212, 280, 1), (-6, 280, 1)], '#a4d8bc', tief=0, ink=None)
    b.form([(120, 250, 1), (134, 243), (160, 247), (178, 236), (212, 234, 1), (212, 262, 1), (150, 262), (118, 260, 1)], '#14100f', tief=0)
    b.flaeche([(86, 232), (120, 246), (170, 238), (186, 214), (150, 218)], '#a08a80', .8)
    rochen(b, 127, 207, 1.08)
    b.form([(-6, 154, 1), (10, 152), (22, 164), (46, 174), (66, 188), (80, 206), (92, 228), (116, 244), (130, 268), (126, 280, 1), (-6, 280, 1)], '#97806c', tief=4, schraff=0, licht=4)
    for p in ([(0, 180), (12, 178), (22, 186), (36, 182)], [(78, 228), (88, 236), (84, 244), (98, 246), (106, 256)], [(50, 250), (58, 242), (62, 254), (72, 246), (76, 258), (88, 252)],
              [(66, 212), (74, 216), (70, 222), (80, 224)], [(24, 192), (34, 186), (42, 190), (52, 184)]):
        b.linie(p, 1.1)
    for x, y in ((72, 232), (80, 238), (66, 222), (92, 250), (58, 206), (100, 258), (48, 196)):
        b.flaeche(kreis(x, y, 4, 2.4, 7), '#cdb79a')
    b.form([(-6, 224, 1), (24, 210), (56, 196), (66, 200, 1), (68, 208, 1), (30, 226), (-6, 246, 1)], '#7a4a40', tief=3, schraff=2.4, w=1.4)
    for x, y in ((22, 220), (4, 230)):
        b.form(kreis(x, y, 6, 4.4), '#8f5a4c', tief=0, w=1)
    b.linie([(50, 206), (62, 201)], 2.2)
    b.linie([(38, 220), (44, 214), (48, 222), (54, 214), (60, 216)], 1.6, spitz=False)
    b.form([(-6, 252, 1), (14, 246), (24, 254, 1), (20, 260), (38, 264, 1), (30, 272, 1), (-6, 272, 1)], '#14100f', tief=0)
    b.form([(22, 160), (24, 150), (34, 147), (46, 149), (51, 158), (48, 169), (36, 173), (26, 169)], '#8d6262', tief=4, schraff=2.6)
    b.form([(33, 148, 1), (30, 140), (38, 143), (50, 144), (55, 144), (50, 152), (42, 152, 1)], '#8d6262', tief=1.5)
    b.form([(-6, -6, 1), (212, -6, 1), (212, 154, 1), (188, 153, 1), (180, 138), (175, 122), (170, 102), (157, 80), (139, 63), (124, 48), (118, 37, 1), (98, 24, 1), (80, 23),
            (61, 28), (40, 43), (16, 70), (-6, 92, 1)], '#92684f', tief=4, schraff=0, licht=3, w=1.3)
    b.flaeche([(120, -6, 1), (212, -6, 1), (212, 150, 1), (190, 120), (180, 70), (150, 30)], '#6f5058', .5)
    for p in ([(68, 14), (92, 12), (110, 16), (126, 26)], [(130, 14), (146, 24), (158, 28), (172, 40)], [(166, 8), (172, 22), (182, 32), (184, 46), (198, 50)], [(150, 44), (160, 52), (158, 62), (170, 70), (172, 84)],
              [(176, 58), (190, 66), (188, 78), (204, 84)], [(174, 92), (182, 104), (180, 116), (192, 128)], [(190, 96), (198, 108), (196, 120), (204, 130)], [(134, 38), (144, 48), (146, 58)], [(22, 48), (30, 36), (42, 30)], [(162, 78), (170, 88), (176, 106)]):
        b.linie(p, 1.1)
    for x, y in ((4, 66), (10, 54), (28, 44), (34, 38)):
        b.form(kreis(x, y, 2.8, 2.2, 8), '#a87a5c', tief=0, w=.9)
    for i in range(5):
        b.linie([(172, 118), (166 - i * 1.4, 112 + i * 4)], .8)
    fisch(b, 137, 53, 1.2, '#a8cdd0')
    with b.bei(154, 78, .82, 116):
        fisch(b, 0, 0, 1, '#dfeae4')
        b.linie([(-8, 0), (0, -3), (8, 1)], 4, spitz=False)
    b.form(kreis(194, 212, 6, 4.4), '#a4d8bc', tief=0, w=1)
    b.form(kreis(122, 240, 6, 4.4), '#a4d8bc', tief=0, w=1)


def g01e(b):  # Gestrandetes Wrack
    himmel(b, 'sturm', W, 130, 3)
    meer(b, 126, W, 60, '#4f8f92')
    boden(b, 172, '#cda872')
    with b.bei(104, 206, 1.35, -14):
        b.form([(-70, -52, 1), (-58, -20), (-30, 2), (24, 6), (60, -14), (76, -44, 1), (62, -36, 1), (54, -44, 1), (44, -30, 1), (30, -38, 1), (18, -24, 1), (0, -34, 1), (-12, -24, 1), (-32, -40, 1), (-48, -34, 1)], '#7d5138', tief=8, schraff=3, w=1.5)
        for k in (12, 22):
            b.linie([(-62 + k * .8, -40 + k), (-26, -12 + k * .6), (26, -10 + k * .6), (62, -34 + k)], 1)
        for x in (-26, -6, 14):
            b.linie([(x, -26), (x - 3, -4)], 1.2)
        b.form([(-14, -14), (-4, -20), (8, -14), (6, -2), (-8, 0)], '#1d1420', tief=0)
        schlauch(b, [(4, -30), (2, -74), (12, -102)], 6, 4, '#8a5a3a', tief=1.6)
        b.form([(8, -96, 1), (40, -78, 1), (30, -62), (38, -46, 1), (18, -54), (6, -44, 1)], '#d8ccb0', tief=5, schraff=3)
        b.linie([(12, -102), (58, -30)], .8)
    muenzhaufen(b, 132, 252, 54, 22)
    beutel(b, 104, 236, 1.7)
    beutel(b, 70, 250, 1.2, '#8a5a34')
    moewe(b, 60, 64, 1.2, .1), moewe(b, 84, 78, .9, .4)
    gras(b, 18, 262, 1.3)


def g02(b):  # Sturm reißt alle Karten fort
    himmel(b, 'sturm', W, 200, 4)
    for x, y, g in ((60, 40, 1.8), (130, 30, 2), (100, 58, 1.5)):
        wolke(b, x, y, g, '#3d4459')
    blitz(b, 150, 48, 92), blitz(b, 58, 62, 62)
    b.verlauf([(0, '#4d7f86'), (1, '#23454f')], 0, 170, W, 100)
    welle(b, 40, 214, 150, 88, '#3b7a80')
    feluke(b, 128, 186, .95, 'weiss', .3, crew=True, wasser=False, dreh=-24)
    welle(b, 150, 282, 190, 78, '#2f6b74')
    welle(b, 20, 290, 150, 62, '#285d68')
    for x, y, d in ((60, 128, -30), (84, 104, 18), (178, 122, 40), (40, 98, 62), (102, 134, -8)):
        with b.bei(x, y, 1, d):
            b.form(rechteck(-7, -10, 14, 20), '#f8ecd9', tief=0, w=1)
            b.form(rechteck(-5, -8, 10, 11), '#5fa98a', tief=0, w=.6)
    for i in range(26):
        x, y = b.r.random() * W, b.r.random() * 190
        b.linie([(x, y), (x - 6, y + 15)], .6, '#cfdcdf')


def g03(b):  # Falke jagt die Tauben
    himmel(b, 'abend', W, 190, 2)
    meer(b, 186, W, 90, '#4a8f98')
    fels(b, 10, 262, 90, 150, '#8a6258', 5)
    fels(b, 196, 272, 70, 90, '#8a6258', 8)
    roch(b, 110, 84, 1.05, t=.05, farbe='#7a4a34')
    taube(b, 62, 164, 1, .2), taube(b, 122, 182, 1.15, .6), taube(b, 160, 148, .85, .4)
    for x, y, d in ((92, 136, 20), (104, 150, -40), (132, 140, 70), (84, 158, 100), (146, 170, 10)):
        with b.bei(x, y, 1, d):
            b.form([(-6, 0, 1), (0, -2.4), (7, 0, 1), (0, 2.4)], '#f7f1e4', tief=0, w=.8)


def g04(b):  # Schlaf unter der Palme
    himmel(b, 'tag', W, 130, 2)
    sonne(b, 128, 52, 15)
    meer(b, 124, W, 60)
    feluke(b, 150, 146, .62, 'blau')
    boden(b, 168)
    palme(b, 40, 222, 142, 30, 1.2)
    b.form(kreis(96, 238, 66, 10), dunkel(SAND, .28), tief=0, ink=None)
    figur(b, 78, 238, 1.15, sitzt=True, blick='zu', kopf=16, neig=-8, weste='#7a4a8a', turban='#3f8a5a', arme=((12, 70), (-10, 40)))
    b.text(104, 146, 'z', 15), b.text(114, 128, 'z', 19), b.text(100, 110, 'z', 24)
    with b.bei(150, 240):       # Sanduhr im Sand
        b.form([(-9, -34, 1), (-8, -24), (-1, -17), (-8, -9), (-9, 0, 1), (9, 0, 1), (8, -9), (1, -17), (8, -24), (9, -34, 1)], '#dcebe4', tief=2)
        b.flaeche([(-8, 0, 1), (-5, -7), (0, -11), (5, -7), (8, 0, 1)], '#d9a04a')
        b.flaeche([(-6, -26, 1), (6, -26, 1), (0, -18, 1)], '#d9a04a')
        b.form(rechteck(-12, -38, 24, 5), HOLZ, tief=1.4), b.form(rechteck(-12, 0, 24, 5), HOLZ, tief=1.4)
    gras(b, 24, 258, 1.2)


def wal(b, x, y, g=1, farbe='#4f7f9a'):
    with b.bei(x, y, g):
        b.form([(-62, 6, 1), (-54, -20), (-26, -36), (12, -34), (44, -18), (60, -14), (76, -34, 1), (84, -24), (96, -30, 1), (90, -10), (72, 0), (56, 8, 1)], farbe, tief=9, schraff=3.2, w=1.5)
        b.form([(-61, 6, 1), (-56, -6), (-28, -2), (4, -4), (24, 6, 1)], '#dfe6d8', tief=2, w=1)
        for i in range(5):
            b.linie([(-50 + i * 13, -3), (-46 + i * 13, 6)], .8)
        b.flaeche(kreis(-38, -13, 3), '#fff8ea'), b.flaeche(kreis(-38.6, -12.6, 1.7), INK)
        for q in (-1, 1):
            b.linie([(-16, -38), (-16 + q * 5, -58), (-16 + q * 16, -62), (-16 + q * 22, -52)], 3.6, '#e4f2ee')
            b.linie([(-16, -38), (-16 + q * 6, -57), (-16 + q * 17, -61), (-16 + q * 23, -50)], .8, dunkel(MEER, .4))


def g05(b):  # Der Wal schiebt die Feluke
    himmel(b, 'tag', W, 150, 3)
    meer(b, 146, W, 130)
    fels(b, 186, 150, 60, 30, '#86a58a')
    feluke(b, 108, 152, 1.3, 'rot', .2, bau=1.5, dreh=-5)
    with b.bei(0, 0):
        b.form([(-8, 196, 1), (40, 186), (100, 178), (160, 188), (212, 182, 1), (212, 208, 1), (-8, 210, 1)], hell(MEER, .1), tief=0, ink=None)
    wal(b, 84, 228, 1.1)
    gischt(b, 84, 236, 150)
    for y in (252, 262):
        b.linie([(20 + y % 7, y), (70, y - 2), (120, y + 1), (180, y - 1)], 1, hell(MEER, .6))
    for x, y in ((24, 118), (18, 132), (30, 144)):
        b.linie([(x - 16, y), (x + 14, y - 1)], 1.1, '#ffffff')
    moewe(b, 66, 56, 1.1, .2), moewe(b, 150, 44, .9, .5)


def g08(b):  # Blick durchs Fernrohr nach vorn
    himmel(b, 'tag', W, 140, 3)
    meer(b, 132, W, 140)
    fels(b, 26, 136, 60, 20, '#86a58a')
    feluke(b, 158, 142, .5, 'gelb')
    b.form([(-10, 214, 1), (60, 208), (120, 196), (176, 172), (206, 146, 1), (214, 150, 1), (190, 200), (150, 240), (128, 280, 1), (-10, 280, 1)], '#a5673a', tief=10, schraff=3.4, w=1.6)
    for k in (12, 28, 46):
        b.linie([(-8, 216 + k), (62, 210 + k), (124, 198 + k), (186 - k * .4, 166 + k)], 1)
    b.linie([(-8, 211), (60, 205), (120, 193), (176, 169), (204, 146)], 3, '#e3b04b', spitz=False)
    b.linie([(-8, 211), (60, 205)], 1)
    schlauch(b, [(20, 214), (18, 90), (24, -10)], 11, 9, '#7b4a2a', tief=3)
    b.form([(-10, -10, 1), (70, -10, 1), (48, 30), (22, 74, 1), (-10, 90, 1)], '#cc4636', tief=6, schraff=3.4)
    def fernrohr(b):
        with b.bei(0, 0, 1, -8):
            b.form(eckig([(-14, -5), (8, -6), (8, 5), (-14, 4)]), '#8a5a3a', tief=2)
            b.form(eckig([(8, -7), (28, -8), (28, 7), (8, 6)]), '#d9a63a', tief=3)
            b.form(kreis(28, -.5, 2.4, 7.4), '#bfe0e4', tief=0, w=1)
    figur(b, 82, 214, 1.12, weste='#3f7f8a', arme=((100, 122), (50, 105)), halten=fernrohr, feder=True)
    moewe(b, 104, 52, 1, .3)


def g09(b):  # Der Strudel wirft das Schiff zurück
    himmel(b, 'sturm', W, 90, 3)
    b.verlauf([(0, '#6aa9ac'), (.4, '#3d8b92'), (1, '#1f4f5c')], 0, 82, W, 190)
    b.linie([(0, 82), (W, 82)], 1, spitz=False)
    cx, cy = 104, 190
    for i, f in enumerate(('#3f8f96', '#357f88', '#2b6d78', '#215a67', '#174753', '#0e303c')):
        k = 1 - i * .165
        b.form(kreis(cx + i * 1.5, cy + i * 3.4, 104 * k, 62 * k, 20), f, tief=0, licht=2.4, w=1.1)
        b.linie(kreis(cx + i * 1.5, cy + i * 3.4, 95 * k, 55 * k, 14, 20 + i * 50, 190 + i * 50), 1.6, hell(f, .6))
        b.linie(kreis(cx + i * 1.5, cy + i * 3.4, 90 * k, 50 * k, 12, 230 + i * 50, 320 + i * 50), 1.1, hell(f, .4))
    b.flaeche(kreis(cx + 9, cy + 20, 11, 6), '#071820')
    feluke(b, 62, 148, .82, 'rot', .6, spiegel=True, dreh=16, wasser=False)
    gischt(b, 64, 156, 56)
    feluke(b, 164, 88, .34, 'gruen', spiegel=True)
    b.punkte(20, 130, 160, 110, 24, '#e4f2ee', 1.1)


def g10(b):  # Zur Höhle der Diebe
    himmel(b, 'nacht', W, 170)
    b.schein(150, 62, 46, '#f4ecc8', .5), b.flaeche(kreis(150, 62, 15), '#f4ecc8'), b.flaeche(kreis(144, 59, 13), '#4a5c86')
    meer(b, 164, W, 110, '#2f6478')
    hand_fels(b, 112, 192, 1.42, '#75646c')
    gischt(b, 112, 194, 180)
    b.schein(130, 206, 38, '#f0a030', .5)
    feluke(b, 52, 240, .85, 'weiss', .1)


def g11(b):  # Zur Höhle der Piraten
    himmel(b, 'abend', W, 180, 2)
    meer(b, 172, W, 100, '#4a7f8c')
    fels(b, 30, 180, 80, 50, '#8a6470'), fels(b, 184, 180, 70, 64, '#8a6470')
    schaedel_fels(b, 104, 196, 1.38)
    gischt(b, 104, 198, 186)
    feluke(b, 156, 246, .78, 'weiss', .4, spiegel=True)
    for x, y in ((40, 70), (62, 56), (160, 74)):
        moewe(b, x, y, 1.2, .4)


def g12(b):  # Nhill auf den Klippen
    himmel(b, 'tag', W, 180, 2)
    stadt(b, 118, 146, 170, 92, 11, dach=['#3f8fa8', '#5a9ac0', '#d9a63a'], tuerme=2)
    b.form([(20, 280, 1), (30, 220), (22, 190), (36, 160), (40, 144, 1), (120, 141), (212, 146, 1), (212, 280, 1)], '#c79a72', tief=8, schraff=3.6, w=1.5)
    for p in ([(60, 152), (56, 176), (64, 198)], [(96, 150), (100, 180), (92, 206)], [(150, 152), (146, 184), (156, 214)], [(184, 150), (188, 190)]):
        b.linie(p, 1.1)
    for i in range(9):      # Treppe zum Hafen
        b.linie([(110 + i * 5, 150 + i * 7), (126 + i * 5, 150 + i * 7)], 1.3, '#f3e2bb', spitz=False)
    meer(b, 214, W, 60)
    b.form(eckig([(96, 212), (204, 208), (204, 220), (96, 224)]), '#b9875a', tief=3, schraff=2.6)
    for x in (108, 136, 166):
        b.form(rechteck(x, 220, 5, 14), '#7d5230', tief=1)
    feluke(b, 54, 240, .92, 'rot', .2)
    beutel(b, 176, 204, .95), muenzhaufen(b, 154, 212, 24, 8)


def g13(b):  # Souan bei Nacht
    himmel(b, 'nacht', W, 190)
    b.schein(66, 68, 70, '#f4ecc8', .55), b.flaeche(kreis(66, 68, 22), '#f6eed0')
    b.flaeche(kreis(60, 62, 4), '#e0d4b0'), b.flaeche(kreis(74, 74, 5), '#e0d4b0')
    np_ = ['#8f7a98', '#a88a94', '#7a7098', '#b89a94']
    stadt(b, 108, 192, 208, 92, 23, np_, ['#5a4f98', '#3f6f98', '#a85a78'], 4)
    b.r.seed(5)
    for _ in range(26):
        x, y = 8 + b.r.random() * 190, 136 + b.r.random() * 48
        b.flaeche(rechteck(x, y, 2.4, 3.6), '#ffd97a')
    meer(b, 190, W, 84, '#2c4a70')
    for x in (20, 60, 112, 150, 188):
        for k in range(4):
            b.linie([(x - 6 + k, 198 + k * 8), (x + 6 - k, 198 + k * 8)], 1.4, '#e0b860')
    feluke(b, 122, 240, 1.05, 'weiss', .7)
    beutel(b, 34, 252, 1)


def pirat(b, x, y, g=1, spiegel=False, arme=((120, 150), (-40, -10)), halten=None, halten_hinten=None, neig=0, haut=1, hemd='#b8473c', kopf=0, beine=(16, -18)):
    figur(b, x, y, g, spiegel, haut, '#2b2430', hemd, '#3a3038', '#5a4a5a', '#8a2f2f', '#1d1418', arme, beine, (0, 0), kopf, 'boese', halten=halten, halten_hinten=halten_hinten, neig=neig, tuch=True)
    with b.bei(x, y, g, neig, spiegel):      # Augenklappe
        b.flaeche(kreis(8, -95.4, 3, 2.6, 8), INK)
        b.linie([(-7, -100), (8, -96), (11, -94)], 1, spitz=False)


def g14a(b):  # Piraten rauben Perlen und Diamanten
    himmel(b, 'abend', W, 120, 2)
    meer(b, 116, W, 50, '#4a8f98')
    b.verlauf([(0, '#b57a48'), (1, '#6f4430')], 0, 158, W, 112)
    for i in range(7):
        b.linie([(i * 34 - 10, 158), ((i * 34 - 10 - 102) * 1.7 + 102, 270)], 1, spitz=False)
    b.form(rechteck(-4, 142, 212, 9), '#8a5a3a', tief=2)
    for x in range(8, 204, 26):
        b.form(rechteck(x, 150, 5, 16), '#8a5a3a', tief=1.4)
    pirat(b, 66, 240, 1.25, halten=L(saebel, 60), arme=((112, 160), (-30, 20)))
    figur(b, 168, 232, 1.08, True, 0, '#e0b040', '#cfe0d8', None, '#7a8a5a', blick='schreck', arme=((120, 170), (100, 160)), neig=8)
    truhe(b, 112, 252, 1.15, 1, farbe='#8a5a3a')
    for i in range(6):
        perle(b, 62 + i * 9, 262 - (i % 2) * 4, 3.4)
    diamant(b, 148, 258, .8, 14)


def piratenschiff(b, x, y, g=1, spiegel=False, t=0):
    feluke(b, x, y, g, '#3a3440', t, spiegel, 1.2, '#5a3a34', crew=False)
    with b.bei(x, y, g, 0, spiegel):
        for q, s in ((-3, 1),):
            b.flaeche(kreis(q, -33, 6.5, 6), '#efe4c8'), b.flaeche(rechteck(q - 3, -29, 6, 5), '#efe4c8')
            b.flaeche(kreis(q - 2.4, -33, 1.6, n=6), INK), b.flaeche(kreis(q + 2.6, -33, 1.6, n=6), INK)
            b.linie([(q - 9, -26), (q + 9, -20)], 1.7, '#efe4c8'), b.linie([(q + 9, -26), (q - 9, -20)], 1.7, '#efe4c8')


def g14b(b):  # Piratenschiff holt auf
    himmel(b, 'sturm', W, 150, 4)
    meer(b, 142, W, 70, '#3f7a84')
    piratenschiff(b, 116, 168, 1.35, t=.2)
    b.verlauf([(0, '#a5673a'), (1, '#6f4430')], 0, 208, W, 66)
    b.form(rechteck(-4, 200, 212, 9), '#c08a50', tief=2.4)
    for y in (226, 246):
        b.linie([(0, y), (100, y + 1), (204, y)], 1, spitz=False)
    krug(b, 34, 218, 1.6, -4), krug(b, 66, 232, 1.4, 6)
    stosszahn(b, 122, 240, 1.5, 6), stosszahn(b, 152, 246, 1.5, -6, True)
    figur(b, 186, 270, 1, True, 2, '#c2453a', '#e6d8b4', blick='schreck', arme=((90, 100), (60, 120)))


def farnrahmen(b):
    for x, y, d in ((-4, 80, 60), (2, 140, 80), (208, 90, -60), (204, 150, -80), (0, 200, 70), (206, 206, -70)):
        for k in range(3):
            e = polar((x, y), 180 - d + k * 22 - 22, 48)
            b.form([(x, y, 1), ((x + e[0]) / 2, (y + e[1]) / 2 - 11), (e[0], e[1], 1), ((x + e[0]) / 2, (y + e[1]) / 2 + 5)], ['#3f7a46', '#5a9a4e', '#2f6340'][k], tief=2.4)
            b.linie([(x, y), ((x + e[0]) / 2, (y + e[1]) / 2 - 3), e], .8)


def dschungel(b, y=190):
    himmel(b, 'dschungel', W, H)
    for i in range(W // 34):
        x = 12 + i * 38 + b.r.uniform(-6, 6)
        schlauch(b, [(x, y + 6), (x + b.r.uniform(-6, 6), y / 2), (x + b.r.uniform(-8, 8), -10)], 13, 9, '#5a6b4a' if i % 2 else '#6b7a52', tief=3, schraff=2.8)
    for x in (30, 84, 128, 176):
        ranke(b, x, -4, 50 + b.r.random() * 40)
    for i in range(W // 34 + 1):
        busch(b, i * 34, y + 6, 1.2, ['#3f7a46', '#4f8f4c'][i % 2])
    boden(b, y, '#7a8a4e')


def g21a(b):  # Wütender Elefant
    dschungel(b, 176)
    for x, d in ((28, -8), (184, 10)):
        stosszahn(b, x, 256, 1.5, d, d > 0)
    elefant(b, 82, 246, 1.12)
    for x, y, r in ((34, 250, 12), (60, 256, 9), (120, 254, 11), (14, 240, 8)):
        b.form(kreis(x, y, r, r * .6), '#d8c79a', tief=2, ink=dunkel(SAND, .5), w=.8)
    farnrahmen(b)


def g21b(b):  # Panther vor den Krügen
    dschungel(b, 186)
    for x in (44, 160):        # Tempelruine
        b.form(rechteck(x - 13, 74, 26, 116), '#b7a888', tief=6, schraff=3)
        b.form(rechteck(x - 18, 64, 36, 12), '#c8ba98', tief=3)
        for y in (104, 134, 162):
            b.linie([(x - 13, y), (x + 13, y)], 1, spitz=False)
    for i, (x, y) in enumerate(((78, 186), (104, 182), (130, 187))):
        krug(b, x, y - 16, 1.25, (-4, 0, 5)[i])
    panther(b, 92, 248, 1.42)
    farnrahmen(b)


def g21c(b):  # Kobra bewacht die Krüge
    himmel(b, 'hoehle', W, H)
    b.schein(104, 110, 100, '#e8b860', .6)
    boden(b, 200, '#8f6f58')
    for x, y, g, d in ((36, 206, 1.7, -6), (172, 204, 1.7, 5), (150, 190, 1.3, 0), (58, 188, 1.3, 0)):
        krug(b, x, y, g, d)
    kobra(b, 102, 246, 1.65)
    hoehlenbogen(b, W, H, '#6b4a48', 26)


def g21d(b):  # Der Vogel Roch über dem Nest
    himmel(b, 'tag', W, H, 4)
    fels(b, 30, 280, 90, 110, '#a98a7a', 3)
    fels(b, 110, 290, 230, 96, '#93705f', 6)
    roch(b, 104, 112, 1.3, t=.75)
    b.form([(36, 226, 1), (46, 212), (102, 206), (160, 212), (170, 226, 1), (156, 250), (104, 258), (50, 250)], '#9a7040', tief=8, schraff=2.4, w=1.4)
    for x, d in ((82, -6), (122, 8)):
        with b.bei(x, 214, 1, d):
            b.form([(-15, 6), (-12, -14), (0, -24), (12, -14), (15, 6), (0, 14)], '#eee6cf', tief=6)
            b.punkte(-10, -12, 20, 18, 9, '#b09a78', 1.3)
    for x, y, d in ((58, 214, -20), (102, 208, 0), (146, 214, 18), (70, 222, 12), (134, 224, -10)):
        diamant(b, x, y, 1.05, d)
    for i in range(30):
        x = 40 + b.r.random() * 126
        y = 224 + b.r.random() * 24 * math.sin((x - 36) / 134 * 3.14)
        b.linie([(x - 9, y + b.r.uniform(-4, 4)), (x + 9, y + b.r.uniform(-4, 4))], 1.1, b.r.choice(['#5a3a24', '#c79a5a', INK]))


def g21e(b):  # Riesenschlange im Tal der Diamanten
    himmel(b, 'wueste', W, 120, 1)
    fels(b, 20, 230, 130, 210, '#9c6a5a', 2), fels(b, 186, 230, 120, 200, '#9c6a5a', 7)
    boden(b, 216, '#b98a66')
    f = '#5f8a5a'
    for p in ([(196, 250), (150, 222), (96, 226), (40, 214), (30, 180), (70, 164)], [(70, 164), (128, 152), (172, 166), (168, 128), (120, 112)]):
        schlauch(b, p, 30 if p[0][0] == 196 else 28, 27 if p[0][0] == 196 else 22, f, tief=8, schraff=3, w=1.5)
        P = kurve(p, False)
        for i in range(4, len(P) - 3, 6):
            x, y = P[i]
            b.form(eckig([(x - 6, y), (x, y - 5), (x + 6, y), (x, y + 5)]), '#d9b85a', tief=0, w=.8)
    b.form([(124, 126), (100, 132), (72, 126), (56, 112), (62, 96), (88, 88), (116, 92), (134, 106)], hell(f, .12), tief=6, schraff=3, w=1.5)
    b.form([(58, 112, 1), (78, 118), (104, 120, 1), (92, 142), (68, 138)], '#b8433a', tief=0)
    for x in (66, 92):
        b.form([(x - 3, 114, 1), (x + 4, 116, 1), (x, 132, 1)], '#fff8e6', tief=0, w=.9)
    b.form(kreis(94, 102, 6.5, 5), '#ffd84a', tief=0), b.linie([(94, 96), (94, 107)], 2, spitz=False)
    b.linie([(66, 128), (46, 136), (34, 130)], 1.8, '#c22f2f'), b.linie([(46, 136), (36, 142)], 1.5, '#c22f2f')
    for x, y, g, d in ((34, 256, 1.1, -10), (62, 250, .9, 12), (90, 258, 1.2, 0), (118, 252, .8, 22), (142, 260, 1, -14), (80, 244, .6, 0), (170, 262, .8, 9)):
        diamant(b, x, y, g, d)


def g21f(b):  # Krake und Riesenmuschel
    himmel(b, 'wasser', W, H)
    for x in (30, 80, 140):
        b.flaeche([(x, -4, 1), (x + 22, -4, 1), (x + 60, 200, 1), (x + 10, 200, 1)], '#c8ebe6', .22)
    fels(b, 14, 240, 90, 90, '#5f8a8a', 3), fels(b, 196, 240, 80, 120, '#5f8a8a', 5)
    boden(b, 226, '#b9b48a')
    krake(b, 104, 186, 1.32, '#b0506a', .1)
    b.form([(52, 246, 1), (56, 222), (80, 206), (108, 202), (136, 208), (158, 224), (160, 246, 1), (106, 236)], '#d99a9a', tief=5, w=1.4)
    for x in range(66, 156, 14):
        b.linie([(106, 238), (x, 212 + abs(x - 106) * .12)], .9)
    for i in range(9):
        perle(b, 68 + i * 9.6, 240 - 4 * math.sin(i * .4), 5.2)
    b.form([(50, 244, 1), (80, 246), (106, 248), (132, 246), (162, 244, 1), (150, 262), (106, 268), (62, 262)], '#e8b4a8', tief=5, schraff=3, w=1.4)
    koralle(b, 22, 264, 1.3), koralle(b, 184, 262, 1.4, '#d98a4a')
    fisch(b, 60, 52, .8, '#e3b04b'), fisch(b, 142, 40, .7, '#e3b04b', True)
    for i in range(9):
        b.form(kreis(162 + 5 * math.sin(i), 180 - i * 14, 2 + i % 3, n=8), '#d6f0ec', tief=0, w=.7)


def g21g(b):  # Skorpione, nach der Abbildung in der Anleitung S. 4
    b.flaeche(rechteck(0, 0, W, H), '#c99a70')
    b.form(eckig([(-6, -6), (50, -6), (58, 58), (-6, 120)]), '#b07c5c', tief=0, schraff=0)
    b.form(eckig([(50, -6), (212, -6), (212, 76), (58, 56)]), '#d9b083', tief=0)
    for p in ([(58, 24), (130, 34), (204, 40)], [(100, -4), (96, 60)], [(160, -4), (158, 70)], [(26, -4), (30, 86)]):
        b.linie(p, 1, spitz=False)
    b.form(eckig([(58, 57), (212, 77), (212, 280), (-6, 280), (-6, 121)]), '#cfa276', tief=0)
    for p in ([(58, 58), (-10, 210)], [(104, 64), (66, 280)], [(156, 70), (150, 280)], [(-6, 160), (212, 196)], [(26, 90), (204, 124)]):
        b.linie(p, 1.1, spitz=False)
    b.flaeche(kreis(112, 176, 84, 60), dunkel('#cfa276', .12), .7)
    skorpion(b, 44, 104, 1.15, 34), skorpion(b, 128, 118, 1.4, 28)
    for i in range(7):
        perle(b, 66 + (i % 4) * 14 + (i // 4) * 6, 184 + (i // 4) * 12, 6.6)
    diamant(b, 138, 190, 1.5, 24)
    skorpion(b, 74, 240, 1.5, -6)
    b.punkte(4, 120, 196, 146, 40, '#7a5236', .8)


def g21h(b):  # Krokodile im Sumpf
    dschungel(b, 150)
    b.verlauf([(0, '#5a9a96'), (1, '#2c5a60')], 0, 160, W, 112)
    b.linie([(0, 160), (100, 158), (204, 161)], 1.2)
    b.form([(66, 176, 1), (82, 162), (118, 158), (150, 164), (162, 176, 1), (114, 182)], '#8f8a52', tief=3)
    for i, (x, d) in enumerate(((92, -20), (112, -4), (132, 12))):
        stosszahn(b, x, 154, 1.35, d, i == 2)
    krokodil(b, 74, 214, 1.12, maul=20, farbe='#b5b45c')
    krokodil(b, 136, 254, 1.3, True, '#9aa84c', 14)
    for y in (196, 222, 236, 264):
        b.linie([(b.r.random() * 40, y), (90, y - 1), (150 + b.r.random() * 50, y + 1)], .9, '#b8d8b0')
    for x, y in ((24, 190), (184, 200), (40, 262)):
        b.form([(x - 11, y), (x, y - 4), (x + 11, y), (x, y + 4)], '#6fa85a', tief=1.2)
    farnrahmen(b)


# ---------------------------------------------------------------- gelb: bekannte Welt

def markt(b, y=196, seed=4, putz=None):
    himmel(b, 'wueste', W, 130, 1)
    stadt(b, 104, 150, 220, 74, seed, putz or PUTZ, DACH, 2)
    for x, w, f in ((26, 74, '#c9503e'), (180, 76, '#3f8a96')):
        b.flaeche(rechteck(x - w / 2 + 4, 126, w - 8, y - 118), '#4a3340')
        for q in (-1, 1):
            b.form(rechteck(x + q * (w / 2 - 5) - 2, 122, 4, y - 118), '#7d5230', tief=1)
        markise(b, x, 126, w, f)
    pflaster(b, y)


def innenraum(b, wand='#b98a6a', y=196, aussicht='tag', seed=3, x=104):
    mauer(b, wand, y)
    def aussen(b):
        himmel(b, aussicht, W, 150, 2)
        if aussicht == 'nacht':
            b.flaeche(kreis(x + 14, 62, 9), '#f6eed0')
        stadt(b, x, 146, 110, 50, seed, ['#8f7a98', '#a88a94'] if aussicht == 'nacht' else PUTZ)
    bogen(b, x, 148, 74, 104, aussen)
    pflaster(b, y, dunkel(wand, .1))


def y04(b):  # Eingeschlafen im Teehaus
    innenraum(b, '#c08a62', 190, 'abend')
    lampe(b, 34, 58, 60), lampe(b, 172, 66, 70)
    teppich(b, 104, 206, 196, 52)
    b.form([(20, 226), (24, 202), (48, 196), (62, 208), (62, 230), (40, 236)], '#4f7f96', tief=6, schraff=3)
    figur(b, 70, 240, 1.2, sitzt=True, blick='zu', kopf=18, neig=-12, gewand=False, hemd='#e6d2a0', turban='#5a7fb0', hose='#8a4a5a', bart='#4a3020')
    with b.bei(150, 238, 1.1):      # Wasserpfeife
        b.linie([(4, -30), (22, -22), (20, 0), (-14, 2), (-34, -20)], 2.4, '#a5402f')
        b.form([(-9, 0, 1), (-11, -10), (-4, -18), (-3, -40, 1), (3, -40, 1), (4, -18), (11, -10), (9, 0, 1)], '#4f9a96', tief=4)
        b.form([(-7, -40, 1), (7, -40, 1), (4, -47), (-4, -47)], '#d9a63a', tief=1.4)
        for i in range(3):
            b.linie([(i * 3 - 2, -50 - i * 9), (5 - i * 4, -56 - i * 9), (i * 2 - 2, -62 - i * 9)], 2.2, '#f3ead8')
    b.text(48, 156, 'z', 15, '#f8ecd9', rand=(INK, 2)), b.text(38, 142, 'z', 19, '#f8ecd9', rand=(INK, 2)), b.text(26, 126, 'z', 24, '#f8ecd9', rand=(INK, 2))


def y05(b):  # Günstiger Wind
    himmel(b, 'tag', W, 170, 0)
    with b.bei(64, 74, 1.25):
        b.form([(-34, 20), (-46, 4), (-38, -14), (-18, -26), (6, -28), (22, -16), (26, 0), (18, 16), (0, 26), (-18, 26)], '#f0f1e4', tief=7, schraff=3)
        b.form([(20, -6), (30, -4), (28, 6), (18, 8)], '#e8a98c', tief=1.4)
        b.linie([(-4, -9), (3, -13), (11, -9)], 2), b.linie([(-9, -19), (0, -23), (11, -20)], 2.4)
        b.form([(12, -14), (20, -13), (22, -5), (14, -3)], '#f0f1e4', tief=1.5)
        b.linie([(-30, -8), (-36, 0), (-30, 8)], 1.4)
        b.form(kreis(4, 6, 8, 6), '#eab8a0', tief=0, ink=None)
    for y, l in ((66, 110), (80, 128), (92, 104)):
        b.linie([(84, y), (84 + l * .4, y - 6), (84 + l * .75, y + 3), (84 + l, y - 5)], 1.8, '#ffffff')
        b.linie([(84, y + 2), (84 + l * .4, y - 4), (84 + l * .75, y + 5), (84 + l, y - 3)], .7, '#5f8a96')
    meer(b, 164, W, 110)
    fels(b, 182, 168, 60, 24, '#c9b072')
    feluke(b, 98, 226, 1.65, 'gelb', .25, bau=2, dreh=-4)
    for y in (246, 258):
        b.linie([(10, y), (60, y - 3), (120, y + 1), (196, y - 2)], 1.2, hell(MEER, .6))


def y06(b):  # Perlen gegen Diamanten
    innenraum(b, '#a8786a', 190, 'tag', 6)
    lampe(b, 28, 74, 80)
    figur(b, 158, 232, 1.18, True, 3, '#6a4a9a', '#cfa83a', '#5a3a7a', '#4a5a8a', gewand=True, bart='#e8e2d4', arme=((66, 92), (30, 70)), halten=lambda b: diamant(b, 0, -9, 1))
    figur(b, 46, 234, 1.16, False, 1, '#c2453a', '#e9dcc0', '#3f7f6a', arme=((62, 86), (30, 60)), halten=lambda b: beutel(b, 2, -12, .8))
    tisch(b, 102, 212, 92, 40, tuch='#3f6f96')
    for i in range(8):
        perle(b, 68 + (i % 4) * 9, 203 - (i // 4) * 6, 4.4)
    for x, d in ((122, 0), (136, 14), (129, -8)):
        diamant(b, x, 202, .8, d)


def y07(b):  # Diamanten gegen Perlen
    himmel(b, 'tag', W, 140, 2)
    meer(b, 128, W, 60)
    feluke(b, 48, 146, .7, 'gruen'), feluke(b, 160, 140, .45, 'rot')
    pflaster(b, 172, '#b98a60')
    markise(b, 104, 62, 200, '#d9a63a', 24)
    for x in (12, 192):
        b.form(rechteck(x - 3, 64, 6, 180), '#7d5230', tief=2)
    figur(b, 50, 240, 1.18, False, 2, '#3f8a96', '#d98a5a', None, gewand=True, bart=None, tuch=True, arme=((64, 90), (24, 60)), halten=lambda b: [perle(b, x, -6 - y, 4.2) for x, y in ((-4, 0), (4, 0), (0, 6))])
    figur(b, 156, 238, 1.16, True, 0, '#e6dcc4', '#7f9ac0', '#8a3f4a', arme=((62, 88), (-14, 10)), halten=lambda b: diamant(b, 1, -8, .9), feder=True)
    tisch(b, 104, 222, 84, 36, tuch='#a83a4a')
    b.form([(70, 214, 1), (138, 214, 1), (128, 222), (80, 222)], '#d9a63a', tief=2)
    for i in range(13):
        perle(b, 76 + (i % 7) * 9.4 + (i // 7) * 4, 211 - (i // 7) * 7, 4.6)


def y15a(b):  # Elfenbein fällt vom Kamel
    himmel(b, 'wueste', W, 150, 1)
    sonne(b, 60, 54, 13)
    for x, h, w in ((40, 40, 150), (160, 54, 170)):
        b.form([(x - w / 2, 172, 1), (x - w * .2, 172 - h * .7), (x, 172 - h, 1), (x + w * .24, 172 - h * .5), (x + w / 2, 172, 1)], '#e6bd76', tief=8)
    boden(b, 168, '#e0b468')
    kamel(b, 92, 232, 1.35)
    for x, y, d in ((48, 190, 40), (28, 224, -10), (58, 250, 14), (74, 212, 80)):
        stosszahn(b, x, y, 1.15, d)
    with b.bei(66, 168, 1, 20):
        b.form(rechteck(-16, -12, 30, 24), '#b98a55', tief=4, schraff=2.6)
        b.linie([(-14, 12), (-4, 6), (6, 13)], 1.4)
    figur(b, 176, 252, 1, True, 1, '#e6dcc4', '#5f8aa0', gewand=True, blick='schreck', arme=((130, 170), (110, 170)))


def y15b(b):  # Affe stiehlt Perlen und Diamanten
    himmel(b, 'tag', W, 150, 2)
    stadt(b, 60, 150, 130, 66, 9)
    palme(b, 178, 160, 100, -18, 1.1)
    b.form(rechteck(-6, 146, 220, 130), '#d8b080', tief=0, licht=3)
    for i in range(16):
        x, y = b.r.random() * 190, 160 + b.r.random() * 100
        b.form(rechteck(x, y, 16, 8), hell('#d8b080', b.r.random() * .3), tief=0, licht=0, ink='#96704a', w=.8)
    b.form(rechteck(-6, 138, 220, 10), '#ecd0a0', tief=2.4)
    affe(b, 96, 140, 1.7)
    diamant(b, 124, 124, 1.1, 10)
    b.linie([(90, 96), (104, 112), (118, 96)], 1)
    for i in range(7):
        perle(b, 88 + i * 5, 98 + 11 * math.sin(i * .52), 3.2)
    for x, y in ((66, 166), (78, 192), (58, 214), (104, 176)):
        perle(b, x, y, 4)
    figur(b, 156, 290, 1.24, True, 3, '#3f8a5a', '#efe0c0', '#a5563a', blick='schreck', arme=((150, 172), (140, 176)))
    diamant(b, 80, 238, .9, 40)


def y15c(b):  # Der Träger stolpert
    markt(b, 190, 14)
    figur(b, 84, 248, 1.15, False, 2, '#c2453a', '#e6d2a0', None, '#5f8a6a', blick='schreck', arme=((112, 150), (100, 140)), beine=(-34, 38), knie=(-20, 0), neig=26)
    krug(b, 162, 142, 1.3, 38), krug(b, 176, 188, 1.15, 80)
    stosszahn(b, 142, 172, 1.2, 50), stosszahn(b, 156, 232, 1.3, 8)
    with b.bei(120, 252):       # Scherben
        for x, y, d in ((0, 0, 0), (18, 5, 40), (32, -4, 100), (-14, 7, 200)):
            with b.bei(x, y, 1, d):
                b.form(eckig([(-7, 4), (0, -7), (8, 2)]), '#9a979c', tief=2)
    b.form(kreis(58, 256, 9, 5), '#8f7a62', tief=2)


def y15d(b):  # Perlen rollen die Treppe hinab
    himmel(b, 'tag', W, 110, 1)
    stadt(b, 104, 118, 220, 66, 31)
    for i in range(7):
        y = 112 + i * 23
        x0 = 96 - i * 17
        b.form(eckig([(x0, y), (212, y), (212, y + 24), (x0, y + 24)]), hell('#c9a072', .1), tief=0, licht=0)
        b.form(eckig([(x0 - 4, y - 1), (212, y - 1), (212, y + 7), (x0 - 4, y + 7)]), '#ecd6aa', tief=2)
    b.form(eckig([(-6, 96), (40, 96), (40, 280), (-6, 280)]), '#d9a283', tief=8, schraff=3.4)
    figur(b, 160, 160, 1.04, True, 3, '#7a4a8a', '#5f9a96', None, gewand=True, bart=None, tuch=True, blick='schreck', arme=((60, 110), (100, 150)))
    with b.bei(128, 128, 1, 130):
        beutel(b, 0, 0, 1)
    for x, y, r in ((122, 144, 4), (112, 158, 4.4), (128, 168, 4.6), (98, 176, 5), (112, 194, 5.4), (84, 200, 5.6), (100, 218, 6), (66, 222, 6), (84, 242, 6.8), (56, 254, 7), (118, 250, 7), (146, 224, 5.4)):
        perle(b, x, y, r)


def y15e(b):  # Die Katze wirft den Krug vom Sims
    innenraum(b, '#9aa088', 200, 'tag', 12, 130)
    b.form(rechteck(-6, 146, 116, 10), HOLZ, tief=3)
    b.form(eckig([(12, 156), (22, 156), (12, 172)]), HOLZ, tief=1.4), b.form(eckig([(80, 156), (90, 156), (80, 172)]), HOLZ, tief=1.4)
    krug(b, 18, 126, 1.15), krug(b, 44, 127, 1.1)
    panther(b, 78, 146, .62, farbe='#c98a4a')
    krug(b, 134, 186, 1.3, 62)
    b.form([(94, 246), (110, 236), (140, 238), (168, 234), (182, 246), (160, 256), (120, 258)], '#7d6a5a', tief=2, licht=2)
    for x, y, d in ((112, 240, 10), (134, 246, 70), (156, 240, 140), (172, 252, 220), (98, 254, 300)):
        with b.bei(x, y, 1.2, d):
            b.form(eckig([(-8, 5), (-2, -8), (8, 1), (3, 6)]), '#9a979c', tief=2.4)
    for q in (0, 1, 2):
        b.linie([(118 + q * 12, 150 - q * 4), (122 + q * 12, 162 - q * 4)], 1.1)


def y15f(b):  # Der Rabe holt die Diamanten
    himmel(b, 'abend', W, 200, 2)
    stadt(b, 104, 210, 230, 92, 41, tuerme=3)
    b.form(rechteck(-6, 206, 220, 70), '#c79072', tief=0, licht=3)
    pflaster(b, 214, '#c79072')
    roch(b, 104, 92, 1.12, t=.2, farbe='#2f3448', kopf='#3c4258', schnabel='#6a6470')
    diamant(b, 129, 78, 1.1, 10)
    diamant(b, 94, 138, 1.2, 14), diamant(b, 112, 144, 1.1, -14)
    figur(b, 60, 268, 1.02, False, 1, '#3f7a96', '#e9d6a8', '#8a3f3a', blick='schreck', arme=((140, 172), (150, 176)))
    b.form([(130, 256, 1), (134, 242), (166, 242), (170, 256, 1), (150, 262)], '#a83a4a', tief=3)


def y16a(b):  # Diebe rudern mit der Beute davon
    himmel(b, 'nacht', W, 160)
    b.schein(142, 60, 50, '#f4ecc8', .5), b.flaeche(kreis(142, 60, 15), '#f6eed0')
    stadt(b, 60, 150, 150, 58, 17, ['#6f6488', '#857490'], ['#4a4478', '#3f5a80'])
    meer(b, 146, W, 128, '#2a5068')
    pirat(b, 66, 226, 1, arme=((70, 96), (50, 90)), hemd='#4a4458')
    pirat(b, 150, 224, .96, True, arme=((60, 100), (40, 84)), hemd='#3f5560', haut=2)
    krug(b, 98, 192, 1.35), krug(b, 122, 194, 1.2)
    stosszahn(b, 112, 176, 1.25, -30)
    b.form([(12, 196, 1), (50, 204), (110, 206), (160, 202), (194, 190, 1), (182, 222), (156, 236, 1), (48, 238, 1), (22, 222)], '#6b4636', tief=8, schraff=3, w=1.5)
    b.linie([(16, 208), (60, 215), (120, 216), (188, 204)], 1)
    schlauch(b, [(86, 178), (60, 220), (40, 254)], 3.6, 3, '#a5774a', tief=1)
    b.form([(44, 244, 1), (34, 250), (28, 264, 1), (40, 262)], '#a5774a', tief=1.5)
    for y in (248, 260):
        b.linie([(60, y), (110, y - 2), (180, y + 1)], 1.1, '#8fb4c4')


def y16b(b):  # Griff durchs Fenster
    mauer(b, '#6f6078', H, 24)
    def nacht(b):
        himmel(b, 'nacht', W, 160)
        b.flaeche(kreis(132, 64, 11), '#f6eed0')
        stadt(b, 104, 170, 120, 40, 8, ['#5a5078', '#6f6488'], ['#3a3868'])
    bogen(b, 104, 166, 104, 128, nacht, '#a58a8a')
    with b.maske(rechteck(0, 0, W, 168)):
        pirat(b, 72, 226, 1.3, hemd='#3a3448', arme=((60, 60), (0, 0)))
    b.form(rechteck(36, 164, 136, 12), '#b99a8a', tief=3)
    schlauch(b, [(92, 132), (128, 158), (136, 186)], 17, 11, '#3a3448', tief=4, licht=2)
    b.form([(128, 184), (142, 182), (146, 192), (142, 202, 1), (138, 194), (136, 206, 1), (131, 196), (127, 202, 1)], HAUT[1], tief=2)
    b.schein(136, 220, 34, '#e4f4f6', .8)
    tisch(b, 118, 250, 130, 30, tuch='#7a3040')
    b.form([(100, 242), (106, 230), (136, 226), (166, 230), (172, 242), (136, 248)], '#c9a03a', tief=4, schraff=2.6)
    diamant(b, 136, 222, 1.7), diamant(b, 116, 230, .9, -14), diamant(b, 157, 231, .9, 12)


def y16c(b):  # Beutelschneider im Basar
    markt(b, 196, 21)
    figur(b, 80, 244, 1.28, False, 0, '#3f8a5a', '#e0b040', '#4a6a9a', gewand=True, arme=((50, 96), (10, 20)), halten=lambda b: krug(b, 4, -14, .8))
    beutel(b, 60, 190, 1)
    pirat(b, 24, 250, 1.12, hemd='#5a4a68', arme=((74, 92), (52, 80)), halten=lambda b: b.form(eckig([(0, -2), (12, -5), (0, 2)]), '#dfe6e8', tief=0))
    for x, y in ((66, 218), (60, 236), (72, 250)):
        muenze(b, x, y, 4)
    figur(b, 168, 238, 1.05, True, 2, '#d8d0bc', '#8a4a5a', gewand=True, bart=None, tuch=True, arme=((30, 60), (20, 50)))


def y16d(b):  # Der Zahn geht über die Mauer
    himmel(b, 'nacht', W, 150)
    b.schein(62, 66, 54, '#f4ecc8', .5), b.flaeche(kreis(62, 66, 18), '#f6eed0')
    stadt(b, 150, 120, 120, 50, 6, ['#6f6488', '#857490'], ['#4a4478'])
    b.form(rechteck(-6, 116, 220, 170), '#a08a90', tief=0, licht=3)
    for j in range(8):
        for i in range(7):
            if b.r.random() < .55:
                b.form(rechteck(i * 32 - 10 + (j % 2) * 14, 128 + j * 18, 28, 14), hell('#a08a90', b.r.random() * .22), tief=0, licht=0, ink='#6a5868', w=.9)
    for x in range(-4, 210, 26):
        b.form(rechteck(x, 104, 16, 14), '#b8a2a4', tief=3)
    pirat(b, 104, 118, .98, hemd='#3f4458', arme=((52, 20), (40, 24)), kopf=14)
    b.linie([(124, 84), (128, 140), (126, 196)], 2.6, INK, spitz=False), b.linie([(124, 84), (128, 140), (126, 196)], 1.2, '#d9b87a', spitz=False)
    stosszahn(b, 126, 206, 2.2, 26)
    b.linie([(114, 200), (124, 208), (138, 200)], 2.4, '#d9b87a', spitz=False)
    stosszahn(b, 44, 254, 1.5, 0), stosszahn(b, 78, 256, 1.4, 6, True)
    gras(b, 184, 266, 1.4, '#4a6a5a')


def y16e(b):  # Überfall in der Gasse
    himmel(b, 'nacht', W, 120)
    for x, s in ((22, 1), (182, -1)):
        haus(b, x, 240, 76, 224, '#8f7488' if s > 0 else '#7a6a8a', 'zinnen', False)
        for wy in (62, 118):
            fenster(b, x + s * 14, wy, 13, 26, '#f0c060' if (wy < 80) == (s > 0) else '#3a2a40')
    pflaster(b, 206, '#7f6a78')
    lampe(b, 104, 58, 70)
    b.linie([(56, -4), (104, -10), (150, -4)], 1)
    figur(b, 154, 246, 1.18, True, 0, '#e0c050', '#c9dcd6', '#a5563a', blick='schreck', arme=((96, 140), (110, 160)))
    pirat(b, 56, 250, 1.24, hemd='#4a3a50', arme=((86, 94), (-20, 30)), halten=lambda b: b.form([(2, -3, 1), (20, -4), (28, -1, 1), (2, 3, 1)], '#dfe6e8', tief=1.4))
    for i in range(9):
        a = i * .7
        perle(b, 112 + 11 * math.sin(a) + (i % 3) * 3, 188 + i * 8, 4.4)


def y16f(b):  # In den Krügen lauern die Räuber
    innenraum(b, '#8a6a70', 172, 'nacht', 19)
    for x, y, g, auge in ((40, 200, 2.1, 0), (160, 200, 2.1, 1), (100, 196, 1.9, 1), (62, 238, 2.5, 1), (146, 240, 2.5, 0)):
        if auge:
            with b.bei(x, y - 15 * g, g):
                b.form([(-7, 2, 1), (-7, -6), (0, -11), (7, -6), (7, 2, 1)], HAUT[1], tief=2)
                b.form([(-8, -4, 1), (-7, -11), (0, -14), (7, -11), (8, -4, 1), (0, -6)], '#8a2f2f', tief=1.6)
                for q in (-3, 3):
                    b.flaeche(kreis(q, -2.6, 1.8, 1.4, 8), '#fff8ea'), b.flaeche(kreis(q + .6, -2.6, .9, n=6), INK)
            krug(b, x, y, g)
        else:
            krug(b, x, y, g)
    b.linie([(116, 232), (122, 224), (130, 222)], 1)


def y17(b):  # Fährmann zur Höhle der Piraten
    himmel(b, 'abend', W, 140, 2)
    meer(b, 134, W, 140, '#4a7084')
    schaedel_fels(b, 148, 142, .66)
    b.flaeche(rechteck(0, 120, W, 34), '#e8c8a8', .22)
    figur(b, 76, 232, 1.25, False, 2, '#6a5a78', '#7f7088', gewand=True, bart='#e4dccb', arme=((74, 100), (110, 150)), halten=lambda b: lampe(b, 2, 4, 4), blick='ruhig', halten_hinten=lambda b: schlauch(b, [(4, -50), (0, 10), (-14, 100)], 4, 3.4, '#8a5a3a', tief=1))
    b.form([(-6, 208, 1), (30, 222), (100, 226), (150, 220), (190, 200, 1), (182, 232), (150, 254, 1), (10, 258, 1), (-6, 250, 1)], '#7d5138', tief=9, schraff=3, w=1.5)
    b.linie([(0, 224), (50, 235), (110, 236), (180, 218)], 1.1)
    beutel(b, 136, 212, 1.05)
    for y in (250, 262):
        b.linie([(30, y + 6), (120, y + 4), (196, y)], 1.1, '#a8c4cc')


def y18(b):  # Führer zur Höhle der Diebe
    himmel(b, 'abend', W, 160, 1)
    meer(b, 146, W, 40, '#5a8a96')
    hand_fels(b, 142, 152, .72, '#8d7466')
    boden(b, 170, '#c99a62')
    b.form([(110, 176), (130, 172), (120, 200), (150, 230), (130, 280, 1), (70, 280, 1), (96, 226), (92, 196)], '#e6c48a', tief=0, licht=0, ink=dunkel(SAND, .4))
    figur(b, 60, 246, 1.35, False, 1, '#4a5a4a', '#6a7a5a', gewand=True, bart='#2b1c1c', tuch=True, arme=((104, 104), (30, 84)), halten_hinten=lambda b: muenzhaufen(b, 2, -4, 12, 5), blick='boese')
    beutel(b, 168, 246, 1.2), muenzhaufen(b, 148, 258, 30, 9)


def spieler(b, a, c):
    teppich(b, 104, 208, 200, 56, '#8a3040')
    figur(b, 42, 246, 1.2, False, 1, a[0], a[1], a[2], a[3], sitzt=True, arme=((74, 110), (20, 60)))
    figur(b, 164, 246, 1.2, True, 0, c[0], c[1], c[2], c[3], sitzt=True, arme=((60, 90), (20, 50)), blick='boese', bart='#6a4a2a')
    for x, y, d, n in ((92, 196, 18, 4), (112, 180, -24, 6)):
        with b.bei(x, y, .95, d):
            b.form(rechteck(-8, -8, 16, 16), '#f8f0dc', tief=2.4)
            from zeichen import AUGEN
            for px, py in AUGEN[n]:
                b.flaeche(kreis(px * 4.4, py * 4.4, 1.5, n=8), INK)
    for x, y in ((82, 178), (124, 164)):
        b.linie([(x - 5, y - 4), (x, y + 2)], 1), b.linie([(x + 3, y - 7), (x + 6, y - 1)], 1)


def y19a(b):  # Würfelspiel um Perlen und Diamanten
    innenraum(b, '#7f8a96', 192, 'nacht', 27)
    lampe(b, 28, 60, 70), lampe(b, 180, 60, 70)
    spieler(b, ('#c2453a', '#e9dcc0', '#3f7a6a', '#5f7fa8'), ('#d9a63a', '#7a9ac0', '#5a3a6a', '#7a4a3a'))
    for i in range(6):
        perle(b, 74 + (i % 3) * 10, 238 - (i // 3) * 7, 4.6)
    for x, d in ((118, 0), (134, 14)):
        diamant(b, x, 236, 1, d)


def y19b(b):  # Würfelspiel um Ambra und Elfenbein
    himmel(b, 'wueste', W, 150, 1)
    stadt(b, 104, 160, 220, 76, 33)
    pflaster(b, 176, '#c9a06a')
    markise(b, 104, 50, 210, '#3f8a5a', 26)
    spieler(b, ('#3f7fa8', '#d98a5a', None, '#5a6a4a'), ('#8a4a8a', '#e6dcc0', '#a5402f', '#4a5a7a'))
    krug(b, 88, 232, 1.05), stosszahn(b, 124, 240, 1.1)


def regal(b, x, y, w, dinge):
    b.form(rechteck(x - w / 2, y, w, 5), HOLZ, tief=1.6)
    n = len(dinge)
    for i, (d, g) in enumerate(dinge):
        xx = x - w / 2 + w * (i + .5) / n
        ware(b, d, xx, y - {'P': 7, 'D': 9, 'E': 11, 'A': 16, 'M': 14}[d] * g, g)


def haendler(b, wand, tuch, person, dinge, auslage, seed=1):
    mauer(b, wand, 200)
    markise(b, 104, 56, 212, tuch, 26)
    regal(b, 38, 116, 62, dinge[0]), regal(b, 168, 116, 60, dinge[1])
    b.flaeche(rechteck(0, 200, W, 80), dunkel(wand, .3))
    person(b)
    tisch(b, 104, 220, 206, 60, tuch=tuch)
    auslage(b)


def y20a(b):  # Händler für alles
    def p(b):
        figur(b, 104, 254, 1.42, False, 3, '#e6dcc4', '#c9503e', '#3f6f96', gewand=True, bart='#e8e2d4', arme=((70, 118), (-50, -20)), feder=True)
    def a(b):
        waage(b, 160, 214, 1.15)
        for i in range(5):
            perle(b, 18 + i * 9, 209, 4.6)
        diamant(b, 72, 206, 1.1), diamant(b, 90, 207, .9, 12)
        stosszahn(b, 122, 208, 1)
        krug(b, 194, 198, 1.1)
    haendler(b, '#b98a6a', '#c9503e', p, ((('A', .9), ('A', .8)), (('E', .8), ('A', .9))), a)


def y20b(b):  # Perlenhändlerin
    def p(b):
        figur(b, 84, 254, 1.42, False, 0, '#5a7fb0', '#e6d8b8', None, gewand=True, bart=None, tuch=True, arme=((66, 108), (20, 70)), halten=lambda b: [perle(b, 6 + 8 * math.sin(i * .9), 2 + i * 5, 3.4) for i in range(8)])
    def a(b):
        waage(b, 166, 214, 1.15)
        for i in range(17):
            perle(b, 22 + (i % 9) * 11 + (i // 9) * 5, 210 - (i // 9) * 8, 5)
    haendler(b, '#7f9aa0', '#3f7fa8', p, ((('P', 1), ('P', 1.2), ('P', 1)), (('P', 1.1), ('P', .9), ('P', 1.2))), a)


def y20c(b):  # Hofjuwelier des Sultans
    mauer(b, '#7a5a7a', 200, 6)
    for x in (22, 182):
        b.form(rechteck(x - 11, 40, 22, 170), '#e6d2b0', tief=6, schraff=3)
        b.form(rechteck(x - 16, 30, 32, 12), '#d9a63a', tief=3)
    b.form([(44, 214, 1), (44, 90), (70, 52), (104, 34, 1), (138, 52), (164, 90), (164, 214, 1)], '#a83a4a', tief=9, schraff=3.4, w=1.5)
    b.form(kreis(104, 46, 9), '#d9a63a', tief=2.5)
    pflaster(b, 206, '#a88a9a')
    figur(b, 104, 230, 1.55, False, 1, '#f0e6d0', '#d9a63a', '#5a3a7a', '#5a3a7a', sitzt=True, feder=True, arme=((66, 118), (-26, 40)), halten=lambda b: diamant(b, 0, -13, 1.6))
    b.schein(150, 128, 30, '#ffffff', .4)
    waage(b, 168, 254, 1.05)
    for x, y, d in ((34, 246, -10), (54, 254, 12), (74, 250, 0), (44, 262, 30)):
        diamant(b, x, y, 1.2, d)


def y20d(b):  # Elfenbeinschnitzer
    def p(b):
        figur(b, 96, 254, 1.42, False, 2, '#c9a03a', '#8a9a6a', None, gewand=True, bart='#c8c0b0', arme=((60, 108), (30, 84)), halten=lambda b: b.form(eckig([(-2, -10), (2, -10), (1, 8), (-1, 8)]), '#c9d2d6', tief=0))
    def a(b):
        waage(b, 170, 214, 1.1)
        stosszahn(b, 60, 206, 1.9), stosszahn(b, 112, 210, 1.4, 8), stosszahn(b, 24, 210, 1.2, 0, True)
        b.punkte(70, 211, 60, 6, 16, '#f6efd9', 1.4)
    haendler(b, '#a8825a', '#5a8a5a', p, ((('E', .85), ('E', .85)), (('E', .8), ('E', .9))), a)


def y20e(b):  # Parfümeur mit Ambra
    def p(b):
        figur(b, 104, 254, 1.42, True, 3, '#8a4a7a', '#d8c8a0', '#4a7a6a', gewand=True, bart='#4a2a1c', arme=((64, 112), (10, 60)), halten=lambda b: krug(b, 2, -13, .85))
    def a(b):
        waage(b, 32, 214, 1.1)
        krug(b, 134, 194, 1.45), krug(b, 164, 196, 1.35), krug(b, 190, 199, 1.15)
        for x, f in ((78, '#d98a5a'), (92, '#6a9ac0'), (106, '#c95a7a')):
            b.form([(x - 4, 214, 1), (x - 5, 206), (x - 1.5, 201), (x - 1.5, 196, 1), (x + 1.5, 196, 1), (x + 1.5, 201), (x + 5, 206), (x + 4, 214, 1)], f, tief=1.6)
    haendler(b, '#9a7a8a', '#7a4a8a', p, ((('A', .95), ('A', .85), ('A', .9)), (('A', .9), ('A', .95))), a)


# ---------------------------------------------------------------- Typen: Nummer der Anleitung -> Motiv, Symbolfeld, Fragezeichen

GRUEN = {
    '01a': ('Tal der Diamanten', g01a, ('gewinn', 1, 'D'), False),
    '01b': ('Elefantenfriedhof', g01b, ('gewinn', 2, 'E'), False),
    '01c': ('Strandgut', g01c, ('gewinn', 1, 'A'), False),
    '01d': ('Der Rochen vor der Höhle', g01d, ('gewinn', 5, 'P'), False),
    '01e': ('Das Wrack', g01e, ('gewinn', '30.000', 'M'), False),
    '02': ('Der Sturm', g02, ('karten-weg',), False),
    '03': ('Der Falke jagt die Tauben', g03, ('tauben-weg',), False),
    '04': ('Schlaf unter der Palme', g04, ('aussetzen',), False),
    '05': ('Der hilfsbereite Wal', g05, ('nochmal',), False),
    '08': ('Segel voraus', g08, ('schiff', 'vor'), False),
    '09': ('Der Strudel', g09, ('schiff', 'zurueck'), False),
    '10': ('Fahrt zur Höhle der Diebe', g10, ('schiff', 'diebe'), False),
    '11': ('Fahrt zur Höhle der Piraten', g11, ('schiff', 'piraten'), False),
    '12': ('Nhill auf den Klippen', g12, ('stadt', 'NHILL', '20.000'), False),
    '13': ('Souan bei Nacht', g13, ('stadt', 'SOUAN', '30.000'), False),
    '14a': ('Piraten an Bord', g14a, ('raub', 'PD'), False),
    '14b': ('Das Piratenschiff holt auf', g14b, ('raub', 'AE'), False),
    '21a': ('Der wütende Elefant', g21a, ('gefahr', [(18, 'E')], 5, 5), True),
    '21b': ('Der Panther', g21b, ('gefahr', [(9, 'A')], 5, 5), True),
    '21c': ('Die Kobra', g21c, ('gefahr', [(6, 'A')], 4, 4), True),
    '21d': ('Das Nest des Vogels Roch', g21d, ('gefahr', [(5, 'D')], 4, 4), True),
    '21e': ('Die Riesenschlange', g21e, ('gefahr', [(7, 'D')], 5, 5), True),
    '21f': ('Der Krake', g21f, ('gefahr', [(12, 'P')], 3, 2), True),
    '21g': ('Die Skorpione', g21g, ('gefahr', [(7, 'P'), (1, 'D')], 3, 3), True),
    '21h': ('Die Krokodile', g21h, ('gefahr', [(12, 'E')], 4, 4), True),
}
GELB = {
    '04': ('Eingeschlafen im Teehaus', y04, ('aussetzen',), False),
    '05': ('Günstiger Wind', y05, ('nochmal',), False),
    '06': ('Perlen gegen Diamanten', y06, ('tausch', 'P', 'D'), False),
    '07': ('Diamanten gegen Perlen', y07, ('tausch', 'D', 'P'), False),
    '15a': ('Verlorene Kamelladung', y15a, ('verlust', 'E'), False),
    '15b': ('Der diebische Affe', y15b, ('verlust', 'PD'), False),
    '15c': ('Der Träger stolpert', y15c, ('verlust', 'AE'), False),
    '15d': ('Perlen auf der Treppe', y15d, ('verlust', 'P'), False),
    '15e': ('Die Katze und der Krug', y15e, ('verlust', 'A'), False),
    '15f': ('Der Rabe holt die Diamanten', y15f, ('verlust', 'D'), False),
    '16a': ('Diebe im Ruderboot', y16a, ('diebstahl', 'AE'), False),
    '16b': ('Griff durchs Fenster', y16b, ('diebstahl', 'D'), False),
    '16c': ('Der Beutelschneider', y16c, ('diebstahl', 'M'), False),
    '16d': ('Über die Mauer', y16d, ('diebstahl', 'E'), False),
    '16e': ('Überfall in der Gasse', y16e, ('diebstahl', 'P'), False),
    '16f': ('Räuber in den Krügen', y16f, ('diebstahl', 'A'), False),
    '17': ('Der Fährmann', y17, ('ueberfahrt', '40.000', 'piraten'), True),
    '18': ('Der Führer', y18, ('ueberfahrt', '50.000', 'diebe'), True),
    '19a': ('Würfelspiel um Perlen und Diamanten', y19a, ('gluecksspiel', 'PD'), True),
    '19b': ('Würfelspiel um Ambra und Elfenbein', y19b, ('gluecksspiel', 'AE'), True),
    '20a': ('Der Händler', y20a, ('markt',), True),
    '20b': ('Die Perlenhändlerin', y20b, ('verkauf', 'P', '8.000'), True),
    '20c': ('Der Hofjuwelier', y20c, ('verkauf', 'D', '40.000'), True),
    '20d': ('Der Elfenbeinschnitzer', y20d, ('verkauf', 'E', '16.000'), True),
    '20e': ('Der Parfümeur', y20e, ('verkauf', 'A', '32.000'), True),
}
