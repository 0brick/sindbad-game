"""Hintergründe 480 × 270, je einer pro Musikthema. Kampfbühnen lassen Platz für figuren/*, Orte sind ohne Spielfiguren vollständig."""
from modell import *
from bausatz import *
from bausatz import _heller
from motive import TAG, GOLDEN, ABEND, NACHT, sandboden, wiese, dschungel, ferne, schaedelhoehle, handhoehle, spielwuerfel, markt, bogen
import wesen as w

SZENEN = {}
def szene(name, musik, text):
    def d(fn): SZENEN[name] = (fn, musik, text); return fn
    return d


def S(ort=(0, 2, 9), ziel=(0, 1.6, 0), fov=34, **o): return Szene(480, 270, fein=3, ort=ort, ziel=ziel, fov=fov, **o)
def kaimauer(s, z=1.2, f='#cdb48c', y=0): s.box((0, y - .6, z + 2), (9, .6, 2), M(f, 'ziegel', s=1.5))
def moewen(s, p, n=4, seed=1):
    r = random.Random(seed)
    for i in range(n): x, y = p[0] + r.uniform(-2, 2), p[1] + r.uniform(-.5, .5); [s.bez((x, y, p[2]), (x + q * .16, y + .16, p[2]), (x + q * .3, y + .02, p[2]), .045, .02, '#fbf7ec', art=OHNE_TUSCHE) for q in (1, -1)]


@szene('titel', 'title', 'Startbildschirm, Code-Eingabe, Wartebereich')
def _():
    s = S((0, 2.0, 11), (0, 2.1, 0), 34, **{**ABEND, 'wolken': .55}, gestirn=(.7, .42, .12, 0), gestirnfarbe='#fff0b8'); s.meer(0, '#c98f8a', '#6a6a96', amp=.12)
    dhau(s, (-2.2, -.05, 1.6), (4, 20, 3), 1.25, segel='#d94a3a', wappen=2, wappenfarbe='#f4d98c'); stadt(s, (6.2, -.1, -14), 6, 1.4, 4, n=22, hoch=2.0, kuppeln=(TUERKIS, ROT, GELB, '#8a5aa0'))
    s.fels((-9.5, .2, -13), (3.4, 2.4, 2), fels_mat('#6a4a6a', '#8a6078'), 4); dhau(s, (4.2, -.02, -3.5), (0, 200, 0), .5, segel='#f0dcb0'); moewen(s, (-.2, 4.4, -2), 5); return s


@szene('basra', 'basra', 'Hafen Basra: verkaufen, Geld hinterlegen, Trophäen eintauschen')
def _():
    s = S((0, 2.7, 10), (0, 2.0, 0), 35, **TAG); s.meer(-.4); stadt(s, (0, -.1, -4.6), 7, 1.6, 3, n=34, hoch=1.35); kuppel(s, (.4, 2.6, -5.2), 1.15, TUERKIS, 'spirale', '#8fd6cc'); haus(s, (.4, 0, -5.2), (1.25, 1.3, 1.0), '#f0dc9c', 0, 3, zinne=.2)
    minarett(s, (-1.4, 0, -4.4), 4.4, .22, '#f3e6c0', ROT, 'streifen', '#d08a5a'); minarett(s, (2.2, 0, -4.4), 4.9, .22, '#f3e6c0', GELB); kuppel(s, (-4.2, 1.9, -4.6), .85, '#e8823c', 'laengs', '#f4b862'); kuppel(s, (4.6, 1.8, -4.4), .8, '#c84a74', 'raute', '#ee9ab0')
    kaimauer(s, .3); dhau(s, (-3.5, -.35, -1.4), (0, 14, 0), 1.0, segel='#f3ead2', wappen=3); dhau(s, (3.6, -.35, -1.7), (0, 192, 0), .95, segel='#e2b04a', gerefft=True)
    markt(s, 3.3, .9, ROT, b=.95, h=1.75); s.box((3.3, .4, 1.5), (.8, .4, .25), holz('#a5683a', 5)); [perle(s, (2.75 + .14 * i, .87, 1.5), .07) for i in range(8)]
    mensch(s, (3.3, 0, 1.1), 0, 1, hemd='#e6d6ae', weste=GRUEN, hut='turban', hutfarbe=GELB, bart='voll'); mensch(s, (1.75, 0, 1.6), 55, 1, hemd='#efe6d2', weste='#2f4f9a', hose=ROT, hutfarbe=ROT, handL=(.3, 1.2, .5)); mensch(s, (-3.0, 0, 1.4), 70, 1, hemd='#8a5fa0', rock='#7a4f90', hutfarbe='#efe6d2', bart='lang', bartfarbe='#ddd6c8')
    [krug(s, (x, 0, z), h) for x, z, h in ((-1.9, 1.4, .8), (-1.45, 1.7, .65), (-1.95, 1.95, .6))]; fass(s, (-4.2, 0, 1.6), .75); truhe(s, (-.5, 0, 1.6), .42, (0, 20, 0), 55, fuell=1); [stosszahn(s, (.2 + .1 * i, .08 + .09 * i, 2.0), (.6, .02 + .1 * i, 2.1), (1.0 - .04 * i, .4 + .09 * i, 2.0), .075) for i in range(3)]; moewen(s, (-2.6, 4.2, -2), 4, 5); return s


@szene('nhill', 'nhill', 'Hafen Nhill, Ware Elfenbein')
def _():
    s = S((0, 2.5, 10), (0, 1.9, 0), 35, oben='#5fa58a', mitte='#a9cf94', unten='#efe2a8', wolken=.35); s.meer(-.4, '#8fc6a4', '#4f9a84'); f = '#b9793f'
    haus(s, (0, 0, -4.2), (1.7, 1.45, 1.0), f, 0, 2.8, zinne=.28); kuppel(s, (0, 2.95, -4.2), .95, '#e8b13c', 'schuppen', '#f4d06a'); [haus(s, (x, 0, -3.8), (.85, h, .8), g, q, 3.4, zinne=.24) for x, h, g, q in ((-3.0, 1.2, '#c98a4c', 5), (3.0, 1.3, '#c98a4c', -5), (-5.0, .9, f, 8), (5.0, .95, f, -8))]
    s.platte((0, .75, -3.17), [(-.55, -.75), (.55, -.75), (.75, .2), (.6, .85), (-.6, .85), (-.75, .2)], .06, '#4a2f24'); [s.bez((x * 1.0, 0, -2.7), (x * 2.0, 1.4, -2.6), (x * .6, 2.7, -2.7), .2, .03, M('#f1e6cc', glanz=.45)) for x in (1, -1)]
    dschungel(s, -5.6, 3, 16, 8); [palme(s, (x, 0, -3), h, l, i) for i, (x, h, l) in enumerate(((-6.0, 3.6, -.5), (-4.2, 3.2, .5), (4.3, 3.3, -.4), (6.1, 3.8, .5)))]; kaimauer(s, .1, '#b98f5c')
    with s.an((-3.1, 0, 1.0), (0, 32, 0), 1.0): w.elefant(s, 0)
    mensch(s, (-1.5, 0, 1.7), -40, 1, haut='#6f4229', hemd=ROT, hose=GELB, hut='tuch', hutfarbe=GRUEN); mensch(s, (2.0, 0, 1.4), -20, 1, haut='#6f4229', hemd='#efe6d2', weste='#8a4a2a', hose='#2f6a45', hutfarbe='#e6ad3c', handR=(-.35, 1.2, .5))
    [stosszahn(s, (2.9 + .12 * (i % 4), .1 + .16 * (i // 4), 1.6), (3.4, .05 + .16 * (i // 4), 1.75), (4.0 - .05 * i, .6 + .14 * (i // 4), 1.6), .1) for i in range(8)]; dhau(s, (.4, -.35, -1.2), (0, 200, 0), .72, wappen=1); return s


@szene('ayr', 'ayr', 'Hafen Ayr, Ware Ambra')
def _():
    s = S((0, 2.6, 10), (0, 2.0, 0), 35, **GOLDEN, wolken=.3, wolkenfarbe='#fbe8b8'); s.meer(-.4, '#a9c4a0', '#6a9a94'); y = '#ecd37a'
    haus(s, (0, 0, -4.6), (3.2, 1.15, 1.2), y, 0, 3, zinne=.24); s.box((0, 2.4, -4.3), (2.6, .06, .9), M('#5fa85a', 'gras', f2='#7fc06a', s=2)); [busch(s, (-2.1 + .6 * i, 2.6, -4.3 + .2 * (i % 2)), .32, i, '#4f9a4a') for i in range(8)]; [haus(s, (x, 0, -4.0), (.75, 1.75, .75), '#f0dc92', 0, 3.2, zinne=.22) for x in (-3.4, 3.4)]
    [krug(s, (x, 3.6, -4.0), 1.45, '#f1ead8', band='#c84a4a') for x in (-3.4, 3.4)]; krug(s, (0, 2.4, -5.0), 2.4, '#f1ead8', band='#c84a4a'); [minarett(s, (x, 0, -4.6), 4.4, .24, y, '#cf4a4a', 'streifen', '#c98a4a') for x in (-5.0, 5.0)]; [haus(s, (x, 0, -3.0), (.6, .55, .5), '#c07a4c', q, 4) for x, q in ((-5.6, 8), (5.7, -8))]
    kaimauer(s, .2, '#d2ac68'); dhau(s, (-3.0, -.35, -1.2), (0, 16, 0), .95, segel='#e8a53c', wappen=6); [palme(s, (x, 0, .8), h, l, i) for i, (x, h, l) in enumerate(((5.0, 3.3, -.5), (5.6, 2.7, .3)))]
    r = random.Random(4); [krug(s, (1.0 + .55 * (i % 5) + .2 * (i // 5), 0, 1.3 + .5 * (i // 5)), r.uniform(.7, .95), ('#9aa0b8', '#a9aec4', '#8a90aa')[i % 3]) for i in range(9)]
    mensch(s, (.2, 0, 1.6), 55, 1, haut='#b9794e', hemd='#5f86b0', weste='#efe6d2', hose='#8a3a3f', hutfarbe=TUERKIS, handL=(.32, 1.2, .5)); 
    with s.an((-2.6, 0, 1.6), (0, -20, 0), .95): w.kamel(s)
    mensch(s, (-1.2, 0, 1.9), -60, 1, haut='#8a5638', hemd='#d9743a', rock='#c8652f', hutfarbe='#efe6d2'); return s


@szene('souan', 'souan', 'Hafen Souan, Ware Diamanten')
def _():
    s = S((0, 2.6, 10), (0, 2.0, 0), 35, oben='#4a6ab0', mitte='#9ab6dc', unten='#f3dcc4', wolken=.5, wolkenfarbe='#fbeee4'); s.meer(-.4, '#8fc4d0', '#4f8fae'); t = '#7fbfae'
    haus(s, (0, 0, -4.8), (2.6, 1.3, 1.0), t, 0, 2.8, zinne=.26); [haus(s, (x, 0, -4.6), (.7, 2.2, .7), '#8fc9ba', 0, 3.2, zinne=.22) for x in (-3.2, 3.2)]; kuppel(s, (0, 2.7, -4.8), 1.2, '#e8923c', 'laengs', '#f4c06a'); [kuppel(s, (x, 4.45, -4.6), .66, '#e8923c', 'spirale', '#f4c06a') for x in (-3.2, 3.2)]; [kuppel(s, (x, 2.7, -4.4), .5, '#cf4a64', 'punkte', '#f0a0b0') for x in (-1.9, 1.9)]
    [minarett(s, (x, 0, -4.4), 4.6, .25, '#e9ecdf', '#6f86c0', 'streifen', '#a9b6cf') for x in (-4.9, 4.9)]; [haus(s, (x, 0, -3.3), (.6, h, .5), f, q, 4) for x, h, f, q in ((-5.6, .7, '#8f9fce', 8), (-4.0, .55, '#e9ecdf', -5), (4.0, .6, '#8f9fce', 6), (5.7, .75, '#e9ecdf', -8))]; brillant(s, (0, 1.2, -3.6), .62, (12, 0, 0))
    kaimauer(s, .2, '#c9c0b4'); dhau(s, (3.2, -.35, -1.3), (0, 196, 0), 1.0, segel='#eef0ea', wappen=1, wappenfarbe='#4a6ab0')
    teppich(s, (-1.2, .02, 1.7), 1.5, .8); r = random.Random(5); [brillant(s, (-2.3 + .37 * i, .18, 1.5 + .3 * (i % 2)), r.uniform(.14, .22), (r.uniform(-15, 25), i * 30, r.uniform(-20, 20))) for i in range(7)]; truhe(s, (-3.4, 0, 1.2), .5, (0, 28, 0), 65, fuell=1)
    mensch(s, (-1.3, 0, .9), 6, 1, hemd='#efe6d2', weste='#6a3f8a', hose='#4a3f7a', hutfarbe='#8a5fb0', bart='voll', handR=(-.4, 1.2, .4)); mensch(s, (1.3, 0, 1.5), -60, 1, haut='#8a5638', hemd=TUERKIS, hose='#efe6d2', hut='fes', hutfarbe='#a5303a'); [palme(s, (x, 0, .7), 3.0, l, i) for i, (x, l) in enumerate(((5.2, -.4), (-5.5, .4)))]; return s


@szene('bur', 'bur', 'Hafen Bur, Elfenbein, Ambra und Diamanten')
def _():
    s = S((0, 2.6, 10), (0, 2.0, 0), 35, **ABEND, gestirn=(.16, .32, .06, 0)); s.meer(-.4, '#b98f94', '#6a6f98'); [haus(s, (x, 0, z), (.8, h, .7), f, q, 3.2, zinne=.24) for x, z, h, f, q in ((-4.6, -4.6, 2.2, '#d9853f', 6), (-3.0, -5.0, 2.7, '#e0964a', -4), (4.7, -4.6, 2.4, '#d9853f', -6), (3.2, -5.2, 2.0, '#e0964a', 5), (-6.0, -3.6, 1.3, '#e8c574', 8), (6.1, -3.6, 1.2, '#e8c574', -8))]
    haus(s, (0, 0, -4.6), (1.9, 1.2, 1.0), '#a9cfc0', 0, 2.8, zinne=.28); kuppel(s, (0, 2.4, -4.6), 1.65, '#3fa08c', 'schuppen', '#7fcab0', RUND); kuppel(s, (0, 4.05, -4.6), .45, '#e8b13c'); [kuppel(s, (x, 2.5, -3.9), .48, '#cf4a64', 'punkte', '#f0a0b0') for x in (-1.75, 1.75)]; [haus(s, (x, 0, -3.0), (.62, h, .5), '#ecdc92', q, 4) for x, h, q in ((-2.9, .8, 5), (2.9, .75, -6))]
    kaimauer(s, .2, '#c99a72')
    for x in (-3.4, 3.4): s.zyl((x, 0, .7), .3, .26, 2.1, M('#ecdc92', 'ziegel', s=3)); kuppel(s, (x, 2.1, .7), .34, TUERKIS); laterne(s, (x, 1.0, 1.05), .5)
    dhau(s, (-.9, -.35, -1.2), (0, 14, 0), 1.0, segel='#f3ead2', wappen=4); markt(s, 2.0, 1.0, TUERKIS, b=.85, h=1.75); mensch(s, (2.0, 0, 1.1), 0, 1, hemd=GELB, weste='#8a2f3a', hutfarbe='#efe6d2'); s.box((2.0, .4, 1.6), (.75, .4, .25), holz('#8a5230', 5)); [krug(s, (1.5 + .26 * i, .8, 1.6), .36) for i in range(2)]; [brillant(s, (2.15 + .2 * i, .92, 1.6), .1) for i in range(2)]
    [stosszahn(s, (-2.3 + .1 * i, .1 + .13 * i, 1.7), (-1.9, .05 + .13 * i, 1.8), (-1.4 - .04 * i, .5 + .12 * i, 1.7), .09) for i in range(4)]; mensch(s, (-.9, 0, 1.7), -50, 1, haut='#8a5638', hemd='#c8553a', hose='#3a4a7a', hutfarbe=GELB); fass(s, (-4.5, 0, 1.4), .8); s.licht((3.3, 1.6, 2), (1.1, .7, .3), 4); s.licht((-3.3, 1.6, 2), (1.1, .7, .3), 4); return s


def grotte(s, f, z=-3.4, n=13, weit=4.6, hoch=3.6, seed=0):
    st = fels_mat(f, _heller(f, 1.25)); s.boden((0, 0, 0), st, .12, .8); s.box((0, 3, z - 1.4), (9, 5, .2), M(_heller(f, .45)))
    with s.gruppe(k=.35):
        for i in range(n): a = -.3 + i * (3.74 / (n - 1)); s.fels((weit * math.cos(a), .5 + hoch * math.sin(a), z), (1.35, 1.2, 1.3), st, i + seed)
    for i in range(9): x = -4 + i * 1.0; s.kap((x, 4.6 + .3 * math.sin(i * 2), z + 2.2 + .3 * (i % 3)), (x + .05, 3.6 + .5 * math.sin(i * 1.7), z + 2.2 + .3 * (i % 3)), .3, .02, st, d=(KNITTER, .05, 3, i))


@szene('hoehle-diebe', 'thieves-cave', 'In der Höhle der Diebe')
def _():
    s = S((0, 2.0, 8.4), (0, 1.55, 0), 36, oben='#1d1626', mitte='#1d1626', unten='#1d1626', sonnenfarbe=(.62, .5, .5), schattenfarbe=(.36, .28, .42)); grotte(s, '#7a5448')
    goldhaufen(s, (-.1, .0, -.7), 1.5, 90); truhe(s, (-2.3, 0, -.2), .75, (0, 28, 0), 62, fuell=1); truhe(s, (1.9, .1, -1.0), .7, (0, -24, 0), 70, fuell=1); [brillant(s, (-1.0 + .4 * i, .55 - .1 * abs(i - 2.5), .1), .15, (20, i * 40, i * 15)) for i in range(6)]
    [krug(s, (x, 0, z), h) for x, z, h in ((3.0, .2, 1.0), (3.5, -.4, .9), (-3.4, -.6, 1.05), (-3.0, .7, .7))]; [stosszahn(s, (2.0 + .12 * i, .1 + .12 * i, .8), (2.5, .05 + .12 * i, .9), (3.1 - .05 * i, .6 + .1 * i, .8), .09) for i in range(3)]; teppich(s, (-.2, .03, 1.5), 1.7, .7); sack(s, (-1.5, 0, 1.1), .32); sack(s, (1.3, 0, 1.3), .28, '#8a4a5a')
    for x, y, z in ((-2.4, 2.9, -.6), (2.5, 3.0, -.6), (0, 3.4, -1.2)): laterne(s, (x, y, z), .6); s.kap((x, y + .6, z), (x, 5.5, z), .015, .015, '#1a1218'); s.licht((x * .9, y, z + .8), (.95, .6, .3), 5.5)
    s.licht((0, 1.2, 1.4), (.45, .3, .12), 4); return s


@szene('hoehle-piraten', 'pirates-cave', 'In der Höhle der Piraten')
def _():
    s = S((0, 1.9, 8.6), (0, 1.6, 0), 36, oben='#10182a', mitte='#16263a', unten='#1d3346', sonnenfarbe=(.45, .6, .72), schattenfarbe=(.24, .28, .46)); grotte(s, '#4f5a72', seed=20); s.meer(.14, '#4f8fa0', '#24506a', amp=.05)
    with s.gruppe(k=.2): s.fels((1.0, -.1, -.6), (3.0, .5, 1.5), fels_mat('#5f6478', '#7c8296'), 5); s.fels((-2.6, -.1, -1.2), (1.6, .5, 1.2), fels_mat('#5f6478', '#7c8296'), 7)
    with s.an((.9, 1.35, -2.4), (0, -8, 0), 1.7):
        from dinge import totenschaedel
        totenschaedel(s, '#d9cda6', False)
    dhau(s, (-3.0, .1, -1.6), (0, 24, 6), .85, segel='#2b2836', wappen=5, wappenfarbe='#efe6d2', gerefft=False, holzfarbe='#4f342c'); goldhaufen(s, (1.6, .35, .1), 1.0, 60); truhe(s, (3.1, .3, -.1), .62, (0, -28, 0), 65, fuell=1); truhe(s, (-.1, .32, .4), .5, (0, 24, 0), 0); fass(s, (.3, .3, -.9), .8); fass(s, (3.9, .25, -.9), .85); [perle(s, (.6 + .22 * i, .42, .95 + .1 * (i % 2)), .11) for i in range(7)]
    s.kap((2.4, .3, -1.0), (2.45, 2.5, -1.0), .04, .04, HOLZ); s.platte((2.46, 1.7, -1.0), [(0, 0), (1.0, .05), (.95, .7), (0, .75)], .015, M('#1d1a24', f3='#efe6d2'), wappen=(.5, .38, .26, 5)); saebel(s, (1.1, .75, .3), (.3, 1, -.2), 1.1)
    for x, y, z in ((-1.2, 2.7, .1), (3.6, 2.5, .2)): laterne(s, (x, y, z), .55); s.kap((x, y + .5, z), (x, 5.5, z), .015, .015, '#0d0f18'); s.licht((x, y, z + .8), (.8, .55, .3), 4)
    s.licht((.9, 1.6, .6), (.4, .32, .18), 2.6); return s


@szene('unerforschte-welt', 'unknown-sea', 'Hintergrund für grüne Karten')
def _():
    s = S((0, 2.6, 10), (0, 1.8, 0), 36, oben='#3f8f8a', mitte='#8fc4a8', unten='#e6e6b4', wolken=.5, nebel=.022, nebelstart=12, nebelfarbe='#b9d8bc'); s.meer(0, '#7fc0a8', '#3f8f86', amp=.14)
    for x, z, g, n in ((-5.4, -4, 1.6, 1), (4.8, -5.5, 1.9, 5), (.4, -13, 2.6, 8)):
        with s.gruppe(k=.3): s.fels((x, .3 * g, z), (1.5 * g, 1.0 * g, 1.0 * g), fels_mat('#7f9a55', '#9fb86c'), n); s.fels((x + .8 * g, .1, z + .4), (1.0 * g, .5 * g, .8 * g), fels_mat('#7f9a55', '#9fb86c'), n + 1)
        [busch(s, (x + (i - 3) * .42 * g, .7 * g + .25 * g * math.cos(i - 3), z + .6 * g), .4 * g ** .5, i, _heller('#4f8a45', .85 + .06 * i)) for i in range(7)]; [palme(s, (x + (i - 1) * .7 * g, .8 * g, z + .2), 2.0 * g ** .6, (i - 1) * .4, i + n) for i in range(3)]
    s.dreh((1.8, 0, -17), [(4.2, -.2), (2.4, 2.2), (1.3, 4.0), (1.0, 4.2), (.6, 3.8)], M('#8a6a60', 'fels', f2='#a07a68', s=.8), d=(FALTEN, .15, 9, 0, 1)); [s.ell((2.0 + .8 * i, 5.0 + .8 * i, -17), (.8 + .35 * i, .6 + .22 * i, .8), M('#c9b9b4', 'flecken', f2='#e0cfc0', s=.8), d=(KNITTER, .2, 1.4, i)) for i in range(4)]
    dhau(s, (-1.0, -.02, 1.8), (3, 190, 2), .95, segel='#f3ead2', wappen=2)
    with s.an((3.3, 0, 1.4), (0, 0, 0), .8): s.bez((-.8, -.3, 0), (-.2, 1.2, 0), (.4, -.3, 0), .2, .2, M('#2f8f74', 'schuppen', f2='#5fc09a', s=5)); s.bez((.5, -.3, 0), (.9, .7, 0), (1.3, -.3, 0), .15, .1, M('#2f8f74', 'schuppen', f2='#5fc09a', s=5))
    return s


@szene('bekannte-welt', 'known-sea', 'Hintergrund für gelbe Karten')
def _():
    s = S((0, 2.6, 10), (0, 1.8, 0), 36, **{**TAG, 'unten': '#fbe9b0'}); s.meer(0, '#86c8c4', '#4f9fa8', amp=.1)
    with s.gruppe(k=.3): s.box((4.6, -.3, -3.6), (4.2, .6, 1.8), M('#e0ae58', 'sand', f2='#ecc274', s=1), rund=.4, d=(KNITTER, .15, .8, 0)); s.fels((.6, -.1, -2.9), (.9, .4, .6), fels_mat('#c58d55'), 3)
    stadt(s, (4.8, .3, -4.0), 3.0, .8, 8, n=16, hoch=1.15, farben=('#e9a94c', '#f0bd62', '#d98a3c', '#f4d080'), kuppeln=('#d98a3c', TUERKIS, ROT)); [palme(s, (x, .3, -2.4), h, l, i) for i, (x, h, l) in enumerate(((1.6, 2.2, -.4), (7.0, 2.6, .4)))]
    s.ell((-7, -.8, -14), (6, 2.6, 3), M('#d8a45a', 'sand', f2='#e6b870', s=.6)); stadt(s, (-6.5, 1.2, -14), 2.6, .6, 3, n=8, hoch=1.3, farben=('#e9a94c', '#f0bd62'), kuppeln=('#d98a3c',)); dhau(s, (-2.2, -.02, 1.4), (2, 12, -2), 1.0, segel='#e8a53c', wappen=1, wappenfarbe='#8a2f35', fracht=True); dhau(s, (.4, -.02, -6), (0, 200, 0), .7, segel='#f3ead2'); moewen(s, (-.5, 4.0, -2), 5, 3); return s


@szene('kampf-spinne', 'spider', 'Bühne für figuren/spinne')
def _():
    s = S((0, 1.7, 9), (0, 1.75, 0), 35, oben='#2f4f4a', mitte='#4a7060', unten='#6f8f6a', nebel=.05, nebelstart=8, nebelfarbe='#6a8f78', sonnenfarbe=(.85, .95, .8), schattenfarbe=(.3, .34, .46)); wiese(s, '#4a6a40', '#5f7f4a'); dschungel(s, -4.6, 5, 16, 6, '#2a5540')
    for x, r_, l in ((-5.0, .7, .6), (5.1, .8, -.7), (-2.6, .4, .3), (2.9, .45, -.3)): s.bez((x, -.2, -2.4), (x + l * .3, 2.4, -2.5), (x + l * 1.6, 6.5, -2.2), r_, r_ * .55, M('#5a4540', 'maserung', f2='#6f5850', s=4), d=(KNITTER, .08, 2, 0)); [s.bez((x + q * r_ * .5, .5, -2.1), (x + q * r_ * 1.5, .3, -1.8), (x + q * r_ * 2.2, -.1, -1.5), r_ * .35, r_ * .12, M('#5a4540', 'maserung', f2='#6f5850', s=4)) for q in (1, -1)]
    f = M('#e6ece4', schraff=0, tusche=.5); c = np.array((2.3, 3.4, -2.6))
    for q, c in ((1, np.array((2.0, 3.5, -2.5))), (-1, np.array((-4.2, 3.9, -2.2)))):
        R = 1.9 if q > 0 else 1.2; e = [c + R * np.array((math.cos(i * .698) * 1.15, math.sin(i * .698), .0)) for i in range(9)]
        with s.gruppe(KEIN_SCHATTEN | OHNE_TUSCHE):
            for i in range(9):
                s.kap(c, e[i], .024, .024, f)
                for k in (.25, .45, .65, .85): a, b = c + (e[i] - c) * k, c + (e[(i + 1) % 9] - c) * k; s.bez(a, (a + b) / 2 * .93 + c * .07, b, .018, .018, f)
    for x, z in ((-3.4, .4), (3.9, .2)): s.ell((x, .35, z), (.32, .5, .3), M('#dfe3d4', 'ringe', f2='#c2c9ba', s=4), rot=(0, 0, 12)); 
    totenkopfchen(s, (-1.9, 0, 1.0)); farn(s, (-4.8, 0, 1.6), 1.6, 8, '#24503a', 1, .14); farn(s, (4.9, 0, 1.6), 1.7, 8, '#24503a', 2, .14); return s


def totenkopfchen(s, p, g=.2):
    from dinge import totenschaedel
    with s.an((p[0], p[1] + g * .5, p[2]), (0, 20, 8), g): totenschaedel(s, knochen=False)


@szene('kampf-riese', 'giant', 'Bühne für figuren/riese')
def _():
    s = S((0, 1.7, 9), (0, 1.75, 0), 35, **{**TAG, 'wolken': .55}); sandboden(s, '#a5a05a', '#b8b26a', amp=.12); st = fels_mat('#9a7a5c', '#b8967090'[:7])
    with s.gruppe(k=.3): [s.fels((x, y, z), r, st, i) for i, (x, y, z, r) in enumerate(((-6.2, 1.2, -5, (2.2, 2.6, 1.5)), (-3.8, .4, -5.5, (1.8, 1.5, 1.2)), (6.2, 1.4, -5, (2.2, 3.0, 1.5)), (3.6, .3, -5.8, (1.8, 1.3, 1.2))))]
    s.ell((5.4, .9, -3.6), (.9, 1.3, .6), '#2a1a20'); ferne(s, 0, -16, 2.4, '#8fa0a5'); s.fels((-3.8, .3, -.8), (.8, .6, .6), st, 11); s.fels((4.6, .2, .2), (.6, .45, .5), st, 13)
    for i in range(5): a = i * 1.26; s.kap((-2.9 + .32 * math.cos(a), .05, 1.0 + .2 * math.sin(a)), (-2.9 - .3 * math.cos(a), .22, 1.0 - .2 * math.sin(a)), .06, .06, '#5a3a26')
    [s.kap((3.0 + .3 * i, .07, 1.5 + .1 * (i % 2)), (3.35 + .3 * i, .07, 1.35), .05, .05, '#efe4c8') for i in range(3)]; totenkopfchen(s, (2.7, 0, 1.3), .19); palme(s, (-5.4, 0, -1.6), 3.6, .5, 1); palme(s, (5.9, 0, -1.4), 3.2, -.5, 2); busch(s, (-5.4, 0, .6), .6, 2, '#6a8f3f'); return s


@szene('kampf-geist', 'genie', 'Bühne für figuren/geist')
def _():
    s = S((0, 1.8, 9), (0, 1.75, 0), 35, **NACHT, gestirn=(.74, .8, .06, 0), gestirnfarbe='#f6efcf', wolken=.3); sandboden(s, '#a08a94', '#b09aa2', amp=.18); st = M('#b9a5a0', 'laengs', f2='#a08c8c', s=9)
    for i, (x, z, h) in enumerate(((-5.2, -2.4, 4.2), (-3.4, -3.0, 2.4), (3.6, -3.0, 4.2), (5.3, -2.2, 3.0))): s.zyl((x, 0, z), .42, .38, h, st, d=(KNITTER, .02, 4, 0)); s.box((x, h + .1, z), (.55, .12, .55), '#c4b0aa'); s.box((x, .12, z), (.58, .14, .58), '#c4b0aa')
    bogen(s, (.1, 0, -5.2), 1.35, 3.2, .3, '#9a8896', .5, muster='ziegel'); s.box((4.4, 4.4, -2.6), (1.5, .18, .5), '#c4b0aa', rot=(0, 0, -4)); s.zyl((-2.9, .3, .2), .36, .36, 1.5, st, rot=(0, 25, -90)); goldhaufen(s, (3.4, .02, .9), .6, 24); krug(s, (4.4, 0, .7), .8); krug(s, (-4.4, 0, 1.0), .75, rot=(0, 0, 70)); laterne(s, (-3.6, 0, 1.4), .6); s.licht((-3.4, .7, 1.8), (1.2, .8, .4), 3.6); s.licht((1.4, 1.4, -.6), (.35, .5, .9), 6); return s


@szene('kampf-seeschlange', 'serpent', 'Bühne für figuren/seeschlange')
def _():
    s = S((0, 1.9, 9), (0, 1.75, 0), 35, oben='#24324a', mitte='#4f6a80', unten='#a9b49a', wolken=.9, wolkenfarbe='#7a8698', sonnenfarbe=(.85, .92, .95), schattenfarbe=(.3, .34, .5)); s.meer(0, '#6fa9a4', '#2f6272', amp=.42, freq=.75)
    s.fels((-6.0, .4, -3.4), (1.5, 2.4, 1.2), fels_mat('#4f5468', '#6a7084'), 3); s.fels((6.2, .3, -4), (1.6, 2.8, 1.2), fels_mat('#4f5468', '#6a7084'), 6); s.fels((4.4, .1, -5), (.9, 1.3, .8), fels_mat('#4f5468', '#6a7084'), 8)
    dhau(s, (-3.4, .15, -1.0), (8, 14, 10), .9, segel='#efe6d2', wappen=3); s.platte((1.0, 0, -12), [(0, 8), (.35, 8), (-.1, 5.6), (.35, 5.6), (-.5, 2.6), (-.05, 5.0), (-.5, 5.0)], .02, M('#fff6cc', leucht=1.3), art=KEIN_SCHATTEN); return s


@szene('kampf-pirat', 'pirates', 'Bühne für figuren/pirat')
def _():
    s = S((0, 1.9, 9), (0, 1.75, 0), 35, **{**ABEND, 'wolken': .6}, gestirn=(.3, .46, .07, 0)); s.meer(-1.2, '#a9808c', '#5a5f88'); s.box((0, -.06, .4), (9, .06, 2.6), holz('#9a6238', 1.6, 1)); f = '#7a4a2c'
    s.box((0, .85, -2.1), (9, .06, .1), f); [s.dreh((x, 0, -2.1), [(.06, 0), (.1, .25), (.05, .45), (.09, .65), (.06, .82)], f) for x in np.arange(-6, 6.1, .5)]; s.zyl((-3.2, 0, -1.1), .24, .2, 7, M(f, 'ringe', f2='#5f3820', s=1.4)); s.zyl((4.6, 0, -1.2), .2, .17, 7, M(f, 'ringe', f2='#5f3820', s=1.4))
    s.platte((0, 0, -1.35), [(-6.4, 5.6), (1.6, 6.4), (.6, 3.6), (-2.6, 3.0), (-6.0, 3.2)], .02, M('#33303f', f3='#efe6d2'), bauch=.4, wappen=(-2.9, 4.4, .8, 5))
    for i in range(6): s.kap((4.6, 6, -1.2), (3.4 + i * .5, .85, -2.1), .015, .015, '#2a1c1a')
    [s.kap((3.9 + .1 * i, 1.4 + .7 * i, -1.9 + .1 * i), (5.5 - .15 * i, 1.4 + .7 * i, -1.9 + .1 * i), .012, .012, '#2a1c1a') for i in range(5)]; fass(s, (-5.0, 0, -.6), 1.0); fass(s, (-4.4, 0, 0), .9); truhe(s, (3.6, 0, -.6), .55, (0, -20, 0), 0); s.zyl((4.9, .35, .5), .22, .17, 1.5, '#3a3a4a', rot=(0, 10, 82)); s.box((4.4, .15, .5), (.5, .15, .3), f); [s.ell((2.9 + .22 * i, .11, .9), .11, M('#33333f', glanz=.5)) for i in range(3)]; laterne(s, (-3.2, 2.3, -.8), .6); s.licht((-3, 2.3, 0), (1.0, .65, .3), 4); return s


@szene('zweikampf', 'duel', 'Bühne für den Zweikampf zweier Abenteurer')
def _():
    s = S((0, 2.1, 9), (0, 1.75, 0), 35, **GOLDEN, gestirn=(.5, .6, .16, 0), gestirnfarbe='#fff2c0'); s.meer(-1.0, '#e2b06a', '#a5744a'); s.box((0, -.06, .4), (9, .06, 3), holz('#b0703c', 1.6, 1)); teppich(s, (0, .02, .6), 2.6, 1.0); f = '#8a5430'
    s.box((0, .85, -2.4), (9, .06, .1), f); [s.dreh((x, 0, -2.4), [(.06, 0), (.1, .25), (.05, .45), (.09, .65), (.06, .82)], f) for x in np.arange(-6, 6.1, .5)]
    for q, fa in ((-1, '#d9a13c'), (1, '#d9a13c')): s.zyl((q * 5.2, 0, -1.4), .24, .2, 7, f); s.platte((q * 5.2, 0, -1.6), [(0, 3.0), (-q * 3.6, 6.4), (-q * 1.0, 6.4), (0, 6.2)] if q < 0 else [(0, 3.0), (0, 6.2), (-1.0, 6.4), (-3.6, 6.4)], .02, '#f3ead2', bauch=.3); fass(s, (q * 4.3, 0, -.9), .9); saebel(s, (q * 4.3, 1.0, -.8), (q * .5, 1, 0), 1.0); laterne(s, (q * 5.0, 1.9, -1.0), .5)
    return s


@szene('gluecksspiel', 'gamble', 'Karte 19: Würfelspiel')
def _():
    s = S((0, 2.7, 8), (0, 1.35, 0), 35, **{**NACHT, 'sonnenfarbe': (.62, .52, .6), 'schattenfarbe': (.34, .26, .4)}, gestirn=(.5, .72, .045, 1)); s.box((0, -.1, 1.2), (9, .1, 4.3), M('#7a4a48', 'schach', f2='#5f3a40', s=1.4)); s.meer(-.6, '#4f6a9a', '#2f4070'); w_ = M('#8a4f6a', 'raute', f2='#7a4460', s=1.6)
    bogen(s, (0, 0, -3.2), 1.25, 2.9, .25, '#8a4f6a', .5); [s.box((x, 2.5, -3.2), (2.2, 3, .24), w_) for x in (-4.1, 4.1)]; s.box((0, 5.1, -3.2), (2, 1.2, .24), w_)
    for x in (-4.0, 4.0): s.platte((x, 1.1, -2.94), [(-.65, 0), (.65, 0), (.65, 1.5), (.45, 1.9), (0, 2.3), (-.45, 1.9), (-.65, 1.5)], .03, M('#2f2440', 'kacheln', f2='#e0a040', s=3))
    teppich(s, (0, .02, .7), 2.7, 1.5); [kissen(s, (x, .3, z), (.75, .28, .5), f, GELB, (0, q, 0)) for x, z, f, q in ((-2.9, .2, GRUEN, 25), (2.9, .2, '#2f3f8f', -25), (-3.7, 1.5, '#8a2f55', 60), (3.7, 1.5, ROT, -60))]
    s.zyl((0, .0, .7), 1.05, 1.05, .34, M('#6b3a28', 'brokat', f2='#d9a13c', s=5)); s.zyl((0, .34, .7), 1.2, 1.2, .06, '#9a5a34'); spielwuerfel(s, (-.25, .55, .85), .15, (0, 25, 0)); spielwuerfel(s, (.25, .55, .65), .15, (0, 62, 0), oben=6); goldhaufen(s, (-.8, .42, .5), .25, 12); [perle(s, (.65 + .14 * i, .48, .95 - .1 * i), .07) for i in range(3)]
    for x, y in ((-2.0, 3.0), (2.0, 3.0), (0, 3.5)): laterne(s, (x, y, -.4), .62); s.kap((x, y + .55, -.4), (x, 6, -.4), .012, .012, '#1d1220'); s.licht((x, y, .4), (.8, .52, .3), 5.5)
    return s


@szene('wagnis', 'peril', 'Karte 21: Lebensgefahr')
def _():
    s = S((0, 1.8, 9), (0, 1.75, 0), 35, oben='#3a1f3a', mitte='#8a3a3f', unten='#e88a4a', wolken=.7, wolkenfarbe='#a54a4a', nebel=.05, nebelstart=9, nebelfarbe='#a5463f', sonnenfarbe=(1, .8, .62), schattenfarbe=(.36, .24, .42)); st = fels_mat('#5f4048', '#7a5458')
    with s.gruppe(k=.2): s.fels((-4.6, -1.2, 0), (3.6, 1.5, 2.0), st, 4); s.fels((4.9, -1.2, -.6), (3.4, 1.6, 2.0), st, 9)
    with s.gruppe(k=.3): s.fels((-6.6, 1.4, -3), (1.6, 3.2, 1.4), st, 12); s.fels((6.8, 1.6, -3), (1.7, 3.6, 1.4), st, 15)
    for i in range(13): u = i / 12; x = -1.6 + 3.5 * u; y = .18 - .55 * math.sin(math.pi * u); s.box((x, y, .1), (.1, .035, .5), HOLZ, rot=(0, 0, 0 if 0 else -30 * math.cos(math.pi * u) * .55))
    for z in (-.4, .6): s.bez((-1.8, 1.0, z), (.15, -.45, z), (2.1, .95, z), .03, .03, '#c9a56a'); [s.kap((x, -.1, z), (x, 1.05, z), .07, .06, HOLZ) for x in (-1.8, 2.1)]
    totenkopfchen(s, (-3.2, .22, 1.0), .28); goldhaufen(s, (4.6, .35, -.4), .7, 34); brillant(s, (4.3, .85, 0), .2); truhe(s, (5.4, .35, -.8), .5, (0, -30, 0), 60, fuell=1)
    with s.an((.3, 3.7, -3.5), m=w.flug((.35, -.15, .9), (0, .8, .5)), skal=1.0): w.vogel(s, 1.8, .5, '#4a2f3a', '#2f1f2a', '#6a4048', n=12)
    s.boden((0, -3.6, 0), M('#f0862c', 'wasser', f2='#ffc04a', s=.6, leucht=.9)); s.licht((0, -1.6, 1), (1.2, .5, .15), 6); return s


@szene('sieg', 'victory', 'Endstand mit Sieger')
def _():
    s = S((0, 2.2, 10), (0, 2.0, 0), 35, **{**GOLDEN, 'oben': '#e08a3a', 'wolken': .4, 'wolkenfarbe': '#fde4a8'}, gestirn=(.5, .5, .2, 0), gestirnfarbe='#fff4cc'); s.meer(-.5, '#efc07a', '#c4834f'); stadt(s, (-5.6, -.1, -5.5), 3.2, 1.2, 6, n=15, hoch=1.5); stadt(s, (5.6, -.1, -5.5), 3.2, 1.2, 7, n=15, hoch=1.5); kaimauer(s, -.2, '#d9b070'); teppich(s, (0, .02, 1.6), 1.3, 1.7)
    [s.zyl((0, .16 * i, -.2), 2.0 - .45 * i, 2.0 - .45 * i, .16, ('#e6d0a0', '#f0e0b8', '#e6d0a0')[i]) for i in range(3)]; goldhaufen(s, (-2.7, .02, .9), .95, 60); goldhaufen(s, (2.8, .02, .9), 1.0, 60, 3); truhe(s, (-3.7, 0, .2), .62, (0, 28, 0), 65, fuell=1); truhe(s, (3.8, 0, .2), .62, (0, -28, 0), 65, fuell=1); [brillant(s, (x, .7, 1.1), .19, (18, i * 40, 0)) for i, x in enumerate((-2.9, -2.4, 2.5, 3.1))]
    for q in (-1, 1): s.kap((q * 2.0, 0, -.9), (q * 2.0, 4.2, -.9), .06, .05, M(GOLD, glanz=.5)); s.platte((q * 2.0, 2.2, -.88), [(0, 0), (q * 1.0, .35), (q * 1.0, 1.75), (0, 1.8)] if q > 0 else [(0, 0), (0, 1.8), (-1.0, 1.75), (-1.0, .35)], .02, M(ROT, f3='#f4d98c'), wappen=(q * .5, 1.05, .34, 2), d=(KNITTER, .05, 2, q)); kuppel(s, (q * 2.0, 4.15, -.9), .12, GOLD); palme(s, (q * 5.4, 0, .4), 3.6, -.5 * q, 3 + q)
    dhau(s, (-3.6, -.45, -2.6), (0, 14, 0), .9, segel=ROT, wappen=2, wappenfarbe='#f4d98c'); dhau(s, (3.8, -.45, -2.8), (0, 194, 0), .85, segel=GELB); return s
