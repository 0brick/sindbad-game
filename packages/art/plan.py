"""Bauteile des Spielplans. Das Programm legt Land, Küste und Seewege selbst und setzt diese Teile darauf (packages/board).

Alle Teile teilen Blickwinkel, Licht und Maßstab: 40 Pixel = 1 Einheit, Kamera 38° von oben, Licht von links vorn.
"""
from modell import *
from bausatz import *
from bausatz import _heller
from motive import schaedelhoehle, handhoehle, spielwuerfel
import wesen as w
from PIL import Image, ImageDraw

N, S_, D = (-.1, .62, .78), 40., 12.
GRUENE = ('#5f9a4a', '#7fb35c'); SAND = '#dfae58'; SANDFELS = '#c58d55'


def Teil(B, H, mass=S_, unten=.32, **o):
    """Durchsichtige Bühne; der Nullpunkt liegt waagrecht mittig, `unten` × H über dem unteren Rand."""
    y = H * (.5 - unten) / mass / math.cos(math.radians(38))
    return Szene(B, H, **{**dict(fein=4, ort=(0, y + D * .6157, D * .788), ziel=(0, y, 0), ortho=H / 2 / mass, hintergrund=0, auslauf=1 - unten, strich=.62, schraffur=.4, sonne=(-.55, .7, .5)), **o})


def _see(s): s.meer(0, '#7fbdbb', '#5a9fa6', amp=.03, freq=1.4)
def _boden(s): s.boden((0, 0, 0), '#fff', art=FAENGER | KEIN_SCHATTEN)


def _sockel(s, rx, rz, f, f2, hoch=.3, seed=0, fels='#a88a62'):
    """Inselsockel: Felskante, darauf bewachsene oder sandige Kuppe."""
    with s.gruppe(k=.14):
        r = random.Random(seed)
        for i in range(9):
            a = i * .698 + r.uniform(-.2, .2); q = r.uniform(.8, 1.05); s.fels((rx * q * math.cos(a) * .8, -.02, rz * q * math.sin(a) * .8), (rx * .29, r.uniform(.12, .22), rz * .3), fels_mat(fels), seed * 10 + i, flaechen=26)
    with s.gruppe(k=.1): s.ell((0, .02, 0), (rx * .92, hoch, rz * .88), M(f, 'gras' if f2 != f else 'sand', f2=f2, s=2.2), d=(KNITTER, .06, 2.4, seed))


def insel_gruen(n):
    s = Teil(128, 112); _see(s); r = random.Random(n * 7 + 1); g, g2 = GRUENE; K = n % 12
    rx, rz = [(1.1, .8), (1.25, .62), (.85, .75), (1.3, .7), (1.0, .8), (1.2, .7), (.95, .7), (1.3, .6), (1.05, .8), (1.15, .75), (.9, .8), (1.2, .65)][K]
    _sockel(s, rx, rz, g, g2, .3, n); m = fels_mat('#7f9a55', '#9fb86c')
    P = lambda x, z, h, i, l=.5: palme(s, (x, .22, z), h, l * (1 if x > 0 else -1), i, wedel=8)
    if K == 0: P(-.35, .1, 1.1, 1); P(.1, -.15, 1.35, 2); P(.5, .15, .95, 3); busch(s, (-.6, .25, .1), .24, 1, g)
    elif K == 1: [busch(s, (x, .22, -.05 + .1 * (i % 2)), .26, i, _heller(g, .9 + .08 * i)) for i, x in enumerate((-.8, -.4, 0, .4))]; P(.8, 0, .9, 4)
    elif K == 2: s.fels((0, .55, -.1), (.5, .75, .45), m, 3); s.fels((.35, .3, .15), (.3, .45, .3), m, 5); busch(s, (-.5, .2, .25), .2, 2, g)
    elif K == 3: s.fels((-.55, .4, -.1), (.35, .6, .35), m, 8); s.fels((.5, .4, -.1), (.35, .7, .35), m, 9); busch(s, (0, .22, .1), .26, 3, g); P(.05, -.2, 1.0, 7)
    elif K == 4: [s.fels((x, .35 + h * .3, z), (.24, h, .24), m, i) for i, (x, z, h) in enumerate(((-.45, 0, .7), (-.1, -.15, .72), (.25, 0, .6), (.55, .1, .5)))]
    elif K == 5: [P(x, z, h, i) for i, (x, z, h) in enumerate(((-.8, .05, .95), (-.4, -.1, 1.15), (0, .1, .95), (.4, -.1, 1.2), (.8, .05, .9)))]
    elif K == 6: s.fels((0, .3, 0), (.6, .5, .5), m, 21); P(-.1, .0, 1.4, 5, .3); busch(s, (.4, .3, .25), .22, 4, g); busch(s, (-.45, .25, .3), .2, 5, g)
    elif K == 7: [busch(s, (r.uniform(-1, 1), .18, r.uniform(-.3, .3)), r.uniform(.16, .28), i, _heller(g, r.uniform(.8, 1.25))) for i in range(8)]
    elif K == 8:
        with s.gruppe(k=.1): s.bez((-.7, .1, 0), (-.1, 1.7, 0), (.65, .1, 0), .26, .3, m, d=(KNITTER, .05, 3, 0))
        busch(s, (-.7, .2, .3), .22, 1, g); busch(s, (.75, .2, .25), .24, 2, g)
    elif K == 9: s.fels((-.35, .35, -.15), (.4, .6, .4), m, 31); P(.35, 0, 1.2, 9, .7); P(.6, .15, .9, 10, .8); busch(s, (0, .2, .3), .24, 6, g)
    elif K == 10: [s.kap((x, .2, z), (x * 1.1, 1.0 + h, z), .07, .04, '#8a6a45') or busch(s, (x * 1.1, 1.0 + h, z), .3, i, _heller(g, .95 + .1 * i)) for i, (x, z, h) in enumerate(((-.35, 0, .0), (.1, -.15, .3), (.45, .1, -.1)))]
    else: s.fels((.0, .25, -.05), (.95, .3, .35), m, 40); [s.fels((-.7 + .35 * i, .5 + .12 * (i % 2), -.05), (.13, .35, .13), m, 41 + i) for i in range(5)]; busch(s, (-.2, .25, .35), .2, 7, g)
    return s


def vulkan(n):
    s = Teil(128, 128); _see(s); g, g2 = GRUENE; _sockel(s, 1.15, .8, g, g2, .26, 50 + n)
    with s.gruppe(k=.06): s.dreh((0, .05, -.05), [(.9, 0), (.55, .45), (.33, .95), (.3, 1.05), (.2, .95)] if n < 2 else [(1.0, 0), (.7, .35), (.45, .7), (.4, .8), (.28, .68)], M('#9a6a48', 'fels', f2='#b9835a', s=2.2), d=(FALTEN, .05, 9, 0, 1))
    h = 1.0 if n < 2 else .74
    with s.gruppe(KEIN_SCHATTEN): s.zyl((0, h - .08, -.05), .22 if n < 2 else .3, .24 if n < 2 else .3, .08, M('#ffb52e', leucht=1.1))
    with s.gruppe(): s.bez((.12, h - .02, .15), (.3, h * .6, .4), (.32, .25, .68), .05, .09, M('#f0762a', leucht=.8), flach=.6)
    for i, x in enumerate((-.75, .75, -.4)): busch(s, (x, .15, .3 + .1 * (i == 2)), .22, i, g)
    palme(s, (.85, .18, .05), .9, .4, 3, wedel=8); return s


def rauch(t):
    s = Teil(80, 96, unten=.04, strich=.55); r = random.Random(3)
    with s.gruppe(KEIN_SCHATTEN, k=.12):
        for i in range(8):
            u = (i / 8 + t) % 1; g = math.sin(math.pi * min(1, u * 1.02) ** .8); s.ell((.3 * math.sin(i * 2.4) * u + .3 * u, .06 + 2.0 * u, .3 * math.cos(i * 2.4) * u), (.02 + .36 * g, .02 + .3 * g, .02 + .3 * g), M(('#b9aebf', '#a59ab0', '#cbc0c8')[i % 3], 'flecken', f2='#d6cdd2', s=2.5, schraff=.3), d=(KNITTER, .07 * g, 4, i))
    return s


def insel_gelb(n):
    """Kleiner Hafen der bekannten Welt auf eigener Insel, ockergelb wie auf dem Brett."""
    s = Teil(136, 136, unten=.28); _see(s); _sockel(s, 1.1, .8, SAND, SAND, .24, 70 + n, SANDFELS); _bau(s, n, .2); return s


def _bau(s, n, y):
    a, b, c = '#e9a94c', '#f0bd62', '#d98a3c'; K = n % 6
    if K == 0: haus(s, (0, y, 0), (.5, .42, .4), a, 8, 5, tuer=True); kuppel(s, (0, y + .86, 0), .42, c, 'spirale', b); minarett(s, (.62, y, -.15), 1.5, .11, b, c); haus(s, (-.6, y, .2), (.2, .24, .2), b, -10, 6)
    elif K == 1: haus(s, (0, y, -.05), (.55, .34, .4), a, -6, 5); haus(s, (0, y + .66, -.05), (.34, .24, .28), b, -6, 6); kuppel(s, (0, y + 1.16, -.05), .28, c, 'raute', b); [kuppel(s, (x, y + .68, .1), .16, c) for x in (-.4, .4)]; minarett(s, (-.72, y, .1), 1.15, .09, b, c)
    elif K == 2: haus(s, (0, y, 0), (.58, .36, .42), a, 4, 5, zinne=.14, tuer=True); haus(s, (.12, y + .7, -.1), (.24, .3, .24), b, 4, 6, zinne=.12); haus(s, (-.68, y, .2), (.2, .2, .2), b, 0, 6)
    elif K == 3:
        with s.gruppe(): s.dreh((0, y, 0), [(.62, 0), (.6, .4), (.5, .75)], M(a, 'fenster', f2='#5a3a30', s=4, par=.7))
        kuppel(s, (0, y + .7, 0), .5, c, 'laengs', b, RUND); haus(s, (.62, y, .25), (.2, .2, .18), b, 20, 6); palme(s, (-.8, y, .1), .9, -.3, 1, wedel=8)
    elif K == 4: [haus(s, (x, y, z), (.24, h, .22), f, q, 6) for x, z, h, f, q in ((-.45, .1, .3, a, 5), (0, -.1, .5, b, -6), (.45, .1, .34, a, 8))]; kuppel(s, (0, y + 1.0, -.1), .24, c, 'zacken', b); kuppel(s, (-.45, y + .6, .1), .2, c); kuppel(s, (.45, y + .68, .1), .2, c, 'spirale', b)
    else: minarett(s, (0, y, -.1), 1.7, .16, b, c, 'streifen', a); haus(s, (-.4, y, .1), (.28, .3, .26), a, 10, 6, tuer=True); kuppel(s, (-.4, y + .6, .1), .24, c, 'laengs', b); haus(s, (.45, y, .12), (.25, .22, .22), a, -8, 6, zinne=.1)


def hafen_gelb(n):
    """Kleiner Hafen am Festland: Haus mit Kuppel, Palmen und Steg nach vorn; Wasser und Strand zeichnet das Programm."""
    s = Teil(160, 136, unten=.3); _boden(s); _bau(s, n + 1, .0); palme(s, (.95, 0, .15), .95, .3, n, wedel=8); palme(s, (1.15, 0, -.1), 1.1, .4, n + 3, wedel=8); s.fels((-1.1, 0, .35), (.18, .12, .15), fels_mat(SANDFELS), n)
    return s


def steg():
    s = Teil(72, 72, unten=.5); h = holz('#c9964f', 9)
    with s.gruppe(): s.box((0, .16, 0), (.2, .025, .8), h)
    for z in (-.7, -.2, .3, .75):
        for x in (-.2, .2): s.zyl((x, -.02, z), .04, .04, .32, '#9a6a3a')
    return s


def insel_piraten(n):
    s = Teil(136, 120, unten=.36); _see(s); k = M('#cdb365', 'flecken', f2='#b39a4c', s=2); q = (-1, 1)[n % 2]
    with s.an((0, .0, 0), (0, q * (10 + 8 * (n % 3)), (0, 8, -12, 16)[n % 4]), (1, .95, 1.05, .9)[n % 4]):
        with s.gruppe(k=.1):
            s.ell((0, .72, -.2), (.82, .68, .78), k, d=(KNITTER, .03, 3, n)); s.ell((0, .26, .3), (.55, .34, .42), k); s.ell((.42, .44, .38), (.22, .15, .16), k); s.ell((-.42, .44, .38), (.22, .15, .16), k)
            for x in (.29, -.29): s.ell((x, .62, .56), (.19, .18, .26), '#33241c', op='weg', k=.04)
            for x in (.06, -.06): s.ell((x, .38, .7), (.055, .1, .16), '#33241c', op='weg', k=.02)
            s.ell((0, .15, .5), (.37, .1, .2), '#33241c', k=.005)
            for i in range(6): s.box(((i - 2.5) * .12, .17, .68 - .012 * (i - 2.5) ** 2), (.05, .085, .04), '#e6d9a0', rund=.03, k=.005)
    s.fels((-.85, .0, .35), (.25, .15, .2), fels_mat('#a89a5a'), n); s.fels((.8, .0, .4), (.2, .12, .2), fels_mat('#a89a5a'), n + 5); palme(s, (.8 * q, .15, -.1), .8, .4 * q, n, wedel=8); busch(s, (-.7 * q, .1, .1), .18, n, GRUENE[0])
    return s


def insel_ungeheuer(n):
    """Größere grüne Insel mit freier Kuppe, auf der die Figur des Ungeheuers steht."""
    s = Teil(168, 128, unten=.4); _see(s); g, g2 = GRUENE; _sockel(s, 1.6, 1.0, g, g2, .24, 90 + n); m = fels_mat('#7f8f55', '#9fae6c'); r = random.Random(n)
    for i in range(5): x = (-1.25, -1.05, 1.1, 1.3, .9)[i]; s.fels((x, .2, r.uniform(-.45, 0)), (.18, r.uniform(.3, .6), .18), m, n * 5 + i)
    for i in range(4): busch(s, ((-1.0, 1.1, -.6, .7)[i], .15, (.4, .35, -.5, -.55)[i]), .2, i, g)
    if n % 2: palme(s, (-1.2, .15, .1), .95, -.4, n, wedel=8)
    else: palme(s, (1.25, .15, .1), .95, .4, n, wedel=8)
    return s


def stadt_teil(name):
    """Häuser und Paläste einer großen Stadt; Hafenbecken und roter Bogen kommen vom Programm."""
    s = Teil(320, 224, unten=.22); _boden(s)
    if name == 'basra':
        stadt(s, (0, 0, -.55), 3.1, 1.0, 11, ('#f0dc9c', '#e8c574', '#f6eabc', '#dda35e'), ('#e8923c', '#3f9a9a', '#cf5a7a', '#e6b13c', '#4f9a5a'), .95, 24, 5); haus(s, (0, 0, -.7), (.62, .85, .5), '#f3e0a0', 0, 4, zinne=.16); kuppel(s, (0, 1.72, -.7), .58, '#3f9a9a', 'spirale', '#8fd0c4')
        kuppel(s, (-1.7, 1.3, -.8), .5, '#e8823c', 'laengs', '#f4b862'); kuppel(s, (1.75, 1.2, -.75), .46, '#cf5a7a', 'punkte', '#f0a0b0'); minarett(s, (-.95, 0, -.4), 2.6, .15, '#f6eabc', '#4f9a5a', 'streifen', '#dda35e'); minarett(s, (1.0, 0, -.45), 2.9, .15, '#f6eabc', '#e8823c')
        [palme(s, (x, 0, z), 1.0, .3, i, wedel=8) for i, (x, z) in enumerate(((-3.2, .5), (-2.8, .75), (3.0, .6), (3.3, .3), (2.5, .85)))]
    elif name == 'bur':
        [haus(s, (x, 0, z), (.42, h, .38), f, q, 5, zinne=.14) for x, z, h, f, q in ((-2.4, -.7, 1.3, '#d9853f', 6), (-1.6, -.95, 1.55, '#e0964a', -4), (2.5, -.7, 1.45, '#d9853f', -6), (1.75, -1.0, 1.2, '#e0964a', 5), (-2.9, .1, .75, '#e8c574', 8), (3.0, .1, .7, '#d9853f', 0))]
        haus(s, (0, 0, -.7), (1.05, .75, .6), '#a9cfc0', 0, 4.4, zinne=.2); kuppel(s, (0, 1.5, -.7), .95, '#3fa08c', 'schuppen', '#7fcab0', RUND); kuppel(s, (0, 2.42, -.7), .26, '#e8b13c'); [kuppel(s, (x, 1.5, -.25), .26, '#cf4a64', 'punkte', '#f0a0b0') for x in (-.95, .95)]
        [haus(s, (x, 0, .25), (.33, h, .3), '#ecdc92', q, 6) for x, h, q in ((-1.7, .5, 5), (-1.0, .36, -6), (1.05, .36, 6), (1.75, .5, -5))]; kuppel(s, (1.75, 1.0, .25), .28, '#b8487a', 'raute', '#e08aa8'); minarett(s, (-3.3, 0, -.4), 2.3, .14, '#7f86b0', '#4f9a5a')
        [palme(s, (x, 0, z), 1.0, .3, i, wedel=8) for i, (x, z) in enumerate(((2.4, .75), (2.8, .9), (3.3, .8), (-2.4, .8)))]
    elif name == 'souan':
        haus(s, (0, 0, -.6), (1.3, .7, .55), '#7fbfae', 0, 4.2, zinne=.18); [haus(s, (x, 0, -.5), (.34, 1.15, .34), '#8fc9ba', 0, 5, zinne=.14) for x in (-1.6, 1.6)]; [kuppel(s, (x, y, z), r, f, m, f2) for x, y, z, r, f, m, f2 in ((0, 1.42, -.6), (-.85, 1.42, -.5), (.85, 1.42, -.5), (-1.6, 2.3, -.5), (1.6, 2.3, -.5)) for r, f, m, f2 in (((.55, '#e8923c', 'laengs', '#f4c06a') if x == 0 else (.27, '#cf4a64', 'punkte', '#f0a0b0')),)] if False else None
        kuppel(s, (0, 1.42, -.6), .58, '#e8923c', 'laengs', '#f4c06a'); [kuppel(s, (x, 1.42, -.45), .27, '#cf4a64', 'punkte', '#f0a0b0') for x in (-.9, .9)]; [kuppel(s, (x, 2.32, -.5), .34, '#e8923c', 'spirale', '#f4c06a') for x in (-1.6, 1.6)]
        [minarett(s, (x, 0, z), h, .15, '#e9ecdf', '#6f86c0', 'streifen', '#a9b6cf') for x, z, h in ((-2.5, -.3, 2.5), (2.5, -.3, 2.7))]; [haus(s, (x, 0, z), (.36, h, .32), f, q, 6) for x, z, h, f, q in ((-2.9, .35, .45, '#8f9fce', 8), (-2.0, .4, .4, '#e9ecdf', -5), (2.0, .4, .42, '#8f9fce', 6), (2.95, .35, .5, '#e9ecdf', -8), (-1.0, .35, .3, '#cfe0d2', 0), (1.0, .35, .3, '#cfe0d2', 0))]
        [brillant(s, (x, y, z), r) for x, y, z, r in ((0, .42, .2, .3), (-2.0, 1.02, .4, .16), (2.0, 1.06, .4, .16))]; [palme(s, (x, 0, .8), .95, .3, i, wedel=8) for i, x in enumerate((-3.3, -2.5, 3.2))]
    elif name == 'ayr':
        haus(s, (0, 0, -.7), (1.7, .6, .75), '#ecd37a', 0, 4.6, zinne=.16); s.box((0, 1.24, -.6), (1.25, .05, .45), M('#5fa85a', 'gras', f2='#7fc06a', s=3)); [busch(s, (-.9 + .45 * i, 1.35, -.6 + .15 * (i % 2)), .2, i, '#4f9a4a') for i in range(5)]
        [haus(s, (x, 0, -.3), (.38, .95, .38), '#f0dc92', 0, 5, zinne=.14) for x in (-1.75, 1.75)]; [krug(s, (x, 1.98, -.3), .75, '#f1ead8', band='#c84a4a') for x in (-1.75, 1.75)]; krug(s, (0, 1.2, -1.2), 1.3, '#f1ead8', band='#c84a4a')
        [minarett(s, (x, 0, z), 2.3, .13, '#ecd37a', '#cf4a4a', 'streifen', '#c98a4a') for x, z in ((-2.6, -.6), (2.6, -.6))]; [haus(s, (x, 0, .35), (.34, h, .3), f, q, 6) for x, h, f, q in ((-2.8, .42, '#b06a45', 6), (-2.0, .32, '#ecd37a', -5), (2.05, .32, '#ecd37a', 6), (2.85, .45, '#b06a45', -6))]
        [palme(s, (x, 0, z), 1.0, .3, i, wedel=8) for i, (x, z) in enumerate(((-3.3, .5), (-3.0, .85), (3.2, .6), (0, .5)))]
    else:
        f = '#b9793f'; haus(s, (0, 0, -.7), (.9, .85, .6), f, 0, 4.4, zinne=.24); [s.kap((x, 1.6, -.3), (x * 1.3, 2.5, -.1), .1, .01, M('#f1e6cc', glanz=.4)) for x in (-.8, .8)]; kuppel(s, (0, 1.75, -.7), .5, '#e8b13c', 'schuppen', '#f4d06a'); s.platte((0, .55, -.08), [(-.26, -.35), (.26, -.35), (.36, .1), (.3, .4), (-.3, .4), (-.36, .1)], .03, '#5a3826')
        [haus(s, (x, 0, z), (.42, h, .38), g, q, 5, zinne=.18) for x, z, h, g, q in ((-1.6, -.5, .7, '#c98a4c', 5), (1.6, -.5, .75, '#c98a4c', -5), (-2.4, -.2, .5, f, 8), (2.4, -.2, .5, f, -8), (-1.2, .3, .3, '#d69a5c', -4), (1.2, .3, .3, '#d69a5c', 4))]; minarett(s, (2.9, 0, -.6), 2.1, .16, f, '#c84a4a'); minarett(s, (-2.9, 0, -.6), 1.8, .16, f, '#e8b13c')
        with s.an((-2.2, 0, .75), (0, 35, 0), .42): w.elefant(s, 0, '#a59aa0')
        [stosszahn(s, (x, 0, .75), (x * 1.25, .5, .8), (x * 1.02, 1.0, .75), .09) for x in (-.5, .5)]; [palme(s, (x, 0, z), 1.1, .3, i, wedel=8) for i, (x, z) in enumerate(((-3.3, .3), (3.3, .4), (2.8, .8)))]; [busch(s, (x, 0, .7), .3, i, '#4f8f45') for i, x in enumerate((-3.0, 1.9, 2.4))]
    return s


def hoehle(art):
    s = Teil(280, 224, unten=.36); 
    if art == 'piraten': _see(s); schaedelhoehle(s, (0, 0, -.2), 1.25, True)
    else: _see(s); _sockel(s, 2.5, 1.45, SAND, SAND, .22, 7, SANDFELS); handhoehle(s, (.1, .05, .15), 1.08); [s.fels((x, .1, z), (.35, .3, .3), fels_mat(SANDFELS), i) for i, (x, z) in enumerate(((-2.2, .3), (2.2, .2), (1.9, .9)))]; palme(s, (2.2, .2, -.5), 1.2, .3, 2, wedel=8)
    return s


def klippe(n):
    s = Teil(136, 96, unten=.3); _boden(s); r = random.Random(n + 40)
    for i in range(4): x = -.95 + i * .62 + r.uniform(-.1, .1); s.fels((x, .1, r.uniform(-.12, .12)), (.42, r.uniform(.25, .62), .3), fels_mat(SANDFELS, '#dba568'), n * 7 + i, flaechen=28)
    return s


def seefels(n):
    s = Teil(56, 56, unten=.38); _see(s); r = random.Random(n + 9); [s.fels((x, .02, z), (g, g * r.uniform(1, 1.8), g), fels_mat('#c07f52', '#d99c68'), n * 3 + i) for i, (x, z, g) in enumerate(((0, 0, .26), (.28, .12, .15), (-.22, .15, .12))[:3 - n % 2])]
    return s


def gewaechs(art, n):
    s = Teil(*{'palmen': (136, 104), 'dschungel': (136, 104), 'busch': (56, 48), 'kaktus': (48, 56)}[art], unten=.22); _boden(s); r = random.Random(n + 3); g = GRUENE[0]
    if art == 'palmen': [palme(s, (x, 0, z), r.uniform(1.0, 1.5), .35 if x > 0 else -.35, n * 5 + i, wedel=9) for i, (x, z) in enumerate(((0, 0), (.45, .2), (-.45, .15), (.15, .35))[:n])]
    elif art == 'busch': [busch(s, (x, .02, z), q, i + n, _heller(g, .85 + .12 * i)) for i, (x, z, q) in enumerate(((0, 0, .28), (.32, .1, .18), (-.3, .12, .2))[:1 + n])]
    elif art == 'kaktus':
        m = M('#5f8f4f', 'laengs', f2='#7fae62', s=10)
        with s.gruppe(k=.05): s.kap((0, 0, 0), (0, .75, 0), .11, .1, m); s.bez((.05, .35, 0), (.38, .32, 0), (.34, .62, 0), .07, .06, m); s.bez((-.05, .45, 0), (-.34, .44, 0), (-.3, .72 if n == 1 else .6, 0), .065, .05, m)
        if n == 2: s.ell((0, .86, 0), .07, '#d9486a')
    else:
        for i in range(9): x, z = r.uniform(-1.05, 1.05), r.uniform(-.4, .45); s.kap((x, 0, z), (x, .45, z), .05, .04, '#6b4a30'); busch(s, (x, r.uniform(.45, .8), z), r.uniform(.28, .4), i + n * 9, _heller('#5f9a48', r.uniform(.75, 1.25)))
        if n % 2: palme(s, (r.uniform(-.6, .6), 0, -.3), 1.6, .3, n, wedel=9)
    return s


def beiwerk(art):
    s = Teil(136, 104, unten=.28); _boden(s)
    if art == 'karawane':
        for x, q in ((-.75, .5), (.65, .5)):
            with s.an((x, 0, 0), (0, 0, 0), q): w.kamel(s, x)
        mensch(s, (-.05, 0, .35), 80, .5, hemd='#5f86b0', rock='#5f86b0', hut='turban', hutfarbe='#efe6d2')
    elif art == 'zelte':
        for x, z, f in ((-.6, 0, ROT), (.55, .1, '#3f6fa0')):
            with s.gruppe(): s.dreh((x, 0, z), [(.52, 0), (.44, .38), (.05, .85)], M('#f0e2c0', 'laengs', f2=f, s=7)); 
            with s.gruppe(OHNE_TUSCHE): s.platte((x, 0, z + .42), [(-.14, 0), (.14, 0), (0, .42)], .06, '#3a2430', rot=(-18, 0, 0))
        s.kap((-.02, 0, .4), (.03, .35, .42), .02, .02, HOLZ)
    elif art == 'oase': s.ell((0, .0, .1), (1.0, .03, .5), M('#5fb0b8', glanz=.6)); [palme(s, (x, 0, z), h, l, i, wedel=9) for i, (x, z, h, l) in enumerate(((-.8, -.1, 1.2, -.3), (-.4, -.35, 1.4, .2), (.75, -.2, 1.3, .4), (.95, .15, 1.0, .4)))]; busch(s, (.3, 0, -.4), .22, 1, GRUENE[0])
    elif art == 'ruine':
        for i, (x, h) in enumerate(((-.8, 1.0), (-.35, .55), (.15, 1.15), (.65, .8))): s.zyl((x, 0, -.1), .13, .12, h, M('#e6cf9c', 'laengs', f2='#cdb27c', s=10)); s.box((x, h, -.1), (.17, .05, .17), '#e6cf9c')
        s.box((-.1, 1.22, -.1), (.42, .06, .17), '#dcc28c', rot=(0, 0, 3)); s.zyl((.2, .1, .45), .11, .11, .6, '#dcc28c', rot=(0, 20, -90))
    else:
        r = random.Random(4)
        with s.gruppe(k=.12): [s.ell((x, .0, z), (g, g * .5, g * .5), M(SAND, 'sand', f2=_heller(SAND, 1.1), s=2)) for x, z, g in ((-.5, 0, .7), (.5, .15, .6), (.05, -.2, .6))]
    return s


ZIERSCHIFFE = {'stern': 1, 'halbmond': 2, 'kreuz': 3, 'rad': 4, 'totenkopf': 5, 'kralle': 6}
def zierschiff(art):
    s = Teil(112, 112, 30, unten=.3); _see(s); dhau(s, (0, -.06, 0), (0, 24, 0), .92, wappen=ZIERSCHIFFE[art], segel='#33303f' if art == 'totenkopf' else '#f6efdc', wappenfarbe={'stern': '#e0932c', 'totenkopf': '#efe6d2'}.get(art, ROT), holzfarbe='#6b4030'); return s


def meerestier(art, t):
    s = Teil(112, 80, unten=.4); s.meer(0, '#7fbdbb', '#5a9fa6', amp=.03, freq=1.4); q = math.sin(6.283 * t)
    if art == 'wal':
        with s.an((0, -.12 + .05 * q, 0), (0, -28, 2 * q), .62): w.wal(s, 6.283 * t)
    else:
        for i, x in enumerate((-.6, .35)):
            u = (t + .5 * i) % 1; y = -.55 + 1.25 * math.sin(math.pi * min(1, u * 1.6)) if u < .625 else -.8
            with s.an((x + .5 * u, y, .1 * i), (0, 0, 0), 1): w.fisch(s, (0, 0, 0), .7, '#6f9ab0', '#dfeaea', 60 - 200 * min(1, u * 1.6) * .6)
    return s


# ---------------------------------------------------------------- Nahtlose Flächen
def _rausch(B, H, zelle, seed):
    """Kachelbares weiches Rauschen, −1 … 1."""
    r = np.random.default_rng(seed); fy, fx = np.fft.fftfreq(H)[:, None], np.fft.fftfreq(B)[None]
    x = np.fft.ifft2(np.fft.fft2(r.normal(size=(H, B))) * np.exp(-(fx ** 2 + fy ** 2) * (zelle * 2.2) ** 2)).real; return x / np.abs(x).max()


def flaeche(art, t=0, G=256, f=2):
    """Kachel als RGBA; Wasser bewegt sich im Kreis durch zwei Rauschfelder und schließt nahtlos."""
    n = G * f; T = 6.283 * t; c, q = math.cos(T), math.sin(T)
    if art == 'wasser':
        a = _rausch(n, n, 46 * f, 1) + .45 * (_rausch(n, n, 22 * f, 2) * c + _rausch(n, n, 22 * f, 3) * q); stufen, farben = (-.42, .1, .55), ('#5398a1', '#579ca4', '#5ba0a7', '#61a5ab')
    elif art == 'sand': a = _rausch(n, n, 34 * f, 11) + .35 * _rausch(n, n, 12 * f, 12); stufen, farben = (-.45, .15, .6), ('#e7b456', '#eab95c', '#edbe63', '#f0c36b')
    else: a = _rausch(n, n, 30 * f, 21) + .5 * _rausch(n, n, 11 * f, 22); stufen, farben = (-.45, .05, .5), ('#78a84c', '#7dad50', '#83b255', '#89b85b')
    b = np.array([rgb(x) for x in farben])[np.digitize(a, stufen)] * 255
    im = Image.new('L', (n * 3, n * 3)); d = ImageDraw.Draw(im); r = random.Random(5)                    # Tuschestriche über den Rand hinaus, danach falten
    def strich(p, w):
        for dx in (0, n, 2 * n):
            for dy in (0, n, 2 * n):
                for i in range(len(p) - 1): u = i / (len(p) - 1); d.line([(p[i][0] + dx, p[i][1] + dy), (p[i + 1][0] + dx, p[i + 1][1] + dy)], 255, max(1, round(w * f * (.4 + math.sin(math.pi * u)))))
    if art == 'wasser':
        for i in range(17):
            x, y, l, ph = r.uniform(0, n), r.uniform(0, n), r.uniform(9, 24) * f, r.uniform(0, 6.28); x += 3 * f * math.sin(T + ph); g = .5 + .5 * math.sin(T + ph * 2)
            strich([(x + (u / 14 - .5) * l * (.6 + .6 * g), y + 1.7 * f * math.sin(u * .9 + ph)) for u in range(15)], .9)
    elif art == 'sand':
        for i in range(15): x, y = r.uniform(0, n), r.uniform(0, n); strich([(x + u * f * 1.0, y - 2.2 * f * math.sin(u / 5)) for u in range(r.randint(5, 13))], .7)
        for i in range(40): x, y = r.uniform(0, n), r.uniform(0, n); strich([(x, y), (x + f, y + .4 * f), (x + 1.6 * f, y)], .7)
    else:
        for i in range(34):
            x, y = r.uniform(0, n), r.uniform(0, n)
            strich([(x + u * f * 1.1 + 1.4 * f * math.cos(u * 1.9), y + 2.4 * f * math.sin(u * 1.9) - .15 * u * f) for u in range(r.randint(8, 17))], .8)
    m = np.asarray(im).reshape(3, n, 3, n).max((0, 2))[..., None] / 255.; ink = np.array(rgb({'wasser': '#3f7f8c', 'sand': '#c8903f', 'dschungel': '#57823a'}[art])) * 255
    return np.ascontiguousarray(np.dstack([b * (1 - m) + ink * m, np.full((n, n), 255.)]).astype(np.uint8))


# ================================================================ Zeichen auf dem Plan
import zeichen as z
from pinsel import Bild, kreis, eckig, rechteck, INK
BOGEN = (68, 90)                                                                    # Innen- und Außenradius in Pixeln


def hafenbogen(name, oben):
    """Roter Halbkreis um das Hafenbecken, Mitte = Bildmitte. `oben`: Bogen über statt unter der Mitte."""
    b = Bild(200, 200, 3, zitter=.03); (r, R), q = BOGEN, -1 if oben else 1; k = lambda rad, a0=6, a1=174: [(100 + rad * math.cos(math.radians(a)), 100 + q * rad * math.sin(math.radians(a))) for a in np.linspace(a0, a1, 40)]
    b.form(eckig(k(R, 0, 180) + k(r, 0, 180)[::-1]), '#d8383c', tief=0, w=2.6); b.linie(k(R - 3.4, 2, 178), 1.6, '#f07a68', spitz=False); b.linie(k(r + 3, 2, 178), 1.6, '#a82434', spitz=False)
    for a in (0, 180): x = 100 + (r + R) / 2 * math.cos(math.radians(a)); b.form(kreis(x, 100, 13.5, n=20), '#f0c24a', tief=0, w=2.2); b.form(kreis(x, 100, 7.5, n=16), '#d8383c', tief=0, w=1.4)
    d = min(15, 118 / max(1, len(name) - 1)) if name else 0
    for i, c in enumerate(name):
        w_ = (i - (len(name) - 1) / 2) * d; m = (r + R) / 2
        with b.bei(100 + m * math.sin(math.radians(w_)), 100 + q * m * math.cos(math.radians(w_)), 1, -w_ if q > 0 else w_): b.text(0, 6.2, c, 17.5, '#fff3d6', schrift='Nimbus Roman')
    return b


def kompassrose():
    b = Bild(160, 176, 3, zitter=.05); b.form(kreis(80, 96, 56, n=40), '#f3e2ba', tief=0, w=2.2); b.linie(kreis(80, 96, 50, n=40) + kreis(80, 96, 50, n=40)[:1], 1.6, '#c98a2a', spitz=False); b.linie(kreis(80, 96, 33, n=36) + kreis(80, 96, 33, n=36)[:1], 1.4, '#c98a2a', spitz=False)
    for i in range(32): a = i * math.pi / 16; b.linie([(80 + 50 * math.cos(a), 96 + 50 * math.sin(a)), (80 + (45 if i % 4 else 42) * math.cos(a), 96 + (45 if i % 4 else 42) * math.sin(a))], 1.3, '#8a5a2a', spitz=False)
    for i, (l, f, h) in [(j, (40, '#3f8a8f', '#8fc6bd')) for j in (1, 3, 5, 7)] + [(j, (64, '#c2383a', '#f0c24a')) for j in (0, 2, 4, 6)]:
        a = i * math.pi / 4 - math.pi / 2; p = lambda r, w_: (80 + r * math.cos(a + w_), 96 + r * math.sin(a + w_)); q = 13 if l > 50 else 10
        b.form(eckig([(80, 96), p(q, -math.pi / 4), p(l, 0)]), h, tief=0, w=1.4); b.form(eckig([(80, 96), p(q, math.pi / 4), p(l, 0)]), f, tief=0, w=1.4)
    b.form(kreis(80, 96, 6, n=16), '#f0c24a', tief=0, w=1.5); b.text(80, 25, 'N', 26, INK, schrift='Nimbus Roman', rand=('#f3e2ba', 5)); return b


def seeweg(art):
    if art == 'pfeil': b = Bild(32, 32, 3, zitter=0); b.flaeche(eckig([(29, 16), (6, 5), (11, 16), (6, 27)]), '#23407a'); return b
    b = Bild(16, 16, 3, zitter=0); b.flaeche(kreis(8, 8, 4.6, n=20), '#23407a'); return b


def preisschild():
    """Pergamentfähnchen; Ware und Preis setzt das Programm. Strecken mit border-image-slice 12 20."""
    b = Bild(128, 40, 3, zitter=.06); b.form(eckig([(4, 5), (124, 5), (118, 20), (124, 35), (4, 35), (10, 20)]), '#f3e2ba', tief=0, w=2); b.linie([(14, 9.5), (114, 9.5)], 1.2, '#d3ae6a', spitz=False); b.linie([(14, 30.5), (114, 30.5)], 1.2, '#d3ae6a', spitz=False); return b


def erzaehlort():
    """Taubensymbol: In dieser Stadt kann man Abenteuer erzählen."""
    b = Bild(72, 64, 3, zitter=.05)
    with b.bei(36, 32, 1.35): z.taube(b, '#f6ead2')
    return b


def rand_ecke():
    """Eckbeschlag des Planrands, links oben; für die anderen Ecken drehen."""
    b = Bild(96, 96, 3, zitter=.03); b.form([(2, 2, 1), (94, 2, 1), (88, 14, 1), (62, 17), (44, 26, 1), (26, 44, 1), (17, 62), (14, 88, 1), (2, 94, 1)], '#e0a83a', tief=0, w=2.2); b.linie([(8, 78), (12, 52), (24, 32), (52, 12), (78, 8)], 2, '#9a5f22'); b.linie([(24, 32), (30, 22), (22, 18), (18, 24), (24, 27)], 1.8, '#9a5f22'); b.form(kreis(11, 11, 5), '#c2383a', tief=0, w=1.5); return b


def ring(t, f):
    """Ring um ein Feld, Mitte = Feldposition; liegt unter der Insel."""
    b = Bild(160, 112, 3, zitter=0); k = lambda r, a0, a1, n=8: [(80 + r * math.cos(math.radians(a)), 56 + r * .7 * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
    r = 68 + 2.5 * math.sin(TAU_ * t)
    for i in range(12): a = i * 30 + 30 * t; b.linie(k(r, a, a + 18), 7.5, '#2a2436', spitz=False)
    for i in range(12): a = i * 30 + 30 * t; b.linie(k(r, a, a + 18), 4.4, f, spitz=False)
    return b


TAU_ = 2 * math.pi


def fund():
    """Verlorener Schatz auf einer Insel."""
    s = Teil(56, 56, 40, unten=.22); _boden(s); truhe(s, (0, 0, 0), .42, (0, -24, 0), 68, fuell=1); return s
