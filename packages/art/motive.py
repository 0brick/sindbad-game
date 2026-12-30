"""Kartenmotive als Szenen, 204 × 270. MOTIVE: Name → (Titel, Wirkung, Stapel, Beleg, Funktion).

Beleg: 'foto' = Motiv einer Originalkarte neu gezeichnet, 'anleitung' = nach Abbildung S. 4, 'entwurf' = eigene Idee.
"""
from modell import *
from bausatz import *
from bausatz import _heller
import wesen as w

TAG = dict(oben='#4f9fc4', mitte='#9ccfd6', unten='#e9e3c4', wolken=.45)
GOLDEN = dict(oben='#dd9a33', mitte='#efb84f', unten='#f6d684')
ABEND = dict(oben='#4b4a86', mitte='#d97b5c', unten='#f6c56b', wolken=.45, wolkenfarbe='#f7c79a', sonnenfarbe='#ffe2b0', schattenfarbe=(.5, .38, .6), nebelfarbe='#e8a878')
NACHT = dict(oben='#141a42', mitte='#28386f', unten='#51659c', sterne=1, sonnenfarbe=(.62, .72, 1.), schattenfarbe=(.24, .24, .44), nebelfarbe='#3a4a80', wolkenfarbe='#4a5a90')
MOTIVE = {}


def motiv(name, titel, wirkung, stapel, beleg='entwurf'):
    def d(fn): MOTIVE[name] = (titel, wirkung, stapel, beleg, fn); return fn
    return d


def S(ort=(0, 1.4, 6), ziel=(0, 1.1, 0), fov=32, **o): return Szene(204, 270, fein=3, ort=ort, ziel=ziel, fov=fov, **o)
def sandboden(s, f='#d2a65c', f2='#e0bb75', y=0, amp=.05, freq=1.2, **o): s.boden((0, y, 0), M(f, 'sand', f2=f2, s=1.5), amp, freq, **o)
def wiese(s, f='#4d8a45', f2='#6aa653', y=0, amp=.08): s.boden((0, y, 0), M(f, 'gras', f2=f2, s=1.4), amp, .8)
def dschungel(s, z=-3, seed=1, n=9, breit=3.2, f='#2f6e42'):
    r = random.Random(seed)
    for i in range(n): busch(s, (r.uniform(-breit, breit), r.uniform(-.2, .5), z + r.uniform(-.8, .5)), r.uniform(.7, 1.2), i, _heller(f, r.uniform(.8, 1.35)))
    for i in range(3): palme(s, (r.uniform(-breit, breit), 0, z + r.uniform(-.6, .4)), r.uniform(2.6, 3.8), r.uniform(-.5, .5), i)
def ferne(s, x, z, r, f='#8d9aa0'):
    with s.gruppe(k=.3): s.fels((x, -.1, z), (r * 1.6, r, r), fels_mat(f), 3); s.fels((x + r * 1.1, -.2, z), (r, r * .6, r), fels_mat(f), 5)


# ================================================================ Grüne Karten: unerforschte Welt
@motiv('nest', 'Die Elster und der Diamant', 'gewinn', 'gruen', 'foto')
def _(s=None):
    s = S((0, 2.1, 6), (0, 1.35, 0), 30, **TAG); r = random.Random(3)
    with s.gruppe(k=.05): s.bez((-2.2, .1, .2), (-.6, .8, 0), (0, .9, -.1), .2, .17, M('#7a5238', 'maserung', s=7), d=(KNITTER, .04, 5, 0)); s.bez((0, .9, -.1), (.9, 1.2, -.1), (2.2, 2.3, -.3), .17, .11, M('#7a5238', 'maserung', s=7), d=(KNITTER, .04, 5, 0))
    with s.gruppe(k=.03): s.dreh((0, .75, 0), [(.3, 0), (.75, .15), (.98, .45), (.92, .56), (.7, .42), (.3, .28)], M('#a5702f', 'fell', f2='#c98f3f', s=6), d=(HAAR, .07, 8, 0, .4))
    for i in range(70):
        a = r.uniform(0, 6.28); R = r.uniform(.7, 1.0); y = 1.0 + r.uniform(-.12, .32); x, z = R * math.cos(a), R * math.sin(a); l = r.uniform(.35, .7); t = a + 1.57 + r.uniform(-.5, .5)
        with s.gruppe(): s.kap((x, y, z), (x + l * math.cos(t) + .25 * math.cos(a), y + r.uniform(-.25, .15), z + l * math.sin(t) + .25 * math.sin(a)), .018, .008, M(r.choice(('#c98a3a', '#e2ab55', '#8f5c28')), tusche=.6))
    for x, z, q in ((-.25, .15, -12), (.12, .22, 10)): s.ell((x, 1.32, z), (.17, .23, .17), M('#9db58c', 'flecken', f2='#7d9470', s=9), rot=(0, 0, q))
    brillant(s, (.4, 1.52, .42), .2, (28, 10, 14))
    with s.an((-.55, 1.45, -.1), (0, 0, 0), 1.35): w.elster(s)
    for i in range(6): s.blatt((1.7, 2.0, -.2), (1.8 + .1 * i, 2.5, 0), (1.4 + .22 * i, 2.5 + .1 * (i % 2), .2), .1, _heller('#4f8a45', .9 + .08 * i))
    return s


@motiv('versunkene-truhe', 'Stoßzahn in der versunkenen Truhe', 'gewinn', 'gruen', 'foto')
def _(s=None):
    s = S((0, 1.5, 6), (0, 1.2, 0), 32, oben='#4fb0ae', mitte='#2f8a90', unten='#1d5a68', nebelfarbe='#2f8790', nebel=.11, nebelstart=4.6, sonnenfarbe=(.85, 1, .92), schattenfarbe=(.26, .36, .5), schraffur=.35)
    sandboden(s, '#5f8a72', '#7aa585', amp=.2); r = random.Random(5)
    for i, (x, y, z, q) in enumerate(((-1.7, .2, -1.5, 1.3), (1.9, .3, -1.7, 1.6), (1.7, 2.9, -.6, .9), (-2.0, 2.7, -.8, .9))): s.fels((x, y, z), (q, q * .9, q * .8), fels_mat('#5d5560', '#77707c'), i + 3)
    truhe(s, (-.35, .05, .1), .82, (0, 24, -9), auf=68)
    stosszahn(s, (-.75, .62, .35), (.35, .75, .75), (.35, 1.65, .3), .13)
    for x, y, z, l, f in ((1.0, 0, .5, 1.0, '#b8434f'), (1.35, .1, .1, .8, '#c9683f'), (-1.15, .0, .9, .5, '#a03f6a')):
        with s.gruppe(k=.05):
            for i in range(7): a = (i - 3) * .28; s.bez((x, y, z), (x + math.sin(a) * l * .3, y + l * .6, z), (x + math.sin(a) * l * .95, y + l * (1 - abs(a) * .3), z + r.uniform(-.1, .1)), .06, .03, f, d=(KNITTER, .015, 14, 0))
    farn(s, (-1.35, .0, .2), 1.2, 7, '#3f8f5a', 2, .06, faecher=(50, 130)); farn(s, (1.6, .1, -.4), 1.6, 8, '#2f7f55', 4, .07, faecher=(50, 130))
    w.fisch(s, (-.65, 1.75, .4), .62, '#d9a13c', '#f2dc94', 12); w.fisch(s, (.6, 2.15, -.4), .42, '#d96a4a', '#f4c9a0', 170); w.fisch(s, (.95, 1.85, -.7), .34, '#d96a4a', '#f4c9a0', 160)
    for i in range(12): s.ell((.2 + .12 * math.sin(i * 1.7), 1.3 + i * .14, .3), .02 + .012 * (i % 3), M('#d3f2ea', glanz=.9), art=KEIN_SCHATTEN)
    return s


@motiv('stosszaehne-am-strand', 'Zwei Stoßzähne am Strand', 'gewinn', 'gruen', 'foto')
def _(s=None):
    s = S((0, 1.55, 6), (0, 1.12, 0), 31, **TAG); s.meer(-.12)
    with s.gruppe(k=.1): s.box((0, -.32, .7), (4, .3, 1.5), M('#d2a65c', 'sand', f2='#e0bb75', s=1.5), rund=.2, d=(KNITTER, .05, 1.5, 0))
    ferne(s, 2.6, -9, .8, '#5f8f6a'); palme(s, (2.4, .5, -8.6), 1.9, .3, 1); palme(s, (3.0, .4, -8.6), 1.5, .4, 2)
    w_ = brokat('#e08a2e', '#f6cf6a', 11)
    mensch(s, (0, 0, .4), 0, haut='#7a4a30', frei=True, hose=w_, schaerpe='#c9702a', schuh=None, handL=(.09, 1.62, .27), handR=(-.09, 1.62, .27), ellL=(.7, -.4, .2), ellR=(-.7, -.4, .2), richtL=(-.1, 1, 0), richtR=(.1, 1, 0), greifL=.1, greifR=.1,
           kopfdreh=(18, 0, 0), hut=None, haar='#1a1310', bart=None, augen='zu', fussL=(.13, 0, 0), fussR=(-.13, 0, 0))
    stosszahn(s, (1.05, .12, 1.3), (-.6, -.05, 1.7), (-1.2, 1.25, 1.1), .12); stosszahn(s, (1.1, .1, 1.62), (-.5, -.05, 2.05), (-1.3, .95, 1.5), .12)
    for i, x in enumerate((-1.3, -.8, -.2, .5, 1.2)): gras(s, (x, .0, 1.9 - .1 * (i % 2)), .34, 12, '#5a9a4a', i, .32)
    with s.gruppe(): s.stein((.8, .0, .55), .1, .04, .02, '#d9704a', 5)
    return s


@motiv('verbundener-fuss', 'Der dankbare Fremde', 'gewinn', 'gruen', 'foto')
def _(s=None):
    s = S((0, 1.55, 6), (0, .95, 0), 30, **TAG); s.meer(-.15); ferne(s, 2.2, -8, .7, '#5f8f6a'); palme(s, (2.1, .4, -7.6), 1.7, .3, 1)
    with s.gruppe(k=.1): s.box((0, -.32, .7), (4, .3, 1.7), M('#d2a65c', 'sand', f2='#e0bb75', s=1.5), rund=.2, d=(KNITTER, .06, 1.5, 0))
    mensch(s, (-.62, 0, .3), 68, haut='#6f4229', frei=True, hose='#3f8a5a', schaerpe='#2f6a45', schuh=None, huefte=(0, .16, 0), lehnen=(-22, 0, 0), handL=(.35, .02, -.42), handR=(-.35, .02, -.42), greifL=.1, greifR=.1, fussL=(.12, 0, .72), fussR=(-.12, .14, 1.0), knieL=(.1, 1, .2), knieR=(0, 1, .2), hut=None, haar='#1a1310', bart=None, kopfdreh=(12, 0, 0), augen='offen')
    mensch(s, (.8, 0, .3), -78, hemd='#e8dfc8', weste='#2f4f9a', hose=ROT, schaerpe=GELB, hut='tuch', hutfarbe=ROT, huefte=(0, .3, 0), lehnen=(20, 0, 0), handL=(.12, .33, .55), handR=(-.12, .4, .58), fussL=(.18, 0, -.25), fussR=(-.18, 0, .1), knieL=(.3, .2, 1), knieR=(-.3, .6, 1), greifL=.7, greifR=.7, bart='spitz', kopfdreh=(20, 0, 0))
    with s.gruppe(): s.kap((.27, .16, .3), (.45, .2, .36), .075, .07, M('#f0e6d0', 'ringe', f2='#cdbfa2', s=4))
    for i, (x, z) in enumerate(((-1.3, 1.5), (.9, 1.6), (-.3, 1.7))): gras(s, (x, 0, z), .22, 8, '#8a9a4a', i, .2)
    s.fels((-1.35, .0, 1.1), (.4, .18, .3), fels_mat('#a07a55'), 2); stosszahn(s, (.35, .06, 1.25), (-.1, .0, 1.4), (-.5, .22, 1.3), .055); stosszahn(s, (.45, .05, 1.45), (0, .0, 1.62), (-.42, .2, 1.5), .055)
    return s


@motiv('gerippe', 'Das Gerippe im Sand', 'gewinn', 'gruen', 'foto')
def _(s=None):
    s = S((-.45, 1.8, 7), (-.4, 1.05, 0), 33, **TAG); sandboden(s, amp=.12); kn = M('#c4a47e', 'flecken', f2='#a5835e', s=4)
    with s.gruppe(k=.14):
        s.ell((-.2, 1.45, .2), (.62, .42, .42), kn, d=(KNITTER, .04, 4, 0)); s.bez((-.5, 1.4, .25), (-1.3, 1.3, .5), (-1.6, .55, .7), .3, .16, kn); s.ell((-.2, 1.52, .62), (.17, .15, .2), '#2a1a22', op='weg', k=.03); s.ell((-1.15, 1.18, .72), (.07, .05, .12), '#2a1a22', op='weg', k=.02)
        s.ell((.35, 1.55, .1), (.4, .34, .36), kn)
    with s.gruppe(k=.08): s.bez((.05, 1.05, .35), (-.6, .55, .7), (-1.6, .0, 1.0), .17, .1, kn, d=(KNITTER, .03, 4, 0))
    with s.gruppe():
        for i in range(6): s.kap((-.55 - i * .15, 1.08 - i * .1, .55 + i * .03), (-.58 - i * .15, .88 - i * .1, .6 + i * .03), .045, .008, '#efe2c4')
    with s.gruppe(k=.05): s.bez((.6, 1.55, 0), (1.5, 2.0, -.3), (2.6, 1.3, -.9), .13, .09, kn, d=(RINGE, .035, 45, 0))
    for i in range(8):
        u = i / 7; x, y, z = .8 + 1.5 * u, 1.7 + .25 * math.sin(u * 3.1) - .3 * u, -.1 - .65 * u
        for q in (1, -1): 
            with s.gruppe(): s.bez((x, y, z), (x + .05, y - .4, z + q * .75), (x - .1, y - 1.5 + .4 * u, z + q * .35), .05, .022, kn)
        with s.gruppe(): s.kap((x, y + .05, z), (x + .12, y + .38 - .15 * u, z), .045, .015, kn)
    krug(s, (-.12, .02, 1.35), .5, '#8d86a5', (0, 0, -8)); krug(s, (.35, .12, 1.15), .46, '#7f7898', (0, 0, -64))
    with s.gruppe(k=.02): s.ell((.95, .13, 1.2), (.13, .12, .12), '#e4d3ad'); s.ell((.91, .14, 1.31), .035, '#2a1a22', op='weg'); s.ell((1.0, .14, 1.31), .035, '#2a1a22', op='weg')
    s.kap((1.1, .06, 1.35), (1.4, .05, 1.2), .03, .03, '#e4d3ad')
    return s


@motiv('rappe', 'Der gebändigte Rappe', 'gewinn', 'gruen', 'foto')
def _(s=None):
    s = S((0, 1.6, 6.4), (0, 1.15, 0), 32, **TAG); sandboden(s, '#c99a55', '#d8b06a'); dschungel(s, -3.2, 4, f='#7a9a3f')
    with s.an((-.22, 0, 0), (0, 215, 0), .92): w.pferd(s)
    mensch(s, (1.0, 0, .1), -48, hemd='#c8553a', hose='#d97a3a', weste='#8a2f35', schaerpe=TUERKIS, hut='turban', hutfarbe='#2f5f9a', handL=(.1, 1.25, .45), handR=(-.12, 1.2, .5), greifL=1, greifR=1, bart='spitz')
    with s.gruppe(): s.bez((-1.05, 1.55, .3), (.0, 1.0, .5), (.72, 1.25, .35), .014, .014, '#5a3a24')
    for x in (-.9, -.6, -.1): s.ell((x, .06, .3), (.22, .1, .15), '#e3c48e', d=(KNITTER, .05, 6, x), art=OHNE_TUSCHE)
    with s.an((1.5, -.35, 1.8), (0, -150, 0), 1.25): mensch(s, haut='#6a3d28', frei=True, hut=None, haar='#17110f', bart=None, ohrring=True, hose='#7a3a5a', schaerpe=None)
    return s


@motiv('rochen', 'Der Rochen vor der Höhle', 'gewinn', 'gruen', 'foto')
def _(s=None):
    s = S((0, 1.5, 6), (0, 1.2, 0), 33, oben='#8fd3c4', mitte='#5fb3ac', unten='#3f8a90', nebelfarbe='#63b5b0', nebel=.09, nebelstart=5, sonnenfarbe=(.95, 1, .92), schattenfarbe=(.33, .4, .52), schraffur=.35)
    sandboden(s, '#8fae86', '#a9c49a', amp=.2); st = fels_mat('#9a6a48', '#b58a62')
    with s.gruppe(k=.25):
        for x, y, z, q, n in ((-1.7, 1.9, -.4, .9, 1), (-1.2, 2.9, -.5, .9, 2), (0, 3.2, -.6, .9, 3), (1.2, 2.9, -.4, .95, 4), (1.75, 1.8, -.3, .95, 5), (1.8, .6, .0, .9, 6), (-1.9, .6, -.2, .85, 7)): s.fels((x, y, z), (q, q * .85, q * .8), st, n)
    for x, h, q in ((.55, 1.7, .32), (1.0, 1.35, .28), (.2, 1.0, .25)): s.fels((x, h * .35, -1.7), (q, h * .7, q), fels_mat('#3a3f55', '#4d5570'), int(h * 9))
    with s.an((.0, 1.05, .9), (58, 24, -12), 1.05): w.rochen(s, f='#7d8a5c')
    for i, (x, y) in enumerate(((.2, 2.25), (.6, 2.05), (.9, 2.4))): w.fisch(s, (x, y, -.3), .4, '#4f9aa5', '#cfe9dc', 15 * i)
    for i in range(5): perle(s, (-.75 + .17 * i, .13 + .02 * (i % 2), 1.65 + .1 * (i % 2)), .09)
    farn(s, (-1.35, .1, 1.1), .7, 6, '#4a8a5a', 1, .06, faecher=(40, 130)); farn(s, (1.3, .1, 1.3), .8, 6, '#b8575a', 5, .05, faecher=(50, 130))
    return s


@motiv('harpyie', 'Die Harpyie', 'karten-verlieren', 'gruen', 'foto')
def _(s=None):
    s = S((0, 3.2, 6.4), (0, 1.5, 0), 34, **TAG, nebel=.035, nebelstart=8, nebelfarbe='#bfd9c4')
    s.boden((0, -2.2, 0), M('#5f9a4c', 'gras', f2='#7db55c', s=.45), .7, .28)
    for x, z, r in ((-5, -14, 3.4), (1, -17, 4), (6, -14, 3.2)): s.ell((x, -2.4, z), (r * 1.6, r, r), M('#7fa85a', 'gras', f2='#9abf6c', s=.5), d=(KNITTER, .3, .5, 0))
    with s.gruppe(): s.bez((-6, -1.75, -5), (-.5, -1.6, -1.5), (6, -1.75, -6), .28, .28, M('#8fd0dc', schraff=0), flach=1)
    with s.an((.0, 2.2, 0), (-8, 0, -8), .78): w.harpyie(s, .5)
    with s.an((.0, .02, .15), (0, 10, 12), .66): mensch(s, hemd=ROT, hose='#a3322c', hut='turban', handL=(.16, 1.95, .05), handR=(-.14, 1.95, .05), ellL=(1, 0, .2), ellR=(-1, 0, .2), fussL=(.25, .1, -.35), fussR=(-.1, 0, .2), knieL=(.3, 0, 1), greifL=1, greifR=1, augen='offen', bart='spitz', kopfdreh=(-15, 0, 0))
    r = random.Random(2)
    for i, (x, y) in enumerate(((-1.0, .5), (.95, .15), (-.75, -.15), (1.15, 1.15))):                   # verlorene Karten wirbeln
        with s.gruppe(): s.box((x, y, .5), (.14, .2, .006), M('#f6ead2', schraff=.2), rot=(r.uniform(-40, 40), r.uniform(-40, 40), r.uniform(-50, 50))); 
    return s


@motiv('falke', 'Der Falke jagt die Tauben', 'tauben-verlieren', 'gruen')
def _(s=None):
    s = S((0, 1.6, 7), (0, 1.6, 0), 32, **ABEND, gestirn=(.72, .3, .07, 0)); s.meer(-.6, '#6a7fa0', '#4a5f8a'); r = random.Random(1)
    s.fels((-2.2, .2, -1), (1.0, 1.9, .9), fels_mat('#7a4f48', '#9a6a55'), 4); s.fels((2.3, -.2, -2), (.9, 1.3, .9), fels_mat('#7a4f48', '#9a6a55'), 7)
    with s.an((.0, 2.3, 0), m=w.flug((-.35, -.55, .6), (.1, .65, .75)), skal=.85): w.vogel(s, 1.8, .35, '#8a5a38', '#5f3a28', '#b9814e', n=11)
    for x, y, z, q, t in ((-.7, .85, .8, .8, .9), (.5, .45, 1.1, .9, -.2), (.8, 1.3, .2, .7, .6)):
        with s.an((x, y, z), m=w.flug((-.8, -.2, .5), (.15, .8, .6)), skal=q): w.taube(s, t)
    for i in range(9): s.blatt((a := np.array([r.uniform(-1, 1), r.uniform(.4, 1.9), .6])), a + (.06, .05, 0), a + (.13, 0, 0), .025, '#f4efe6')
    return s


@motiv('alter-vom-meer', 'Der Alte vom Meer', 'aussetzen', 'gruen', 'foto')
def _(s=None):
    s = S((0, 1.75, 6), (0, 1.55, 0), 27, oben='#6fa06a', mitte='#8fbf7a', unten='#4f8a55'); wiese(s, '#3f7a40'); dschungel(s, -2.6, 6, 11, 2.6)
    p = mensch(s, (0, 0, 0), 6, 1.02, hemd=M('#d9743a', 'laengs', f2='#c8602c', s=10), hose='#c8452f', schaerpe=M('#efe6d2', 'schach', f2='#b83a3f', s=14), hut='turban', hutfarbe=ROT, handR=(-.62, 1.0, .25), greifR=1, handL=(.2, 1.42, .3), greifL=.8, richtL=(-.6, .6, .1), lehnen=(7, 0, 0), kopfdreh=(-4, 8, 0), brauen=-.8, augen='schmal', bart='schnurr', aermel=.5)
    gr = '#93a06a'
    with s.an((0, 1.95, -.12), (0, 0, 0), .8):                                                    # der Alte sitzt auf den Schultern
        with s.gruppe(k=.06): s.ell((0, .1, 0), (.2, .2, .16), gr); s.ell((0, .36, .02), (.18, .2, .13), gr); s.kap((0, .5, .02), (0, .62, .05), .07, .06, gr)
        for x in (1, -1):
            with s.gruppe(k=.05): s.kap((x * .12, .06, .05), (x * .3, -.08, .35), .085, .07, gr); s.kap((x * .3, -.08, .35), (x * .14, -.58, .42), .068, .045, gr); s.ell((x * .1, -.63, .5), (.05, .035, .11), gr)
            with s.gruppe(k=.04): s.kap((x * .2, .47, .0), (x * .38, .25, .1), .06, .05, gr); s.kap((x * .38, .25, .1), (x * .17, .08, .27), .05, .035, gr)
            hand(s, (x * .17, .08, .27), (-x * .8, -.2, .3), gr, .7, x)
        with s.an((0, .77, .1), (10, 8, 0), .17): kopf(s, haut=gr, hut=None, haar='#5d6a3c', bart='lang', bartfarbe='#6d7a48', brauen=1.2, nase=1.8, augen='schmal')
        r = random.Random(4)
        for i in range(16): a = r.uniform(.1, 3.04); c, q = math.cos(a), math.sin(a); L = r.uniform(.2, .36); s.blatt((c * .13, .86 + q * .08, .02), (c * L * 1.0, .9 + q * L * .9, .05), (c * L * 1.6, .8 + q * L * 1.1, .1), .045, _heller('#7a8a3f', r.uniform(.75, 1.3)))
    farn(s, (-1.0, .1, .9), 1.5, 7, '#2f7a45', 1, .13); farn(s, (1.15, .0, .8), 1.7, 7, '#2a6f4a', 2, .14); farn(s, (-1.2, 1.7, -.5), 1.0, 6, '#3f8a4a', 3, .1, faecher=(-20, 80)); farn(s, (1.25, 1.9, -.5), 1.0, 6, '#3f8a4a', 4, .1, faecher=(100, 200))
    return s


@motiv('grube', 'In der Grube', 'aussetzen', 'gruen', 'foto')
def _(s=None):
    s = S((0, 6.6, 4.4), (0, -.35, .0), 33, sonne=(-.35, .8, .25), oben='#e0a050', mitte='#e0a050', unten='#e0a050')
    with s.gruppe(k=.12):
        s.box((0, -2.05, 0), (5, 2, 5), M('#d2a052', 'sand', f2='#deb468', s=1.3), rund=.05); s.dreh((0, -3.4, 0), [(.85, 0), (1.15, .6), (1.4, 1.6), (1.58, 3.0), (1.7, 3.9)], M('#a5532c', 'fels', f2='#c4723a', s=1.4), op='weg', d=(FALTEN, .06, 17, 0, 1))
    s.zyl((0, -3.42, 0), 1.2, 1.2, .1, '#7a4a30')
    for i, (x, z, ro) in enumerate(((-.42, -.1, 160), (.1, -.5, 200), (.45, .1, 120), (-.05, .35, 0))):
        mensch(s, (x, -3.3, z), ro, .62, hemd=('#c8553a', '#3f6fa0', '#d9a13c', '#efe6d2')[i], hose=('#3a4a7a', '#8a3a3f', '#2f7d54', ROT)[i], hutfarbe=('#efe6d2', ROT, '#2f7d54', GELB)[i], handL=(.32, 1.95, .1), handR=(-.32, 1.9 if i != 2 else .9, .1), ellL=(1, 0, 0), ellR=(-1, 0, 0), kopfdreh=(-35, 0, 0), greifL=.1, greifR=.1, bart=('spitz', 'voll', 'schnurr', 'lang')[i], augen='offen')
    for i, (x, z, r) in enumerate(((-1.75, -1.6, .25), (1.8, -1.5, .2), (1.7, 1.75, .28), (-1.7, 1.7, .2), (.2, -2.2, .13))): s.fels((x, .0, z), (r, r * .7, r), fels_mat('#a5805c'), i)
    with s.gruppe(): s.bez((1.45, .05, -.7), (1.25, -.6, -.55), (1.05, -1.9, -.45), .035, .03, M('#c9a56a', 'ringe', f2='#9a7a48', s=22)); s.kap((1.8, .1, -.95), (1.45, .06, -.7), .035, .035, '#c9a56a')
    return s


@motiv('riesenaffe', 'Der Riesenaffe wirft Felsen', 'nochmal', 'gruen', 'foto')
def _(s=None):
    s = S((0, 1.9, 6.4), (0, 1.35, 0), 33, **TAG); s.meer(-.3, '#6fb8a6', '#4a9a92')
    with s.gruppe(k=.15): s.fels((-1.6, -.4, .6), (1.5, .9, 1.0), fels_mat('#8a5a40'), 3); s.fels((-.4, -.75, 1.6), (1.1, .6, .7), fels_mat('#8a5a40'), 4)
    with s.an((-.85, .0, .4), (0, 0, 0), .9): w.riesenaffe(s); s.fels((.85, 3.02, .15), (.42, .33, .36), fels_mat('#6d6675', '#857d8c'), 9)
    dhau(s, (1.15, -.28, -2.6), (4, 160, 8), .42, wappen=2); s.fels((.55, 1.5, -1.2), .13, fels_mat('#6d6675'), 2); s.fels((.85, 1.05, -1.8), .1, fels_mat('#6d6675'), 5)
    s.ell((.7, -.2, -1.9), (.2, .3, .15), '#eef5ee', d=(KNITTER, .1, 6, 0), art=OHNE_TUSCHE)
    for i in range(7): s.blatt((-1.5, 3.05, 1.0), (-1.2 + .12 * i, 3.1 - .03 * i, 1.1), (-1.15 + .16 * i, 2.75 - .05 * (i % 3), 1.2), .13, _heller('#4f8f45', .85 + .07 * i))
    return s


@motiv('flaschengeist', 'Der Geist aus der Truhe', 'tausch-diamanten-perlen', 'gruen', 'foto')
def _(s=None):
    s = S((0, 2.3, 6), (0, 1.25, 0), 32, **GOLDEN); sandboden(s, '#d99f48', '#e3b260', amp=.04)
    truhe(s, (-.75, 1.0, -1.2), .55, (0, 32, 0), auf=70); s.box((-.75, .45, -1.25), (.8, .55, .5), fels_mat('#b9803f'), rund=.2, d=(KNITTER, .06, 3, 0))
    f = '#c9dcd4'; m = M(f, 'flecken', f2='#e2efe6', s=2.4)
    with s.gruppe(k=.12): s.bez((-.7, 1.55, -1.1), (-.35, 2.5, -1.0), (.35, 2.45, -.7), .06, .2, m, d=(KNITTER, .04, 4, 1)); s.bez((.35, 2.45, -.7), (1.05, 2.35, -.4), (.85, 1.7, -.05), .2, .36, m, d=(WICKEL, .05, 5, 0, .5))
    with s.gruppe(k=.12): s.ell((.75, 1.42, .1), (.42, .4, .32), m); s.ell((.6, 1.3, .2), (.36, .3, .28), m)
    for a, b, c in (((1.02, 1.35, .15), (1.25, .75, .4), (.45, .32, 1.2)), ((.4, 1.3, .3), (.1, .95, .65), (-.35, .62, .95))):
        with s.gruppe(k=.05): s.kap(a, b, .11, .075, m); s.kap(b, c, .075, .045, m)
        hand(s, c, np.array(c) - b, f, .8, 1, .06, zeigt=True)
    with s.an((.38, 1.12, .55), (30, -30, 14), .26): kopf(s, haut='#dfeae2', hut='turban', hutfarbe='#e6efe6', bart='spitz', bartfarbe='#23222e', nase=1.7, brauen=1.1, mund=.7, augen='offen', iris='#3f8a7a')
    r = random.Random(3)
    for i in range(7): x, z = r.uniform(-1.0, .25), r.uniform(.9, 2.1); (brillant if i % 2 else perle)(s, (x, .12, z), .12 if i % 2 else .1)
    for i in range(10): x, z = r.uniform(-1.05, .35), r.uniform(.8, 2.1); s.stein((x, r.uniform(.25, .6), z), .035, .07, .07, M('#fff3b0', leucht=1), 4, art=KEIN_SCHATTEN | OHNE_TUSCHE)
    return s


@motiv('segel-voraus', 'Segel voraus', 'schiff-vor', 'gruen')
def _(s=None):
    s = S((-.3, 1.9, 6), (.1, 1.35, 0), 34, **TAG); s.meer(-.9)
    with s.gruppe(): s.rumpf((-1.2, .55, .6), 2.9, 1.25, 1.5, .55, holz(s=5), spitz=2.2); s.rumpf((-1.2, .9, .6), 2.75, 1.1, 1.1, .55, holz('#9a6a42', 5), op='weg', spitz=2.2)
    with s.gruppe(): s.bez((-3, 1.0, 1.9), (-.2, .3, 2.2), (1.65, 1.3, .7), .05, .05, GOLD)
    s.kap((-1.35, -.2, -.1), (-1.25, 4, -.1), .11, .09, '#6b4329')
    s.platte((0, 0, -.05), [(-3, 1.9), (-1.0, 3.4), (.0, 4.4), (-.35, 2.4), (-1.4, 1.7)], .015, '#e3a040', bauch=.3)
    mensch(s, (.05, .02, .35), 58, 1.0, hemd='#efe6d2', weste='#2f4f9a', hose=ROT, schaerpe=GELB, handR=(-.1, 1.66, .5), handL=(.12, 1.66, .5), ellL=(.7, -.6, .2), ellR=(-.7, -.6, .2), greifL=1, greifR=1, bart='spitz', kopfdreh=(0, 0, 0))
    q = drehung((0, 58, 0)) @ np.array([0, 1.67, .42]) + (.05, .02, .35); r_ = drehung((0, 58, 0)) @ np.array([0, .02, 1])
    with s.gruppe(): s.kap(q, q + r_ * .3, .05, .05, M(GOLD, glanz=.6)); s.kap(q + r_ * .28, q + r_ * .55, .062, .062, '#7a3f2a'); s.kap(q + r_ * .55, q + r_ * .58, .07, .07, M(GOLD, glanz=.6))
    dhau(s, (2.0, -.8, -8), (0, 200, 0), .72, segel='#efe6d2', wappen=3); ferne(s, 3.6, -14, 1.2)
    return s


@motiv('meergeist', 'Der Meergeist zieht das Schiff zurück', 'schiff-zurueck', 'gruen', 'foto')
def _(s=None):
    s = S((0, 1.6, 6.6), (0, 1.2, 0), 32, **TAG); s.meer(-.05, '#7dbb8a', '#4f9a7f', amp=.3, freq=.9)
    dhau(s, (-.5, .1, .0), (6, 195, 12), .7, wappen=3)
    f = '#b9c46a'; m = M(f, 'flecken', f2='#d3da8c', s=3)
    with s.an((.82, .7, .1), (0, 0, 0), .85):
        with s.gruppe(k=.1): s.ell((0, .55, 0), (.3, .24, .2), m, rot=(0, 0, 25)); s.bez((.2, .45, 0), (.9, .3, -.1), (.5, -.1, 0), .2, .12, m); s.bez((.5, -.1, 0), (.1, -.45, .1), (.9, -.75, .1), .12, .03, m)
        for z in (.18, -.18):
            with s.gruppe(k=.04): s.kap((-.15, .62, z), (-.4, .42, z), .085, .065, m); s.kap((-.4, .42, z), (-.72, .5, z * .8), .062, .045, m)
            hand(s, (-.72, .5, z * .8), (-1, .1, 0), f, .8, 1, .07)
        with s.an((-.2, .95, .05), (0, -55, 0), .2): kopf(s, haut=f, hut=None, haar='#7d8a3c', bart='spitz', bartfarbe='#6d7a34', augen='offen', brauen=1, nase=1.5, mund=.6)
    for i in range(9): s.ell((-1.3 + i * .32, .05 + .1 * (i % 2), 1.1), (.2, .1, .1), '#eef6ea', d=(KNITTER, .07, 6, i), art=OHNE_TUSCHE)
    return s


@motiv('vogel-roch', 'Der Vogel Roch trägt das Schiff', 'hoehle-diebe', 'gruen', 'foto')
def _(s=None):
    s = S((0, 1.6, 7), (0, 1.6, 0), 32, **TAG); s.meer(-.7, '#8fcfc4', '#5aa9a4', amp=.22, freq=.8)
    with s.an((-.1, 2.5, 0), m=w.flug((.7, -.12, .6), (-.05, .75, .65)), skal=1.0): w.vogel(s, 1.75, .3, '#b0502c', '#8a3522', '#c9683a', n=13, schwanz=1.3)
    dhau(s, (-.1, .95, .35), (0, 12, 16), .5, wappen=1)
    for i in range(16): u = i / 15; s.ell((-.35 - .5 * u + .1 * math.sin(i * 2), .85 - 1.5 * u, .4), (.07 + .18 * u, .13 + .08 * u, .1 + .1 * u), M('#e6f3ee', schraff=.2), d=(KNITTER, .06, 7, i), art=OHNE_TUSCHE | KEIN_SCHATTEN)
    for i in range(8): s.ell((-1.5 + i * .3, -.6 + .12 * math.sin(i * 2.2), .8), (.28, .16, .2), '#eef6f0', d=(KNITTER, .1, 5, i), art=OHNE_TUSCHE)
    ferne(s, 2.4, -9, .9)
    return s


@motiv('vulkan', 'Der Vulkan bricht aus', 'hoehle-piraten', 'gruen', 'foto')
def _(s=None):
    s = S((0, 1.7, 7.5), (0, 1.75, 0), 33, **TAG); wiese(s, '#5f7f3a', '#7f9f4a')
    with s.gruppe(k=.1): s.dreh((0, 0, -3), [(2.1, -.2), (1.35, .6), (.95, 1.4), (.72, 2.0), (.55, 2.05), (.4, 1.75)], M('#a34f34', 'fels', f2='#c06a44', s=1.1), d=(FALTEN, .1, 11, 0, 1))
    with s.gruppe(KEIN_SCHATTEN): s.zyl((0, 1.8, -3), .5, .55, .3, M('#ffb52e', leucht=1.1))
    with s.gruppe(OHNE_TUSCHE | KEIN_SCHATTEN, k=.1): s.zyl((0, 1.9, -3), .45, .6, 1.2, M('#f6dfae', 'laengs', f2='#e8b45a', s=9, leucht=.6))
    r = random.Random(4)
    for i in range(17):
        a = i / 16; x = r.uniform(-1, 1) * (1.0 + .7 * math.sin(a * 3.1)); y = 3.05 + a * 1.7; s.ell((x, y, -3 + r.uniform(-.5, .5)), r.uniform(.45, .75), M(r.choice(('#c9b7a8', '#a5949a', '#e0c9a0', '#8f8290')), 'flecken', f2='#d9b070', s=1.8), d=(KNITTER, .16, 2.4, i))
    for i in range(7): a = r.uniform(.3, 2.8); L = r.uniform(.7, 1.6); s.fels((math.cos(a) * L, 2.3 + math.sin(a) * L * .7, -2.4), .09, M('#e8662a', leucht=.8), i)
    with s.gruppe(): s.bez((.35, 1.85, -2.5), (.6, 1.2, -2.0), (.55, .5, -1.55), .09, .16, M('#f08a2a', leucht=.8), flach=1); s.bez((-.3, 1.85, -2.45), (-.45, 1.3, -2.0), (-.75, .75, -1.7), .07, .11, M('#f08a2a', leucht=.8))
    for i in range(9): busch(s, (r.uniform(-2.2, 2.2), -.1, r.uniform(-1, 1.2)), r.uniform(.45, .7), i, _heller('#5a7f38', r.uniform(.8, 1.3)))
    farn(s, (-1.6, -.1, 2.0), 1.3, 7, '#24402f', 1, .1); farn(s, (1.5, -.1, 2.0), 1.4, 8, '#24402f', 2, .1); farn(s, (1.8, 1.1, .8), 1.0, 6, '#3f8a4a', 6, .1, faecher=(90, 200)); palme(s, (-1.7, 0, -.6), 1.5, .2, 5)
    return s


def _beutel(s, text_f, seed=0):
    f = '#8a4f34'
    with s.gruppe(k=.1):
        s.ell((0, 1.05, 0), (1.12, 1.0, .95), M(f, 'fell', f2='#a5653f', s=1.8), d=(KNITTER, .04, 3, seed)); s.ell((0, .35, 0), (1.0, .4, .85), f)
        s.dreh((0, 1.85, 0), [(.62, 0), (.36, .2), (.34, .3), (.52, .5), (.72, .72)], M(f, 'fell', f2='#a5653f', s=2), d=(FALTEN, .06, 9, 0, 1))
        r = random.Random(seed)
        for i in range(12): a = r.uniform(-1.2, 1.2); y = r.uniform(.2, .75); s.ell((math.sin(a) * .98, y, math.cos(a) * .86), (.2, .2, .1), f, k=.05)
    with s.gruppe(): s.ring((0, 2.08, 0), .4, .055, M('#e0b768', 'ringe', f2='#b98a42', s=3)); s.ring((0, 2.17, 0), .38, .05, M('#e0b768', 'ringe', f2='#b98a42', s=3)); s.bez((.3, 2.1, .3), (.55, 2.0, .5), (.5, 1.65, .8), .04, .03, '#e0b768')


def schriftzug(s, text, pos, h, f, wölb=1.0, tief=.02, weit=.72):
    """Handgemalte Druckbuchstaben auf einer Rundung."""
    B = {'S': [[(1, .85), (.5, 1.1), (.05, .8)], [(.05, .8), (.1, .5), (.5, .5)], [(.5, .5), (1, .45), (.95, .2)], [(.95, .2), (.6, -.12), (0, .15)]], 'O': [[(.5, 1), (-.1, 1), (0, .5)], [(0, .5), (0, 0), (.5, 0)], [(.5, 0), (1.1, 0), (1, .5)], [(1, .5), (1, 1), (.5, 1)]],
         'U': [[(0, 1), (0, .6), (0, .35)], [(0, .35), (.45, -.35), (.95, .35)], [(.95, .35), (1, .7), (1, 1)]], 'A': [[(0, 0), (.25, .6), (.5, 1)], [(.5, 1), (.8, .5), (1, 0)], [(.2, .38), (.5, .42), (.82, .38)]], 'N': [[(0, 0), (.02, .5), (0, 1)], [(0, 1), (.5, .5), (1, 0)], [(1, 0), (.98, .5), (1, 1)]],
         'H': [[(0, 0), (.02, .5), (0, 1)], [(1, 0), (.98, .5), (1, 1)], [(0, .5), (.5, .54), (1, .5)]], 'I': [[(.5, 0), (.52, .5), (.5, 1)]], 'L': [[(.1, 1), (.12, .5), (.1, 0)], [(.1, 0), (.5, .03), (.95, 0)]]}
    n = len(text); b = h * weit
    for i, c in enumerate(text):
        with s.gruppe(OHNE_TUSCHE):
            for st in B[c]:
                q = []
                for x, y in st: X = (i - n / 2 + .5) * b * 1.32 + (x - .5) * b; a = X / wölb; q.append((pos[0] + math.sin(a) * wölb, pos[1] + y * h + .05 * h * math.sin(i * 2.3), pos[2] - wölb + math.cos(a) * wölb))
                s.bez(*q, h * .085, h * .075, M(f, schraff=.3))


@motiv('beutel-nhill', 'Ein Beutel für Nhill', 'stadt-nhill', 'gruen')
def _(s=None):
    s = S((0, 1.7, 6.6), (0, 1.35, 0), 30, **TAG); sandboden(s, '#c49a5c', '#d3ad70'); _beutel(s, 0, 2); schriftzug(s, 'NHILL', (0, .98, 1.02), .37, '#f4d466')
    dschungel(s, -4, 3, 8, 3); 
    for i in range(6): muenze(s, (-1.1 + .4 * i, .06, 1.3 + .1 * (i % 3)), .12, (12 * i, 0, 10))
    return s


@motiv('piratenduell', 'Zweikampf mit den Piraten', 'raub-perlen-diamanten', 'gruen', 'foto')
def _(s=None):
    s = S((0, 1.35, 6), (0, 1.25, 0), 32, **TAG); sandboden(s, amp=.08)
    p = mensch(s, (-.75, 0, -.9), 95, 1.0, haut='#b9794e', frei=True, hose=M('#efe6d2', 'laengs', f2='#7a86b0', s=14), schaerpe='#5a6aa0', hut='tuch', hutfarbe='#33406f', handR=(-.15, 2.0, .3), handL=(.3, 1.2, .5), ellR=(-.6, .3, -.5), greifR=1, fussL=(.2, 0, .45), fussR=(-.2, .06, -.45), lehnen=(14, 0, 0), bart='voll', brauen=1)
    saebel(s, p['h-1'], (.55, .75, .1), .85)
    p = mensch(s, (.35, 0, -1.6), -70, 1.0, hemd='#c8452f', hose='#c8652f', schaerpe=GRUEN, hut='turban', hutfarbe='#2f7d54', handR=(-.3, 1.35, .45), handL=(.35, 1.1, .3), greifR=1, fussL=(.22, 0, .25), fussR=(-.22, 0, -.3), brauen=.5, bart='spitz', augen='offen')
    saebel(s, p['h-1'], (-.5, .8, .2), .8)
    with s.an((.95, -.5, 2.0), (0, 160, 0), 1.3): mensch(s, haut='#5a3424', frei=True, hose=M('#8a3a3f', 'laengs', f2='#6a2a35', s=10), schaerpe=M('#a5703a', 'ringe', f2='#7a4a28', s=3), hut='tuch', hutfarbe='#6a3a4a', bart=None, handL=(.42, .95, .15), handR=(-.42, .95, .2), greifL=1, greifR=1)
    saebel(s, (.38, .8, 1.75), (-.1, 1, 0), 1.0)
    for i in range(4): perle(s, (-.5 + .2 * i, .1, .9 + .12 * (i % 2)), .08)
    brillant(s, (-.95, .16, 1.0), .15); truhe(s, (-1.35, 0, .2), .32, (0, 40, 0), 55, fuell=1)
    return s


@motiv('piratenschiff', 'Das Piratenschiff holt auf', 'raub-ambra-elfenbein', 'gruen')
def _(s=None):
    s = S((0, 1.7, 7), (0, 1.35, 0), 33, oben='#2f3a5f', mitte='#6f7f9a', unten='#c9b7a0', wolken=.8, wolkenfarbe='#8f92a8', schattenfarbe=(.36, .34, .54)); s.meer(-.35, '#5f93a0', '#3a6a80', amp=.2, freq=.9)
    dhau(s, (-.25, -.3, -1.6), (5, -28, 5), 1.05, segel='#33303f', wappen=5, wappenfarbe='#efe6d2', holzfarbe='#4f342c', flagge='#1d1a24')
    with s.gruppe(): s.box((0, -.15, 3.2), (3, .28, .8), holz('#8a5a38', 6), rund=.03)
    with s.gruppe(): s.box((0, .42, 2.5), (3, .05, .07), holz('#a5703f', 6)); [s.zyl((x, .1, 2.5), .05, .05, .32, '#7a4c2e') for x in (-1.4, -.95, -.5, -.05, .4, .85, 1.3)]
    krug(s, (-.9, .3, 2.9), .55, '#9aa0b8'); krug(s, (-.58, .3, 3.0), .48, '#8a90aa'); stosszahn(s, (.4, .42, 2.95), (.0, .32, 3.1), (-.3, .8, 2.9), .06); stosszahn(s, (.5, .4, 3.05), (.1, .3, 3.2), (-.2, .7, 3.0), .055)
    mensch(s, (.68, .1, 2.85), -165, .72, hemd='#d9a13c', hose='#2f4f9a', weste=ROT, handL=(.55, 1.7, .2), handR=(-.2, 1.7, .3), greifL=.1, greifR=.1, ellL=(1, 0, 0))
    return s


@motiv('wasserfall', 'Der Affe am Wasserfall', 'verlust-diamanten', 'gruen', 'foto')
def _(s=None):
    s = S((0, 1.7, 6.4), (0, 1.35, 0), 33, oben='#a9cf8a', mitte='#8fc07a', unten='#6aa66a'); s.meer(-.05, '#8fc99a', '#5aa585', amp=.05); r = random.Random(8)
    with s.gruppe(k=.2):
        for i in range(7): s.fels((-2.4 + i * .8, 1.7 + .5 * math.sin(i), -3.2), (1.0, 2.6, .8), fels_mat('#5f8a55', '#7fae66'), i)
    with s.gruppe(OHNE_TUSCHE): s.box((-.55, 2.0, -2.2), (.2, 2.1, .12), M('#e9f6f0', 'laengs', f2='#bfe2dc', s=16), rund=.1, d=(HAAR, .05, 7, 0, .2))
    for i in range(12): a = i * .52; s.ell((-.55 + .5 * math.cos(a), .15 + .22 * abs(math.sin(a)), -1.7 + .3 * math.sin(a)), .24, '#f4faf4', d=(KNITTER, .1, 6, i), art=OHNE_TUSCHE | KEIN_SCHATTEN)
    with s.an((-.62, .5, -.4), (-8, 20, 0), .22): kopf(s, haut=HAUT, hut=None, haar='#4a2a1c', bart='spitz', augen='zu', mund=.6)
    with s.gruppe(k=.08): s.kap((-.9, .08, -.42), (-.34, .08, -.42), .15, .15, HAUT); s.kap((-.62, .1, -.42), (-.62, .35, -.42), .08, .08, HAUT)
    for i in range(9): farn(s, (r.uniform(-2.2, 2.2), r.uniform(.2, 2.6), -2.4), r.uniform(.7, 1.2), 6, _heller('#4f9a4a', r.uniform(.8, 1.3)), i, .11)
    with s.gruppe(k=.15): s.fels((1.25, -.08, .9), (.95, .5, .7), fels_mat('#8a5a40'), 5)
    s.bez((1.2, 3.6, -.2), (1.9, 2.0, -.1), (1.75, -.2, -.3), .5, .42, M('#8a4f30', 'fell', f2='#a5653f', s=2.5), d=(HAAR, .05, 4, 0, .3))
    with s.an((.9, .42, 1.0), (0, -30, 0), 1.0): w.affe(s, handR=(-.5, .4, .3), handL=(.2, .55, .35), blick=-10)
    sack(s, (.28, .42, 1.35), .14, '#8a4a3a'); brillant(s, (.2, .38, 1.62), .09); brillant(s, (.45, .36, 1.68), .075)
    return s


@motiv('affe-am-wrack', 'Der Affe stiehlt den Krug', 'verlust-ambra', 'gruen', 'foto')
def _(s=None):
    s = S((0, 1.5, 6.4), (0, 1.15, 0), 33, **NACHT, gestirn=(.8, .84, .05, 1), gestirnfarbe='#f6efcf'); s.meer(-.25, '#3f5f90', '#2a4070')
    with s.gruppe(k=.1): s.box((0, -.32, 1.2), (4, .3, 1.7), M('#a5946f', 'sand', f2='#b9a880', s=1.5), rund=.2, d=(KNITTER, .06, 1.5, 0))
    with s.an((-1.2, .75, -.7), (0, 22, 10), 1.45):
        with s.gruppe(): s.rumpf((0, .1, 0), 1.7, .55, .85, .5, holz('#7a4c30', 8)); s.rumpf((0, .24, 0), 1.6, .46, .6, .5, HOLZ_DUNKEL, op='weg')
        s.kap((.1, 0, 0), (.4, 2.4, -.2), .07, .05, '#5a3a26'); s.kap((-1.4, .9, 0), (1.3, 1.5, -.1), .035, .025, '#5a3a26')
    with s.an((-.35, .0, 1.1), (0, 0, 24), 1.55): krug(s, (0, 0, 0), .62, '#9aa2b8')
    with s.gruppe(): s.bez((-.5, .85, 1.2), (.1, .9, 1.5), (.55, .75, 1.3), .025, .025, M('#d9b87a', 'ringe', f2='#a5854c', s=16))
    with s.an((.82, .0, 1.15), (0, -24, 0), 1.3): w.affe(s, f='#a5663f', handL=(.2, .5, .4), handR=(-.42, .62, .25), schwanz=True, blick=-15)
    s.licht((.7, 1.9, 3.0), (.75, .68, .55), 5)
    return s


# ---- Lebensgefahr
@motiv('schwimmer', 'Perlentaucher und Haie', 'gefahr-perlen', 'gruen', 'foto')
def _(s=None):
    s = S((0, 1.0, 5.2), (0, .95, 0), 30, **TAG); s.meer(-.1, '#8fc6ba', '#5aa39c', amp=.2, freq=1.4)
    mensch(s, (.1, -1.08, .3), -32, 1.05, hemd='#c8453f', hose=ROT, schaerpe=None, hut='turban', hutfarbe='#c8453f', handR=(-.75, 1.12, .75), handL=(.7, 1.05, .1), greifR=.1, greifL=.2, brauen=-.6, augen='schmal', bart='spitz', kopfdreh=(0, 14, 0), aermel=.5, kopfgross=1.15)
    for x, z, g in ((-1.05, -1.4, .55), (-.55, -2.2, .45), (1.25, -2.6, .4)):
        with s.gruppe(): s.platte((x, -.05, z), [(-.3 * g / .5, 0), (.32 * g / .5, 0), (.22 * g / .5, .25 * g / .5), (.3 * g / .5, .62 * g / .5), (0, .42 * g / .5)], .03, M('#4a5a6a', glanz=.4), rot=(0, 20, 0), rund=.02)
    for i in range(12): s.ell((-1.2 + i * .23, .02 + .08 * math.sin(i * 1.9), .95 + .06 * (i % 3)), (.17, .09, .12), '#f2f9f2', d=(KNITTER, .07, 8, i), art=OHNE_TUSCHE)
    for i in range(5): perle(s, (-.25 + .17 * i, .17, 1.62 + .04 * (i % 2)), .07)
    s.ell((.1, .02, 1.6), (.55, .13, .3), M('#e8c9b0', 'laengs', f2='#d3a58f', s=20)); return s


@motiv('elefant', 'Der wütende Elefant', 'gefahr-elfenbein-18', 'gruen')
def _(s=None):
    s = S((.2, 1.35, 6.4), (0, 1.35, 0), 33, oben='#7fb87a', mitte='#a5cf85', unten='#5f9a5a'); wiese(s); dschungel(s, -3, 2, 11, 2.8)
    with s.an((-.3, 0, -.4), (0, -48, 0), 1.2): w.elefant(s, .6)
    for i, (x, z, q) in enumerate(((-1.0, 1.7, 1), (.75, 1.9, -1), (1.0, 1.4, -1))): stosszahn(s, (x, .1, z), (x + q * .3, .05, z + .15), (x + q * .5, .45, z), .07)
    farn(s, (-1.5, 0, 1.6), 1.1, 6, '#2a6f42', 1, .12); farn(s, (1.45, 0, 1.0), 1.4, 7, '#2a6f42', 2, .13)
    for i in range(6): s.ell((-.9 + i * .35, .08, .7), (.24, .13, .16), '#d9cba0', d=(KNITTER, .07, 6, i), art=OHNE_TUSCHE)
    return s


@motiv('panther', 'Der schwarze Panther', 'gefahr-ambra-9', 'gruen')
def _(s=None):
    s = S((0, 1.35, 6.2), (0, 1.15, 0), 32, oben='#3f7a5a', mitte='#5f9a68', unten='#2f5f45', nebel=.06, nebelstart=6, nebelfarbe='#5f9a78'); wiese(s, '#3a6a3a', '#4f8548'); dschungel(s, -3.2, 9, 10, 2.8, '#24583c')
    for x, h in ((-1.1, 2.6), (1.15, 1.5)):
        with s.gruppe(k=.03): s.zyl((x, 0, -1.5), .27, .25, h, M('#a59a80', 'laengs', f2='#8f8468', s=12), d=(KNITTER, .02, 5, 0)); s.box((x, h, -1.5), (.36, .1, .36), '#b3a88c'); s.box((x, .08, -1.5), (.38, .12, .38), '#b3a88c')
    s.fels((.0, .1, .1), (1.5, .42, .7), fels_mat('#8f8a78', '#a8a28c'), 4)
    with s.an((-.22, .44, .15), (0, -42, 0), 1.0): w.panther(s)
    for i, (x, z, h) in enumerate(((-.95, 1.35, .5), (-.6, 1.55, .42), (.95, 1.35, .52), (.62, 1.6, .4), (.2, 1.75, .38))): krug(s, (x, 0, z), h, ('#9aa0b8', '#8a90aa')[i % 2])
    farn(s, (-1.4, 0, 1.2), 1.2, 7, '#22603c', 3, .12); farn(s, (1.4, 1.9, .3), 1.1, 6, '#2f7a45', 5, .12, faecher=(110, 220))
    return s


@motiv('kobra', 'Die Kobra', 'gefahr-ambra-6', 'gruen')
def _(s=None):
    s = S((0, 1.45, 6), (0, 1.25, 0), 31, oben='#3a2a35', mitte='#3a2a35', unten='#3a2a35', sonnenfarbe=(.95, .85, .8), schattenfarbe=(.35, .28, .45), hintergrund=1); s.boden((0, 0, 0), fels_mat('#7a5a50'), .08, 1); st = fels_mat('#7f5a55', '#96706a')
    with s.gruppe(k=.3):
        for i in range(11): a = -.35 + i * .384; s.fels((2.0 * math.cos(a), .9 + 1.9 * math.sin(a), -.9), (.8, .75, .7), st, i)
    s.box((0, 2, -3), (4, 4, .2), M('#4a3340'))
    with s.an((0, .0, .1), (0, -10, 0), 1.12): w.kobra(s)
    for i, (x, z, h) in enumerate(((-1.0, .5, .62), (-.72, 1.2, .5), (1.0, .5, .6), (.75, 1.25, .5), (1.2, 1.1, .45), (-1.2, 1.15, .42))): krug(s, (x, 0, z), h, ('#a5aac0', '#9095b0')[i % 2])
    s.licht((-.6, 2.4, 2.4), (.95, .62, .3), 5); s.licht((1.2, .6, 2.6), (.5, .3, .15), 3); return s


@motiv('roch-nest', 'Das Nest des Vogels Roch', 'gefahr-diamanten-5', 'gruen')
def _(s=None):
    s = S((0, 2.4, 6.6), (0, 1.5, 0), 33, **TAG); st = fels_mat('#a5805c', '#c09a70'); r = random.Random(6)
    with s.gruppe(k=.2): s.fels((0, -.6, .2), (2.0, 1.3, 1.5), st, 3); s.fels((-2.1, .2, -1.4), (.9, 1.8, .9), st, 6); s.fels((2.2, -.1, -1.6), (.9, 1.5, .9), st, 8)
    with s.gruppe(k=.03): s.dreh((0, .42, .4), [(.5, 0), (1.05, .12), (1.22, .42), (1.1, .5), (.8, .3), (.3, .2)], M('#8a5f34', 'fell', f2='#a8783f', s=5), d=(HAAR, .07, 6, 0, .4))
    for i in range(46): a = r.uniform(0, 6.28); R = r.uniform(.95, 1.25); t = a + 1.57 + r.uniform(-.4, .4); l = r.uniform(.3, .6); s.kap((R * math.cos(a), .75 + r.uniform(-.1, .18), .4 + R * math.sin(a)), (R * math.cos(a) + l * math.cos(t), .8 + r.uniform(-.1, .2), .4 + R * math.sin(a) + l * math.sin(t)), .03, .015, M(r.choice(('#a5743f', '#7a5230', '#c4945a')), tusche=.6))
    for x, z, q in ((-.45, .3, -14), (.4, .25, 12), (0, .0, 0)): s.ell((x, 1.05, z), (.32, .44, .32), M('#efe4cc', 'flecken', f2='#cdb795', s=5), rot=(0, 0, q))
    for i, (x, z) in enumerate(((-.7, .95), (-.32, 1.1), (.1, 1.0), (.45, 1.1), (.78, .85))): brillant(s, (x, .88, z), .16, (20, i * 30, i * 14 - 20))
    with s.an((0, 2.5, -1.2), m=w.flug((.25, -.3, .85), (.0, .8, .5)), skal=.95): w.vogel(s, 1.75, .45, '#a4552f', '#7a3a24', '#d6b48a', n=12)
    return s


@motiv('riesenschlange', 'Die Riesenschlange', 'gefahr-diamanten-7', 'gruen')
def _(s=None):
    s = S((0, 1.6, 6.2), (0, 1.3, 0), 33, **TAG); st = fels_mat('#a8754f', '#c49468'); sandboden(s, amp=.1)
    with s.gruppe(k=.15): s.fels((-1.9, .8, -2), (1.1, 2.4, 1), st, 2); s.fels((1.9, .7, -2), (1.1, 2.2, 1), st, 5); s.fels((-.9, .2, -2.6), (.9, 1.0, .8), st, 7)
    w.schlange(s, [(1.5, .12, 1.2), (.4, .1, 1.5), (-1.2, .15, .9), (-1.5, .9, .0), (.2, 1.1, -.5), (1.5, 1.2, -.2), (1.0, 2.35, .1), (-.35, 2.25, .5)], .23, '#4f8f3e', '#f0cc4a', kopf_richt=(-1, -.1, .75), offen=.85, muster='raute')
    for i, (x, z) in enumerate(((-.75, 1.75), (-.35, 1.95), (.1, 1.8), (.5, 2.0), (.95, 1.8), (-1.0, 2.1), (.25, 2.2))): brillant(s, (x, .14, z), .14, (18, i * 25, i * 11 - 30))
    return s


@motiv('krake', 'Der Krake und die Perlen', 'gefahr-perlen', 'gruen')
def _(s=None):
    s = S((0, 1.5, 6), (0, 1.25, 0), 33, oben='#5fb8c0', mitte='#3a8f9f', unten='#235a70', nebelfarbe='#3a8a9c', nebel=.09, nebelstart=5, sonnenfarbe=(.92, 1, .98), schattenfarbe=(.3, .34, .52), schraffur=.35); sandboden(s, '#7fa58f', '#96bba2', amp=.2)
    for i, (x, y, q) in enumerate(((-1.9, .4, 1.1), (1.9, .5, 1.2), (-1.7, 2.4, .7))): s.fels((x, y, -1.4), (q, q, q * .8), fels_mat('#5a6070', '#747c8c'), i + 2)
    with s.an((0, .12, -.3), (0, 0, 0), 1.18): w.krake(s, 1)
    with s.gruppe(k=.02): s.ell((0, .15, 1.6), (.62, .15, .42), M('#e8b9b0', 'laengs', f2='#d09a94', s=22), rot=(6, 0, 0)); s.ell((0, .27, 1.62), (.52, .1, .34), '#f6e2dc', op='weg')
    with s.gruppe(): s.ell((0, .62, 1.22), (.62, .42, .09), M('#e8b9b0', 'laengs', f2='#d09a94', s=22), rot=(-24, 0, 0))
    for i in range(12): perle(s, (-.36 + .145 * (i % 6), .27 + .04 * (i // 6), 1.78 - .16 * (i // 6)), .07)
    farn(s, (-1.3, 0, 1.1), 1.0, 7, '#c4574a', 1, .05, faecher=(45, 135)); farn(s, (1.35, 0, .9), 1.2, 7, '#3f9a6a', 2, .07, faecher=(45, 135)); w.fisch(s, (-.95, 2.6, .2), .45, '#e8a23c', rot=8); w.fisch(s, (1.0, 2.3, .1), .4, '#e8a23c', rot=175)
    return s


@motiv('skorpione', 'Die Skorpione', 'gefahr-perlen-diamant', 'gruen', 'anleitung')
def _(s=None):
    s = S((0, 5.2, 4.2), (0, .1, .15), 32, sonne=(-.6, .7, .3)); s.boden((0, 0, 0), M('#c99a68', 'ziegel', s=1.0), .0, 1); r = random.Random(2)
    for i in range(9): s.fels((r.uniform(-1.8, 1.8), .0, r.uniform(-2, 2)), r.uniform(.05, .13), fels_mat('#a87f58'), i)
    for x, z, ro, t in ((-.75, -1.25, -35, 0), (.75, -.8, 200, 1.5), (-.55, 1.2, 25, 3)):
        with s.an((x, 0, z), (0, ro, 0), 1.0): w.skorpion(s, t)
    for i in range(7): perle(s, (.35 + .17 * (i % 4), .09, .55 + .2 * (i // 4)), .085)
    brillant(s, (.98, .17, .95), .17, (15, 0, 8)); return s


@motiv('krokodile', 'Die Krokodile', 'gefahr-elfenbein-12', 'gruen')
def _(s=None):
    s = S((0, 2.7, 6.4), (0, .8, 0), 33, oben='#6fa56a', mitte='#8fbf7a', unten='#4f8a55'); s.meer(0, '#6f9a70', '#44705a', amp=.03); dschungel(s, -4, 5, 12, 3.2)
    with s.gruppe(k=.1): s.ell((.1, .0, -1.3), (.8, .3, .5), M('#7a9a4a', 'gras', f2='#94b55c', s=2), d=(KNITTER, .05, 4, 0))
    for i in range(6): x = -.35 + .16 * i; stosszahn(s, (x, .25, -1.2), (x + .03, .55, -1.05), (x + (.35 if i % 2 else -.35), 1.0, -1.15), .065)
    for x, z, ro, o in ((-.35, .15, -24, .9), (.45, 1.0, 212, .7), (-.5, 1.95, -30, .5)):
        with s.an((x, -.1, z), (0, ro, 0), .62): w.krokodil(s, x, offen=o)
    farn(s, (-1.55, 0, 1.0), 1.4, 7, '#256a42', 1, .12); farn(s, (1.55, 0, .3), 1.6, 7, '#256a42', 2, .13); return s


# ================================================================ Gelbe Karten: bekannte Welt
def raum(s, wand='#d9a04a', boden='#b06a3c', fliese='#8f4f30', z=-1.5, hoch=5):
    s.boden((0, 0, 0), M(boden, 'schach', f2=fliese, s=1.7)); s.box((0, hoch / 2, z - .1), (5, hoch, .1), M(wand, 'flecken', f2=_heller(wand, 1.07), s=1.2))
def kai(s, z=-1.2, f='#cdb48c'): s.boden((0, 0, 0), M(f, 'ziegel', s=1.6))
def markt(s, x, z, f, f2='#efe6d2', b=.7, h=1.7):
    for q in (-1, 1): s.kap((x + q * b, 0, z), (x + q * b, h, z), .035, .035, HOLZ)
    with s.gruppe(): s.box((x, h + .12, z + .25), (b * 1.15, .02, .45), M(f, 'planken' if 0 else 'laengs' if 0 else 'streifen', f2=f2, s=3), rot=(22, 0, 0)); 
    with s.gruppe():
        for i in range(9): s.ell((x - b * 1.1 + i * b * .275, h - .06, z + .67), (b * .14, .1, .02), (f, f2)[i % 2])


@motiv('pelikane', 'Die Pelikane', 'gewinn', 'gelb', 'foto')
def _(s=None):
    s = S((0, 1.5, 6), (0, .95, 0), 31, **TAG); s.meer(0, '#8fcfc8', '#5fb0b0', amp=.05)
    with s.an((.05, .02, .6), (0, 12, 0), 1.35): w.pelikan(s)
    with s.an((.45, .02, -.9), (0, -65, 0), 1.35): w.pelikan(s)
    brillant(s, (-.72, 1.62, .78), .13, (10, 0, 10)); brillant(s, (.12, 1.6, -.25), .13, (0, 30, -8)); ferne(s, -2.8, -12, 1)
    return s


@motiv('kerzengasse', 'Handel bei Kerzenschein', 'gewinn', 'gelb', 'foto')
def _(s=None):
    s = S((0, 1.45, 6), (0, 1.35, 0), 31, **{**NACHT, 'unten': '#5f6aa5', 'schattenfarbe': (.2, .18, .34), 'sonnenfarbe': (.42, .42, .72)}); s.boden((0, 0, 0), M('#7a6a78', 'ziegel', s=1.8))
    haus(s, (-1.75, 0, -1.2), (.75, 1.9, 1.6), '#a5806c', 0, 1.6); haus(s, (1.85, 0, -1.2), (.75, 1.7, 1.6), '#a5806c', 0, 1.6, zinne=.2); haus(s, (-.35, 0, -5), (.9, 1.2, .5), '#8f7a80', 0, 2.5, zinne=.15); kuppel(s, (.75, 1.9, -5.5), .6, '#5a6aa0')
    mensch(s, (-.72, 0, .7), 78, 1.05, hemd='#3a3550', hose='#33304a', schaerpe='#6a5a3a', hut='tuch', hutfarbe='#d9a848', bart='spitz', handL=(.35, .95, -.1), handR=(-.25, 1.0, -.2), umhang='#2f2c44', nase=1.4)
    p = mensch(s, (.72, 0, .7), -78, 1.05, hemd='#463a50', hose='#3a3248', schaerpe='#7a5a3a', hut='turban', hutfarbe='#d9a848', bart='voll', handL=(.12, 1.25, .62), handR=(-.12, 1.42, .55), greifL=.1, richtL=(0, .1, 1), greifR=1, richtR=(0, 1, .1), nase=1.5)
    k = p['h-1']; s.kap(k + (0, -.02, 0), k + (0, .42, 0), .035, .032, '#f4ead2')
    with s.gruppe(KEIN_SCHATTEN | OHNE_TUSCHE): s.dreh(k + (0, .43, 0), [(.012, 0), (.045, .07), (.02, .17), (.002, .25)], M('#ffdf7a', leucht=1.5))
    s.licht(k + (0, .55, .1), (1.5, 1.0, .5), 4.2); sack(s, p['h1'] + (-.05, .02, 0), .13, '#a5703f')
    fass(s, (-.25, 0, -.9), .6); fass(s, (.15, 0, -1.1), .6); sack(s, (0, 0, -.3), .26); return s


@motiv('ringkampf', 'Ringkampf an Deck', 'tauben-verlieren', 'gelb', 'foto')
def _(s=None):
    s = S((0, 1.6, 6.8), (0, 1.35, 0), 32, **{**NACHT, 'sonnenfarbe': (.62, .95, .85), 'schattenfarbe': (.2, .26, .38)}); s.boden((0, 0, 0), M('#5f7a72', 'planken', s=3.2, par=1)); g = '#8fc4a4'
    s.box((0, .75, -2.2), (4, .08, .1), '#4a5a5c'); [s.zyl((x, 0, -2.2), .07, .07, .75, '#4a5a5c') for x in np.arange(-2.5, 2.6, .5)]
    s.kap((.9, 0, -1.4), (.9, 6, -1.4), .13, .1, '#44505a'); s.kap((-3, 2.7, -1.4), (3, 2.55, -1.4), .07, .06, '#44505a'); [s.kap((.9, 5, -1.4), (x, .8, -2.2), .012, .012, '#2a3040') for x in (-1.8, -.9, 2.4)]
    o = dict(haut=g, frei=True, schaerpe='#5f9a86', schuh='#5a8a7a', bartfarbe='#2f4a44', hutfarbe='#a5d4b4', iris='#1c3a34')
    mensch(s, (-1.0, 0, .3), 85, 1.0, hose='#7ab094', handR=(-.1, 1.45, .72), handL=(.4, 1.1, .3), greifR=1, greifL=1, fussL=(.2, 0, .35), fussR=(-.2, 0, -.35), lehnen=(10, 0, 0), brauen=1, **o)
    mensch(s, (.05, 0, .1), -70, 1.0, hose='#6da088', handL=(.55, 1.3, .3), handR=(-.6, 1.4, .1), lehnen=(-22, 0, 0), greifL=.2, greifR=.2, fussL=(.2, 0, .5), fussR=(-.2, .05, .1), augen='offen', brauen=-1, **o)
    p = mensch(s, (.95, 0, .6), -160, 1.0, hose='#7ab094', handR=(-.3, 2.0, .15), handL=(.4, 1.0, .3), greifR=1, fussL=(.25, 0, .1), fussR=(-.25, 0, -.05), **o); s.kap(p['h-1'] + (-.35, 0, 0), p['h-1'] + (.35, .05, 0), .045, .03, '#7a9a86')
    for x, y, t in ((-1.0, 2.75, .7), (.1, 3.0, -.4)):
        with s.an((x, y, -.5), m=w.flug((.8, .1, .5), (-.1, .8, .6)), skal=.7): w.taube(s, t, '#c9ddd4')
    return s


@motiv('floetenspiel', 'Verzaubert vom Flötenspiel', 'aussetzen', 'gelb', 'foto')
def _(s=None):
    s = S((0, 1.35, 5.4), (0, .95, 0), 30, **GOLDEN); raum(s, '#e0a03c'); bogen(s, (.9, .9, -1.45), .4, 1.2, .05, '#d9953a', .1)
    kissen(s, (-1.0, .2, -.6), (.6, .22, .35)); kissen(s, (.9, .16, -.7), (.6, .18, .35), '#8a2f55')
    p = mensch(s, (.68, .28, -.6), -16, 1.0, haut='#6f4530', hemd='#5f86a0', hose='#4f7690', schaerpe='#8aa8b8', hut='turban', hutfarbe='#6f96ac', huefte=(0, .16, 0), fussL=(-.2, .0, .4), fussR=(.2, .02, .42), knieL=(1, .3, .3), knieR=(-1, .3, .3), handL=(.07, .72, .34), handR=(-.05, .6, .42), ellL=(.8, -.4, 0), ellR=(-.8, -.4, 0), greifL=.8, greifR=.8, augen='zu', bart='spitz')
    s.kap((.62, 1.18, -.3), (.52, .75, .1), .022, .05, M('#a5683a', 'ringe', f2='#7a4a28', s=6))
    mensch(s, (-.38, 0, .55), 8, 1.12, haut='#d3a075', hemd='#f3ecdc', hose='#efe6d2', rock=M('#f3ecdc', 'fell', f2='#e2d6bf', s=3), sitz=True, schaerpe=brokat(ROT, GELB, 14), hut='turban', hutfarbe=ROT, huefte=(0, .24, 0), fussL=(.25, 0, .5), fussR=(-.25, 0, .5), knieL=(1, .3, .4), knieR=(-1, .3, .4), handL=(.16, .38, .5), handR=(-.16, .38, .5), bart=None, augen='zu', mund=.5, ohrring=True, kopfdreh=(10, 8, 6), haar='#33201a')
    with s.gruppe(OHNE_TUSCHE): [s.ell((x, y, -1.2), (.06, .045, .03), '#3a1f1c', rot=(0, 0, 25)) or s.kap((x + .05, y, -1.2), (x + .06, y + .28, -1.2), .012, .012, '#3a1f1c') for x, y in ((.1, 1.75), (.35, 1.95), (-.15, 2.05))]
    teppich(s, (-.1, .015, .9), 1.35, .7); return s


@motiv('gesprengte-kette', 'Durch die Hafenkette', 'nochmal', 'gelb', 'foto')
def _(s=None):
    s = S((0, 1.5, 7), (0, 1.35, 0), 32, **TAG); s.meer(-.2, '#8fcfd0', '#56a5b0', amp=.07)
    s.box((0, -.1, -4.6), (6, .42, .6), M('#c9b48c', 'ziegel', s=2)); stadt(s, (-.6, .3, -5.4), 2.8, .5, 3, n=12, hoch=.95, kuppeln=('#e2a93a', '#e2a93a', '#c08aa8')); palme(s, (-2.0, .3, -4.4), 1.2, .2, 1)
    dhau(s, (.55, -.12, -1.9), (3, 188, 0), 1.0, wappen=6); r = '#6a4f4c'
    for q in (1, -1):
        for i in range(5):
            a = np.array([q * (1.62 - i * .3), .72 - i * .22 - .02 * i * i, 1.7]); d = np.array([-q * .8, -.6, 0]); d /= np.linalg.norm(d)
            with s.an(a, m=np.column_stack([d, np.cross([0, 0, 1], d), [0, 0, 1]]) @ (drehung((90, 0, 0)) if i % 2 else np.eye(3))), s.gruppe(k=.02):
                for y in (.095, -.095): s.kap((-.12, y, 0), (.12, y, 0), .05, .05, M(r, glanz=.3), k=.03)
                for x in (.12, -.12): s.ring((x, 0, 0), .095, .05, M(r, glanz=.3), rot=(90, 0, 0), k=.03)
    for i in range(4): s.ell((-.35 + i * .22, -.16, 1.6), (.16, .06, .1), '#f2f9f2', d=(KNITTER, .06, 8, i), art=OHNE_TUSCHE)
    for i in range(4): x, y = -1.1 + .4 * i, 3.1 + .13 * (i % 2); s.bez((x, y, -4), (x + .12, y + .12, -4), (x + .2, y, -4), .018, .012, '#f7f3e8'); s.bez((x, y, -4), (x - .12, y + .12, -4), (x - .2, y, -4), .018, .012, '#f7f3e8')
    return s


@motiv('beutel-souan', 'Ein Beutel für Souan', 'stadt-souan', 'gelb', 'foto')
def _(s=None):
    s = S((0, 1.7, 6.6), (0, 1.35, 0), 30, oben='#c98f62', mitte='#dba878', unten='#e8c39a'); sandboden(s, '#c08f66', '#cfa078'); _beutel(s, 0, 5); schriftzug(s, 'SOUAN', (0, .98, 1.02), .35, '#f4d466')
    for i in range(5): muenze(s, (-1.0 + .5 * i, .06, 1.35 + .1 * (i % 3)), .12, (12 * i, 0, 10))
    return s


@motiv('juwelier', 'Beim Juwelier', 'tausch-perlen-diamanten', 'gelb')
def _(s=None):
    s = S((0, 1.6, 6), (0, 1.2, 0), 31, **GOLDEN); raum(s, '#c98a4a'); bogen(s, (0, 1.1, -1.5), .5, 1.3, .06, '#d9a05a', .12)
    mensch(s, (-.62, 0, 0), 38, 1, hemd='#efe6d2', weste='#2f4f9a', hose=ROT, handL=(.28, 1.05, .55), handR=(-.1, 1.1, .5), greifL=.2, richtL=(0, .2, 1), bart='spitz')
    mensch(s, (.68, 0, -.1), -38, 1, hemd='#7a3f7a', weste=brokat('#8a5fa0', '#f0d080', 14), hose='#4a2f5a', rock='#6d3f7e', handR=(-.3, 1.08, .55), handL=(.1, 1.1, .5), greifR=.2, richtR=(0, .2, 1), hut='turban', hutfarbe='#d9a13c', bart='lang', bartfarbe='#d9d3c8', nase=1.4, mund=.5)
    with s.gruppe(): s.box((0, .42, .95), (1.15, .42, .35), M('#8a3a44', 'raute', f2='#d9a13c', s=3.5)); s.box((0, .87, .95), (1.2, .035, .4), '#a5683a')
    for i in range(9): perle(s, (-.85 + .16 * (i % 5), .97, 1.02 + .16 * (i // 5)), .075)
    for i in range(5): brillant(s, (.3 + .17 * i, 1.0, 1.0 + .13 * (i % 2)), .1, (15, i * 20, i * 9))
    laterne(s, (-1.05, 2.05, .2), .4); laterne(s, (1.05, 2.05, .2), .4); return s


@motiv('hafentausch', 'Tausch am Hafen', 'tausch-diamanten-perlen', 'gelb')
def _(s=None):
    s = S((0, 1.6, 6), (0, 1.25, 0), 31, **TAG); kai(s); s.meer(-.5)
    s.box((0, 0, 0), (0.01, .01, .01), '#000'); dhau(s, (-.3, -.3, -5), (0, 25, 0), .95, wappen=2)
    s.prims.pop(0); s.gruppen[:] = []; s.prims[:] = []; s.lichter[:] = []                                 # Kai endet vor dem Wasser
    with s.gruppe(): s.box((0, -.5, 1), (4, .5, 2.2), M('#cdb48c', 'ziegel', s=1.8))
    s.meer(-.5); dhau(s, (-.3, -.3, -4.6), (0, 25, 0), .95, wappen=2); markt(s, 0, -.3, TUERKIS, b=1.05, h=2.25)
    mensch(s, (-.6, 0, .1), 42, 1, hemd='#d9743a', hose='#3a4a7a', weste='#7a3a2a', hut='tuch', hutfarbe=GRUEN, handL=(.3, 1.05, .5), greifL=.2, richtL=(0, .2, 1), bart='voll')
    mensch(s, (.62, 0, .1), -42, 1, hemd='#efe6d2', hose=ROT, weste=GRUEN, handR=(-.3, 1.05, .5), greifR=.2, richtR=(0, .2, 1), haut='#8a5638', bart='schnurr', hutfarbe='#efe6d2')
    s.box((0, .4, 1.0), (.9, .4, .3), holz(HOLZ, 5)); [perle(s, (-.7 + .15 * (i % 6), .87, .9 + .15 * (i // 6)), .07) for i in range(12)]; [brillant(s, (.45 + .17 * i, .9, .95), .1, (10, 20 * i, 0)) for i in range(3)]
    return s


@motiv('kamelladung', 'Verlorene Kamelladung', 'verlust-elfenbein', 'gelb')
def _(s=None):
    s = S((0, 1.5, 6.6), (0, 1.25, 0), 32, **TAG); sandboden(s, amp=.35, freq=.35); [s.ell((x, -.6, z), (3, 1.3, 1.6), M('#dcb068', 'sand', f2='#e6c07c', s=1)) for x, z in ((-3, -6), (2.5, -8))]
    with s.an((-.3, .0, -.2), (0, -32, 0), 1.02): w.kamel(s)
    mensch(s, (.8, 0, .75), -40, 1, hemd='#5f86b0', rock='#5f86b0', schaerpe=ROT, hut='turban', hutfarbe='#efe6d2', handL=(.42, 1.5, .25), handR=(-.42, 1.5, .25), ellL=(1, 0, 0), ellR=(-1, 0, 0), greifL=.1, greifR=.1, augen='offen', brauen=-1, bart='voll', mund=-.8)
    for i, (x, z, q) in enumerate(((-1.0, 1.3, 1), (-.4, 1.5, -1), (.25, 1.3, 1), (-.75, 1.8, 1), (.1, 1.9, -1))): stosszahn(s, (x, .1, z), (x + q * .25, .06, z + .1), (x + q * .45, .35, z), .06)
    with s.gruppe(): s.kap((-.85, .75, .45), (-.55, .2, .8), .02, .02, '#c9a56a')
    return s


@motiv('diebischer-affe', 'Der diebische Affe', 'verlust-perlen-diamanten', 'gelb')
def _(s=None):
    s = S((0, 1.6, 6), (0, 1.35, 0), 31, **TAG); kai(s, f='#cfae7c')
    with s.gruppe(): s.box((0, .8, -.6), (4, .8, .3), M('#dcbf88', 'ziegel', s=1.9)); s.box((0, 1.63, -.6), (4, .06, .38), '#e8d0a0')
    stadt(s, (-.3, .6, -3.6), 2.4, .5, 8, n=9, hoch=.95); palme(s, (1.5, 0, -1.5), 3.0, -.3, 2)
    with s.an((-.35, 1.68, -.5), (0, 14, 0), 1.35): w.affe(s, handL=(.3, .55, .35), handR=(-.32, .62, .3))
    with s.gruppe(): [perle(s, (-.62 + .1 * i, 2.18 - .32 * math.sin(i * .45), .12), .05) for i in range(8)]
    brillant(s, (-.78, 2.62, -.05), .14)
    mensch(s, (.72, 0, .5), -128, 1, hemd='#efe6d2', weste=ROT, hose='#2f6a8a', handL=(.35, 2.0, .3), handR=(-.3, 1.95, .35), ellL=(1, 0, 0), ellR=(-1, 0, 0), greifL=.1, greifR=.1, hutfarbe=GRUEN)
    [perle(s, (-.9 + .3 * i, .08, .9 + .15 * (i % 2)), .07) for i in range(4)]; brillant(s, (.15, .12, 1.2), .1); return s


@motiv('stolpernder-traeger', 'Der Träger stolpert', 'verlust-ambra-elfenbein', 'gelb')
def _(s=None):
    s = S((0, 1.5, 6), (0, 1.15, 0), 32, **TAG); kai(s); stadt(s, (0, 0, -3.6), 2.6, .5, 12, n=11, hoch=1.05); markt(s, -1.1, -1.4, ROT); markt(s, 1.1, -1.5, GELB)
    mensch(s, (-.35, .12, .3), 62, 1, hemd=GRUEN, hose='#c98a3a', schaerpe=ROT, lehnen=(48, 0, 0), handL=(.3, 1.15, 1.05), handR=(-.25, 1.0, 1.05), greifL=.1, greifR=.1, fussL=(.15, .35, -.75), fussR=(-.12, 0, .1), knieL=(.1, -.3, 1), augen='offen', brauen=-1, mund=-1, bart='schnurr', kopfdreh=(-30, 0, 0))
    krug(s, (.85, 1.0, .5), .6, '#a0a5ba', (0, 0, -48)); krug(s, (.5, 1.55, .3), .5, '#9095b0', (20, 0, 35)); krug(s, (1.15, .16, .9), .5, '#a0a5ba', (0, 0, -80))
    stosszahn(s, (.2, .8, 1.2), (.5, .75, 1.3), (.75, 1.1, 1.2), .06); stosszahn(s, (.2, .1, 1.5), (.55, .05, 1.6), (.85, .35, 1.5), .06)
    for i in range(5): s.fels((-.6 + .28 * i, .05, 1.4), (.1, .05, .08), '#a0a5ba', i)
    with s.gruppe(): s.fels((-.55, .07, .95), .1, fels_mat('#8a7a6a'), 3)
    return s


@motiv('perlentreppe', 'Perlen auf der Treppe', 'verlust-perlen', 'gelb')
def _(s=None):
    s = S((0, 2.0, 6), (0, 1.35, 0), 32, **TAG)
    for i in range(9): s.box((0, -.05 + i * .24, 1.4 - i * .42), (1.45, .13, .3), M('#d9bd8a', 'fels', f2='#e6cfa0', s=2), rund=.02)
    for x in (-1.75, 1.75): s.box((x, 1.2, -.5), (.35, 1.7, 2.4), M('#c9a56c', 'ziegel', s=2))
    stadt(s, (.0, 1.9, -5), 2.2, .5, 5, n=9, hoch=.9)
    mensch(s, (.35, 1.18, -.6), 8, .95, hemd='#7ab0c0', rock='#4f8fa5', schaerpe=GELB, hut='tuch', hutfarbe='#e6ad3c', bart=None, handL=(.45, 1.55, .3), handR=(-.42, 1.1, .4), greifL=.1, greifR=.5, augen='offen', brauen=-1, mund=-.9, haar='#33201a', ellL=(1, 0, 0))
    sack(s, (-.12, 2.1, -.18), .17, '#8a4a3a', (0, 0, 130)); r = random.Random(3)
    for i in range(24): st = r.randint(0, 5); perle(s, (r.uniform(-1.05, .6), .17 + st * .24 + (r.uniform(.05, .3) if i % 3 == 0 else 0), 1.5 - st * .42), .075)
    return s


@motiv('katze-am-krug', 'Die Katze und der Krug', 'verlust-ambra', 'gelb')
def _(s=None):
    s = S((0, 1.5, 5.6), (0, 1.25, 0), 31, **TAG); raum(s, '#8f9a8a', '#a5785a', '#8a5f48', -.9); bogen(s, (0, 1.5, -.85), .5, 1.2, .08, '#b9b8a0', .12); s.prims = [p for p in s.prims]
    s.box((0, 1.35, -.45), (1.5, .05, .32), '#8a5a38'); [s.kap((x, 1.3, -.2), (x, 1.05, -.7), .035, .035, '#6b4329') for x in (-1.1, 1.1)]
    krug(s, (-1.0, 1.4, -.45), .55, '#9aa0b8'); krug(s, (1.05, 1.4, -.45), .5, '#a5aac0')
    with s.an((-.3, 1.4, -.4), (0, -12, 0), 1.0): w.katze(s)
    krug(s, (.62, .95, .0), .55, '#9aa0b8', (10, 0, -72))
    for i in range(10): a = i * .63; s.fels((.35 + .5 * math.cos(a), .06, .75 + .35 * math.sin(a)), (.13, .05, .1), '#9aa0b8', i, rot=(20 * (i % 3), i * 40, 0))
    s.ell((.35, .02, .75), (.62, .02, .4), M('#e2b95a', glanz=.8)); return s


@motiv('rabe', 'Der Rabe holt die Diamanten', 'verlust-diamanten', 'gelb')
def _(s=None):
    s = S((0, 1.5, 6.4), (0, 1.45, 0), 32, **ABEND, gestirn=(.25, .35, .06, 0)); kai(s, f='#c98f6a'); stadt(s, (0, 0, -4), 2.6, .6, 21, n=13, hoch=1.05)
    with s.an((.3, 2.3, .2), m=w.flug((-.5, -.25, .8), (.0, .75, .65)), skal=.75): w.vogel(s, 1.6, .5, '#33364a', '#22222e', '#2c2e40', '#4a4450', n=11)
    brillant(s, (.2, 1.78, .5), .16, (0, 20, 8)); brillant(s, (.5, 1.72, .45), .13, (10, 0, -20))
    mensch(s, (-.55, 0, .6), 28, 1, hemd='#efe6d2', weste='#8a2f3a', hose='#2f5f9a', hut='turban', hutfarbe=TUERKIS, handL=(.42, 1.9, .3), handR=(-.35, 1.75, .35), ellL=(1, 0, 0), ellR=(-1, 0, 0), greifL=.1, greifR=.1, kopfdreh=(-24, 0, 0), augen='offen', brauen=-1, mund=-.9)
    with s.gruppe(): s.box((.7, .1, 1.1), (.28, .1, .2), M('#a5303a', 'raute', f2=GOLD, s=9)); s.box((.7, .2, 1.1), (.24, .06, .16), '#5a1a24', op='weg')
    brillant(s, (.45, .1, 1.45), .1); return s


def _nachts(s, y=0): sandboden(s, '#8a8f78', '#9aa088', y)


@motiv('naechtliche-diebe', 'Diebe in der Nacht', 'diebstahl-ambra', 'gelb', 'foto')
def _(s=None):
    s = S((0, 1.35, 6.4), (0, 1.35, 0), 32, **{**NACHT, 'sonnenfarbe': (.3, .34, .55), 'schattenfarbe': (.12, .12, .24)}, gestirn=(.36, .84, .06, 1), gestirnfarbe='#f6f0d0', sonne=(-.3, .6, -.6)); s.meer(-.3, '#4a5f98', '#33457a')
    with s.gruppe(k=.1): s.box((0, -.32, 1.6), (4, .3, 2.2), M('#a5a98a', 'sand', f2='#b8bc9a', s=1.4), rund=.2, rot=(0, 0, 3), d=(KNITTER, .06, 1.5, 0))
    for x, z, g in ((-.65, .5, 1.0), (.55, -.2, .92)):
        mensch(s, (x, -.02, z), 78, g, haut='#2f2838', hemd='#23203a', hose='#211e35', schaerpe='#2f2b48', schuh='#1c1a2c', hut='tuch', hutfarbe='#2a2644', bart=None, handL=(.2, 1.6, .22), handR=(-.2, 1.6, .22), greifL=.6, greifR=.6, fussL=(.12, 0, .38), fussR=(-.12, .1, -.42), lehnen=(16, 0, 0), knieR=(-.1, -.2, 1))
        krug(s, (x + .22, 1.5 * g, z + .1), .62, '#4a4a70', (0, 0, -64))
    palme(s, (1.55, -.1, -.6), 3.3, -.3, 3, '#1f3a3a'); gras(s, (-.9, 0, 1.6), .3, 9, '#5a6a50', 1); gras(s, (.9, 0, 1.3), .3, 9, '#5a6a50', 2); return s


@motiv('ruderboot', 'Diebe im Ruderboot', 'diebstahl-ambra-elfenbein', 'gelb')
def _(s=None):
    s = S((0, 1.7, 6.4), (0, 1.0, 0), 32, **NACHT, gestirn=(.72, .82, .07, 0), gestirnfarbe='#f6efcf'); s.meer(0, '#3f6090', '#263f70', amp=.05); stadt(s, (0, -.1, -7), 3.6, .6, 9, n=14, hoch=1.1)
    boot(s, (0, .0, .3), (0, -8, 0), 1.15)
    for x, ro in ((-.62, 80), (.55, -80)): mensch(s, (x, .18, .3), ro, .95, haut='#a87248', hemd='#33304a', hose='#2a273c', schaerpe='#5a4a6a', hut='maske', hutfarbe='#2a2740', bart=None, huefte=(0, .32, 0), fussL=(.12, 0, .4), fussR=(-.12, 0, .4), knieL=(0, 1, .4), knieR=(0, 1, .4), handL=(.14, .85, .5), handR=(-.14, .85, .5), greifL=1, greifR=1, brauen=1)
    krug(s, (-.12, .3, .3), .55, '#8a94b8'); krug(s, (.2, .3, .15), .5, '#7a84a8'); stosszahn(s, (.1, .45, .65), (-.1, .5, .75), (-.25, 1.0, .6), .055); stosszahn(s, (.95, .4, .5), (1.2, .6, .5), (1.25, 1.0, .4), .055)
    s.kap((-.2, 1.05, .85), (-1.25, -.05, 1.5), .025, .025, HOLZ); s.ell((-1.3, -.1, 1.53), (.09, .2, .03), HOLZ, rot=(0, 0, -45)); laterne(s, (1.45, .75, .3), .3); s.licht((1.3, 1.2, 1.2), (1.2, .8, .4), 3.2); s.licht((-.4, 1.8, 2.4), (.6, .55, .6), 3.5); return s


@motiv('griff-durchs-fenster', 'Griff durchs Fenster', 'diebstahl-diamanten', 'gelb')
def _(s=None):
    s = S((0, 1.6, 5.6), (0, 1.3, 0), 31, **NACHT, gestirn=(.62, .74, .045, 0), gestirnfarbe='#f6efcf'); s.o['schattenfarbe'] = (.3, .24, .4)
    s.boden((0, 0, 0), M('#7a4a48', 'schach', f2='#5f3a40', s=1.7)); bogen(s, (0, 1.0, -.6), .72, 1.55, .15, '#8a5f78', 1.6, muster='ziegel')
    s.box((0, .45, -.6), (3, .55, .15), M('#8a5f78', 'ziegel', s=4)); s.box((0, 1.02, -.5), (.95, .06, .35), '#a57a88')
    mensch(s, (-.05, .35, -1.2), 6, 1, haut='#a87248', hemd='#2f2c48', hose='#2a273c', hut='maske', hutfarbe='#262340', bart=None, lehnen=(26, 0, 0), handR=(-.05, .95, 1.55), handL=(.48, .75, .75), greifR=.45, greifL=.4, richtR=(0, -.4, 1), brauen=1, augen='offen', kopfdreh=(-14, 0, 0))
    s.box((0, .35, 1.0), (.85, .35, .4), holz('#7a4a34', 5)); kissen(s, (0, .76, 1.0), (.5, .08, .28), '#8a2f3a')
    for i, (x, y) in enumerate(((-.2, .93), (.02, .95), (.24, .93), (-.08, 1.1), (.13, 1.1))): brillant(s, (x, y, 1.05), .13, (12, i * 24, i * 10 - 20))
    laterne(s, (.7, .74, 1.0), .4); s.licht((.6, 1.15, 1.4), (1.3, .85, .4), 3.2); return s


@motiv('beutelschneider', 'Der Beutelschneider', 'diebstahl-geld', 'gelb', 'foto')
def _(s=None):
    s = S((0, 1.35, 6), (0, 1.15, 0), 31, **TAG); sandboden(s, '#cfa869', '#dcb87c')
    with s.an((.3, .75, -1.5), (0, 0, 8), 1.6):
        with s.gruppe(): s.rumpf((0, 0, 0), 1.9, .6, .9, .45, holz('#96603c', 8))
        with s.gruppe(): s.bez((-1.7, .4, .2), (0, -.2, 1.05), (1.7, .4, .2), .05, .05, M('#e0a040', 'zacken', f2=ROT, s=1, par=4))
    mensch(s, (-.4, 0, .45), 10, 1.04, hemd='#e2b03c', hose=brokat('#c8433a', '#f0c04a', 13), schaerpe=GRUEN, hut='turban', hutfarbe=ROT, handR=(-.42, 1.0, -.02), ellR=(-1, 0, -.3), handL=(.3, 1.0, .12), greifR=1, brauen=.3, bart='schnurr', kopfdreh=(0, -16, 0), augen='zu', aermel=.5)
    mensch(s, (.42, 0, .1), -12, 1.06, frei=True, haut='#c98a5a', hose='#efe9dc', schaerpe='#dfe6e4', schuh=None, hut='turban', hutfarbe='#f3efe4', handR=(-.3, .98, .4), handL=(.42, 1.0, .1), greifR=.8, brauen=.9, bart='voll', kopfdreh=(8, -34, 0), blick=(-1, -.5), fussR=(-.12, 0, .05))
    sack(s, (.02, .84, .62), .1, '#3f8a4a'); fass(s, (1.35, 0, .6), .5); s.fels((-1.3, 0, .9), (.18, .1, .15), fels_mat(), 2); return s


@motiv('ueber-die-mauer', 'Über die Mauer', 'diebstahl-elfenbein', 'gelb')
def _(s=None):
    s = S((0, 1.6, 6.4), (0, 1.55, 0), 32, **NACHT, gestirn=(.25, .8, .075, 0), gestirnfarbe='#f6efcf'); _nachts(s); s.zinnen((0, 1.05, -.8), (4, 1.05, .35), M('#8f8aa0', 'ziegel', s=1.8), .5, .25); stadt(s, (.4, .5, -5), 2.6, .5, 14, n=9, hoch=1.3)
    mensch(s, (.25, 1.88, -.75), 26, .95, haut='#a87248', hemd='#33304a', hose='#2a273c', schaerpe=ROT, hut='maske', hutfarbe='#262340', bart=None, huefte=(0, .62, 0), lehnen=(24, 0, 0), fussL=(.22, 0, .2), fussR=(-.22, 0, -.1), knieL=(.8, .3, 1), knieR=(-.8, .3, 1), handL=(.18, .55, .55), handR=(-.18, .62, .5), greifL=1, greifR=1, brauen=1)
    s.kap((.42, 2.45, -.1), (.42, .85, -.05), .022, .022, '#d3b87a'); 
    for i in range(4): stosszahn(s, (.05 + .06 * i, .6 + .1 * i, .02 + .06 * i), (.45, .45 + .08 * i, .05 + .06 * i), (.9 - .05 * i, .95 + .05 * i, .0 + .06 * i), .065)
    s.ring((.42, .72, .05), .17, .03, '#d3b87a', rot=(70, 0, 0)); [stosszahn(s, (x, .1, 1.3), (x + .25, .05, 1.4), (x + .5, .35, 1.3), .06) for x in (-1.1, -.7)]
    busch(s, (-1.4, 0, .1), .5, 1, '#3a5a58'); busch(s, (1.5, 0, .2), .6, 2, '#3a5a58'); return s


@motiv('gasse', 'Überfall in der Gasse', 'diebstahl-perlen', 'gelb')
def _(s=None):
    s = S((0, 1.6, 6), (0, 1.3, 0), 32, **NACHT); s.boden((0, 0, 0), M('#7f7488', 'ziegel', s=2)); haus(s, (-1.85, 0, -.6), (.75, 1.9, 1.3), '#8a7890', 0, 1.7); haus(s, (1.85, 0, -.6), (.75, 2.1, 1.3), '#8a7890', 0, 1.7); haus(s, (0, 0, -5), (1.5, 1.1, .4), '#7a7898', 0, 2.2, zinne=.2); kuppel(s, (0, 2.2, -5), .6, '#4f6aa0')
    p = mensch(s, (-.62, 0, .5), 72, 1.02, haut='#a87248', hemd='#33304a', hose='#2a273c', schaerpe='#6a2f3a', hut='maske', hutfarbe='#262340', bart=None, handL=(.2, 1.4, .55), handR=(-.2, 1.1, .5), greifL=1, greifR=.3, brauen=1.2, augen='offen', umhang='#2a2740'); saebel(s, p['h1'], (.7, .7, .1), .7)
    mensch(s, (.62, 0, .45), -72, 1, hemd=GELB, hose='#3f6aa0', weste=ROT, hut='turban', hutfarbe='#efe6d2', handL=(.4, 1.75, .2), handR=(-.4, 1.75, .2), ellL=(1, 0, 0), ellR=(-1, 0, 0), greifL=.05, greifR=.05, augen='offen', brauen=-1.1, mund=-1, dick=.3)
    sack(s, (.1, 0, 1.0), .22, '#8a4a5a', (0, 0, 75)); [perle(s, (-.35 + .14 * i, .08, 1.25 + .13 * (i % 3)), .075) for i in range(8)]
    laterne(s, (.0, 2.35, -.2), .5); s.kap((-1.2, 2.85, -.2), (1.2, 2.9, -.2), .012, .012, '#1d1826'); s.licht((0, 2.3, .3), (1.4, .95, .5), 4); return s


@motiv('raeuber-in-kruegen', 'Räuber in den Krügen', 'diebstahl-ambra', 'gelb')
def _(s=None):
    s = S((0, 1.8, 6), (0, 1.0, 0), 32, **GOLDEN); raum(s, '#b9785a', '#a5683f', '#8a5034'); bogen(s, (0, .8, -1.45), .55, 1.6, .06, '#c98a62', .14)
    for i, (x, z, h) in enumerate(((-.85, .3, 1.25), (0, .8, 1.15), (.88, .25, 1.3), (-.4, -.7, 1.2), (.5, -.75, 1.2))):
        with s.an((x, 0, z), (0, 0, 0), h / .6): 
            with s.gruppe(k=.02): s.dreh((0, 0, 0), [(.12, 0), (.14, .02), (.13, .04), (.2, .16), (.225, .28), (.2, .4), (.15, .48), (.14, .53), (.17, .58), (.16, .6)], M(('#8d93ad', '#a0a5ba')[i % 2], 'zacken', f2='#5f6a90', s=12, par=5)); s.zyl((0, .5, 0), .135, .14, .2, '#1d1826', op='weg', k=0)
        if i < 3:
            with s.an((x, h * 1.09, z), (4, -14 * (x > .2) + 14 * (x < -.2), 0), .2): kopf(s, haut=('#a87248', '#8a5638', '#c98d5e')[i], hut='maske' if i == 1 else 'tuch', hutfarbe=('#8a2f3a', '#2f2c48', '#2f6a5a')[i], bart=(None, None, 'voll')[i] or 'schnurr', brauen=1.2, augen='offen', blick=((1, 0), (0, 0), (-1, 0))[i])
    with s.an((-1.0, 0, 1.6)): krug(s, (0, 0, 0), .42, '#c9a55a', (0, 0, 78))
    laterne(s, (1.15, 2.3, 0), .4); return s


@motiv('faehrmann', 'Der Fährmann', 'ueberfahrt-piraten', 'gelb')
def _(s=None):
    s = S((0, 1.7, 6.6), (0, 1.35, 0), 32, **ABEND, gestirn=(.3, .3, .06, 0)); s.meer(0, '#8f7f9a', '#5f5f8a', amp=.05); schaedelhoehle(s, (1.7, 0, -6), 1.15)
    boot(s, (-.1, .02, .4), (0, 12, 0), 1.25); p = mensch(s, (-.35, .28, .45), 12, 1.0, hemd='#7a5a8a', rock='#6a4f7e', schaerpe='#d9a13c', hut='kapuze', hutfarbe='#6a4f7e', bart='lang', bartfarbe='#d9d3c8', handL=(.35, 1.05, .35), handR=(-.42, 1.35, .3), greifL=.1, richtL=(.2, .1, 1), greifR=1, nase=1.5)
    s.kap(p['h-1'] + (-.15, -1.7, .15), p['h-1'] + (.1, 1.0, -.1), .03, .03, HOLZ); laterne(s, (1.25, .75, .35), .42); s.licht((1.2, 1.1, .8), (1.1, .7, .3), 3); sack(s, (.45, .3, .5), .2); muenze(s, p['h1'] + (0, .07, .05), .06, (30, 0, 0)); return s


@motiv('fuehrer', 'Der Führer', 'ueberfahrt-diebe', 'gelb')
def _(s=None):
    s = S((0, 1.6, 6.4), (0, 1.3, 0), 32, **ABEND, gestirn=(.78, .42, .06, 0)); sandboden(s, '#c98f5a', '#d9a46c', amp=.1); handhoehle(s, (1.2, -.05, -4.6), .95)
    mensch(s, (-.5, 0, .5), 28, 1.05, hemd='#4f7a5a', rock='#4a7355', weste=brokat('#7a4a2a', '#d9a13c', 12), schaerpe=ROT, hut='turban', hutfarbe='#d9c8a0', bart='voll', handL=(.72, 1.5, .5), ellL=(1, -.2, 0), zeigtL=True, greifL=1, handR=(-.42, 1.05, .3), greifR=1, nase=1.3, brauen=.4)
    s.kap((-.95, 0, .85), (-.88, 1.75, .75), .035, .03, HOLZ); s.kap((-.88, 1.75, .75), (-.7, 1.85, .8), .03, .03, HOLZ)
    with s.gruppe(): s.bez((-.2, .02, 2.2), (.9, .02, .6), (.9, .05, -3.4), .3, .12, M('#e2b57c', schraff=0), flach=1) if 0 else None
    [s.fels((x, 0, z), (.25, .14, .2), fels_mat('#a5704f'), i) for i, (x, z) in enumerate(((1.0, 1.2), (.65, -.6), (-1.35, -.4), (1.5, -.2)))]; sack(s, (.55, 0, 1.4), .22); return s


def _wuerfler(s, links, rechts):
    s.o.update(ort=(0, 1.9, 5.8), ziel=(0, .95, 0), fov=31)
    o = dict(huefte=(0, .16, 0), fussL=(-.18, 0, .42), fussR=(.18, .02, .44), knieL=(1, .3, .3), knieR=(-1, .3, .3))
    mensch(s, (-.68, .05, .15), 40, 1.12, handL=(.25, .75, .55), greifL=.3, handR=(-.3, .35, .4), **o, **links); mensch(s, (.68, .05, .15), -40, 1.12, handR=(-.3, .8, .5), greifR=.2, handL=(.3, .35, .4), **o, **rechts)
    teppich(s, (0, .02, .9), 1.25, .8); [spielwuerfel(s, p, .1, q) for p, q in (((-.12, .13, 1.0), (0, 20, 0)), ((.14, .13, .8), (0, 55, 0)), ((.05, .62, .75), (35, 20, 40)))]


@motiv('sultan', 'Würfelspiel mit dem Sultan', 'gluecksspiel-ambra-elfenbein', 'gelb', 'foto')
def _(s=None):
    s = S((0, 1.35, 5.0), (0, 1.0, 0), 31, **GOLDEN); s.boden((0, 0, 0), M('#e2c98f', 'flecken', f2='#eed8a4', s=1)); s.box((0, 2, -1.4), (4, 3, .1), '#e6a93e')
    for x in (-.8, .8):
        with s.gruppe(): s.platte((x, 1.1, -1.28), [(-.42, 0), (.42, 0), (.42, 1.0), (.32, 1.2), (.12, 1.32), (0, 1.52), (-.12, 1.32), (-.32, 1.2), (-.42, 1.0)], .03, M('#4a3f5a', 'raute', f2='#2a2438', s=7))
    kissen(s, (-.85, .5, -.6), (.6, .42, .35), '#2f3f8f', '#c9d4ea'); kissen(s, (.85, .5, -.6), (.6, .42, .35), '#2f3f8f', '#c9d4ea')
    mensch(s, (0, .1, -.1), 0, 1.3, haut='#d9a87c', hemd='#a8323a', hose=GRUEN, weste=brokat('#dc8f34', '#6f8fc0', 11), schaerpe='#c8a040', hut='krone', hutfarbe=ROT, huefte=(0, .16, 0), fussL=(.32, 0, .5), fussR=(.2, .0, .42), knieL=(.5, 1, .3), knieR=(-1, .3, .4), handR=(-.5, .22, .55), richtR=(-.2, -.3, 1), greifR=.1, handL=(.32, .48, .5), greifL=.4, brauen=1, bart='spitz', bartfarbe='#15110f', dick=.25, schuh=GRUEN, umhang=brokat('#dc8f34', '#6f8fc0', 8))
    spielwuerfel(s, (-.42, .1, 1.05), .1, (0, 25, 0)); spielwuerfel(s, (-.15, .1, 1.2), .1, (0, 60, 0)); krug(s, (1.0, 0, 1.0), .5, '#9aa0b8'); stosszahn(s, (.45, .08, 1.45), (.75, .03, 1.6), (1.0, .35, 1.5), .055); return s


@motiv('wuerfelrunde', 'Würfelspiel um Perlen und Diamanten', 'gluecksspiel-perlen-diamanten', 'gelb')
def _(s=None):
    s = S(**{**NACHT, 'sonnenfarbe': (.75, .68, .8), 'schattenfarbe': (.32, .26, .42)}, gestirn=(.6, .8, .04, 0)); raum(s, '#7a5a7a', '#8a5a4a', '#6a4440'); bogen(s, (0, .9, -1.4), .6, 1.5, .06, '#8f6f8a', .14)
    _wuerfler(s, dict(hemd='#efe6d2', weste=GRUEN, hose='#2f4f8a', bart='voll', hutfarbe=ROT, augen='offen'), dict(hemd='#7a3a6a', hose='#8a5a2a', schaerpe=TUERKIS, hut='fes', hutfarbe='#a5303a', bart='schnurr', mund=.4, haut='#8a5638'))
    [perle(s, (-.65 + .15 * (i % 3), .11, 1.1 + .15 * (i // 3)), .075) for i in range(6)]; [brillant(s, (.45 + .18 * i, .14, 1.25), .1, (10, i * 30, 0)) for i in range(3)]
    laterne(s, (-.95, 1.95, .3), .45); laterne(s, (.95, 1.95, .3), .45); s.licht((-.7, 1.9, .9), (1.1, .75, .4), 3.6); s.licht((.7, 1.9, .9), (1.1, .75, .4), 3.6); return s


def _haendler(s, wand, z=0): raum(s, wand); 


@motiv('reicher-haendler', 'Der reiche Händler', 'markt', 'gelb', 'foto')
def _(s=None):
    s = S((0, 1.45, 5.4), (0, 1.0, 0), 31, **GOLDEN); s.boden((0, 0, 0), M('#dcb566', 'flecken', f2='#e8c67c', s=1)); s.box((0, 2, -1.6), (4, 3, .1), '#eab84e')
    kissen(s, (0, .75, -.75), (1.35, .75, .4), '#4f8f5a', '#e08a3a')
    mensch(s, (0, .12, -.2), 0, 1.25, haut='#dca67a', hemd=M('#e09a3c', 'punkte', f2='#8a4a2a', s=16), hose=M('#e09a3c', 'laengs', f2='#4a4a8a', s=18), weste='#33408f', schaerpe=None, dick=1.0, huefte=(0, .28, 0), fussL=(.75, .05, .62), fussR=(-.75, .05, .62), fussdreh=(40, -40), knieL=(.5, .6, 1), knieR=(-.5, .6, 1), handR=(-.68, 1.0, .35), greifR=.3, richtR=(-.1, 1, .3), handL=(.85, .62, .4), greifL=.2, bart='voll', breit=1.25, mund=0, augen='zu', brauen=.7, kopfgross=1.2, schuh='#a5303a', hut='turban', hutfarbe='#b8323a')
    s.ell((-.84, 1.52, .32), (.14, .15, .14), M('#e8923a', 'laengs', f2='#d97f2c', s=16)); truhe(s, (-.1, 0, 1.15), .5, (0, 6, 0)); sack(s, (.95, 0, .95), .42, '#a9774a')
    with s.gruppe(k=.02): s.dreh((-.98, 0, 1.2), [(.2, 0), (.28, .12), (.3, .2)], '#8a5a38')
    [brillant(s, (-1.12 + .14 * (i % 3), .24 + .1 * (i // 3), 1.25 + .05 * (i % 2)), .1, (12, i * 20, i * 15)) for i in range(6)]; return s


@motiv('perlenhaendlerin', 'Die Perlenhändlerin', 'verkauf-perlen', 'gelb')
def _(s=None):
    s = S((0, 1.5, 5.6), (0, 1.2, 0), 31, **TAG); kai(s); stadt(s, (0, 0, -4), 2.4, .5, 31, n=10, hoch=1.0); markt(s, 0, .1, '#8a3f6a', b=1.1, h=2.3)
    mensch(s, (0, .05, .2), 0, 1.08, haut='#b9794e', hemd='#2c8c8f', rock='#2c8c8f', weste=brokat('#e6ad3c', '#b8323a', 14), schaerpe=ROT, hut='tuch', hutfarbe='#e8c46a', haar='#231813', bart=None, augen='offen', mund=.5, ohrring=True, handL=(.42, 1.2, .5), handR=(-.42, 1.2, .5), greifL=.4, greifR=.4, kopfdreh=(0, 6, 0))
    with s.gruppe(): [perle(s, (-.44 + .068 * i, 1.32 - .3 * math.sin(i * .2417), .78), .042) for i in range(14)]
    s.box((0, .42, 1.1), (1.2, .42, .3), M('#a5683a', 'planken', s=5)); s.box((0, .86, 1.1), (1.25, .03, .36), '#c98a4a')
    for x, f in ((-.8, '#8fb6dc'), (-.28, '#c9d8ea'), (.28, '#8fb6dc'), (.8, '#e6d0d8')):
        with s.gruppe(k=.02): s.dreh((x, .88, 1.15), [(.12, 0), (.2, .06), (.22, .1)], '#7a4a2e')
        [perle(s, (x + .09 * math.cos(i * 1.05), .98 + .05 * (i == 6), 1.15 + .09 * math.sin(i * 1.05)), .06, f) for i in range(7)]
    return s


@motiv('diamantenkaeufer', 'Der Diamantenkäufer', 'verkauf-diamanten', 'gelb', 'foto')
def _(s=None):
    s = S((0, 1.35, 5.4), (0, 1.12, 0), 29, **GOLDEN); s.boden((0, 0, 0), M('#c08a5a', 'flecken', f2='#cc9a68', s=1)); s.box((0, 2.5, -1.5), (4, 3, .1), M('#eab040', 'flecken', f2='#f0bc54', s=1)); bogen(s, (0, 0, -1.4), .72, 2.15, .05, '#e2a232', .12)
    with s.gruppe(): s.box((0, 1.3, -1.52), (.75, 1.3, .1), '#a9d0d0')
    for x in (-1.05, 1.05): s.zyl((x, 0, -1.2), .07, .07, 2.2, '#a9c4c0')
    p = mensch(s, (0, 0, .1), 0, 1.06, haut='#d6a077', hemd='#a5303c', hose='#2b3f94', weste=brokat('#2f7d54', '#1f5a3c', 13), schaerpe=M('#e6a13c', 'streifen', f2='#3a3a5a', s=16), hut='turban', hutfarbe='#b8303c', handR=(-.55, 1.2, .35), richtR=(-.7, .1, .5), greifR=.05, handL=(.5, .85, .15), greifL=.2, bart='schnurr', bartfarbe='#8a4a24', augen='zu', mund=.4, kopfgross=1.2, nase=1.1, aermel=1.2)
    sack(s, p['h-1'] + (-.14, .05, .06), .11, '#a5683a'); sack(s, p['h-1'] + (-.02, .05, .1), .1, '#96602f'); sack(s, (1.0, -.1, .0), .62, '#b07c4c'); sack(s, (-1.0, .45, -.5), .4, '#a9774a'); truhe(s, (-.95, 0, .35), .42, (0, 25, 0), 0)
    [brillant(s, (.45 + .2 * i, .12, 1.0 + .12 * (i % 2)), .11, (10, 30 * i, 8 * i)) for i in range(3)]; return s


@motiv('elfenbeinschnitzer', 'Der Elfenbeinschnitzer', 'verkauf-elfenbein', 'gelb')
def _(s=None):
    s = S((0, 1.55, 5.6), (0, 1.1, 0), 31, **GOLDEN); raum(s, '#c9905a'); s.box((0, 1.95, -1.3), (1.5, .04, .25), HOLZ)
    for i, x in enumerate((-1.1, -.5, .15, .8)): 
        with s.gruppe(k=.02): s.dreh((x, 1.98, -1.3), [[(.12, 0), (.13, .05), (.05, .1), (.08, .25), (.03, .4)], [(.14, 0), (.14, .22), (.1, .3), (.02, .42)], [(.1, 0), (.06, .12), (.12, .22), (.05, .38)], [(.15, 0), (.12, .1), (.13, .2), (.03, .34)]][i], M('#f1e6cc', 'laengs', f2='#e2d2ae', s=9))
    p = mensch(s, (0, .0, -.1), 6, 1.1, haut='#8a5638', hemd='#c96a3a', hose='#5a4a3a', rock='#8a5a3a', schaerpe=TUERKIS, hut='fes', hutfarbe='#7a2f3a', bart='voll', bartfarbe='#c9c3b8', handR=(-.2, 1.08, .55), handL=(.25, 1.05, .52), greifR=1, greifL=.7, brauen=-.2, kopfdreh=(16, 0, 0), nase=1.3)
    s.kap(p['h-1'], p['h-1'] + (.22, -.12, .12), .015, .008, '#c9d0d8'); s.box((0, .42, 1.0), (1.15, .42, .35), holz('#8a5a38', 5)); s.box((0, .87, 1.0), (1.2, .035, .4), '#a5703f')
    stosszahn(s, (-.7, 1.0, 1.0), (0, .85, 1.1), (.75, 1.45, .95), .11); 
    with s.an((.75, .9, 1.05), (0, -30, 0), .2): w.elefant(s, f='#f1e6cc')
    [s.bez((-.4 + .2 * i, .92, 1.25), (-.35 + .2 * i, .98, 1.3), (-.3 + .2 * i, .92, 1.28), .012, .004, '#f7efdc') for i in range(5)]; stosszahn(s, (-1.15, .1, .5), (-1.25, .9, .5), (-.95, 1.6, .4), .1); return s


@motiv('alchemist', 'Der Alchemist', 'verkauf-ambra', 'gelb', 'foto')
def _(s=None):
    s = S((0, 1.55, 4.6), (.1, 1.42, 0), 29, oben='#c9a06a', mitte='#d9b07a', unten='#c4935c'); s.box((0, 2, -1.3), (4, 3, .1), M('#cfa46c', 'flecken', f2='#d9b07c', s=1)); s.boden((0, 0, 0), '#8a5a3c'); g = '#a9d6e0'
    def kolben(x, y, z, r, f, voll=.05):
        with s.gruppe(): s.ell((x, y, z), r, M('#e6e2c4', glanz=.9, schraff=.2)); s.zyl((x, y + r * .8, z), r * .28, r * .24, r * .75, '#e6e2c4'); s.zyl((x, y + r * 1.45, z), r * .32, r * .32, r * .25, '#a5713f')
        with s.gruppe(): s.ell((x, y - .01, z), r * 1.02, M(f, glanz=.8, schraff=.2)); s.box((x, y + r * 1.05, z), (r * 1.3, r, r * 1.3), f, op='weg')
    kolben(-.62, 1.9, -.3, .27, '#4f96c8'); kolben(-.62, 1.2, -.2, .25, '#5fa9d0'); s.kap((-.62, 1.42, -.25), (-.62, 1.66, -.28), .05, .05, '#e6e2c4'); kolben(1.05, 1.75, -.5, .27, '#4f96c8'); s.bez((-.45, 2.1, -.25), (-.25, 2.35, -.2), (-.15, 2.42, -.2), .03, .02, '#e6e2c4')
    [s.ell((-.1 + .13 * math.cos(i), 2.55 + .06 * i, -.2), .1 + .02 * (i % 3), M('#f4efe6', schraff=.2), d=(KNITTER, .05, 8, i), art=OHNE_TUSCHE) for i in range(5)]
    [s.ell((-.68 + .08 * i, 1.12 + .07 * (i % 3), .05), .018, M('#e9f7fb', leucht=.5), art=KEIN_SCHATTEN) for i in range(3)]
    p = mensch(s, (.42, -.12, .1), -52, 1.12, haut='#dcab80', hemd=M('#3f76a8', 'sterne', f2='#e0693f', s=5.5), rock=M('#3f76a8', 'sterne', f2='#e0693f', s=5.5), weste='#2f7d54', schaerpe=None, hut='spitz', hutfarbe='#b8303c', hut2=GOLD, hutmat=M('#b8303c', 'sterne', f2='#2f7d54', s=1.6), bart='lang', bartfarbe='#1a1614', nase=2.4, brauen=.9, handR=(-.3, 1.32, .5), handL=(.1, 1.15, .45), greifR=.8, richtR=(-.1, 1, .3), greifL=.3, kopfgross=1.35, umhang='#2f7d54', kopfdreh=(4, 10, 0))
    h = p['h-1']; s.kap(h + (.02, .05, .08), h + (.3, .3, .15), .028, .028, '#c8483a'); s.box((-.5, .42, .7), (.7, .42, .35), holz('#8a5230', 5)); krug(s, (-.75, .84, .75), .42, '#9aa0b8'); krug(s, (-.38, .84, .85), .34, '#8a90aa'); return s


# ================================================================ geteilte Kulissen
def spielwuerfel(s, p, h, rot=(0, 0, 0), f='#f7f0de', punkt='#2a1c1a', oben=5):
    """Würfel mit Augen; ohne Drehung liegt `oben` oben, vorn (+z) 2 oder 1, rechts (+x) die passende dritte Seite."""
    A_ = {1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, 1), (1, 1), (-1, -1), (1, -1)], 5: [(-1, 1), (1, 1), (-1, -1), (1, -1), (0, 0)], 6: [(-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1)]}
    vorn = {1: 2, 2: 1, 3: 2, 4: 2, 5: 1, 6: 2}[oben]; rechts = {(1, 2): 4, (2, 1): 3, (3, 2): 1, (4, 2): 6, (5, 1): 4, (6, 2): 3}[(oben, vorn)]
    with s.an(p, rot):
        with s.gruppe(): s.box((0, 0, 0), (h, h, h), M(f, glanz=.3), rund=h * .22)
        for n, ax in ((oben, 'y'), (7 - oben, '-y'), (vorn, 'z'), (7 - vorn, '-z'), (rechts, 'x'), (7 - rechts, '-x')):
            q = 1 if ax[0] != '-' else -1; r = h * (.24 if n == 1 else .175)
            for a, b in A_[n]:
                a, b = a * h * .5, b * h * .5; pos, rr = {'y': ((a, q * h, b), (r, h * .06, r)), 'z': ((a, b, q * h), (r, r, h * .06)), 'x': ((q * h, a, b), (h * .06, r, r))}[ax[-1]]
                s.ell(pos, rr, M(ROT if n == 1 else punkt, schraff=0), art=OHNE_TUSCHE | KEIN_SCHATTEN)


def schaedelhoehle(s, p, g=1., gold=False):
    """Höhle der Piraten: riesiger Schädel mit Rippen im Meer, blickt nach +z."""
    k = M('#dcb27a', 'flecken', f2='#c4935c', s=1.6)
    with s.an(p, (0, -14, 0), g):
        with s.gruppe(k=.2):
            s.ell((0, 1.55, -.2), (1.15, 1.1, 1.15), k, d=(KNITTER, .03, 2, 0)); s.ell((0, .62, .35), (.8, .6, .75), k); s.ell((.62, .95, .6), (.32, .22, .25), k); s.ell((-.62, .95, .6), (.32, .22, .25), k)
            for x in (.42, -.42): s.ell((x, 1.28, .85), (.29, .27, .4), '#2a1822', op='weg', k=.06)
            s.ell((.09, .88, 1.05), (.09, .16, .25), '#2a1822', op='weg', k=.03); s.ell((-.09, .88, 1.05), (.09, .16, .25), '#2a1822', op='weg', k=.03); s.box((0, .16, 1.0), (.55, .2, .5), '#2a1822', op='weg', k=.05)
        for i in range(7): x = (i - 3) * .155; s.box((x, .43, 1.06 - .5 * x * x), (.065, .13, .06), '#f0dcae', rund=.04)
        for q in (1, -1):
            for i in range(3):
                with s.gruppe(): s.bez((q * (1.3 + .25 * i), -.3, -.3 - .5 * i), (q * (2.0 + .25 * i), 1.0 - .1 * i, -.2 - .5 * i), (q * (1.35 + .3 * i), 2.0 - .35 * i, -.1 - .5 * i), .15, .05, k)
        busch(s, (-.7, 2.3, .1), .3, 1, '#4f8a45'); busch(s, (.75, 2.2, -.3), .24, 2, '#4f8a45'); s.fels((1.3, -.1, 1.2), (.3, .3, .25), k, 4); s.fels((-1.4, -.1, 1.0), (.24, .2, .2), k, 6)
        if gold: goldhaufen(s, (0, .05, 1.1), .5, 24)


def handhoehle(s, p, g=1., gold=True):
    """Höhle der Diebe: Felsen in Form einer greifenden Hand mit dunklem Eingang."""
    k = M('#c08a5c', 'fels', f2='#a8734a', s=1.4)
    with s.an(p, (0, 0, 0), g):
        with s.gruppe(k=.22):
            s.fels((0, .3, -.7), (1.55, 1.0, .9), k, 12); s.ell((0, 1.05, -.45), (1.25, .8, .8), k, d=(FELSEN, .05, 2, 0)); s.ell((0, .42, .35), (.62, .72, .95), '#1d121c', op='weg', k=.1)
            for i in range(4): x = -.72 + i * .48; s.bez((x * 1.05, 1.45 - .1 * abs(i - 1.5), -.1), (x * 1.1, 1.75 - .15 * abs(i - 1.5), .75), (x * .92, .72 + .1 * abs(i - 1.5), .95), .26, .15, k, k=.08, d=(FELSEN, .03, 3, i))
            s.bez((-1.2, .7, -.1), (-1.75, .6, .6), (-1.0, .2, .95), .28, .16, k)
        for i in range(4): x = -.72 + i * .48; s.ell((x * .92, .73 + .1 * abs(i - 1.5), 1.06), (.1, .14, .05), '#e2c096', rot=(14, 0, 0))
        s.ell((-.95, .24, 1.08), (.1, .08, .05), '#e2c096')
        with s.gruppe(): s.box((0, .35, -.25), (.75, .6, .1), '#1a1018')
        if gold: goldhaufen(s, (0, .0, .25), .42, 22)
