"""Gemalte Bausteine: Landschaft, Waren, Schiffe, Städte, Menschen und Tiere."""
from pinsel import *

HAUT = ['#d99a66', '#b87444', '#8a5232', '#e8b07c']
HOLZ, SAND, LAUB, FELS = '#a5673a', '#e2b96c', '#5f9a4a', '#8d7a72'
MEER = '#3fa79f'


def schlauch(b, pts, w0, w1, farbe, **k):
    """Verjüngter Schlauch entlang einer Kurve: Tentakel, Schwanz, Arm, Ast."""
    P = kurve(pts, False)
    n = len(P)
    li, re = [], []
    for i, (x, y) in enumerate(P):
        x0, y0 = P[max(0, i - 1)]
        x1, y1 = P[min(n - 1, i + 1)]
        d = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2
        li.append((x + nx * w, y + ny * w))
        re.append((x - nx * w, y - ny * w))
    st = max(1, n // 14)
    li, re = li[::st] + [li[-1]], re[::st] + [re[-1]]
    dx, dy = P[-1][0] - P[-2][0], P[-1][1] - P[-2][1]
    d = math.hypot(dx, dy) or 1
    spitze = [(P[-1][0] + dx / d * w1 * .45, P[-1][1] + dy / d * w1 * .45)]
    b.form(li + spitze + re[::-1], farbe, **k)


def polar(p, winkel, l):
    a = math.radians(winkel)
    return p[0] + math.sin(a) * l, p[1] + math.cos(a) * l


# --- Landschaft

HIMMEL = {
    'tag': [(0, '#5fb9d2'), (.7, '#a5dcd8'), (1, '#e6eecb')],
    'abend': [(0, '#6a5a8c'), (.45, '#d98a6a'), (.8, '#f3c06d'), (1, '#f9e0a0')],
    'nacht': [(0, '#1f2748'), (.6, '#33477a'), (1, '#6d84a4')],
    'sturm': [(0, '#33384e'), (.6, '#5f7080'), (1, '#93a49b')],
    'wueste': [(0, '#74bccb'), (.6, '#c5ddc0'), (1, '#f4dca2')],
    'wasser': [(0, '#8fcbd2'), (.5, '#6fb2c0'), (1, '#5b98a8')],
    'hoehle': [(0, '#2d2436'), (.6, '#4d3b48'), (1, '#6d5450')],
    'dschungel': [(0, '#a8cf8a'), (.5, '#6fa56b'), (1, '#3f7355')],
}


def himmel(b, art, w, h, wolken=3):
    b.verlauf(HIMMEL[art], 0, 0, w, h)
    b.flaeche(rechteck(-4, h - 1, w + 8, 400), HIMMEL[art][-1][1])   # nie eine Lücke unter dem Horizont
    if art == 'nacht':
        for _ in range(int(w * h / 900)):
            x, y = b.r.random() * w, b.r.random() * h * .7
            b.flaeche(kreis(x, y, b.r.choice([.6, .7, 1.1]), n=6), '#f4ecc8')
    elif art in ('tag', 'abend', 'sturm', 'wueste'):
        for i in range(wolken):
            wolke(b, w * (i + b.r.uniform(.2, .8)) / max(1, wolken), h * b.r.uniform(.2, .6), b.r.uniform(.7, 1.25),
                  {'tag': '#f4f3e2', 'abend': '#f0b98c', 'sturm': '#4c5468', 'wueste': '#f7efd6'}[art])


def wolke(b, x, y, g=1, farbe='#f4f3e2', ink=True):
    with b.bei(x, y, g):
        b.form([(-26, 5, 1), (-24, -2), (-16, -5), (-12, -11), (-2, -13), (6, -8), (14, -9), (18, -3), (26, 0), (28, 5, 1), (0, 6)], farbe,
               tief=3, licht=0, schatten=dunkel(farbe, .14), ink=mix(farbe, INK, .55) if ink else None, w=.8)


def sonne(b, x, y, r, farbe='#ffe9a0'):
    b.schein(x, y, r * 3.2, farbe, .7)
    b.flaeche(kreis(x, y, r), farbe)


def meer(b, y, w, h, farbe=MEER, ruhig=.6):
    b.verlauf([(0, hell(farbe, .35)), (.35, farbe), (1, dunkel(farbe, .28))], 0, y, w, h)
    b.linie([(0, y), (w * .5, y + .4), (w, y)], .8, dunkel(farbe, .5), spitz=False)
    n = int(w * h / 420)
    for _ in range(n):
        v = b.r.random() ** 1.3
        yy = y + 4 + v * (h - 5)
        l = 5 + v * 16 * ruhig + b.r.random() * 6
        x = b.r.random() * w
        f = b.r.choice([hell(farbe, .55), dunkel(farbe, .45), dunkel(farbe, .45)])
        b.linie([(x - l, yy), (x - l / 3, yy - 1.4 - v), (x + l / 3, yy + .6 + v * .6), (x + l, yy - .6)], .6 + v * .6, f)


def gischt(b, x, y, w):
    for i in range(int(w / 5)):
        xx = x - w / 2 + i * 5 + b.r.uniform(-1, 1)
        b.form(kreis(xx, y + b.r.uniform(-1, 1), 3.4, 2, 8), '#eaf6ec', tief=0, ink=dunkel(MEER, .3), w=.5)


def fels(b, x, y, w, h, farbe=FELS, seed=None, n=7, schraff=2.6):
    """Zerklüfteter Felsen mit Standlinie bei y."""
    r = random.Random(seed if seed is not None else b.r.random())
    p = [(x - w / 2, y, 1)]
    for i in range(n):
        u = (i + .5) / n
        hh = h * (math.sin(math.pi * u) ** .55) * r.uniform(.72, 1.05)
        p.append((x - w / 2 + w * u + r.uniform(-.03, .03) * w, y - hh, r.random() < .7))
    p.append((x + w / 2, y, 1))
    b.form(p, farbe, tief=min(12, w * .16), schraff=schraff)
    for _ in range(max(2, int(w / 14))):
        u = r.uniform(.15, .85)
        yy = y - h * r.uniform(.15, .6) * math.sin(math.pi * u)
        xx = x - w / 2 + w * u
        b.linie([(xx, yy), (xx + r.uniform(-3, 3), yy + h * .08), (xx + r.uniform(-4, 5), yy + h * .2)], .8)


def palme(b, x, y, h=60, neig=8, g=1):
    with b.bei(x, y, g):
        k = (neig, -h)
        schlauch(b, [(0, 0), (neig * .1, -h * .35), (neig * .5, -h * .7), k], 7, 4, '#a87845', tief=2)
        for i in range(1, 9):
            u = i / 9
            xx = neig * u * u
            b.linie([(xx - 2.6, -h * u + 1), (xx, -h * u + 2), (xx + 2.6, -h * u)], .7)
        for a, l in ((-165, 24), (165, 22), (-120, 28), (118, 28), (-78, 25), (80, 25), (-52, 16), (54, 17)):
            m = polar(k, a, l * .6)
            e = polar(k, a * .72 if abs(a) > 90 else a * .55, l)
            f = b.r.choice(['#5f9a4a', '#74ab4e', '#4b8347'])
            b.form([(k[0], k[1], 1), (m[0], m[1] - 5), (e[0], e[1], 1), (m[0] * .9 + k[0] * .1, m[1] + 2)], f, tief=1.5, w=.9)
        for dx in (-3, 2):
            b.form(kreis(k[0] + dx, k[1] + 3, 2.6), '#7d5230', tief=1, w=.8)


def busch(b, x, y, g=1, farbe=LAUB):
    with b.bei(x, y, g):
        b.form([(-16, 0, 1), (-18, -7), (-11, -10), (-8, -16), (0, -14), (6, -18), (11, -11), (17, -9), (16, 0, 1)], farbe, tief=4, schraff=2.4)
        for i in range(5):
            xx = -10 + i * 5
            b.linie([(xx, -4), (xx + 1, -7), (xx + 3, -6)], .7)


def gras(b, x, y, g=1, farbe='#4f8a4a'):
    with b.bei(x, y, g):
        for i in range(7):
            a = -36 + i * 12
            e = polar((i - 3, 0), 180 - a, 9 + (i % 3) * 3)
            b.linie([(i - 3, 0), (i - 3 + (e[0] - i + 3) * .3, e[1] * .6), e], 1.4, farbe)


def ranke(b, x, y, l, farbe='#3f7a46'):
    p = [(x + 3 * math.sin(i * 1.3), y + l * i / 6) for i in range(7)]
    b.linie(p, 1.6, dunkel(farbe, .3), spitz=False)
    for i, (px, py) in enumerate(p[1:]):
        q = -1 if i % 2 else 1
        b.form([(px, py, 1), (px + 5 * q, py - 2), (px + 8 * q, py + 3, 1), (px + 3 * q, py + 4)], farbe, tief=1, w=.7)


def koralle(b, x, y, g=1, farbe='#c9675c'):
    with b.bei(x, y, g):
        for a, l in ((-22, 20), (4, 26), (28, 18)):
            e = polar((0, 0), 180 - a, l)
            schlauch(b, [(0, 0), (e[0] * .4, e[1] * .55), e], 5, 3, farbe, tief=1.2, w=.9)
            m = polar((e[0] * .5, e[1] * .5), 180 - a - 38, l * .4)
            schlauch(b, [(e[0] * .5, e[1] * .5), m], 3.5, 2.5, farbe, tief=.8, w=.8)


def hoehlenbogen(b, w, h, farbe='#8a5f4e', dicke=34):
    """Felsrahmen, durch den man hinausblickt, wie auf der Originalkarte mit dem Rochen."""
    p = [(-5, -5, 1), (w + 5, -5, 1), (w + 5, h + 5, 1), (w - dicke * .5, h + 5, 1), (w - dicke * .55, h * .78), (w - dicke * 1.1, h * .5),
         (w - dicke * 1.2, h * .3), (w - dicke * 2, h * .15), (w * .52, dicke * .62), (w * .3, dicke * .8), (dicke, h * .18), (dicke * .4, h * .32), (-5, h * .42, 1)]
    b.form(p, farbe, tief=5, schraff=3, w=1.4)
    for i in range(9):
        u = i / 8
        x = w - dicke * (.2 + .7 * b.r.random())
        y = h * (.06 + .6 * u)
        b.linie([(x, y), (x + 5, y + 9), (x + 1, y + 15), (x + 7, y + 26)], 1)
    for i in range(6):
        x = w * (.2 + .1 * i)
        b.linie([(x, 5 + b.r.random() * 8), (x + 14, 3 + b.r.random() * 8), (x + 24, 8 + b.r.random() * 6)], .9)


# --- Waren in den Farben der Originalspielsteine: Perlen blau, Diamanten klar, Elfenbein weiß, Ambra grau

def perle(b, x, y, r=5, farbe='#7fb0dc'):
    b.form(kreis(x, y, r), farbe, tief=r * .5, w=1)
    b.flaeche(kreis(x - r * .35, y - r * .4, r * .28, r * .2, 8), '#ffffff')


def diamant(b, x, y, g=1, dreh=0):
    with b.bei(x, y, g, dreh):
        b.form(eckig([(-9, -6), (-5, -10), (5, -10), (9, -6), (0, 9)]), '#d5eef0', tief=0, w=1.1)
        b.flaeche(eckig([(-9, -6), (-3, -6), (0, 9)]), '#ffffff')
        b.flaeche(eckig([(3, -6), (9, -6), (0, 9)]), '#8fc4d4')
        b.flaeche(eckig([(-5, -10), (0, -10), (-3, -6)]), '#b4dfe6')
        b.linie(eckig([(-9, -6), (9, -6)]), .7, spitz=False)
        b.linie(eckig([(-3, -6), (0, 9), (3, -6), (0, -10), (-3, -6)]), .6, '#4a7788', spitz=False)
        b.form(eckig([(-9, -6), (-5, -10), (5, -10), (9, -6), (0, 9)]), '#fff', tief=0, licht=0, deck=0, w=1.1)


def stosszahn(b, x, y, g=1, dreh=0, spiegel=False):
    with b.bei(x, y, g, dreh, spiegel):
        schlauch(b, [(15, -11), (10, 0), (0, 7), (-16, 9)], 9, 1.5, '#f6efd9', tief=2.2, w=1.1, schatten='#cdb48c')
        b.form(kreis(15, -12, 4.6, 2.4), '#d9c49a', tief=0, w=.9)


def krug(b, x, y, g=1, dreh=0, farbe='#9a979c'):
    with b.bei(x, y, g, dreh):
        for q in (-1, 1):
            b.linie([(q * 4, -13), (q * 11, -13), (q * 12, -7), (q * 8, -2)], 2.6, INK, spitz=False)
            b.linie([(q * 4, -13), (q * 11, -13), (q * 12, -7), (q * 8, -2)], 1.1, farbe, spitz=False)
        b.form([(-5, -13, 1), (-9, -5), (-10, 3), (-6, 13), (-4, 16, 1), (4, 16, 1), (6, 13), (10, 3), (9, -5), (5, -13, 1)], farbe, tief=4, schraff=2.2)
        b.form(kreis(0, -15, 7, 2.4), hell(farbe, .2), tief=0, w=1)
        b.linie([(-9, -1), (0, 1), (9, -1)], .8)
        b.linie([(-9.6, 2), (0, 4), (9.6, 2)], .8)


def beutel(b, x, y, g=1, farbe='#a5713f'):
    with b.bei(x, y, g):
        b.form([(-3, -7, 1), (-10, -2), (-13, 6), (-9, 13), (0, 14), (9, 13), (13, 6), (10, -2), (3, -7, 1)], farbe, tief=4, schraff=2.4)
        b.form([(-3, -8, 1), (-7, -14), (-1, -13), (3, -16), (7, -13), (3, -8, 1)], hell(farbe, .12), tief=1.5)
        b.linie([(-4, -7.5), (0, -6.5), (4, -7.5)], 2.2, '#d8b04a', spitz=False)
        for q in (-6, 0, 6):
            b.linie([(q * .4, -5), (q, 2), (q * 1.1, 8)], .7)


def muenze(b, x, y, r=4, flach=.75):
    b.form(kreis(x, y, r, r * flach), '#edbf45', tief=r * .4, w=.9)
    b.linie(kreis(x, y, r * .5, r * .5 * flach, 8), .5, '#8c5e1c', spitz=False)


def muenzhaufen(b, x, y, w, n=14):
    for i in range(n):
        u = i / n
        muenze(b, x + b.r.uniform(-1, 1) * w / 2 * (1 - u * .8), y - u * w * .3, 4)


def truhe(b, x, y, g=1, offen=0, inhalt=True, farbe=HOLZ):
    """offen 0..1 klappt den Deckel nach hinten."""
    with b.bei(x, y, g):
        if offen:
            h = 6 + 12 * offen
            b.form([(-20, -10, 1), (-19, -10 - h), (-12, -13 - h), (12, -13 - h), (19, -10 - h), (20, -10, 1)], dunkel(farbe, .35), tief=2)
            b.form(rechteck(-17, -9 - h * .7, 34, h * .7), '#2b1c24', tief=0, w=.7)
            if inhalt and offen > .4:
                b.schein(0, -12, 26, '#ffe58a', .8 * offen)
                for i in range(9):
                    muenze(b, -14 + i * 3.5, -11 - 2.5 * math.sin(i * 1.1) ** 2, 3.4)
                perle(b, -6, -14, 3)
                diamant(b, 7, -15, .5)
        else:
            b.form([(-20, -9, 1), (-19, -17), (-12, -21), (12, -21), (19, -17), (20, -9, 1)], hell(farbe, .06), tief=3.5, schraff=2.4)
        b.form(rechteck(-20, -10, 40, 20), farbe, tief=4, schraff=2.6)
        b.linie([(-19, -3), (0, -2.5), (19, -3)], .7)
        b.linie([(-19, 4), (0, 4.4), (19, 4)], .7)
        for q in (-13, 13):
            b.form(rechteck(q - 2, -10, 4, 20), '#c79a3c', tief=1, w=.8)
            if not offen:
                b.linie([(q, -20), (q, -10)], 2.8, '#c79a3c', spitz=False)
        b.form(rechteck(-4, -11, 8, 8), '#e0b64a', tief=1.5, w=.9)
        b.flaeche(kreis(0, -7, 1.4), INK)


def kiste(b, x, y, w=30, h=22, farbe='#b98a55'):
    b.form(rechteck(x - w / 2, y - h, w, h), farbe, tief=3, schraff=2.6)
    for i in (1, 2):
        b.linie([(x - w / 2, y - h * i / 3), (x + w / 2, y - h * i / 3 + .4)], .8, spitz=False)
    b.linie([(x - w / 2 + 3, y - 1), (x - w / 2 + 3, y - h + 1)], .7, spitz=False)
    b.linie([(x + w / 2 - 3, y - 1), (x + w / 2 - 3, y - h + 1)], .7, spitz=False)


def ware(b, art, x, y, g=1):
    {'P': lambda: perle(b, x, y, 7 * g), 'D': lambda: diamant(b, x, y, g), 'E': lambda: stosszahn(b, x, y, g), 'A': lambda: krug(b, x, y, g), 'M': lambda: beutel(b, x, y, g)}[art]()


# --- Schiffe

SEGEL = {'rot': '#cc4636', 'blau': '#3a6fb8', 'gelb': '#e6b437', 'gruen': '#3f9257', 'weiss': '#efe6d2'}


def feluke(b, x, y, g=1, segel='weiss', t=0, spiegel=False, bau=1, rumpf='#9a5a32', crew=True, wasser=True, dreh=0):
    """Nullpunkt ist die Wasserlinie. `t` (0..1) ist die Phase von Segel und Wimpel, `bau` die Füllung des Segels."""
    s = SEGEL.get(segel, segel)
    q = math.sin(t * 2 * math.pi)
    with b.bei(x, y, g, dreh, spiegel):
        b.form([(-41, -15, 1), (-34, -5), (-20, -2), (8, -2), (26, -8), (42, -22, 1), (47, -21, 1), (38, -3), (27, 9, 1), (-27, 9, 1), (-37, 0)], rumpf, tief=5, schraff=2.6, w=1.4)
        b.linie([(-39, -10), (-22, 1), (8, 1), (29, -5), (43, -18)], 1.6, '#e3b04b', spitz=False)
        b.linie([(-35, -1), (-18, 5), (10, 5), (31, -1)], .8)
        for i in range(7):
            b.form(eckig([(-20 + i * 6, 1.5), (-17 + i * 6, 4.5), (-14 + i * 6, 1.5)]), s, tief=0, w=.5)
        b.form(rechteck(-36, -21, 13, 12), hell(rumpf, .15), tief=2)
        b.form(rechteck(-38, -24, 17, 4), s, tief=1, w=1)
        if crew:
            b.form([(-12, -3, 1), (-13, -12), (-9, -15), (-5, -12), (-4, -3, 1)], '#d9c7a0', tief=1.5, w=.9)
            b.form(kreis(-9, -17, 3), HAUT[1], tief=1, w=.8)
            b.form(kreis(-9, -20.5, 4, 2.6), s if segel != 'weiss' else '#c2503e', tief=1, w=.8)
        schlauch(b, [(4, -2), (3, -32), (2, -60)], 3.6, 2.2, '#7b4a2a', tief=1, w=1)
        # Lateinsegel an schräger Rute
        rute0, rute1 = (-30, -72), (40, -20)
        fuell = 9 * bau + 3 * q * bau
        b.form([(-28, -70, 1), (6, -45), (38, -21, 1), (20, -13 + q), (-14 - fuell * .3, -13, 1), (-24 - fuell, -34 + q * 2)], s, tief=6, schraff=3, w=1.3)
        for u, v in ((.25, .3), (.5, .55), (.75, .78)):
            ox, oy = rute0[0] + 70 * u, rute0[1] + 52 * u
            ux, uy = -14 + 34 * v, -13
            b.linie([(ox, oy), ((ox + ux) / 2 - fuell * .5, (oy + uy) / 2), (ux, uy)], .8, dunkel(s, .5))
        b.linie([rute0, (5, -45), rute1], 2.4, INK, spitz=False)
        b.linie([rute0, (5, -45), rute1], 1, '#a06a3c', spitz=False)
        b.linie([(2, -60), (24, -34), (42, -21)], .6)
        b.linie([(2, -60), (-20, -30), (-38, -14)], .6)
        b.form([(2, -61, 1), (-8, -64 + q * 2), (-18, -61 - q * 2.5, 1), (-9, -59 + q), (2, -56, 1)], '#e9c14b' if segel != 'gelb' else '#cc4636', tief=0, w=.8)
        if wasser:
            p = (t * 9) % 9
            for i in range(5):
                xx = -34 + i * 17 - p
                b.form([(xx - 9, 11, 1), (xx - 4, 7), (xx + 1, 8), (xx + 9, 11, 1), (xx, 13)], '#d9f0e6', tief=0, ink=dunkel(MEER, .45), w=.6)
            b.linie([(-46, 13), (-20, 12), (4, 14), (28, 12), (48, 13)], .9, dunkel(MEER, .5))


# --- Städte

PUTZ = ['#ecd3a0', '#e2b98a', '#f1e2c2', '#d9a283', '#e8c7b0', '#cfb7a0']
DACH = ['#3f8fa8', '#c9573f', '#5a9a6a', '#d9a63a', '#7a68a0']


def fenster(b, x, y, w=4, h=7, farbe='#4a3040'):
    b.form([(x - w / 2, y, 1), (x - w / 2, y - h * .6), (x, y - h, 1), (x + w / 2, y - h * .6), (x + w / 2, y, 1)], farbe, tief=0, w=.7)


def kuppel(b, x, y, r, farbe, spitze=True):
    b.form([(x - r, y, 1), (x - r * 1.12, y - r * .6), (x - r * .5, y - r * 1.25), (x, y - r * 1.75, 1), (x + r * .5, y - r * 1.25), (x + r * 1.12, y - r * .6), (x + r, y, 1)], farbe, tief=r * .45, schraff=2.3)
    if spitze:
        b.linie([(x, y - r * 1.7), (x, y - r * 1.7 - 5)], 1, spitz=False)
        b.flaeche(kreis(x, y - r * 1.7 - 4, 1.3, n=8), '#e8bd4a')


def haus(b, x, y, w, h, farbe, dach=None, fen=True):
    b.form(rechteck(x - w / 2, y - h, w, h), farbe, tief=min(5, w * .2), schraff=2.8)
    if fen:
        for j in range(int(h // 14)):
            for i in range(max(1, int(w // 10))):
                n = max(1, int(w // 10))
                if b.r.random() < .85:
                    fenster(b, x - w / 2 + w * (i + .5) / n, y - h + 11 + j * 13)
    if dach == 'zinnen':
        for i in range(int(w // 5)):
            b.form(rechteck(x - w / 2 + i * 5 + .5, y - h - 3, 3, 3.4), farbe, tief=0, w=.7)
    elif dach:
        kuppel(b, x, y - h, w * .4, dach)


def minarett(b, x, y, h, farbe, dach):
    b.form(eckig([(x - 4, y), (x - 3, y - h), (x + 3, y - h), (x + 4, y)]), farbe, tief=2, schraff=2.4)
    b.form(rechteck(x - 5, y - h * .72, 10, 3), hell(farbe, .2), tief=0, w=.8)
    b.form(rechteck(x - 5, y - h, 10, 3), hell(farbe, .2), tief=0, w=.8)
    fenster(b, x, y - h * .8, 2.6, 5)
    kuppel(b, x, y - h, 4, dach)


def stadt(b, x, y, w, h, seed=1, putz=PUTZ, dach=DACH, tuerme=2):
    """Häusermeer in zwei Reihen, hinten höher und blasser."""
    alt, b.r = b.r, random.Random(seed)
    r = b.r
    for reihe, (hh, blass) in enumerate(((1, .22), (.62, 0))):
        xx = x - w / 2
        while xx < x + w / 2 - 6:
            ww = r.uniform(14, 26)
            mitte = 1 - abs((xx + ww / 2 - x) / (w / 2)) * .5
            f = hell(r.choice(putz), blass)
            haus(b, xx + ww / 2, y, ww, h * hh * mitte * r.uniform(.55, .85), f, r.choice(dach + ['zinnen', 'zinnen', None]))
            xx += ww * r.uniform(.8, 1)
        if reihe == 0:
            for i in range(tuerme):
                minarett(b, x - w / 2 + w * (i + .5 + r.uniform(-.2, .2)) / tuerme, y, h * r.uniform(1, 1.2), r.choice(putz), r.choice(dach))
    b.r = alt


# --- Menschen

def figur(b, x, y, g=1, spiegel=False, haut=0, turban='#c2453a', hemd='#efe3c8', weste=None, hose='#5f7fa8', schaerpe='#d9a63a', bart='#2b1c1c',
          arme=((20, 45), (-15, 10)), beine=(6, -8), knie=(0, 0), kopf=0, blick='ruhig', gewand=False, halten=None, halten_hinten=None, neig=0,
          tuch=False, feder=False, sitzt=False, gy=None):
    """Mensch in Dreiviertelansicht nach rechts, Füße bei (x, y), etwa 112 hoch. Winkel: 0 = nach unten, 90 = nach vorn."""
    h = HAUT[haut] if isinstance(haut, int) else haut
    with b.bei(x, y, g, neig, spiegel):
        hueft = (0, -46) if not sitzt else (0, -16)
        dy = hueft[1] + 46
        schulter_v, schulter_h = (7, -76 + dy), (-8, -76 + dy)

        def arm(s, w, vorn, ding):
            e = polar(s, w[0], 17)
            m = polar(e, w[1], 16)
            f = hemd if vorn else dunkel(hemd, .18)
            if ding and not vorn:
                with b.bei(*m, 1):
                    ding(b)
            schlauch(b, [e, m], 7, 5, h, tief=1.4, w=1)
            schlauch(b, [s, polar(s, w[0], 9), polar(e, w[1], 5)], 11, 9.5, f, tief=2, w=1.1)
            if ding and vorn:
                with b.bei(*m, 1):
                    ding(b)
            b.form(kreis(m[0], m[1], 4.1, n=9), h, tief=1.2, w=1)

        arm(schulter_h, arme[1], False, halten_hinten)
        if sitzt:
            b.form([(-20, -2, 1), (-22, -11), (-8, -19), (10, -18), (25, -9), (22, -1, 1), (4, 1)], hose, tief=4, schraff=2.6)
            b.linie([(-14, -5), (2, -9), (17, -5)], 1)
            b.form([(17, -2, 1), (24, -7), (32, -5), (33, -1, 1)], '#a5402f', tief=1, w=1)
        else:
            for i, (w, k, hx) in enumerate(((beine[1], knie[1], -5), (beine[0], knie[0], 4))):
                p0 = (hx, hueft[1])
                p1 = polar(p0, w, 21)
                p2 = polar(p1, w * .3 + k, 19)
                f = hose if i else dunkel(hose, .2)
                if not gewand:
                    schlauch(b, [p1, p2], 7, 5.5, h, tief=1.4, w=1)
                    b.form([(p0[0] - 7, p0[1], 1), (p1[0] - 8.5, p1[1] - 4), (p1[0] - 6, p1[1] + 7, 1), (p1[0] + 6, p1[1] + 7, 1), (p1[0] + 8.5, p1[1] - 4), (p0[0] + 7, p0[1], 1)], f, tief=3, schraff=2.8)
                b.form([(p2[0] - 5, p2[1] + 5, 1), (p2[0] - 4.5, p2[1] - .5), (p2[0] + 3, p2[1]), (p2[0] + 10, p2[1] + 1), (p2[0] + 14, p2[1] - 3, 1), (p2[0] + 11, p2[1] + 5, 1)], '#a5402f', tief=1.3, w=1)
        if gewand and not sitzt:
            b.form([(-11, -52, 1), (-15, -30), (-18, -4, 1), (-6, -2), (6, -4), (17, -3, 1), (14, -28), (10, -52, 1)], hemd, tief=6, schraff=2.8)
            for q in (-8, 0, 8):
                b.linie([(q * .5, -40), (q, -22), (q * 1.2, -7)], .8)
        b.form([(-12, -80 + dy), (0, -83 + dy), (12, -79 + dy), (13, -64 + dy), (10, -45 + dy, 1), (-10, -45 + dy, 1), (-13, -64 + dy)], hemd, tief=5, schraff=2.6)
        if weste:
            b.form([(-12, -80 + dy, 1), (-3, -82 + dy, 1), (-1, -64 + dy), (-4, -46 + dy, 1), (-11, -45 + dy, 1), (-14, -64 + dy)], weste, tief=2.5, w=1)
            b.form([(6, -82 + dy, 1), (13, -79 + dy, 1), (14, -64 + dy), (11, -46 + dy, 1), (7, -46 + dy, 1), (5, -64 + dy)], weste, tief=2, w=1)
        b.form([(-12, -51 + dy, 1), (0, -49 + dy), (12, -52 + dy, 1), (12, -45 + dy, 1), (0, -42 + dy), (-12, -44 + dy, 1)], schaerpe, tief=2, w=1)
        with b.bei(1, -84 + dy, 1, kopf):
            b.form(rechteck(-4, -4, 8, 8), dunkel(h, .15), tief=0, w=.9)
            b.form([(-8, -14), (-6, -4), (0, 0), (6, -1), (9, -7), (12, -9), (9.5, -13), (9, -18), (0, -21), (-7, -19)], h, tief=2.6, w=1.15)
            b.form(kreis(-5.5, -10, 2, 3, 8), h, tief=.6, w=.8)
            if bart:
                b.form([(-6, -9, 1), (-6, -2), (-1, 5), (5, 5, 1), (9, 0), (9, -5, 1), (6, -6), (2, -4.5), (-2, -8, 1)], bart, tief=1.4, licht=.5)
                b.linie([(3, -5), (7, -6.4), (10, -5)], 1.6, bart)
            b.linie([(4, -3.6), (7.5, -3.6)], .9, '#7a2f2a')
            if blick == 'zu':
                for q in (1.5, 7):
                    b.linie([(q - 1.8, -11), (q, -10), (q + 1.8, -11)], 1, spitz=False)
            else:
                for q in (1.6, 7):
                    b.flaeche(kreis(q, -11.4, 1.9, 2.3 if blick == 'schreck' else 1.7, 8), '#fff8ea')
                    b.flaeche(kreis(q + .6, -11.3, 1, n=6), INK)
                br = {'ruhig': 0, 'boese': 2, 'schreck': -1.6}[blick]
                b.linie([(-.8, -14.6 - br * .3), (3.4, -14.8 + br)], 1.3, bart or INK, spitz=False)
                b.linie([(5.8, -14.8 + br), (9, -14.6 - br * .3)], 1.3, bart or INK, spitz=False)
            if tuch:       # Kopftuch der Piraten und Diebe
                b.form([(-9, -13, 1), (-10, -21), (0, -25), (9, -20), (10, -15, 1), (0, -17)], turban, tief=2.4)
                b.form([(-9, -15, 1), (-17, -12), (-18, -6, 1), (-12, -8), (-9, -11, 1)], turban, tief=1.4, w=1)
            else:
                b.form([(-11, -15), (-14, -22), (-9, -30), (1, -33), (11, -29), (14, -21), (10, -15), (0, -17)], turban, tief=4)
                for p in ([(-11, -17), (-2, -23), (11, -27)], [(-12, -23), (0, -28), (8, -31)], [(-3, -17), (6, -20), (13, -21)]):
                    b.linie(p, .9, dunkel(turban, .6))
                if feder:
                    b.form(kreis(5, -24, 2.6), '#e8bd4a', tief=.8, w=.8)
                    b.form([(5, -26, 1), (3, -36), (9, -43, 1), (10, -34), (6, -26, 1)], '#f4ead2', tief=1, w=.9)
        arm(schulter_v, arme[0], True, halten)


def saebel(b, dreh=120, l=1):
    with b.bei(0, 0, l, dreh):
        b.form([(-2, 5, 1), (0, 14), (3, 26), (11, 40, 1), (0, 34), (-4, 22), (-3.5, 5, 1)], '#d5dde0', tief=1.4, w=1)
        b.linie([(-6, 5), (4, 5)], 2.4, '#d9a63a', spitz=False)
        b.linie([(-1, -4), (-1, 4)], 2.8, '#5a3524', spitz=False)


# --- Tiere

def fisch(b, x, y, g=1, farbe='#a9ccd0', spiegel=False):
    with b.bei(x, y, g, 0, spiegel):
        b.form([(-9, 0, 1), (-17, -7, 1), (-14, 0), (-17, 7, 1)], farbe, tief=0, w=1)
        b.form([(-10, 0), (-3, -7), (7, -6), (13, 0), (7, 6), (-3, 7)], farbe, tief=2.5, w=1.1)
        b.form([(-3, -7, 1), (2, -12), (7, -6, 1)], farbe, tief=0, w=.9)
        b.flaeche(kreis(8, -1.5, 2), '#fff')
        b.flaeche(kreis(8.6, -1.4, 1.1), INK)
        b.linie([(3, -4), (4.5, 0), (3, 4)], .7)


def rochen(b, x, y, g=1):
    with b.bei(x, y, g):
        schlauch(b, [(-10, -10), (-26, -18), (-38, -33), (-52, -34)], 9, 4, '#9aa883', tief=1.6)
        b.form([(-46, -33), (-54, -40), (-65, -37), (-63, -30), (-52, -28)], '#a99a86', tief=2)
        for q in (0, 1):
            b.form([(-24 + q * 14, -10 - q * 7, 1), (-31 + q * 14, -15 - q * 8), (-28 + q * 13, -21 - q * 6, 1), (-17 + q * 14, -13 - q * 6, 1)], '#93a97c', tief=1, w=1)
        b.form([(-26, 0), (-16, -9), (2, -14), (24, -18), (42, -11), (42, 4), (34, 13), (26, 10), (12, 15), (-8, 14), (-22, 8)], '#a3b183', tief=6, schraff=3)
        for px, py, r in ((-15, 1, 5), (-1, -1, 6.5), (24, -11, 6), (8, 9, 5)):
            b.linie(kreis(px, py, r, r * .6, 10), 1.6, '#b06a4a', spitz=False)
            b.linie(kreis(px, py, r * .5, r * .3, 8), 1, '#b06a4a', spitz=False)
        for px, py in ((26, 4), (35, -2)):
            b.form(kreis(px, py, 3.2, 3.6), '#c99a6a', tief=0, w=1)
            b.flaeche(kreis(px, py, 1.4), INK)


def skorpion(b, x, y, g=1, dreh=0, spiegel=False, farbe='#a8492f'):
    with b.bei(x, y, g, dreh, spiegel):
        for i in range(4):
            xx = -11 + i * 7
            for q, k in ((-1, .8), (1, 1)):
                b.linie([(xx, 0), (xx - 3 + i * 2, q * 9 * k - 3), (xx - 7 + i * 4, q * 14 * k + 3)], 2, spitz=False)
                b.linie([(xx, 0), (xx - 3 + i * 2, q * 9 * k - 3)], .9, farbe, spitz=False)
        for i in range(6):
            b.form(kreis(-18 - 11 * math.sin(i * .62), -2 - i * 5.4, 4.6 - i * .35, n=9), farbe, tief=1.4, w=1)
        b.form([(-22, -34, 1), (-17, -40), (-8, -37, 1), (-14, -33)], '#4a2430', tief=1, w=1)
        b.form([(-18, 0), (-10, -7), (6, -7), (15, -3), (15, 4), (4, 7), (-10, 6)], farbe, tief=3.5, schraff=2.3)
        for xx in (-10, -4, 2, 8):
            b.linie([(xx, -6), (xx + 2, 0), (xx, 6)], .9)
        for q in (-1, 1):
            schlauch(b, [(13, q * 3), (22, q * 11), (30, q * 9)], 4, 4.5, farbe, tief=1, w=1)
            b.form([(28, q * 9, 1), (32, q * 14), (43, q * 13, 1), (37, q * 9.5, 1), (43, q * 6, 1), (33, q * 4)], farbe, tief=1.6, w=1.1)
        b.flaeche(kreis(13, -1.5, 1.1), '#ffe08a')
        b.flaeche(kreis(13, 1.8, 1.1), '#ffe08a')


def kobra(b, x, y, g=1, spiegel=False, farbe='#7f9a4a', t=0):
    s = 2 * math.sin(t * 2 * math.pi)
    with b.bei(x, y, g, 0, spiegel):
        for ry, w, dx in ((0, 34, 0), (-9, 27, 2), (-17, 19, 3)):
            b.form(kreis(dx, ry, w, 8.5, 18), farbe, tief=4, schraff=2.6)
            for i in range(6):
                b.linie([(dx - w * .7 + i * w * .28, ry - 5), (dx - w * .66 + i * w * .28, ry + 6)], .7)
        schlauch(b, [(3, -16), (1, -30), (3 + s * .5, -44), (4 + s, -60)], 19, 15, farbe, tief=4, schraff=2.6)
        b.form([(4 + s, -86), (16 + s, -76), (21 + s, -62), (12 + s, -46), (4 + s, -42), (-4 + s, -46), (-13 + s, -62), (-8 + s, -76)], farbe, tief=4, schraff=2.8)
        b.form([(4 + s, -72), (10 + s, -62), (8 + s, -48), (4 + s, -44), (0 + s, -48), (-3 + s, -62)], '#e3cf8a', tief=0, w=.9)
        for i in range(4):
            b.linie([(-1 + s, -64 + i * 5), (9 + s, -64 + i * 5)], .7, spitz=False)
        b.form([(-4 + s, -84), (0 + s, -92), (10 + s, -92), (17 + s, -84), (14 + s, -77), (3 + s, -75)], hell(farbe, .12), tief=2.5)
        for q in (5, 12):
            b.form(kreis(q + s, -85, 2.2), '#ffd84a', tief=0, w=.8)
            b.linie([(q + s, -87), (q + s, -83)], .9, spitz=False)
        b.linie([(14 + s, -78), (21 + s, -75), (25 + s, -78)], 1.1, '#c22f2f', spitz=False)
        b.linie([(21 + s, -75), (25 + s, -73)], 1, '#c22f2f', spitz=False)


def panther(b, x, y, g=1, spiegel=False, farbe='#38323f'):
    with b.bei(x, y, g, 0, spiegel):
        schlauch(b, [(-38, -30), (-56, -34), (-62, -50), (-54, -62)], 6, 4, farbe, tief=1.4, licht=1)
        for px, d in ((-28, -4), (18, 8)):
            schlauch(b, [(px, -24), (px + d, -10), (px + d + 3, -2)], 11, 7, dunkel(farbe, .3), tief=2)
        b.form([(-42, -30), (-32, -42), (-10, -40), (12, -46), (28, -42), (32, -28), (20, -20), (-6, -20), (-28, -16), (-40, -20)], farbe, tief=6, licht=2.4)
        for px, d in ((-34, 6), (24, 12)):
            schlauch(b, [(px, -26), (px + d * .3, -12), (px + d, -3)], 13, 7.5, farbe, tief=2, licht=1.5)
            b.form(kreis(px + d + 3, -2, 7, 3.4), farbe, tief=1, licht=1, w=1)
        b.form([(22, -44), (28, -58), (34, -54), (44, -56), (48, -62), (52, -53), (56, -42), (52, -32), (40, -29), (28, -33)], farbe, tief=4, licht=2)
        for q in (38, 48):
            b.form([(q - 4, -47, 1), (q, -50), (q + 4, -46, 1), (q, -44)], '#f2d64a', tief=0, w=.8)
            b.linie([(q, -49), (q, -45)], 1.2, spitz=False)
        b.form([(38, -39, 1), (46, -42), (54, -39, 1), (51, -31), (42, -31)], '#b8433a', tief=0, w=1)
        for q in (40.5, 51):
            b.form(eckig([(q - 1.8, -40), (q + 1.8, -40), (q, -34)]), '#fff8e6', tief=0, w=.6)
        b.flaeche(kreis(46, -42.5, 2.4, 1.6), '#14101a')


def elefant(b, x, y, g=1, spiegel=False, farbe='#8f8a98', wut=True):
    with b.bei(x, y, g, 0, spiegel):
        for px in (-34, 10):
            b.form(eckig([(px - 9, -40), (px + 9, -40), (px + 8, 0), (px - 9, 0)]), dunkel(farbe, .3), tief=3)
        for px in (-42, 18):
            b.form([(px - 11, -42, 1), (px - 11, -10), (px - 12, 0, 1), (px + 11, 0, 1), (px + 10, -14), (px + 11, -42, 1)], farbe, tief=4, schraff=3)
            for q in (-7, -1, 5):
                b.form(kreis(px + q, -1.5, 2.8, 2.6, 8), '#ded4c4', tief=0, w=.8)
        schlauch(b, [(-52, -62), (-60, -48), (-58, -34)], 4, 2.5, farbe, tief=1)
        b.form([(-54, -50), (-50, -78), (-28, -92), (2, -90), (22, -76), (24, -44), (8, -30), (-28, -28), (-50, -32)], farbe, tief=12, schraff=3.2, w=1.4)
        b.form([(12, -86), (24, -104), (44, -104), (56, -90), (54, -70), (42, -58), (24, -60), (12, -70)], farbe, tief=7, schraff=3, w=1.4)
        b.form([(20, -96), (4, -108), (-12, -98), (-14, -76), (-2, -58), (14, -62), (22, -76)], hell(farbe, .1), tief=6, schraff=3, w=1.3)
        r = [(52, -78), (68, -74), (78, -90), (74, -108), (84, -116)] if wut else [(52, -76), (62, -58), (62, -30), (70, -18)]
        schlauch(b, r, 17, 7, farbe, tief=4)
        for i in range(1, 6):
            p = kurve(r, False)
            q = p[int(len(p) * i / 7)]
            b.linie([(q[0] - 5, q[1] - 1), (q[0] + 4, q[1] + 2)], .8)
        schlauch(b, [(48, -64), (62, -52), (80, -56), (92, -70)], 9, 2, '#f6efd9', tief=2, schatten='#cdb48c')
        b.flaeche(kreis(43, -86, 3.4, 3), '#fff8ea')
        b.flaeche(kreis(44, -85.6, 1.7), '#a02020' if wut else INK)
        b.linie([(36, -93), (48, -89)], 2, spitz=False)


def roch(b, x, y, g=1, spiegel=False, t=0, farbe='#a8663c', kopf='#efe0c0', schnabel='#e3a835'):
    """Der Vogel Roch im Flug."""
    q = math.sin(t * 2 * math.pi)
    with b.bei(x, y, g, 0, spiegel):
        for sp, k in ((1, .85), (-1, 1)):
            f = dunkel(farbe, .22) if sp == 1 else farbe
            s = -30 - q * 20
            b.form([(-2 * sp, -4, 1), (18 * sp, s), (44 * sp, s - 8 * k), (76 * sp, s + 14, 1), (62 * sp, s + 18, 1), (64 * sp, s + 30, 1), (48 * sp, s + 24, 1), (46 * sp, s + 38, 1), (32 * sp, s + 30, 1), (24 * sp, 8, 1), (4 * sp, 10)], f, tief=6, schraff=3, w=1.4)
            for i in range(4):
                b.linie([((20 + i * 11) * sp, s + 6), ((24 + i * 11) * sp, s + 24 + i)], .8)
        b.form([(-6, 14, 1), (-16, 36, 1), (-6, 32, 1), (0, 40, 1), (6, 32, 1), (16, 36, 1), (8, 14, 1)], farbe, tief=3)
        b.form([(-11, -6), (-6, -18), (8, -18), (13, -4), (10, 14), (0, 20), (-9, 14)], hell(farbe, .22), tief=5, schraff=2.6)
        b.form([(-6, -16), (-4, -30), (6, -34), (14, -28), (12, -16), (4, -10)], kopf, tief=3)
        b.form([(11, -30, 1), (22, -27), (23, -16, 1), (17, -21), (11, -20, 1)], schnabel, tief=1.6)
        b.flaeche(kreis(8, -26, 2.2), '#ffd84a')
        b.flaeche(kreis(8.6, -26, 1.1), INK)
        b.linie([(3, -30), (12, -27.5)], 1.5, spitz=False)
        for q2 in (-5, 6):
            b.linie([(q2, 18), (q2 + 1, 27)], 3, spitz=False)
            b.linie([(q2, 18), (q2 + 1, 27)], 1.4, '#e3a835', spitz=False)
            for d in (-4, 1, 6):
                b.linie([(q2 + 1, 27), (q2 + d, 33)], 1.6, spitz=False)


def krake(b, x, y, g=1, farbe='#b8506a', t=0):
    with b.bei(x, y, g):
        for i, (a, l) in enumerate(((-78, 66), (78, 66), (-52, 62), (52, 60), (-26, 50), (26, 52), (-104, 58), (104, 58))):
            w = 7 * math.sin(t * 2 * math.pi + i)
            e = polar((0, -4), a, l)
            m = polar((0, 0), a * .75, l * .55)
            s = 1 if a > 0 else -1
            pts = [(s * 7, -6), (m[0], m[1] + 6 + w * .5), (e[0], e[1] + w), (e[0] + 8 * s, e[1] - 12 + w), (e[0] - 2 * s, e[1] - 16 + w)]
            schlauch(b, pts, 13, 3, dunkel(farbe, .18) if i > 5 else farbe, tief=3)
            P = kurve(pts, False)
            for j in range(2, 8):
                q = P[int(len(P) * j / 9)]
                b.form(kreis(q[0], q[1] + 2, 2.3 - j * .15, n=8), '#f0c4a8', tief=0, w=.6)
        b.form([(-22, -10), (-28, -34), (-20, -58), (0, -68), (20, -58), (28, -34), (22, -10), (0, -2)], farbe, tief=9, schraff=3, w=1.4)
        for q in (-9, 10):
            b.form(kreis(q, -20, 6.4, 7), '#ffeec0', tief=0, w=1.1)
            b.flaeche(kreis(q + 1, -19, 2.2, 4), INK)
            b.linie([(q - 7, -29 if q > 0 else -31), (q + 6, -31 if q > 0 else -27)][::1], 2, spitz=False)
        b.punkte(-18, -58, 34, 24, 9, dunkel(farbe, .4), 1.5)


def krokodil(b, x, y, g=1, spiegel=False, farbe='#6f8a4c', maul=14):
    with b.bei(x, y, g, 0, spiegel):
        b.form([(-58, 0, 1), (-40, -14), (-12, -20), (12, -20), (20, -8), (18, 0, 1)], farbe, tief=5, schraff=2.8)
        for i in range(8):
            xx = -48 + i * 8
            yy = -9 - 11 * math.sin(min(1.57, (i + 1) * .25))
            b.form(eckig([(xx - 4, yy + 2), (xx, yy - 6), (xx + 4, yy + 1)]), dunkel(farbe, .2), tief=0, w=1)
        for px in (-30, 2):
            b.form([(px, -8), (px + 8, -7), (px + 7, 1), (px + 16, 2), (px + 14, 5, 1), (px - 2, 5, 1), (px - 1, 0)], farbe, tief=1.6)
        with b.bei(12, -8, 1, 4):
            b.form([(0, 4, 1), (30, 3), (54, 2, 1), (52, 9), (20, 13), (0, 10, 1)], farbe, tief=2.5)
        with b.bei(12, -10, 1, -maul):
            for i in range(7):
                b.form(eckig([(16 + i * 6, -1), (20 + i * 6, -1), (18 + i * 6, 5)]), '#fff8e6', tief=0, w=.6)
            b.form([(-6, 2, 1), (-4, -11), (6, -15), (14, -8), (40, -7), (54, -9), (58, -4), (56, 0, 1), (10, 1)], farbe, tief=3, schraff=2.6)
            b.form(kreis(6, -12, 4, 4), '#ffd84a', tief=0, w=1)
            b.linie([(6, -15), (6, -9)], 1.5, spitz=False)
            b.flaeche(kreis(53, -7, 1.3), INK)


def kamel(b, x, y, g=1, spiegel=False, farbe='#c99a5c', decke='#b8433a'):
    with b.bei(x, y, g, 0, spiegel):
        for px, d in ((-24, 3), (16, -3), (-30, -2), (22, 3)):
            schlauch(b, [(px, -38), (px + d, -20), (px + d * .5, 0)], 9, 4.5, farbe if px in (-30, 22) else dunkel(farbe, .25), tief=1.8)
            b.form(kreis(px + d * .5 + 1, -1, 5, 2.6), dunkel(farbe, .3), tief=0, w=.9)
        b.linie([(-36, -48), (-43, -36), (-41, -26)], 2.4, spitz=False)
        b.form([(-36, -44), (-30, -58), (-16, -62), (-8, -80), (4, -78), (10, -60), (26, -54), (30, -42), (18, -34), (-20, -34)], farbe, tief=6, schraff=3)
        b.form([(-16, -64, 1), (-6, -80), (4, -78), (12, -58, 1), (12, -40, 1), (-16, -42, 1)], decke, tief=3)
        for i in range(6):
            b.linie([(-15 + i * 5, -41), (-15 + i * 5, -36)], 1.1, '#e3b04b', spitz=False)
        b.linie([(-15, -46), (12, -45)], 1.4, '#e3b04b', spitz=False)
        schlauch(b, [(24, -48), (40, -46), (46, -66), (44, -82)], 14, 9, farbe, tief=3)
        b.form([(38, -84), (44, -94), (56, -92), (66, -84), (64, -78), (50, -78), (42, -78)], farbe, tief=3)
        b.flaeche(kreis(51, -87, 1.7), INK)
        b.linie([(47, -90), (55, -89)], 1.2, spitz=False)
        b.linie([(54, -80), (64, -81)], .9)
        b.form([(42, -92, 1), (38, -98), (45, -95, 1)], farbe, tief=0, w=1)
        b.linie([(58, -92), (60, -78)], 1.1, '#b8433a', spitz=False)


def affe(b, x, y, g=1, spiegel=False, farbe='#8a5a3a'):
    with b.bei(x, y, g, 0, spiegel):
        schlauch(b, [(-8, -8), (-24, -6), (-30, -22), (-22, -30)], 4, 3, farbe, tief=1)
        b.form([(-12, 0, 1), (-14, -14), (-6, -26), (6, -26), (11, -12), (10, 0, 1)], farbe, tief=4, schraff=2.4)
        schlauch(b, [(2, -6), (14, -8), (12, 0)], 7, 5, farbe, tief=1.5)
        for q in (-9, 11):
            b.form(kreis(q, -36, 4), '#e3b48c', tief=0, w=1)
        b.form([(-9, -36), (-6, -46), (4, -48), (12, -42), (12, -32), (4, -25), (-5, -28)], farbe, tief=3)
        b.form([(-2, -36), (2, -41), (8, -41), (12, -37), (12, -30), (5, -27), (-1, -30)], '#e3b48c', tief=0, w=.9)
        for q in (3, 9):
            b.flaeche(kreis(q, -37, 1.4), INK)
        b.linie([(1, -31), (6, -29), (11, -32)], 1, spitz=False)


def moewe(b, x, y, g=1, t=0, farbe='#f4eee0'):
    q = math.sin(t * 2 * math.pi)
    with b.bei(x, y, g):
        b.linie([(-9, -3 - 3 * q), (-4, -4 + q), (0, 0), (4, -4 + q), (9, -3 - 3 * q)], 1.4)


def taube(b, x, y, g=1, t=0, spiegel=False, farbe='#f7f1e4', zweig=False):
    q = math.sin(t * 2 * math.pi)
    with b.bei(x, y, g, 0, spiegel):
        b.form([(-2, -3, 1), (-6, -14 - q * 9), (-1, -24 - q * 11, 1), (7, -14 - q * 6), (8, -3, 1)], dunkel(farbe, .14), tief=2, w=1)
        b.form([(-10, 1, 1), (-24, -4, 1), (-21, 1, 1), (-25, 6, 1), (-9, 6, 1)], farbe, tief=1.4, w=1)
        b.form([(-12, 2), (-4, -5), (8, -5), (13, -10), (19, -9), (20, -4), (14, 3), (4, 8), (-6, 7)], farbe, tief=3, w=1.1)
        b.form([(-7, -2, 1), (-14, -12 - q * 12), (-12, -23 - q * 14, 1), (-3, -15 - q * 9), (5, -2, 1)], farbe, tief=2.4, w=1.1)
        for i in range(3):
            b.linie([(-10 + i * 4, -13 - q * 10 + i * 3), (-5 + i * 3, -4)], .7)
        b.form(eckig([(19, -8), (25, -5.5), (19, -4.5)]), '#e39a35', tief=0, w=.8)
        b.flaeche(kreis(16.5, -6.5, 1.1), INK)
        if zweig:
            b.linie([(23, -5), (28, 1)], 1, '#4f8a4a')


# --- Höhlen

def hand_fels(b, x, y, g=1, farbe='#8d7466', glut=True):
    """Höhle der Diebe: eine zupackende Felsenhand, die Finger bilden das Eingangsgitter."""
    with b.bei(x, y, g):
        b.form([(-62, 0, 1), (-54, -16), (-40, -30), (-26, -50), (-4, -66), (22, -70), (46, -56), (58, -32), (60, -12), (66, 0, 1)], farbe, tief=10, schraff=3, w=1.6)
        b.form([(-10, 0, 1), (-16, -18), (-6, -38), (16, -48), (38, -40), (48, -20), (46, 0, 1)], '#1d1420', tief=0, w=1.4)
        if glut:
            b.schein(16, -16, 17, '#f0a030', .9)
            muenzhaufen(b, 16, -2, 34, 12)
        for fx, fy, l, d in ((-4, -46, 34, 12), (12, -54, 42, 4), (28, -52, 40, -6), (43, -42, 30, -14)):
            with b.bei(fx, fy, 1, d):
                b.form([(-7, -8, 1), (-7.5, l * .4), (-5, l * .86), (0, l), (5, l * .86), (7.5, l * .4), (7, -8, 1)], hell(farbe, .08), tief=4, schraff=2.6, w=1.3)
                b.linie([(-5, l * .32), (0, l * .37), (5, l * .32)], 1)
                b.linie([(-5, l * .62), (0, l * .67), (5, l * .62)], 1)
                b.form([(-3, l * .82, 1), (-3, l * .96), (0, l + 2), (3, l * .96), (3, l * .82, 1), (0, l * .78)], '#d6c3a4', tief=0, w=.8)
        b.form([(-56, -2, 1), (-52, -16), (-38, -28), (-22, -24), (-12, -12), (-14, -3), (-26, -8), (-34, -2, 1)], hell(farbe, .1), tief=4, schraff=2.6, w=1.3)
        b.linie([(-44, -14), (-34, -20), (-24, -16)], .9)


def schaedel_fels(b, x, y, g=1, farbe='#d9cba8', glut=True):
    """Höhle der Piraten: ein riesiger Totenschädel zwischen Rippen."""
    with b.bei(x, y, g):
        for q in (-1, 1):
            for px, h in ((66, 58), (54, 70)):
                schlauch(b, [(q * (px - 6), 2), (q * (px + 6), -h * .5), (q * (px - 6), -h)], 8, 2, dunkel(farbe, .12), tief=2.4)
        b.form([(-40, -36), (-36, -66), (-16, -84), (12, -86), (34, -70), (42, -40), (34, -20), (26, -14, 1), (25, 0, 1), (-24, 0, 1), (-25, -14, 1), (-34, -20)], farbe, tief=10, schraff=3, w=1.6)
        for q in (-17, 18):
            b.form([(q - 11, -36), (q - 2, -46), (q + 10, -41), (q + 10, -29), (q, -24), (q - 10, -28)], '#1d1420', tief=0, w=1.2)
            if glut:
                b.schein(q, -34, 13, '#f0a030', .95)
        b.form(eckig([(0, -30), (6, -17), (1, -19), (-5, -17)]), '#1d1420', tief=0)
        b.form([(-17, 0, 1), (-17, -10), (0, -13), (18, -10), (18, 0, 1)], '#1d1420', tief=0)
        for i in range(6):
            xx = -15 + i * 6
            b.form(rechteck(xx - 2.2, -13, 4.6, 6 + (i % 2)), hell(farbe, .2), tief=1, w=.8)
        b.linie([(10, -84), (15, -70), (9, -62), (14, -53)], 1.1)
        b.linie([(-30, -58), (-22, -62), (-14, -58)], .9)
        gras(b, -20, -80, .7)
