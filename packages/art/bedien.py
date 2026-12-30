"""Menü und Bedienelemente: Tafeln und Knöpfe zum Strecken (border-image), Schalter, Felder, Lobby, Logo, Symbole, Zeiger."""
from modell import *
from bausatz import *
from bausatz import _heller
from pinsel import Bild, kreis, eckig, rechteck, INK
from motive import spielwuerfel
import zeichen as z

CREME, DUNKEL, G1, G2, G3 = '#f6ead2', '#3a2430', '#f6cf62', '#d99a2f', '#9a5f22'


def U(B, H, mass=32, **o):
    """Frontalansicht; Koordinaten in Pixel / 32, Nullpunkt in der Bildmitte."""
    return Szene(B, H, **{**dict(fein=4, ort=(0, 0, 20), ziel=(0, 0, 0), ortho=H / 2 / mass, hintergrund=0, strich=.7, schraffur=.25, sonne=(-.45, .75, .85), spiegel=0), **o})


def _kasten(s, b, h, z0, tief, m, rund=.1): 
    with s.gruppe(): s.box((0, 0, z0), (b, h, tief), m, rund=rund)
def _naegel(s, b, h, z0, r=.075):
    for x in (-b, b):
        for y in (-h, h): s.ell((x, y, z0), r, M(GOLD, glanz=.7))


# ================================================================ Tafeln
def tafel(art):
    """192 × 192, border-image-slice 40."""
    s = U(192, 192)
    if art == 'pergament':
        with s.gruppe(): s.box((0, 0, 0), (2.92, 2.92, .1), M('#8a5430', 'planken', s=4.4), rund=.14)
        with s.gruppe(): s.box((0, 0, .12), (2.55, 2.55, .06), M('#f3e2ba', 'flecken', f2='#eddaae', s=.7, schraff=0), rund=.05, d=(KNITTER, .02, 2.4, 0))
        ecken(s, 2.62, .24)
    elif art == 'holz':
        with s.gruppe(): s.box((0, 0, 0), (2.92, 2.92, .1), M('#5f3a26', 'planken', s=3), rund=.14)
        with s.gruppe(): s.box((0, 0, .3), (2.92, 2.92, .24), M('#8a5430', 'maserung', s=5), rund=.14); s.box((0, 0, .5), (2.5, 2.5, .6), '#8a5430', op='weg', rund=.1)
        ecken(s, 2.68, .56)
    else:                                                                             # Glas für Hinweise über dem Spielplan
        with s.gruppe(): s.box((0, 0, 0), (2.9, 2.9, .1), M('#2a2438', 'flecken', f2='#302a42', s=.8, schraff=0), rund=.3)
        with s.gruppe(): s.box((0, 0, .1), (2.8, 2.8, .05), M(GOLD, schraff=.3), rund=.26); s.box((0, 0, .1), (2.7, 2.7, .3), GOLD, op='weg', rund=.22)
    return s


def ecken(s, b, z0):
    g = M(GOLD, 'brokat', f2='#c98f2a', s=5, glanz=.5)
    for x in (-1, 1):
        for y in (-1, 1):
            with s.gruppe(k=.02): s.platte((x * b, y * b, z0), [(x * .24, y * .24), (-x * .62, y * .24), (-x * .5, -y * .02), (-x * .16, -y * .16), (-x * .02, -y * .5), (x * .24, -y * .62)][::x * y], .05, g, rund=.03)
            s.ell((x * (b + .04), y * (b + .04), z0 + .08), .09, M('#fff0b0', glanz=.8))


def band(f):
    """Schriftband für Überschriften, 320 × 72; border-image-slice 0 72 (nur waagrecht strecken)."""
    s = U(320, 72); m = M(f, 'flecken', f2=_heller(f, 1.08), s=1); d = _heller(f, .72)
    for q in (-1, 1):
        with s.gruppe(): s.platte((q * 3.9, -.22, -.3), [(-.75, -.66), (1.0, -.66), (.55, .0), (1.0, .62), (-.75, .62)] if q > 0 else [(-1.0, -.66), (.75, -.66), (.75, .62), (-1.0, .62), (-.55, 0)], .04, d)
        with s.gruppe(): s.platte((q * 3.35, -.72, -.15), [(-.25, .02), (.25, .02), (.25 * -q, -.2)], .03, _heller(f, .5))
    with s.gruppe(): s.box((0, .1, 0), (3.6, .78, .06), m, rund=.04)
    for y in (.72, -.52): s.box((0, y, .07), (3.6, .03, .02), M(GOLD, schraff=.3))
    return s


# ================================================================ Knöpfe
ZUSTAENDE = ('normal', 'darueber', 'gedrueckt', 'gesperrt')
KNOPF = {'rot': '#c23a38', 'gruen': '#2f8a5a', 'holz': '#96603a'}


def _farbe(f, zustand): return {'normal': f, 'darueber': _heller(f, 1.22), 'gedrueckt': _heller(f, .78), 'gesperrt': '#a39a92'}[zustand]


def knopf(art, zustand):
    """192 × 64, border-image-slice 24 28."""
    s = U(192, 64); f = _farbe(KNOPF[art], zustand); t = -.09 if zustand == 'gedrueckt' else 0; g = '#8f8880' if zustand == 'gesperrt' else ('#ffd86a' if zustand == 'darueber' else GOLD)
    with s.gruppe(): s.box((0, -.09, 0), (2.92, .84, .1), '#33202a', rund=.24)
    with s.gruppe(): s.box((0, .06 + t, .2), (2.9, .82, .12), M(g, glanz=.0 if zustand == 'gesperrt' else .4, schraff=.3), rund=.24)
    with s.gruppe(): s.box((0, .06 + t, .34), (2.76, .68, .1), M(f, 'planken' if art == 'holz' else 'flecken', f2=_heller(f, 1.07), s=3 if art == 'holz' else 1.1, schraff=.2), rund=.18)
    if zustand != 'gedrueckt':
        with s.gruppe(OHNE_TUSCHE): s.box((0, .06 + t + .5, .45), (2.5, .05, .02), M(_heller(f, 1.32), schraff=0), rund=.04)
    for x in (-2.52, 2.52):
        with s.gruppe(): s.stein((x, .06 + t, .46), .13, .08, .02, M(g, glanz=.6), 4, rot=(90, 0, 0))
    return s


def knopf_rund(zustand):
    """64 × 64 für ein Symbol aus ui/symbole."""
    s = U(64, 64); f = _farbe('#2f6f86', zustand); t = -.07 if zustand == 'gedrueckt' else 0; g = '#8f8880' if zustand == 'gesperrt' else ('#ffd86a' if zustand == 'darueber' else GOLD)
    with s.gruppe(): s.zyl((0, -.07, -.1), .9, .9, .2, '#33202a', rot=(90, 0, 0))
    with s.gruppe(): s.zyl((0, .05 + t, .1), .9, .88, .2, M(g, glanz=.4, schraff=.3), rot=(90, 0, 0), rund=.04)
    with s.gruppe(): s.zyl((0, .05 + t, .2), .75, .75, .18, M(f, 'flecken', f2=_heller(f, 1.08), s=1.4, schraff=.2), rot=(90, 0, 0), rund=.04)
    return s


# ================================================================ Schalter, Regler, Felder
def schalter(an):
    s = U(80, 44); f = '#2f8a5a' if an else '#6a5a62'
    with s.gruppe(): s.kap((-.56, 0, 0), (.56, 0, 0), .6, .6, M(GOLD, glanz=.4, schraff=.3))
    with s.gruppe(): s.box((0, 0, .5), (1.05, .46, .2), M(f, schraff=.2), rund=.45)
    x = .56 if an else -.56
    with s.gruppe(): s.zyl((x, 0, .75), .44, .42, .16, M('#f6ead2' if an else '#cfc4b8', glanz=.3), rot=(90, 0, 0), rund=.05)
    with s.gruppe(): s.ring((x, 0, .92), .27, .03, M(GOLD if an else '#8f8880'), rot=(90, 0, 0)); return s


def haken(an):
    s = U(44, 44)
    with s.gruppe(): s.box((0, 0, 0), (.6, .6, .1), M(GOLD, glanz=.4, schraff=.3), rund=.12)
    with s.gruppe(): s.box((0, 0, .1), (.46, .46, .08), M('#f3e2ba', schraff=.2), rund=.06)
    if an:
        with s.gruppe(k=.03): s.kap((-.32, .02, .3), (-.08, -.3, .3), .1, .1, '#b8303a'); s.kap((-.08, -.3, .3), (.5, .5, .3), .1, .07, '#b8303a')
    return s


def regler(teil):
    if teil == 'knopf': s = U(44, 44); s.zyl((0, 0, 0), .56, .54, .2, M(GOLD, glanz=.5), rot=(90, 0, 0), rund=.05); s.zyl((0, 0, .2), .36, .34, .14, M('#c23a38', glanz=.5), rot=(90, 0, 0), rund=.05); return s
    s = U(192, 24); f = {'schiene': '#4a3038', 'fuellung': '#e0a83a'}[teil]
    if teil == 'schiene':
        with s.gruppe(): s.box((0, 0, 0), (2.9, .3, .1), M('#9a6a3a', schraff=.2), rund=.28)
    with s.gruppe(): s.box((0, 0, .15), (2.8, .2, .08), M(f, glanz=.0 if teil == 'schiene' else .4, schraff=.2), rund=.18)
    return s


def eingabe(zustand):
    """192 × 56, border-image-slice 20; auch für den Raumcode."""
    s = U(192, 56); g = {'normal': '#a5703a', 'aktiv': GOLD, 'fehler': '#c23a38'}[zustand]
    with s.gruppe(): s.box((0, 0, 0), (2.9, .8, .1), M(g, glanz=.3, schraff=.2), rund=.2)
    with s.gruppe(): s.box((0, 0, .12), (2.74, .64, .06), M('#fbf0d2', 'flecken', f2='#f7e9c4', s=.8, schraff=0), rund=.12)
    with s.gruppe(OHNE_TUSCHE): s.box((0, .58, .2), (2.68, .05, .02), M('#d9c08c', schraff=0), rund=.04)
    return s


def codefeld(zustand):
    s = U(56, 72); 
    with s.gruppe(): s.box((0, 0, 0), (.78, 1.02, .1), M(GOLD if zustand == 'aktiv' else '#a5703a', glanz=.3, schraff=.2), rund=.16)
    with s.gruppe(): s.box((0, 0, .12), (.64, .88, .06), M('#fbf0d2' if zustand != 'leer' else '#e4d2a8', 'flecken', f2='#f3e4bc', s=1, schraff=0), rund=.1)
    return s


def balken(teil):
    """Fortschritt und Zuglänge, 256 × 32: Rahmen über die Füllung legen und deren Breite ändern."""
    s = U(256, 32)
    if teil == 'fuellung':
        with s.gruppe(): s.box((0, 0, 0), (3.7, .26, .1), M('#e0a83a', 'laengs', f2='#f0c25a', s=1, glanz=.3), rund=.2)
        return s
    with s.gruppe(): s.box((0, 0, .1), (3.95, .46, .2), M('#8a5430', 'maserung', s=4), rund=.2); s.box((0, 0, .2), (3.7, .26, .6), '#8a5430', op='weg', rund=.2)
    for x in (-3.8, 3.8): s.ell((x, 0, .35), .13, M(GOLD, glanz=.7))
    return s


def reiter(an):
    """Karteireiter, 144 × 48, border-image-slice 20 24 0 24."""
    s = U(144, 48); f = '#f3e2ba' if an else '#b98f5c'
    with s.gruppe(): s.box((0, -.5, 0), (2.15, 1.15, .1), M('#8a5430', schraff=.2), rund=.22)
    with s.gruppe(): s.box((0, -.6, .12), (2.0, 1.1, .06), M(f, 'flecken', f2=_heller(f, .96), s=.8, schraff=0), rund=.18)
    return s


def plakette(f):
    """Zähler an Waren, Karten und Trophäen; die Zahl setzt das Programm."""
    s = U(40, 40); s.zyl((0, 0, 0), .56, .54, .16, M(GOLD, glanz=.5), rot=(90, 0, 0), rund=.05); s.zyl((0, 0, .1), .42, .42, .12, M(f, schraff=.2), rot=(90, 0, 0), rund=.04); return s


def sitz(art):
    """Platz im Wartebereich, 224 × 88, border-image-slice 28 28 28 92; das Rund links nimmt ein Porträt auf."""
    s = U(224, 88); an = art == 'besetzt'
    with s.gruppe(): s.box((0, 0, 0), (3.4, 1.25, .1), M('#8a5430' if an else '#6f5a50', 'planken', s=3), rund=.2)
    with s.gruppe(): s.box((.55, 0, .12), (2.65, 1.02, .06), M('#f3e2ba' if an else '#cdbb98', 'flecken', f2='#eddaae' if an else '#c4b18c', s=.8, schraff=0), rund=.14)
    with s.gruppe(): s.zyl((-2.12, 0, .1), 1.14, 1.12, .24, M(GOLD if an else '#8f8880', glanz=.4, schraff=.3), rot=(90, 0, 0), rund=.05)
    with s.gruppe(): s.zyl((-2.12, 0, .3), .94, .94, .1, M('#2b6f78' if an else '#5a5058', schraff=.2), rot=(90, 0, 0), rund=.03)
    if not an:
        with s.gruppe(): s.ell((-2.12, .22, .4), (.34, .38, .1), '#80747a'); s.ell((-2.12, -.62, .36), (.62, .42, .1), '#80747a')
    return s


def ablage():
    """Leerer Kartenplatz in Kartengröße, 240 × 376."""
    b = Bild(240, 376, 3, zitter=0); from karten import rund
    b.flaeche(rund(3, 3, 234, 370, 16), '#3b2b3a'); b.flaeche(rund(7, 7, 226, 362, 13), '#4d3a49')
    u = rund(14, 14, 212, 348, 10); u = u + u[:1]
    from pinsel import kurve; P = kurve(u, False); weg = 0; st = [P[0]]
    for i in range(1, len(P)):
        weg += math.dist(P[i - 1], P[i]); st.append(P[i])
        if weg > 13: b.linie([(x, y, 1) for x, y in (st[0], st[len(st) // 2], st[-1])], 2.4, '#d9b25a', spitz=False) if len(st) > 2 else None; st = [P[i]]; weg = -8 if weg > 0 else 0
    with b.bei(120, 188, 2.6): z.feluke(b, '#4d3a49')
    return b


# ================================================================ Logo
def logo():
    """Schriftzug: goldene Lettern mit Tiefe vor rotem Segel und Halbmond."""
    B, H = 520, 200; b = Bild(B, H, 5, zitter=.05); X = B / 2
    b.form([(70, 150, 1), (150, 60), (258, 10, 1), (330, 40), (448, 150, 1), (330, 164), (190, 164)], '#8f2430', tief=0, w=3); b.flaeche([(84, 146, 1), (156, 66), (256, 18, 1), (324, 46), (434, 146, 1), (330, 157), (190, 157)], '#c2383a')
    for q in ([(258, 14), (236, 80), (240, 160)], [(258, 14), (300, 80), (322, 160)], [(258, 14), (180, 92), (160, 160)], [(258, 14), (350, 88), (396, 156)]): b.linie(q, 2, '#8f2430')
    b.flaeche(kreis(258, 52, 20, n=28), '#f6cf62'); b.flaeche(kreis(267, 47, 17, n=28), '#c2383a')
    t = lambda dx, dy, f, rand=None, g=112: b.text(X + dx, 152 + dy, 'SINDBAD', g, f, schrift='Nimbus Roman', rand=rand)
    for i in range(9, -1, -1): t(i * .5, i, '#5a2418', (INK, 9 if i == 9 else 7))
    for i in range(8, 0, -1): t(i * .5, i, '#7d3a1c')
    t(0, 0, G2, (G3, 2.4))
    with b.maske(rechteck(0, 0, B, 122)): t(0, 0, G1)
    with b.maske(rechteck(0, 0, B, 92)): t(0, 0, '#fde9a4')
    b.form([(40, 172, 1), (150, 177), (X, 175), (370, 177), (480, 172, 1), (372, 184), (X, 181), (148, 184)], G1, tief=0, w=2, ink=INK); b.form(eckig([(X, 167), (X + 12, 178), (X, 189), (X - 12, 178)]), '#cdeef5', tief=0, w=2)
    return b


def zierleiste():
    b = Bild(256, 24, 5, zitter=.05)
    for q in (-1, 1): b.form([(128 + q * 14, 12, 1), (128 + q * 60, 8), (128 + q * 122, 12, 1), (128 + q * 60, 15)], G2, tief=0, w=1.4, ink=G3); b.linie([(128 + q * 24, 12), (128 + q * 34, 4), (128 + q * 44, 8), (128 + q * 38, 12)], 1.8, G2)
    b.form(eckig([(128, 2), (138, 12), (128, 22), (118, 12)]), '#c2383a', tief=0, w=1.6, ink=G3); return b


# ================================================================ Symbole, 48 × 48: cremefarben mit Tuscherand, auf hellem und dunklem Grund lesbar
def symbol(name):
    b = Bild(48, 48, 3, zitter=.08); f = CREME
    with b.bei(24, 24): SYMBOLE[name][1](b, f)
    return b


def _strich(b, pts, w=4.4, f=CREME, spitz=False): b.linie(pts, w + 3, INK, spitz=spitz); b.linie(pts, w, f, spitz=spitz)
def _voll(b, pts, f=CREME, w=1.8): b.form(pts, f, tief=0, w=w)


def y_zahnrad(b, f):
    p = []
    for i in range(8):
        for d, r in ((-15, 13), (-9, 19), (9, 19), (15, 13)): a = math.radians(i * 45 + d); p.append((r * math.cos(a), r * math.sin(a), 1))
    _voll(b, p); b.form(kreis(0, 0, 6), '#7a5a4a', tief=0, w=1.6)
def y_ton(b, f, an=True):
    _voll(b, eckig([(-18, -6), (-10, -6), (0, -15), (0, 15), (-10, 6), (-18, 6)]))
    if an: [_strich(b, kreis(0, 0, r, n=9, a0=-48, a1=48), 3) for r in (9, 17)]
    else: _strich(b, [(7, -7), (19, 7)], 3.6, '#e0564a'); _strich(b, [(19, -7), (7, 7)], 3.6, '#e0564a')
def y_musik(b, f, an=True):
    _strich(b, [(-7, 12), (-7, -14, 1), (12, -18, 1), (12, 8)], 3.4); _voll(b, eckig([(-8, -15), (13, -20), (13, -11), (-8, -6)])); b.form(kreis(-11, 13, 6.4, 5), f, tief=0, w=1.8); b.form(kreis(8, 9, 6.4, 5), f, tief=0, w=1.8)
    if not an: _strich(b, [(-19, 17), (19, -17)], 3.8, '#e0564a')
def y_kreuz(b, f): _strich(b, [(-12, -12), (12, 12)], 6.4); _strich(b, [(12, -12), (-12, 12)], 6.4)
def y_haken(b, f): _strich(b, [(-14, 1, 1), (-4, 12, 1), (15, -12, 1)], 6, '#8fd08a')
def y_pfeil(b, f, d=0):
    with b.bei(0, 0, 1, d): _voll(b, eckig([(18, 0), (2, -15), (2, -6), (-17, -6), (-17, 6), (2, 6), (2, 15)]))
def y_frage(b, f, t='?'): b.form(kreis(0, 0, 19, n=24), f, tief=0, w=2); b.text(0, 10.5, t, 30, INK)
def y_vollbild(b, f, zu=False):
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        a, c = (6, 16) if not zu else (16, 6); _strich(b, [(x * c, y * a, 1), (x * c, y * c, 1), (x * a, y * c, 1)], 4)
def y_menue(b, f): [_strich(b, [(-15, y), (15, y)], 4.6) for y in (-11, 0, 11)]
def y_plus(b, f, minus=False): _strich(b, [(-14, 0), (14, 0)], 6.4); None if minus else _strich(b, [(0, -14), (0, 14)], 6.4); _strich(b, [(-14, 0), (14, 0)], 6.4) if minus else b.linie([(-13, 0), (13, 0)], 6.4, f, spitz=False)
def y_lupe(b, f, t): 
    _strich(b, [(7, 7), (17, 17)], 6, '#c98a4a'); b.form(kreis(-4, -4, 13.5, n=24), '#d7eef0', tief=0, w=4.4, ink=INK); b.linie(kreis(-4, -4, 13.5, n=24) + kreis(-4, -4, 13.5, n=24)[:1], 2.4, f, spitz=False); b.linie([(-10, -4), (2, -4)], 3, INK, spitz=False)
    if t == '+': b.linie([(-4, -10), (-4, 2)], 3, INK, spitz=False)
def y_kopieren(b, f): b.form(rechteck(-15, -17, 20, 25), '#d9c69c', tief=0, w=1.8); b.form(rechteck(-6, -9, 20, 26), f, tief=0, w=1.8); [b.linie([(-2, y), (10, y)], 1.8, spitz=False) for y in (-3, 3, 9)]
def y_teilen(b, f): _strich(b, [(-11, 1), (10, -12)], 3); _strich(b, [(-11, 1), (10, 13)], 3); [b.form(kreis(x, y, 6), f, tief=0, w=1.8) for x, y in ((-11, 1), (11, -12), (11, 13))]
def _person(b, x, y, g, f): b.form([(x - 11 * g, y + 17 * g, 1), (x - 10 * g, y + 6 * g), (x, y + 2 * g), (x + 10 * g, y + 6 * g), (x + 11 * g, y + 17 * g, 1)], f, tief=0, w=1.8); b.form(kreis(x, y - 5 * g, 7 * g), f, tief=0, w=1.8); b.form([(x - 8 * g, y - 6 * g, 1), (x - 8 * g, y - 13 * g), (x, y - 16 * g), (x + 8 * g, y - 13 * g), (x + 8 * g, y - 6 * g, 1), (x, y - 9 * g)], '#c2383a', tief=0, w=1.6)
def y_spieler(b, f): _person(b, 9, -2, .8, '#d9c69c'); _person(b, -6, 1, 1, f)
def y_person(b, f): _person(b, 0, 1, 1.12, f)
def y_krone(b, f): _voll(b, eckig([(-17, 11), (-19, -8), (-8, 1), (0, -15), (8, 1), (19, -8), (17, 11)]), G1); b.form(rechteck(-17, 10, 34, 6), G2, tief=0, w=1.8); [b.form(kreis(x, y, 2.6), '#c2383a', tief=0, w=1.3) for x, y in ((-19, -9), (0, -16), (19, -9))]
def y_netz(b, f, an=True):
    for r, c in ((20, 1), (13, 1), (6, 1)): _strich(b, kreis(0, 13, r + 3, n=9, a0=-140, a1=-40), 3.6, f if an else '#a89a90')
    b.form(kreis(0, 13, 3.6), f if an else '#a89a90', tief=0, w=1.6); None if an else _strich(b, [(-16, -15), (16, 17)], 3.8, '#e0564a')
def y_logbuch(b, f): b.form(eckig([(-15, -17), (13, -17), (13, 17), (-15, 17)]), '#96603a', tief=0, w=1.9); b.form(eckig([(-9, -13), (16, -13), (16, 14), (-9, 14)]), f, tief=0, w=1.6); [b.linie([(-5, y), (11, y)], 1.7, spitz=False) for y in (-7, -1, 5)]; b.form(eckig([(4, 8), (10, 8), (10, 20), (7, 17), (4, 20)]), '#c2383a', tief=0, w=1.4)
def y_karten(b, f):
    for x, d, c in ((-8, -18, '#5fb08a'), (0, 0, f), (8, 18, '#f0d25a')):
        with b.bei(x, 1 + abs(d) * .1, 1, d): b.form(rechteck(-8, -14, 16, 26), c, tief=0, w=1.7)
def y_kompass(b, f): b.form(kreis(0, 0, 19, n=24), G2, tief=0, w=1.8); b.form(kreis(0, 0, 15, n=24), f, tief=0, w=1.4); b.form(eckig([(8, -10), (3, 3), (-3, -3)]), '#c2383a', tief=0, w=1.2); b.form(eckig([(-8, 10), (3, 3), (-3, -3)]), '#3a4a6a', tief=0, w=1.2)
def y_schloss(b, f): _strich(b, [(-8, 0), (-8, -9), (0, -15), (8, -9), (8, 0)], 3.6); b.form(rechteck(-13, -2, 26, 19), G2, tief=0, w=1.9); b.flaeche(kreis(0, 6, 3), INK); b.linie([(0, 6), (0, 12)], 2.6, spitz=False)
def y_auge(b, f): b.form([(-20, 0, 1), (-9, -11), (9, -11), (20, 0, 1), (9, 11), (-9, 11)], f, tief=0, w=1.9); b.form(kreis(0, 0, 7.6), '#3f8aa0', tief=0, w=1.4); b.flaeche(kreis(0, 0, 3.6), INK); b.flaeche(kreis(-2.4, -2.6, 1.6), '#ffffff')
def y_warnung(b, f): _voll(b, [(0, -18, 1), (19, 15, 1), (-19, 15, 1)], G1, 2.2); b.linie([(0, -6), (0, 5)], 4.4, spitz=False); b.flaeche(kreis(0, 10.4, 2.4), INK)
def y_pause(b, f): [b.form(rechteck(x, -15, 9, 30), f, tief=0, w=1.9) for x in (-13, 4)]
def y_start(b, f): _voll(b, eckig([(-11, -16), (17, 0), (-11, 16)]))
def y_tuer(b, f): b.form([(-14, 18, 1), (-14, -8), (-3, -18), (8, -8), (8, 18, 1)], '#96603a', tief=0, w=1.9); b.form([(-9, 18, 1), (-9, -6), (-3, -12), (3, -6), (3, 18, 1)], INK, tief=0); b.form(eckig([(20, 4), (10, -5), (10, 0), (-3, 0), (-3, 8), (10, 8), (10, 13)]), f, tief=0, w=1.7)
def y_haus(b, f): b.form(rechteck(-13, -2, 26, 19), f, tief=0, w=1.8); b.form([(-15, -1, 1), (-12, -11), (0, -19, 1), (12, -11), (15, -1, 1)], '#3f9a9a', tief=0, w=1.8); b.form([(-4.6, 17, 1), (-4.6, 8), (0, 4), (4.6, 8), (4.6, 17, 1)], INK, tief=0)
def y_saebel(b, f):
    for q in (False, True):
        with b.bei(0, 0, 1, 0, q): b.form([(-9, 10, 1), (3, 2), (13, -10), (15, -20, 1), (19, -8), (10, 6), (-5, 14, 1)], f, tief=0, w=1.6); _strich(b, [(-12, 7), (-4, 16)], 2.6, G1); _strich(b, [(-8, 12), (-15, 18)], 3, '#96603a')
def y_pokal(b, f): [_strich(b, [(q * 9, -12), (q * 18, -12), (q * 16, -2), (q * 7, 1)], 2.8, G2) for q in (-1, 1)]; b.form([(-11, -17, 1), (-10, -3), (-3, 5, 1), (-3, 11, 1), (-10, 17, 1), (10, 17, 1), (3, 11, 1), (3, 5, 1), (10, -3), (11, -17, 1)], G1, tief=0, w=1.9)
def y_eimer(b, f): b.form(eckig([(-11, -9), (11, -9), (8, 18), (-8, 18)]), f, tief=0, w=1.8); b.form(rechteck(-14, -14, 28, 5), f, tief=0, w=1.8); _strich(b, [(-5, -15), (-4, -19), (4, -19), (5, -15)], 2); [b.linie([(x, -4), (x * .8, 13)], 1.7, spitz=False) for x in (-5, 0, 5)]
def y_stift(b, f): b.form(eckig([(-17, 17), (-13, 5), (9, -17), (17, -9), (-5, 13)]), G1, tief=0, w=1.8); b.form(eckig([(-17, 17), (-13, 5), (-5, 13)]), f, tief=0, w=1.5); b.flaeche(eckig([(-17, 17), (-15.4, 12), (-12, 15.6)]), INK)
def y_schnell(b, f): [b.form(eckig([(x, -13), (x + 15, 0), (x, 13)]), f, tief=0, w=1.8) for x in (-17, 1)]
def y_punkte(b, f): [b.form(kreis(x, 0, 4.6), f, tief=0, w=1.7) for x in (-13, 0, 13)]
def y_blase(b, f): b.form([(-18, -13), (0, -17), (18, -13), (19, 0), (12, 9), (0, 10, 1), (-9, 18, 1), (-8, 10, 1), (-17, 6), (-19, -4)], f, tief=0, w=1.9); [b.flaeche(kreis(x, -3, 2.4), INK) for x in (-8, 0, 8)]
def y_aus_zeichen(fn, g=1.0, f=None, *a): return lambda b, c: _in(b, g, fn, f or c, *a)
def _in(b, g, fn, f, *a):
    with b.bei(0, 0, g): fn(b, *a, f=f)


SYMBOLE = {
    'einstellungen': ('Einstellungen', y_zahnrad), 'ton-an': ('Geräusche an', y_ton), 'ton-aus': ('Geräusche aus', lambda b, f: y_ton(b, f, False)), 'musik-an': ('Musik an', y_musik), 'musik-aus': ('Musik aus', lambda b, f: y_musik(b, f, False)),
    'schliessen': ('Schließen', y_kreuz), 'bestaetigen': ('Bestätigen, bereit', y_haken), 'zurueck': ('Zurück', lambda b, f: y_pfeil(b, f, 180)), 'weiter': ('Weiter', y_pfeil), 'hoch': ('Nach oben', lambda b, f: y_pfeil(b, f, -90)), 'runter': ('Nach unten', lambda b, f: y_pfeil(b, f, 90)),
    'hilfe': ('Spielregeln, Hilfe', y_frage), 'hinweis': ('Hinweis', lambda b, f: y_frage(b, f, 'i')), 'warnung': ('Warnung', y_warnung), 'vollbild': ('Vollbild', y_vollbild), 'vollbild-ende': ('Vollbild verlassen', lambda b, f: y_vollbild(b, f, True)), 'menue': ('Menü', y_menue), 'mehr': ('Mehr', y_punkte),
    'plus': ('Hinzufügen, mehr einsetzen', y_plus), 'minus': ('Entfernen, weniger einsetzen', lambda b, f: y_plus(b, f, True)), 'vergroessern': ('Karte vergrößern', lambda b, f: y_lupe(b, f, '+')), 'verkleinern': ('Karte verkleinern', lambda b, f: y_lupe(b, f, '-')), 'zentrieren': ('Zum eigenen Schiff', y_kompass),
    'kopieren': ('Code kopieren', y_kopieren), 'teilen': ('Einladen', y_teilen), 'spieler': ('Mitspieler', y_spieler), 'person': ('Name', y_person), 'spielleiter': ('Leitet das Spiel', y_krone), 'verbunden': ('Verbunden', y_netz), 'getrennt': ('Verbindung getrennt', lambda b, f: y_netz(b, f, False)),
    'logbuch': ('Logbuch', y_logbuch), 'handkarten': ('Handkarten', y_karten), 'waren': ('Laderaum', y_aus_zeichen(z.truhe, .95, '#c98f56')), 'geld': ('Miskhals', y_aus_zeichen(z.geldbeutel, 1.05, '#d9a860')), 'handel': ('Handeln, verkaufen', y_aus_zeichen(z.waage, .95)), 'kampf': ('Kämpfen', y_saebel), 'trophaee': ('Trophäen', y_pokal), 'wuerfeln': ('Würfeln', y_aus_zeichen(z.wuerfel_schraeg, 1.35)), 'segeln': ('Schiff bewegen', y_aus_zeichen(z.feluke, .9)), 'warten': ('Warten auf Mitspieler', y_aus_zeichen(z.sanduhr, .92)), 'erzaehlen': ('Abenteuer erzählen', y_aus_zeichen(z.taube, .92)),
    'verlassen': ('Spiel verlassen', y_tuer), 'startseite': ('Startbildschirm', y_haus), 'gesperrt': ('Gesperrt', y_schloss), 'ansehen': ('Ansehen', y_auge), 'pause': ('Pause', y_pause), 'start': ('Start', y_start), 'schneller': ('Animationen überspringen', y_schnell), 'loeschen': ('Löschen', y_eimer), 'umbenennen': ('Umbenennen', y_stift), 'melden': ('Ereignis, Meldung', y_blase)}


# ================================================================ Bewegtes und Zeiger
def laden(t):
    """Kompassnadel sucht den Kurs."""
    s = U(96, 96); g = M(GOLD, glanz=.5); s.zyl((0, 0, 0), 1.4, 1.36, .2, g, rot=(90, 0, 0), rund=.05); s.zyl((0, 0, .15), 1.16, 1.16, .1, M('#f3e2ba', schraff=.2), rot=(90, 0, 0), rund=.02)
    for i in range(8): a = i * .7854; s.box((1.0 * math.cos(a), 1.0 * math.sin(a), .27), (.1 if i % 2 == 0 else .06, .025, .01), '#5a3a30', rot=(0, 0, math.degrees(a)))
    w = 360 * t + 22 * math.sin(6.2832 * t * 2)
    with s.an((0, 0, .34), (0, 0, -w)):
        with s.gruppe(): s.platte((0, 0, 0), [(-.17, 0), (.17, 0), (0, .92)], .03, M('#c2383a', glanz=.3))
        with s.gruppe(): s.platte((0, 0, 0), [(-.17, 0), (0, -.92), (.17, 0)], .03, M('#3a4a6a', glanz=.3))
        s.ell((0, 0, .06), .12, g)
    return s


def am_zug(t):
    """Wippender Pfeil über dem Schiff, das am Zug ist."""
    s = U(56, 64); y = .1 * math.sin(6.2832 * t)
    with s.an((0, y, 0), (0, 360 * t, 0)):
        with s.gruppe(): s.stein((0, .1, 0), .5, .35, .72, M('#f0c24a', glanz=.7), 4)
    return s


def banner(sieg):
    """Kranz mit Pokal oder zerbrochenem Schiff; Text setzt das Programm in ein Band darunter."""
    s = U(256, 192); f = '#d9a634' if sieg else '#8a8494'
    for q in (-1, 1):
        for i in range(11): a = math.radians(-100 + i * 15); c = (q * 2.25 * math.cos(a), 2.15 * math.sin(a) + .1, 0); r = a + q * 0 + .9; e = (c[0] + q * .75 * math.cos(r), c[1] + .75 * math.sin(r), .15); s.blatt(c, ((c[0] + e[0]) / 2 + q * .1, (c[1] + e[1]) / 2, .3), e, .2, M(_heller(f, .9 + .04 * (i % 4)), glanz=.4 if sieg else 0), .03)
    if sieg:
        g = M(GOLD, glanz=.6)
        with s.gruppe(k=.03): s.dreh((0, -1.4, 0), [(.75, 0), (.7, .15), (.25, .3), (.16, .7), (.3, .95), (.85, 1.5), (1.0, 2.2), (.98, 2.35)], g); s.zyl((0, .75, 0), .84, .84, .5, '#7a4a1a', op='weg')
        for q in (-1, 1): s.bez((q * .9, .75, 0), (q * 1.9, .8, 0), (q * .6, -.35, 0), .1, .07, g)
        brillant(s, (0, .35, 1.0), .28, (70, 0, 0), '#e0483e')
    else: dhau(s, (-.1, -.9, 0), (0, 14, -26), .85, segel='#cfc6b8', wappen=5, wappenfarbe='#4a4452', holzfarbe='#6a4a3a', flagge='#5a5464')
    return s


def zeiger(art):
    b = Bild(40, 40, 3, zitter=0)
    if art == 'pfeil': b.form(eckig([(5, 4), (30, 20), (19, 22.5), (25, 34), (19.5, 36.5), (13.5, 25), (6, 32)]), CREME, tief=0, w=2.4); b.flaeche(eckig([(8, 9), (22, 18.4), (15, 19.6), (9, 24)]), '#ffffff')
    else: b.form([(13, 5, 1), (16.5, 3.4), (19, 6), (20, 16, 1), (23, 13.6), (26, 16, 1), (29, 14.8), (31, 18, 1), (33.6, 17.6), (35, 20.6), (34, 29), (30, 37, 1), (15, 37, 1), (7, 25), (6.4, 21), (9.6, 20.4), (13.6, 24, 1)], CREME, tief=0, w=2.4); [b.linie([(x, 17), (x + .6, 23)], 1.3, spitz=False) for x in (20.6, 26, 31)]
    return b


def tisch():
    """Hintergrund für Wartebereich, Einstellungen und Endabrechnung: Kartentisch von oben, Mitte frei."""
    s = Szene(480, 270, fein=3, ort=(0, 9, 2.4), ziel=(0, 0, .25), fov=34, sonne=(-.6, .7, .2), sonnenfarbe='#ffe8c0', schattenfarbe=(.4, .33, .46)); s.box((0, -.1, 0), (9, .1, 6), M('#7a4a2e', 'planken', s=.9, par=1))
    with s.gruppe(): s.box((0, .06, .1), (3.6, .04, 1.95), M('#ecd8a8', 'flecken', f2='#e2ca92', s=.7), rot=(0, 2, 0), d=(KNITTER, .02, 1.3, 0))
    for z0 in (-1.9, 2.15): s.kap((-3.6, .1, z0 + .1), (3.6, .1, z0 - .1), .12, .12, '#d9bd84')
    s.zyl((-4.1, .05, -1.5), .62, .6, .16, M(GOLD, glanz=.6)); s.zyl((-4.1, .2, -1.5), .5, .5, .04, '#f6ead2'); s.box((-4.1, .27, -1.5), (.06, .015, .4), '#c2383a', rot=(0, 35, 0)); r = random.Random(4)
    [muenze(s, (3.7 + r.uniform(-.7, .7), .06 + .05 * (i % 3), 1.7 + r.uniform(-.45, .45)), .17, (r.uniform(-14, 14), 0, r.uniform(-14, 14))) for i in range(16)]; spielwuerfel(s, (4.1, .2, .5), .2, (0, 25, 0)); spielwuerfel(s, (3.75, .2, .05), .2, (0, 60, 0), oben=3)
    s.zyl((4.2, .02, -1.7), .3, .26, .4, '#2f3f6a'); s.kap((4.2, .4, -1.7), (3.4, 1.5, -1.2), .03, .015, '#f4ead2'); s.blatt((3.95, .75, -1.55), (3.7, 1.3, -1.3), (3.2, 1.8, -1.0), .22, '#f7f1e2'); [perle(s, (-4.3 + .24 * i, .12, 1.7 + .12 * (i % 2)), .12) for i in range(5)]; saebel(s, (-3.3, .12, 2.6), (-.35, 0, -1), 1.7); s.licht((0, 4, -.6), (.12, .08, .03), 6); return s
