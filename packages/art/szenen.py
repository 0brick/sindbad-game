"""Bühnenbilder 480 x 270. Kampfszenen sind leer, die Figuren aus figuren/ kommen darüber."""
from pinsel import *
from requisiten import *
import motive as m
from motive import (pflaster, mauer, bogen, markise, teppich, lampe, blitz, welle, tisch, waage, knochen, schaedel, regal, piratenschiff, ranke, pirat)

W, H = 480, 270
m.W, m.H = W, H


def _kai(b, y, farbe='#c9a06a'):
    pflaster(b, y, farbe)
    b.form(rechteck(-4, y - 5, W + 8, 7), hell(farbe, .25), tief=2)
    for x in range(30, W, 86):
        b.form([(x - 5, y + 2, 1), (x - 5, y - 10), (x, y - 13), (x + 5, y - 10), (x + 5, y + 2, 1)], '#6a5a50', tief=2)


def _kruege(b, pos, farbe='#6b5248'):
    """Dunkle Krüge im Vordergrund, wie auf dem Schachteldeckel."""
    for x, y, g in pos:
        krug(b, x, y, g, 0, farbe)


def titel(b):
    himmel(b, 'abend', W, 170, 5)
    sonne(b, 330, 132, 24)
    stadt(b, 90, 166, 190, 64, 5, ['#b8807a', '#c99080', '#a87080'], ['#7a5a88', '#a85a68', '#d9a050'], 3)
    fels(b, 440, 168, 110, 44, '#8a6478')
    meer(b, 164, W, 110, '#4a8f98')
    for k in range(7):
        b.linie([(316 - k * 6, 172 + k * 11), (330, 171 + k * 11), (344 + k * 6, 172 + k * 11)], 2.6, '#ffdf98')
    feluke(b, 408, 180, .55, 'blau', .4)
    feluke(b, 226, 232, 2.1, 'rot', .2, bau=1.5)
    for x, y in ((130, 50), (152, 62), (360, 74), (384, 60)):
        m.moewe(b, x, y, 1.3, .3)


def basra(b):  # Kai mit Händlern, nach dem Schachteldeckel
    himmel(b, 'tag', W, 120, 4)
    stadt(b, 350, 116, 260, 68, 5, tuerme=4)
    kuppel(b, 356, 82, 20, '#e0ac3a')
    fels(b, 50, 114, 60, 20, '#b8705a')
    meer(b, 108, W, 80)
    feluke(b, 150, 158, 1.75, 'weiss', .1)
    feluke(b, 420, 140, .8, 'gruen', .5, spiegel=True)
    _kai(b, 176, '#ddb878')
    for x, y in ((196, 176), (228, 176), (212, 154)):
        kiste(b, x, y, 32, 22)
    teppich(b, 250, 212, 250, 44, '#3f7f98')
    figur(b, 186, 244, 1.12, False, 0, '#c9382f', '#efe6d2', '#d98a4a', '#e6dcc8', sitzt=True, arme=((50, 70), (10, 50)))
    figur(b, 312, 246, 1.18, True, 0, '#4a9a3f', '#d9c04a', '#5a9a4a', '#4a5f98', sitzt=True, arme=((58, 80), (10, 40)))
    beutel(b, 226, 240, .9), stosszahn(b, 254, 240, 1)
    for i in range(6):
        perle(b, 240 + i * 7, 250 - (i % 2) * 5, 3.6)
    figur(b, 428, 232, .95, True, 2, '#a5402f', '#d9a0a0', '#a5402f', gewand=True)
    _kruege(b, ((28, 226, 2.7), (70, 246, 2), (456, 244, 2.3)))


def nhill(b):
    himmel(b, 'tag', W, 200, 4)
    b.form([(120, 280, 1), (136, 190), (126, 150), (150, 122), (260, 116), (400, 118), (490, 108, 1), (490, 280, 1)], '#c08f6c', tief=10, schraff=3.8, w=1.6)
    stadt(b, 320, 122, 300, 90, 12, dach=['#3f8fa8', '#5a9ac0', '#d9a63a'], tuerme=3)
    for x in (180, 250, 340, 420):
        b.linie([(x, 134), (x - 6, 160), (x + 4, 184)], 1.2)
    meer(b, 186, W, 90)
    feluke(b, 66, 206, 1.05, 'gelb', .3)
    _kai(b, 216, '#c99a6c')
    elefant(b, 352, 254, .72, True, wut=False)
    for x, d, s in ((150, 0, 0), (180, 8, 1), (212, 0, 0), (166, -20, 0)):
        stosszahn(b, x, 246 if d != -20 else 230, 1.35, d, bool(s))
    figur(b, 250, 256, .95, False, 2, '#efe6d2', '#c9503e', gewand=True, arme=((60, 100), (10, 20)))


def ayr(b):
    himmel(b, 'wueste', W, 170, 3)
    sonne(b, 90, 50, 16)
    for x, h, w in ((90, 44, 260), (390, 56, 320)):
        b.form([(x - w / 2, 170, 1), (x - w * .2, 170 - h * .7), (x, 170 - h, 1), (x + w * .24, 170 - h * .5), (x + w / 2, 170, 1)], '#e6bd76', tief=8)
    stadt(b, 240, 176, 330, 82, 33, ['#e8b48a', '#d99a78', '#f1d2b0'], ['#5a9a6a', '#7ab06a', '#3f8a7a'], 3)
    pflaster(b, 174, '#dcae70')
    for x, h in ((36, 120), (446, 130), (404, 96)):
        palme(b, x, 214, h, 12 if x < 200 else -12, 1.2)
    markise(b, 130, 132, 120, '#5a9a6a', 24)
    for q in (76, 184):
        b.form(rechteck(q, 132, 5, 92), '#7d5230', tief=1.4)
    figur(b, 130, 226, 1.05, False, 1, '#5a9a6a', '#e9d6a8', '#8a5a3a', gewand=True, arme=((60, 100), (-20, 20)))
    tisch(b, 130, 206, 104, 34, tuch='#a5563a')
    for i in range(4):
        krug(b, 90 + i * 24, 186, 1)
    kamel(b, 306, 244, 1.05, True)
    for x, y, g in ((210, 236, 1.3), (238, 244, 1.5), (190, 250, 1.2)):
        krug(b, x, y - 8, g)


def souan(b):
    himmel(b, 'nacht', W, 190)
    b.schein(360, 58, 90, '#f4ecc8', .5), b.flaeche(kreis(360, 58, 24), '#f6eed0'), b.flaeche(kreis(352, 52, 5), '#e0d4b0')
    p, d = ['#8f7a98', '#a88a94', '#7a7098', '#b89a94'], ['#5a4f98', '#3f6f98', '#a85a78']
    stadt(b, 240, 174, 480, 100, 21, p, d, 7)
    r = random.Random(4)
    for _ in range(46):
        b.flaeche(rechteck(r.random() * W, 118 + r.random() * 50, 2.6, 4), '#ffd97a')
    meer(b, 170, W, 60, '#2c4a70')
    feluke(b, 110, 192, .9, 'weiss', .6)
    _kai(b, 206, '#8a7a94')
    lampe(b, 40, 142, 0), b.form(rechteck(38, 160, 4, 62), '#4a3a50', tief=1), lampe(b, 440, 142, 0), b.form(rechteck(438, 160, 4, 62), '#4a3a50', tief=1)
    figur(b, 296, 252, 1.05, True, 3, '#a85a78', '#5a4f98', '#d9a63a', gewand=True, bart='#e8e2d4', arme=((60, 110), (10, 30)), halten=lambda b: diamant(b, 0, -10, 1.2), feder=True)
    tisch(b, 236, 232, 78, 28, tuch='#7a3a5a')
    b.schein(236, 220, 40, '#e4f4f6', .5)
    for x, dd in ((208, 0), (226, 10), (244, -8), (262, 0)):
        diamant(b, x, 221, 1.05, dd)


def bur(b):
    himmel(b, 'abend', W, 170, 4)
    b.form(rechteck(60, 92, 380, 86), '#cfa070', tief=8, schraff=3.4)
    for i in range(24):
        b.form(rechteck(60 + i * 16, 84, 10, 9), '#cfa070', tief=1.5)
    stadt(b, 250, 92, 300, 58, 40, dach=['#c9573f', '#d9a63a'], tuerme=3)
    for x in (66, 434):
        b.form(rechteck(x - 22, 62, 44, 118), '#dcb080', tief=8, schraff=3), kuppel(b, x, 62, 22, '#c9573f')
        fenster(b, x, 104, 9, 20)
    def tor(b):
        himmel(b, 'abend', W, 180, 0), stadt(b, 250, 180, 90, 40, 3)
    bogen(b, 250, 178, 70, 78, tor)
    pflaster(b, 176, '#c98a5a')
    for x, f in ((130, '#c9503e'), (370, '#3f8a96')):
        b.flaeche(rechteck(x - 46, 148, 92, 60), '#4a3340')
        for q in (-48, 44):
            b.form(rechteck(x + q, 146, 4, 72), '#7d5230', tief=1)
        markise(b, x, 150, 104, f)
    figur(b, 128, 224, .95, False, 0, '#d9a63a', '#5f8aa0', '#8a3f4a', arme=((60, 90), (-10, 20)))
    figur(b, 366, 224, .95, True, 2, '#c2453a', '#e6dcc4', '#5a7a4a', gewand=True, arme=((60, 90), (10, 20)))
    for x, w in ((118, 'EE'), (150, 'E'), (346, 'AA'), (384, 'D')):
        kiste(b, x, 238, 30, 18)
        for i, a in enumerate(w):
            ware(b, a, x - 6 + i * 12, 212 if a != 'D' else 212, .8)
    kamel(b, 246, 246, .8)


def _grotte(b, farbe, licht='#e8a850', lx=240, ly=130, boden='#6a5048'):
    b.verlauf([(0, '#231a2c'), (.6, '#3d2f3c'), (1, '#4d3b40')])
    b.schein(lx, ly, 190, licht, .75)
    for x, w, h in ((60, 150, 150), (420, 150, 140), (150, 90, 90), (340, 100, 80)):
        fels(b, x, 214, w, h, dunkel(farbe, .15))
    r = random.Random(8)
    for i in range(15):
        x = 16 + i * 32 + r.uniform(-8, 8)
        l = r.uniform(20, 66) * (1.3 if x < 120 or x > 360 else .7)
        b.form([(x - 15, -6, 1), (x - 6, l * .5), (x, l, 1), (x + 7, l * .45), (x + 16, -6, 1)], farbe, tief=4, schraff=2.6)
    b.form([(-6, 206, 1), (90, 196), (240, 202), (390, 194), (486, 206, 1), (486, 280, 1), (-6, 280, 1)], boden, tief=0, licht=3)
    b.verlauf([(0, boden), (1, dunkel(boden, .45))], 0, 212, W, 60, deck=.6)


def hoehle_diebe(b):
    _grotte(b, '#7a6058', '#f0b050', 240, 150)
    b.form([(178, 206, 1), (170, 150), (196, 104), (240, 90), (286, 104), (310, 150), (304, 206, 1)], '#a8d0d0', tief=0, w=1.6)
    b.flaeche(rechteck(172, 172, 136, 34), '#4a9a9c')
    for x, l, d in ((180, 150, 6), (217, 172, 2), (253, 174, -2), (292, 152, -6)):
        with b.bei(x, 26, 1, d):
            b.form([(-14, -20, 1), (-14, l * .5), (-9, l * .9), (0, l), (9, l * .9), (14, l * .5), (13, -20, 1)], '#8d7060', tief=7, schraff=2.8, w=1.5)
            b.linie([(-9, l * .35), (0, l * .4), (9, l * .35)], 1.2), b.linie([(-9, l * .66), (0, l * .7), (9, l * .66)], 1.2)
            b.form([(-5, l * .84, 1), (-6, l * .98), (0, l + 5), (6, l * .98), (5, l * .84, 1), (0, l * .8)], '#d6c3a4', tief=0)
    truhe(b, 100, 232, 1.7, 1), truhe(b, 386, 236, 1.5, 1)
    muenzhaufen(b, 170, 248, 90, 40), muenzhaufen(b, 322, 246, 80, 34)
    krug(b, 52, 226, 1.6), krug(b, 436, 226, 1.7), krug(b, 150, 222, 1.2)
    for i in range(14):
        perle(b, 208 + (i % 7) * 11 + (i // 7) * 5, 252 - (i // 7) * 9, 5.6)
    stosszahn(b, 292, 250, 1.4)
    for x in (30, 456):
        b.schein(x, 130, 40, '#f8c060', .9), b.linie([(x, 140), (x, 168)], 4, '#6a4028'), b.form([(x - 6, 140), (x - 5, 128), (x, 114, 1), (x + 5, 128), (x + 6, 140)], '#f8b040', tief=2)


def hoehle_piraten(b):
    _grotte(b, '#b8a888', '#e8a060', 240, 120, '#7a6a5a')
    for x in (160, 320):           # Blick durch die Augenhöhlen hinaus
        a = [(x - 46, 110), (x - 30, 72), (x + 12, 62), (x + 44, 90), (x + 42, 130), (x + 4, 152), (x - 36, 140)]
        b.form([(p[0] + (p[0] - x) * .22, p[1] + (p[1] - 106) * .22) for p in a], '#d9cba8', tief=6, schraff=3)
        with b.maske(a):
            himmel(b, 'abend', W, 130, 0), b.flaeche(rechteck(0, 122, W, 60), '#4a8f98')
            piratenschiff(b, x + 6, 130, .5)
        b.form(a, '#000000', tief=0, licht=0, deck=0, w=1.6)
    b.form(eckig([(240, 118), (260, 166), (244, 158), (222, 166)]), '#231a2c', tief=0)
    for i in range(9):
        b.form(rechteck(140 + i * 23, 182, 20, 22 + (i % 2) * 5), '#e6dab8', tief=3, schraff=2.6)
    truhe(b, 92, 240, 1.9, 1, farbe='#7a4a34')
    muenzhaufen(b, 156, 254, 70, 28), muenzhaufen(b, 380, 250, 90, 40)
    for x, y, d in ((230, 246, 0), (262, 250, 10), (292, 246, -12), (246, 232, 20)):
        stosszahn(b, x, y, 1.4, d)
    schaedel(b, 436, 236, 1.6), knochen(b, 408, 258, 40, -10), krug(b, 334, 236, 1.4)
    b.form(rechteck(28, 236, 40, 30), HOLZ, tief=5, schraff=2.8), b.linie([(28, 246), (68, 246)], 2, spitz=False), b.linie([(28, 258), (68, 258)], 2, spitz=False)


def unerforschte_welt(b):
    himmel(b, 'tag', W, 140, 4)
    fels(b, 90, 146, 150, 76, '#7f9a8a', 3), fels(b, 250, 146, 120, 40, '#8fae9a', 6)
    meer(b, 140, W, 134)
    b.form([(300, 196, 1), (330, 168), (400, 158), (490, 160, 1), (490, 210, 1), (380, 208)], '#cfc27c', tief=0, licht=3)
    fels(b, 440, 176, 130, 110, '#7d7a6a', 9)
    for x, g in ((344, 1.1), (376, 1.4), (412, 1.3), (450, 1.5)):
        busch(b, x, 184, g, ['#4f8f4c', '#5fa04e'][int(x / 2) % 2])
    palme(b, 334, 188, 88, -14, 1.1), palme(b, 396, 192, 104, 10, 1.2)
    feluke(b, 160, 222, 1.35, 'rot', .2)
    schlauch(b, [(40, 262), (46, 232), (66, 226), (76, 262)], 13, 11, '#3f8f6a', tief=4), schlauch(b, [(86, 264), (94, 244), (108, 242), (114, 264)], 10, 7, '#3f8f6a', tief=3)
    roch(b, 290, 60, .6, t=.1)


def bekannte_welt(b):
    himmel(b, 'wueste', W, 140, 4)
    stadt(b, 350, 142, 230, 60, 14, tuerme=3)
    b.form([(-6, 146, 1), (40, 122), (110, 116), (180, 134), (210, 146, 1)], '#e6bd76', tief=8)
    meer(b, 138, W, 136, '#4ab0a8')
    b.form([(236, 158, 1), (270, 144), (380, 140), (490, 140, 1), (490, 176, 1), (330, 172)], '#ecc05a', tief=0, licht=3)
    palme(b, 262, 160, 62, -8, 1), palme(b, 60, 150, 50, 10, .9)
    feluke(b, 150, 214, 1.4, 'blau', .3), feluke(b, 436, 206, .8, 'gelb', .6, spiegel=True)


def kampf_spinne(b):
    _grotte(b, '#6a5a70', '#8fb0a0', 260, 110, '#5a4a58')
    for cx, cy, r, n in ((380, 70, 120, 14), (40, 50, 80, 12)):
        for i in range(n):
            e = polar((cx, cy), i * 360 / n, r)
            b.linie([(cx, cy), e], 1.1, '#d8d4dc', spitz=False)
        for k in range(1, 7):
            b.linie([polar((cx, cy), i * 360 / n, r * k / 6.5 * (1 if i % 2 else .93)) for i in range(n + 1)], .9, '#d8d4dc', spitz=False)
    for x, y in ((190, 80), (300, 60)):        # eingesponnene Beute
        b.linie([(x, -4), (x, y)], 1.2, '#d8d4dc', spitz=False)
        b.form([(x - 9, y), (x, y - 5), (x + 9, y), (x + 11, y + 22), (x + 5, y + 44), (x - 5, y + 44), (x - 11, y + 22)], '#dcd6d2', tief=5, schraff=2.6)
        for k in range(4):
            b.linie([(x - 10, y + 8 + k * 9), (x, y + 12 + k * 9), (x + 10, y + 7 + k * 9)], .8)
    schaedel(b, 60, 246, 1.3, -14), knochen(b, 90, 252, 34, 12), knochen(b, 420, 248, 30, -20)


def kampf_riese(b):
    himmel(b, 'sturm', W, 190, 4)
    for x, w, h, s in ((60, 170, 140, 3), (430, 190, 170, 8), (250, 160, 70, 5)):
        fels(b, x, 212, w, h, '#93806e', s)
    b.form([(380, 212, 1), (376, 150), (404, 116), (440, 120), (460, 160), (458, 212, 1)], '#2a1c26', tief=0, w=1.6)
    m.boden(b, 206, '#a8966a', 16)
    for x, y, d in ((70, 246, -12), (106, 256, 20), (300, 252, 6)):
        knochen(b, x, y, 34, d)
    schaedel(b, 48, 240, 1.4), schaedel(b, 344, 240, 1.1, 12)
    for x, g in ((160, 1), (270, 1.2), (470, 1.4)):
        gras(b, x, 236, g, '#6a7a3a')


def kampf_geist(b):
    himmel(b, 'nacht', W, 200)
    b.flaeche([(94, 34, 1), (110, 46), (108, 66), (90, 74), (74, 66, 1), (92, 64), (100, 50)], '#f6eed0')
    for x, h in ((40, 150), (120, 176), (360, 176), (440, 130)):
        b.form(rechteck(x - 13, 212 - h, 26, h), '#a89a98', tief=7, schraff=3)
        b.form(rechteck(x - 19, 204 - h, 38, 11), '#b8aaa4', tief=3)
        for k in range(1, 4):
            b.linie([(x - 13, 212 - h * k / 4), (x + 13, 212 - h * k / 4)], 1, spitz=False)
    b.form(rechteck(98, 22, 286, 14), '#b8aaa4', tief=4)
    b.schein(260, 170, 130, '#6fd0e0', .55)
    m.boden(b, 206, '#8f7a78', 16)
    for x in (30, 450):
        palme(b, x, 224, 100, 8 if x < 200 else -8, 1.1)
    truhe(b, 180, 236, 1.1, 1), muenzhaufen(b, 214, 248, 40, 14)


def kampf_seeschlange(b):
    himmel(b, 'sturm', W, 150, 6)
    blitz(b, 90, 24, 96), blitz(b, 400, 36, 80)
    meer(b, 140, W, 90, '#3f7a84')
    welle(b, 90, 206, 190, 60, '#3b7a80'), welle(b, 430, 204, 170, 50, '#3b7a80')
    b.verlauf([(0, '#3b7a80'), (1, '#24505a')], 0, 204, W, 70)
    for i in range(24):
        x, y = b.r.random() * W, 210 + b.r.random() * 54
        b.linie([(x - 14, y), (x, y - 2), (x + 14, y)], 1.1, '#a8d0cc')
    for _ in range(60):
        x, y = b.r.random() * W, b.r.random() * 220
        b.linie([(x, y), (x - 6, y + 16)], .7, '#cfdcdf')


def _deck(b, y=196):
    b.verlauf([(0, '#c08850'), (1, '#6f4430')], 0, y, W, H - y)
    for i in range(19):
        x = i * 27 - 4
        b.linie([(x, y), ((x - W / 2) * 1.5 + W / 2, H)], 1.1, spitz=False)
    b.form(rechteck(-4, y - 22, W + 8, 9), '#8a5a3a', tief=2.4)
    for x in range(12, W, 34):
        b.form(rechteck(x, y - 14, 6, 18), '#8a5a3a', tief=1.6)
    b.linie([(0, y + 3), (W, y + 3)], 1.4, spitz=False)


def kampf_piraten(b):
    _grotte(b, '#6f6a78', '#e89a50', 250, 120, '#5f5a5a')
    b.form([(150, 196, 1), (150, 110), (200, 76), (290, 72), (340, 112), (344, 196, 1)], '#f0b880', tief=0, w=1.6)
    with b.maske([(150, 196, 1), (150, 110), (200, 76), (290, 72), (340, 112), (344, 196, 1)]):
        himmel(b, 'abend', W, 150, 0), b.flaeche(rechteck(0, 146, W, 60), '#4a7f8c'), piratenschiff(b, 246, 166, .95)
    b.form(rechteck(-4, 194, W + 8, 90), '#8a5f40', tief=0, licht=3)
    for y in (208, 224, 244):
        b.linie([(0, y), (W, y)], 1.2, spitz=False)
    kiste(b, 40, 214, 48, 40), kiste(b, 88, 216, 40, 30), krug(b, 62, 156, 1.2)
    b.linie([(424, 60), (424, 210)], 3.4, '#5a3a2a', spitz=False)
    b.form([(424, 62, 1), (456, 68), (478, 62, 1), (474, 98, 1), (450, 102), (424, 98, 1)], '#2b2430', tief=4), schaedel(b, 448, 88, .9)
    kiste(b, 450, 216, 44, 30)


def zweikampf(b):
    himmel(b, 'abend', W, 160, 4)
    sonne(b, 240, 112, 26)
    meer(b, 136, W, 60, '#4a8f98')
    _deck(b)
    schlauch(b, [(240, 204), (240, 80), (240, -10)], 17, 13, '#7b4a2a', tief=5, schraff=3)
    b.form([(-10, -10, 1), (180, -10, 1), (150, 40), (96, 78), (30, 90), (-10, 80, 1)], '#cc4636', tief=7, schraff=3.4)
    b.form([(490, -10, 1), (300, -10, 1), (330, 40), (384, 78), (450, 90), (490, 80, 1)], '#3a6fb8', tief=7, schraff=3.4)
    for x in (212, 268):
        b.linie([(240, 0), (x, 190)], 1.2)
    kiste(b, 34, 224, 44, 34), kiste(b, 452, 226, 44, 32)


def gluecksspiel(b):
    mauer(b, '#7a6a88', 190, 30)
    def nacht(b):
        himmel(b, 'nacht', W, 150), stadt(b, 240, 146, 160, 50, 27, ['#8f7a98', '#a88a94'], ['#5a4f98', '#3f6f98'])
        b.flaeche(kreis(262, 60, 10), '#f6eed0')
    for x in (96, 384):
        bogen(b, x, 150, 66, 100, lambda b: b.flaeche(rechteck(0, 0, W, H), '#3a2c48'))
    bogen(b, 240, 154, 100, 124, nacht)
    pflaster(b, 188, '#6f5a70')
    for x in (30, 168, 312, 450):
        lampe(b, x, 56, 66)
    teppich(b, 240, 210, 380, 50, '#8a3040')
    for x, f in ((70, '#4f7f96'), (410, '#c98a3a')):
        b.form([(x - 24, 226), (x - 20, 200), (x + 6, 196), (x + 24, 208), (x + 22, 230), (x, 236)], f, tief=6, schraff=3)
    tisch(b, 240, 220, 130, 22, tuch='#2f6f5a')
    muenzhaufen(b, 196, 214, 28, 10), muenzhaufen(b, 290, 214, 28, 10)


def wagnis(b):
    m.dschungel(b, 196)
    b.form([(140, 200, 1), (150, 70), (166, 58, 1), (314, 58, 1), (330, 70), (340, 200, 1)], '#a89c80', tief=10, schraff=3.4, w=1.6)
    b.form(rechteck(130, 46, 220, 18), '#b8ac8c', tief=5)
    b.form([(196, 202, 1), (196, 124), (240, 92, 1), (284, 124), (284, 202, 1)], '#1d1622', tief=0, w=1.6)
    b.schein(240, 170, 46, '#f0c060', .7)
    for x in (220, 260):
        b.flaeche(kreis(x, 146, 4, 3), '#ffe45a'), b.flaeche(kreis(x, 146, 1.4, 3), INK)
    schaedel(b, 239, 84, 1.3)
    for x in (152, 306):
        for y in (90, 122, 154):
            b.form(rechteck(x, y, 24, 18), hell('#a89c80', .12), tief=2)
    for x in (134, 180, 300, 346):
        ranke(b, x, 50, 60 + (x % 5) * 10)
    for i in range(4):
        b.form(rechteck(186 - i * 10, 200 + i * 12, 108 + i * 20, 12), hell('#a89c80', .1 - i * .02), tief=3)
    for x, y, d in ((-4, 120, 60), (484, 130, -60), (-2, 200, 70), (484, 210, -70)):
        for k in range(4):
            e = polar((x, y), 180 - d + k * 20 - 30, 84)
            b.form([(x, y, 1), ((x + e[0]) / 2, (y + e[1]) / 2 - 16), (e[0], e[1], 1), ((x + e[0]) / 2, (y + e[1]) / 2 + 8)], ['#3f7a46', '#5a9a4e', '#2f6340', '#4f8f4c'][k], tief=3)
    schaedel(b, 100, 250, 1.3), knochen(b, 130, 256, 34, -8)


def sieg(b):
    himmel(b, 'tag', W, 150, 3)
    stadt(b, 240, 170, 480, 96, 5, tuerme=6)
    haus(b, 240, 176, 130, 90, '#f4e4c0', None, False), kuppel(b, 240, 88, 44, '#e0ac3a')
    pflaster(b, 172, '#ddb878')
    for i in range(24):       # Wimpelkette
        x = i * 21
        y = 30 + 22 * abs(math.sin(i * .37))
        b.form(eckig([(x, y), (x + 15, y + 1), (x + 8, y + 16)]), ['#cc4636', '#3a6fb8', '#e6b437', '#3f9257', '#efe6d2'][i % 5], tief=1.4, w=1)
    b.linie([(i * 21, 30 + 22 * abs(math.sin(i * .37))) for i in range(24)], 1.2, spitz=False)
    b.form(eckig([(196, 172), (284, 172), (330, 280), (150, 280)]), '#a83a3a', tief=0)
    b.linie([(202, 172), (160, 280)], 2.4, '#e3b04b', spitz=False), b.linie([(278, 172), (320, 280)], 2.4, '#e3b04b', spitz=False)
    b.form([(206, 210, 1), (206, 126), (222, 106), (240, 96, 1), (258, 106), (274, 126), (274, 210, 1)], '#7a4a8a', tief=7, schraff=3)
    b.form(kreis(240, 104, 7), '#e0ac3a', tief=2)
    figur(b, 240, 218, 1.12, False, 0, '#cc4636', '#f0e6cc', '#e0ac3a', '#3f6f96', sitzt=True, feder=True, arme=((130, 168), (-40, -20)), halten=lambda b: muenze(b, 0, -8, 6))
    leute = ((40, 238, 2, '#3a6fb8', '#e9d6a8'), (92, 226, 0, '#e6b437', '#5f8aa0'), (388, 226, 1, '#3f9257', '#e6d8b4'), (442, 238, 3, '#efe6d2', '#a5563a'))
    for x, y, h, t, he in leute:
        figur(b, x, y, .95, x > 240, h, t, he, gewand=x in (40, 388), arme=((150, 172), (140, 176)))
    truhe(b, 142, 246, 1.4, 1), truhe(b, 340, 246, 1.4, 1), muenzhaufen(b, 180, 258, 40, 16), muenzhaufen(b, 304, 258, 40, 16)
    r = random.Random(2)
    for _ in range(50):
        x, y = r.random() * W, r.random() * 150
        b.flaeche(eckig([(x, y), (x + 3, y + 1), (x + 2, y + 4), (x - 1, y + 3)]), r.choice(['#e6b437', '#cc4636', '#f4ecd2', '#3f9257']))


# Dateiname = Name des Musikthemas auf Deutsch; die Zuordnung steht in manifest.json
SZENEN = {
    'titel': (titel, 'title', 'Startbildschirm, Code-Eingabe, Wartebereich'),
    'basra': (basra, 'basra', 'Hafen Basra: verkaufen, Geld hinterlegen, Trophäen eintauschen'),
    'nhill': (nhill, 'nhill', 'Hafen Nhill, Ware Elfenbein'),
    'ayr': (ayr, 'ayr', 'Hafen Ayr, Ware Ambra'),
    'souan': (souan, 'souan', 'Hafen Souan, Ware Diamanten'),
    'bur': (bur, 'bur', 'Hafen Bur, Elfenbein, Ambra und Diamanten'),
    'hoehle-diebe': (hoehle_diebe, 'thieves-cave', 'In der Höhle der Diebe'),
    'hoehle-piraten': (hoehle_piraten, 'pirates-cave', 'In der Höhle der Piraten'),
    'unerforschte-welt': (unerforschte_welt, 'unknown-sea', 'Hintergrund für grüne Karten'),
    'bekannte-welt': (bekannte_welt, 'known-sea', 'Hintergrund für gelbe Karten'),
    'kampf-spinne': (kampf_spinne, 'spider', 'Bühne für figuren/spinne'),
    'kampf-riese': (kampf_riese, 'giant', 'Bühne für figuren/riese'),
    'kampf-geist': (kampf_geist, 'genie', 'Bühne für figuren/geist'),
    'kampf-seeschlange': (kampf_seeschlange, 'serpent', 'Bühne für figuren/seeschlange'),
    'kampf-pirat': (kampf_piraten, 'pirates', 'Bühne für figuren/pirat'),
    'zweikampf': (zweikampf, 'duel', 'Bühne für den Zweikampf, links rot und rechts blau nur als Segel'),
    'gluecksspiel': (gluecksspiel, 'gamble', 'Karte 19: Würfelspiel'),
    'wagnis': (wagnis, 'peril', 'Karte 21: Lebensgefahr'),
    'sieg': (sieg, 'victory', 'Endstand mit Sieger'),
}
