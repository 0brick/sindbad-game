"""Spielmaterial: Waren, Geld, Würfel, Schiffe, Ungeheuer, Porträts und Wirkungen."""
from modell import *
from bausatz import *
from bausatz import _heller
from motive import spielwuerfel, TAG, ABEND, GOLDEN
from plan import Teil, FAENGER
from pinsel import Bild, kreis, eckig, rechteck, INK
import wesen as w

TAU = 6.2832


def Ding(B, H, mass, unten=.2, winkel=18, **o):
    """Durchsichtige Bühne mit Bodenschatten für einzelne Gegenstände; mass = Pixel je Einheit."""
    y = H * (.5 - unten) / mass; a = math.radians(winkel)
    s = Szene(B, H, **{**dict(fein=4, ort=(0, y + 9 * math.sin(a), 9 * math.cos(a)), ziel=(0, y, 0), ortho=H / 2 / mass, hintergrund=0, auslauf=1 - unten, strich=.66, schraffur=.4, sonne=(-.55, .7, .62)), **o})
    s.boden((0, 0, 0), '#fff', art=FAENGER | KEIN_SCHATTEN); return s


# ================================================================ Waren
def ware(art, zahl):
    if zahl == 1:
        s = Ding(64, 64, 48, .16)
        if art == 'perle': perle(s, (0, .42, 0), .42)
        elif art == 'diamant': brillant(s, (0, .52, 0), .5, (16, 12, 0))
        elif art == 'elfenbein': stosszahn(s, (.42, .16, .1), (-.32, .0, .2), (-.42, 1.05, -.1), .15)
        else: krug(s, (0, 0, 0), 1.06, '#a6abc2')
        return s
    s = Ding(96, 88, 40, .16, 24); kiste(s, (0, 0, 0), 1.0)
    for i in range(5):
        x, z = (-.52, 0, .52, -.27, .27)[i], (.02, -.06, .02, .2, .2)[i]; y = .62 + (.1 if i > 2 else 0)
        if art == 'perle': perle(s, (x, y + .04, z), .25)
        elif art == 'diamant': brillant(s, (x, y + .06, z), .24, (18, i * 24, i * 9 - 18))
        elif art == 'elfenbein': stosszahn(s, (x * .8, .5, z), (x * 1.0 - .12, 1.0, z), (x * 1.3 + .24, 1.55 - .1 * (i % 2), z), .1)
        else: krug(s, (x, .42, z - .05), .72, ('#a6abc2', '#979db6')[i % 2])
    return s


def kiste(s, p, b):
    with s.an(p, skal=b):
        h = holz('#a86f3e', 6, 1)
        with s.gruppe(): s.box((0, .3, 0), (.86, .3, .46), h, rund=.02); s.box((0, .42, 0), (.79, .3, .39), '#3a241a', op='weg')
        with s.gruppe():
            for x in (-.8, .8): s.box((x, .31, .47), (.06, .33, .03), '#7d4c2a')
            s.box((0, .56, .48), (.88, .05, .03), '#7d4c2a'); s.box((0, .06, .48), (.88, .05, .03), '#7d4c2a')


# ================================================================ Geld
SCHEINE = {1000: ('#f0a24a', '#5a2e1a'), 5000: ('#b9dc9a', '#2f4a2a'), 10000: ('#f4c648', '#5a3a14'), 50000: ('#a9d2ea', '#23405f'), 250000: ('#f0a9c4', '#5f2340')}


def _stich(szene, papier, tinte, stufen=(.17, .36, .56, .76)):
    """Szene als einfarbiger Kupferstich in Tönen zwischen Tinte und Papier."""
    p = szene.bild().astype(float); g = (p[..., :3] @ [.3, .59, .11]) / 255; a, b = (np.array(rgb(c)) * 255 for c in (tinte, papier)); k = np.digitize(g, stufen)
    anteil = np.array([0, .3, .62, .88, 1.12])[k][..., None]; f = np.clip(a + (b - a) * anteil, 0, 255); return np.dstack([f, p[..., 3]])


def schein(wert):
    """Geldschein nach dem Original: Schildkröte auf fliegendem Teppich über der nächtlichen Stadt."""
    papier, tinte = SCHEINE[wert]; B, H, F = 200, 92, 5; b = Bild(B, H, 3, zitter=.04); hell = _heller(papier, 1.12); mt = lambda t: '#%02x%02x%02x' % tuple(int(255 * (x + (y - x) * t)) for x, y in zip(rgb(papier), rgb(tinte)))
    b.flaeche(rechteck(0, 0, B, H), papier); b.linie(eckig([(3, 3), (B - 3, 3), (B - 3, H - 3), (3, H - 3), (3, 3)]), .8, tinte, spitz=False)
    b.flaeche(rechteck(9, 10, 86, 62), mt(.34)); 
    for i in range(29):
        for j in range(21): b.flaeche(kreis(10.5 + i * 3, 11.6 + j * 3, .55, n=6), mt(.72))
    b.form([(24, 15, 1), (18, 18), (16, 24), (20, 30), (27, 31, 1), (22, 27), (20, 22)], hell, tief=0, w=.5, ink=tinte)
    b.linie(kreis(142, 41, 27, n=22, a0=-62, a1=196), 1.1, mt(.6)); b.linie(kreis(133, 34, 25, n=20, a0=-20, a1=152), 1.0, mt(.6))
    b.flaeche(rechteck(33, 13, 38, 8.6), hell); b.text(52, 19.8, 'MISKHLAS', 6.6, tinte, schrift='Nimbus Roman')
    b.text(B - 8, H - 9, wert if wert < 10000 else '{:,}'.format(wert).replace(',', '.'), 17 if wert < 100000 else 15, tinte, anker='end', schrift='Nimbus Roman')
    F = min(F, GROB or F); grund = b.pixel(F).astype(float)
    s = Szene(B, H, fein=F, ort=(0, 3.6, 9), ziel=(0, .95, 0), ortho=1.15, hintergrund=0, strich=.5, schraffur=.6)
    with s.an((-1.62, -.12, -2), (0, 0, 0), .62):
        for x, h, b_, f in ((-.9, .3, .22, '#eee'), (-.45, .55, .26, '#ddd'), (.25, .36, .34, '#eee'), (.85, .26, .22, '#ddd')): haus(s, (x, 0, 0), (b_, h, .2), f, 6, 6)
        kuppel(s, (-.45, 1.1, 0), .3, '#eee', 'spirale', '#999'); kuppel(s, (.25, .72, 0), .32, '#fff', 'raute', '#999'); [palme(s, (x, 0, .5), .8, .2, i, '#999', 8) for i, x in enumerate((-1.15, .8))]
    with s.an((.16, .5, .4), (0, 14, 7), 1.0):
        s.box((.05, 0, 0), (1.35, .03, .52), M('#ffffff', 'teppich', f2='#e4e4e4', f3='#8a8a8a', s=2.4, leucht=.5), d=(FALTEN, .03, 3, 0, 0))
        for x in (-1.32, 1.42): [s.kap((x, 0, -.48 + .12 * i), (x + (.09 if x > 0 else -.09), -.03, -.48 + .12 * i), .02, .012, '#ddd') for i in range(9)]
        with s.an((-.1, .05, .05), (0, -46, 0), .98): w.schildkroete(s); s.bez((-.52, .5, .1), (-.1, 1.0, .1), (.42, 1.12, 0), .05, .1, M('#f4f4f4', 'streifen', f2='#999', s=5))
    st = _stich(s, papier, tinte); a = st[..., 3:] / 255
    return np.ascontiguousarray(np.dstack([grund[..., :3] * (1 - a) + st[..., :3] * a, np.full(a.shape[:2], 255.)]).astype(np.uint8)), B, H, F


# ================================================================ Würfel
def augen(n):
    s = Ding(96, 96, 40, .22, 42); spielwuerfel(s, (0, .55, 0), .55, (0, -24, 0), oben=n); return s


def wurf(t):
    """Rollt von links herein und bleibt an der Stelle von `augen` liegen."""
    s = Ding(208, 128, 40, .22, 42); u = 1 - (1 - t) ** 1.7; h = abs(math.cos(u * 3.5 * math.pi)) * 1.05 * (1 - u) ** 1.2; k = 1 - u
    spielwuerfel(s, (-1.7 + 1.7 * u, .55 + h + .25 * abs(math.sin(k * 9)) * (k > .02), .0), .55, (-300 * k, -24 + 260 * k, 420 * k)); return s


# ================================================================ Schiffe der Spieler
SEGEL = {'rot': ('#cf3f38', '#f0e2c4', 'Rote'), 'blau': ('#3a72c4', '#f0e2c4', 'Blaue'), 'gelb': ('#efbf3a', '#8a3a2a', 'Gelbe'), 'gruen': ('#3f9a55', '#f0e2c4', 'Grüne'), 'weiss': ('#f7f1e2', '#3a4a6a', 'Weiße')}


def feluke(farbe, t, lage):
    f, wf, _ = SEGEL[farbe]; s = Teil(136, 136, 38, unten=.27, fein=3); T = TAU * t; sink = t if lage == 'untergang' else 0
    s.meer(0, '#7fbdbb', '#5a9fa6', amp=.04, freq=1.4, phase=T)
    q = 1 if lage == 'fahrt' else .5
    rot = (4 * q * math.sin(T), 18, 3 * q * math.sin(T + 1)) if not sink else (30 * sink, 18, 34 * sink)
    dhau(s, (0, -.05 + .04 * q * math.sin(T) - 2.7 * sink ** 1.5, 0), rot, .92, segel=f, flagge=f if farbe != 'weiss' else ROT, wappen=2, wappenfarbe=wf, gerefft=lage == 'ruhe', bauch=.4 + .12 * math.sin(T), holzfarbe='#8a5430')
    if sink:
        if sink > .5: fass(s, (-.7, -.05, .55), .4, (70, 30, 0)); s.box((.55, .03, .5), (.42, .03, .07), '#8a5430', rot=(0, 25, 4))
    return s


# ================================================================ Ungeheuer und Piraten
FIGUREN = {'spinne': 'Große Spinne', 'riese': 'Einäugiger Riese', 'geist': 'Böser Geist der Lampe', 'seeschlange': 'Riesige Seeschlange', 'pirat': 'Pirat'}
BUEHNE = (384, 272, [214, 231])                                                    # Breite, Höhe, Standpunkt


def _schlag(t):
    """Ausholen, zuschlagen, zurück: 0 … 1 … 0."""
    return 0 if t <= 0 or t >= 1 else -.18 * math.sin(math.pi * t / .3) if t < .3 else math.sin(math.pi / 2 * (t - .3) / .22) if t < .52 else 1 - (t - .52) / .48


def kaempfer(name, t, lage):
    s = Szene(*BUEHNE[:2], fein=3, ort=(0, 3.3, 10), ziel=(0, 1.32, 0), ortho=1.88, hintergrund=0, auslauf=.85, strich=.85, schraffur=.45, sonne=(-.3, .85, .55)); s.boden((0, 0, 0), '#fff', art=FAENGER | KEIN_SCHATTEN) if name != 'seeschlange' else s.meer(0, '#7fbdbb', '#5a9fa6', amp=.05, freq=1.2, phase=TAU * t)
    T = TAU * t; h = max(-.2, _schlag(t)) if lage == 'angriff' else 0; f = 1 - (1 - t) ** 2 if lage == 'besiegt' else 0; T = T if lage == 'ruhe' else 0; x = .32
    if name == 'spinne':
        with s.an((x - .5 * h, 0, 0), (0, -42, 0), 1.18 - .1 * f): w.spinne(s, T, h, f)
    elif name == 'riese':
        with s.an((x - .25 * h + .2, 0, 0), (0, -28, 0), .78): w.riese(s, T, h, f)
    elif name == 'geist':
        with s.an((x - .1 - .35 * h, 0, 0), (0, -26, 0), .95): w.geist(s, T, h, f)
    elif name == 'seeschlange':
        with s.an((x - .42 - .05 * h, 0, 0), (0, 16, 0), 1.12): w.seeschlange(s, T, h, f)
        if f: [s.ell((x - .2 + 1.3 * math.cos(i * .7) * f, .02, .3 * math.sin(i * .7)), (.2 * math.sin(math.pi * min(1, f + .12)) + .03, .1, .1), M('#f2f8f0', schraff=.2), d=(KNITTER, .04, 7, i), art=KEIN_SCHATTEN) for i in range(9)]
    else:
        with s.an((x + .75, 0, -.8), (0, -48, 0), 1.0): mensch(s, (0, .0, 0), 0, hemd='#5f7a8a', hose='#6a4a3a', schaerpe=ROT, hut='tuch', hutfarbe='#3f7a4a', bart='schnurr', handR=(-.3, 1.0 + .25 * h, .5), greifR=1, brauen=1, huefte=(0, .9 + .012 * math.sin(T + 1), 0)) if f < .75 else None
        with s.an((x - .1 - .35 * h, 0, 0), (0, -52, 0), 1.14): w.pirat(s, T, h, f)
    return s


def spielstein(name):
    """Stehende Figur für die Insel, im Blickwinkel des Spielplans."""
    s = Teil(128, 136, 40, unten=.2)
    if name == 'seeschlange': s.meer(0, '#7fbdbb', '#5a9fa6', amp=.03, freq=1.4)
    else: s.boden((0, 0, 0), '#fff', art=FAENGER | KEIN_SCHATTEN)
    p, d, g = {'spinne': ((0, 0, .1), -24, .95), 'riese': ((.2, 0, 0), -14, .82), 'geist': ((-.1, 0, 0), -14, .92), 'seeschlange': ((-.25, 0, 0), 14, .78), 'pirat': ((.08, 0, 0), -24, 1.18)}[name]
    with s.an(p, (0, d, 0), g): getattr(w, name)(s)
    return s


def trophaee(name):
    """Goldmedaille mit dem Kopf des Besiegten; 250.000 Miskhals in Basra."""
    s = Szene(96, 96, fein=4, ort=(0, 0, 9), ziel=(0, 0, 0), ortho=1.0, hintergrund=0, strich=.75, schraffur=.4, sonne=(-.5, .6, .8)); g = M(GOLD, glanz=.6)
    with s.gruppe(): s.zyl((0, 0, -1.2), .93, .93, .2, g, rot=(90, 0, 0)); s.zyl((0, 0, -1.1), .76, .76, .3, '#1f6f78', rot=(90, 0, 0), op='weg')
    with s.gruppe(): s.zyl((0, 0, -1.3), .8, .8, .1, M('#2b7f86', 'zacken', f2='#246d76', s=5, par=3), rot=(90, 0, 0))
    with s.gruppe(): s.ring((0, 0, -.98), .84, .05, M('#f5d368', 'ringe', f2='#c98f2a', s=6, glanz=.6), rot=(90, 0, 0))
    for i in range(12): a = i * .5236; s.ell((.845 * math.cos(a), .845 * math.sin(a), -.95), .05, M('#fff0b0', glanz=.8))
    p, d, g = {'spinne': ((0, -.62, -.4), 0, .95), 'riese': ((0, -1.78, -.4), -16, .82), 'geist': ((-.1, -2.62, -.4), -10, .98), 'seeschlange': ((.62, -1.5, -.4), 26, .9), 'pirat': ((.0, -2.72, -.4), -18, 1.72)}[name]
    n = len(s.gruppen)
    with s.an(p, (0, d, 0), g): getattr(w, name)(s, **({'lampe': False} if name == 'geist' else {}))
    im = s.bild(); h, b = im.shape[:2]; y, x = np.mgrid[0:h, 0:b]; r = np.hypot((x + .5) / b * 2 - 1, (y + .5) / h * 2 - 1)      # was über die Medaille ragt, bleibt nur oben stehen
    im[(r > .985)] = 0
    return np.ascontiguousarray(im), 96, 96, s.fein


# ================================================================ Porträts der Kapitäne
KAPITAENE = {
    'rot': dict(haut='#d6a077', hemd='#f1e6cc', weste='#7f2c36', hut='turban', hutfarbe='#cf3f38', bart='spitz', brauen=.4, mund=.4),
    'blau': dict(haut='#8a5638', hemd='#e6d6ae', weste='#2f4f8a', hut='turban', hutfarbe='#3a72c4', bart='voll', brauen=.8),
    'gelb': dict(haut='#b9794e', hemd='#7a4a34', weste='#c98a2a', hut='turban', hutfarbe='#efbf3a', bart='lang', bartfarbe='#e9e0d0', nase=1.3, mund=.3),
    'gruen': dict(haut='#c98d5e', hemd='#efe2c2', weste='#2f6a45', hut='tuch', hutfarbe='#3f9a55', bart=None, haar='#2a1a16', ohrring=True, augen='offen', mund=.5),
    'weiss': dict(haut='#6f4229', hemd='#5f7a9a', weste='#3f3a54', hut='turban', hutfarbe='#f7f1e2', bart='schnurr', brauen=.2, mund=.3, augen='offen')}


def portraet(farbe):
    f = SEGEL[farbe][0]; s = Szene(128, 128, fein=4, ort=(0, 1.55, 4), ziel=(0, 1.5, 0), fov=20, strich=.9, sonne=(-.5, .55, .85), **{**TAG, 'wolken': .5}); s.meer(-.6)
    k = dict(KAPITAENE[farbe]); hd = {x: k.pop(x) for x in ('hemd', 'weste')}
    s.kap((1.0, -1, -2.5), (1.15, 5, -2.5), .1, .08, '#6b4329'); s.platte((0, 0, -3), [(-3, .9), (1.1, 3.4), (.9, 1.2)], .02, f, bauch=.3)
    mensch(s, (0, 0, 0), {'rot': 16, 'blau': -18, 'gelb': 14, 'gruen': -14, 'weiss': 18}[farbe], 1, hose='#3a4a7a', kopfgross=1.12, **hd, **k); return s


def rahmen_rund(farbe):
    """Goldring für Porträts, in Spielerfarbe eingelegt; liegt über portraets/<farbe>."""
    s = Szene(128, 128, fein=4, ort=(0, 0, 9), ziel=(0, 0, 0), ortho=1.0, hintergrund=0, strich=.8, schraffur=.3, sonne=(-.5, .6, .8))
    with s.gruppe(): s.ring((0, 0, 0), .87, .085, M(GOLD, glanz=.6), rot=(90, 0, 0))
    with s.gruppe(): s.ring((0, 0, .07), .87, .04, M(SEGEL[farbe][0], glanz=.5), rot=(90, 0, 0))
    for i in range(8): a = i * .7854 + .3927; s.ell((.87 * math.cos(a), .87 * math.sin(a), .08), .065, M('#f8dc7c', glanz=.8))
    return s


# ================================================================ Wirkungen, 128 × 128
def _w(unten=.5, **o): return Szene(128, 128, **{**dict(fein=3, ort=(0, 0, 9), ziel=(0, 0, 0), ortho=1.0, hintergrund=0, strich=.85, schraffur=.35, sonne=(-.5, .65, .7)), **o})
def _flach(): return Bild(128, 128, 3, zitter=.1)
def _polar(x, y, w_, l): return (x + math.cos(math.radians(w_)) * l, y - math.sin(math.radians(w_)) * l)
WEISS_ = M('#f2f9f4', schraff=.2); SPITZE = '#5a9fa6'


def e_gischt(t):
    s = _w(); r = random.Random(4); T = t * .92
    with s.gruppe(k=.07):
      for i in range(26):
        a, v = r.uniform(-1.05, 1.05), r.uniform(1.3, 2.7); x, y = math.sin(a) * v * T * .75, -.8 + math.cos(a) * v * T * 1.5 - 2.5 * T * T; g = r.uniform(.07, .16) * (1 - T * .8)
        if y > -.95: s.ell((x, y, r.uniform(-.2, .2)), (g * .8, g * 1.5, g * .8), WEISS_, rot=(0, 0, -math.degrees(a)))
    with s.gruppe(k=.12): [s.ell((math.sin(i * .9 - 2.7) * (.25 + .55 * T), -.82 + .5 * math.sin(math.pi * min(1, T * 1.5)) * math.cos((i - 3) * .42) * (i % 2 * .4 + .6), 0), .2 * (1 - .75 * T), WEISS_, d=(KNITTER, .05, 7, i)) for i in range(7)]
    return s


def e_treffer(t):
    b = _flach(); k = min(1, t * 2.4) ** .6; g = 1 - max(0, t - .45) / .6
    if t < .97:
        for R, f in ((58, '#c8362e'), (44, '#f2a32c'), (28, '#fff3b8')):
            p = []
            for i in range(20): a = i * 18 + 6 + 8 * t; q = R * k * (1 if i % 2 == 0 else .5) * (.85 + .25 * math.sin(i * 2.3)) * (g if f != '#c8362e' else g ** .5); p.append((*_polar(64, 64, a, max(1.5, q)), 1))
            b.form(p, f, tief=0, w=2 if f == '#c8362e' else 1)
    if t > .3: [b.linie([_polar(64, 64, i * 45 + 20, 26 + 34 * t), _polar(64, 64, i * 45 + 20, 34 + 34 * t + 8 * g)], 4 * g + .5, '#5a2430') for i in range(8)]
    return b


def e_goldregen(t):
    s = _w(); r = random.Random(3); g = M(GOLD, glanz=.7)
    for i in range(20):
        x, ph, v = r.uniform(-.85, .85), r.random() * .45, r.uniform(.9, 1.25); u = t * 1.2 - ph + .3; q = i % 5
        if u < 0: continue
        y = max(-.86 + .1 * q * (1 - abs(x)), 1.1 - 2.1 * u * u * v); liegt = y <= -.8 + .1 * q; muenze(s, (x * (.8 if liegt else 1), y, .1 * q), .15, (72 if liegt else 90 + 300 * u + i * 40, i * 50, 20 * (i % 3)))
    return s


def e_tod(t):
    s = _w(); r = random.Random(1); a = 1 - (1 - t) ** 2
    with s.gruppe(KEIN_SCHATTEN, k=.1): [s.ell((math.cos(i * .9 + t) * (.25 + .55 * a), -.45 + .35 * math.sin(i * .9 + t) + .4 * a, -.8), .32 * (1.1 - .8 * t), M('#5f5674', 'flecken', f2='#77698c', s=2), d=(KNITTER, .08, 4, i)) for i in range(7)]
    with s.an((0, -.35 + .4 * a, 0), (0, 14 * math.sin(t * 9), 0), .62 + .22 * a): totenschaedel(s)
    return s


def totenschaedel(s, f='#f1e6cc', knochen=True):
    k = M(f, 'flecken', f2=_heller(f, .9), s=2.5)
    if knochen:
        for q in (1, -1):
            with s.gruppe(k=.05): s.kap((-.75 * q, -.62, -.3), (.75 * q, .05 - .1, -.3), .075, .075, k); [s.ell((x * q, y, -.3), .11, k) for x, y in ((-.78, -.53), (-.72, -.7), (.78, -.17), (.72, 0.0))]
    with s.gruppe(k=.1):
        s.ell((0, .22, 0), (.6, .55, .55), k); s.ell((0, -.28, .2), (.36, .24, .3), k); s.ell((.36, -.05, .3), (.15, .1, .13), k); s.ell((-.36, -.05, .3), (.15, .1, .13), k)
        for x in (.22, -.22): s.ell((x, .08, .5), (.155, .15, .25), '#241720', op='weg', k=.04)
        s.ell((0, -.13, .56), (.06, .1, .2), '#241720', op='weg', k=.02)
    for i in range(5): s.box(((i - 2) * .11, -.42, .42 - .02 * (i - 2) ** 2), (.045, .09, .04), '#fbf4e0', rund=.03)


def e_blitz(t):
    b = _flach(); i = round(t * 9)
    def zacke(x, h, br):
        p = [(x + 14, 2), (x - 10, h * .42), (x + 4, h * .42), (x - 14, h)]; q = [(x + 10, h * .34), (x - 2, h * .34), (x + 14 + br, 2)]; b.form(eckig(p + q), '#fff0a0', tief=0, w=2.2, ink='#5a4a9a'); b.flaeche(eckig([(x + 15, 6), (x - 4, h * .39), (x + 8, h * .39), (x - 8, h * .8), (x + 6, h * .37), (x + 1, h * .37), (x + 18, 6)]), '#ffffff')
    if i in (1, 2, 4, 5): b.flaeche(kreis(60, 112, 34 - 4 * (i % 2), 10), '#fbe58a'); zacke(66 if i < 3 else 74, 114, 10)
    elif i in (0, 3): zacke(66, 60 if i == 0 else 100, 6)
    if i >= 2:
        b.form(kreis(60, 114, 10 + 3 * i, 3 + .8 * i, 20), '#4a3a48', tief=0, w=1)
        for k in range(7): a = 20 + k * 23; q = 12 + (i - 2) * 6; b.linie([_polar(60, 112, a, q), _polar(60, 112, a, q + 9)], 4 * (1.25 - t), '#f0932c')
    return b


def e_rauch(t):
    s = _w()
    with s.gruppe(KEIN_SCHATTEN, k=.13 * (1 - t) + .01):
      for i in range(9): a = i * .7 + .4 * t; q = .12 + .62 * t ** .7; g = (.4 if i % 2 else .3) * (1 - t ** 2.2) + .015; s.ell((math.cos(a) * q, -.1 + math.sin(a) * q * .85 + .25 * t, .2 * math.sin(i * 2)), g, M(('#ddd3cc', '#c4b9bb', '#cfc4c8')[i % 3], 'flecken', f2='#ece4dc', s=2.4), d=(KNITTER, .09 * (1 - t), 4, i))
    return s


def e_taube(t):
    s = _w()
    with s.an((0, -.05 + .08 * math.sin(TAU * t), 0), m=w.flug((-.75, .12, .6), (.15, .85, .5)), skal=.92): w.taube(s, .75 * math.sin(TAU * t)); s.bez((.42, .02, 0), (.5, -.1, .05), (.6, -.2, .12), .012, .008, '#4f7a3a'); [s.blatt((.5 + .03 * i, -.1 - .04 * i, .05), (.55 + .03 * i, -.1 - .04 * i, .14), (.6 + .03 * i, -.16 - .04 * i, .2), .03, '#5f9a44') for i in range(3)]
    return s


def e_sanduhr(t):
    s = _w(); u = min(1, t / .78); dreh = 0 if t < .78 else 180 * (t - .78) / .22; sand = M('#efb648', schraff=.4)
    with s.an((0, 0, 0), (0, 12, dreh), .92):
        for y in (-.88, .88):
            with s.gruppe(): s.zyl((0, y - .07, 0), .58, .58, .14, holz('#8a4f2c', 5)); s.zyl((0, y - .1 if y > 0 else y + .04, 0), .5, .5, .06, M(GOLD, glanz=.5))
        for i in range(4): a = i * 1.571 + .785; s.kap((.5 * math.cos(a), -.85, .5 * math.sin(a)), (.5 * math.cos(a), .85, .5 * math.sin(a)), .035, .035, M(GOLD, glanz=.5))
        o = (1 - u) ** .6; d = u ** .6
        if o > .06: s.dreh((0, .07, 0), [(.03, 0), (.36 * o, .62 * o), (.36 * o, .62 * o + .01)], sand, art=KEIN_SCHATTEN)
        if d > .06: s.dreh((0, -.8, 0), [(.4, 0), (.38, .1 * d), (.03, .62 * d)], sand, art=KEIN_SCHATTEN)
        if 0 < u < 1: s.kap((0, .08, 0), (0, -.78, 0), .018, .018, sand, art=KEIN_SCHATTEN | OHNE_TUSCHE)
        for q in (1, -1):                                                  # Glas nur als Kontur
            for a in (-1, 1): s.bez((a * .43, q * .8, .0), (a * .46, q * .32, .0), (a * .05, 0, .0), .018, .018, M('#cfe9ee', glanz=.8, leucht=.6), art=KEIN_SCHATTEN)
        s.bez((-.3, .7, .3), (-.33, .45, .3), (-.2, .3, .3), .022, .01, M('#ffffff', leucht=1), art=KEIN_SCHATTEN | OHNE_TUSCHE)
    return s


def e_wind(t):
    b = _flach()
    for i, (y, l, dy) in enumerate(((34, 74, -1), (64, 92, 1), (92, 60, -1))):
        x = -56 + 220 * ((t + i * .29) % 1); p = [(x - l * .5, y + 3), (x - l * .15, y - 5 * dy), (x + l * .22, y + 1), (x + l * .46, y - 10 * dy), (x + l * .36, y - 21 * dy), (x + l * .2, y - 15 * dy), (x + l * .25, y - 7 * dy)]
        b.linie(p, 8, '#2f7683'); b.linie(p, 5, '#f4faf4')
    return b


def e_duell(t):
    s = _w(); zu = min(1, t * 2.3) ** 2 if t < .45 else 1 - .7 * ((t - .45) / .55)
    for q in (1, -1):
        a = math.radians(8 + 36 * zu); p = np.array((q * (.95 - .42 * zu), -.72, .12 * q)); 
        with s.an(p, m=np.diag([q, 1., 1.])): saebel(s, (0, 0, 0), (-math.sin(a), math.cos(a), 0), 1.5)
    if .36 < t < .85:
        g = 1 - (t - .36) / .5
        for i in range(10): a = i * .628; R = .12 + .75 * (t - .36); s.kap((math.cos(a) * R, .28 + math.sin(a) * R, .5), (math.cos(a) * (R + .2 * g), .28 + math.sin(a) * (R + .2 * g), .5), .045 * g + .005, .005, M(('#ffd23f', '#fff6c8')[i % 2], leucht=1.2), art=KEIN_SCHATTEN)
    return s


def e_schatz(t):
    s = _w(ort=(0, 3.2, 8.4), ziel=(0, 0, 0)); o = max(0, min(1, (t - .12) * 2.4)); r = 4 * math.sin(t * 60) if t < .14 else 0
    with s.an((0, -.78, 0), (0, -22, r), 1.0): truhe(s, (0, 0, 0), .62, auf=95 * (1 - (1 - o) ** 2), fuell=1 if o > .1 else None)
    if t > .4:
        T = t - .4; q = random.Random(7)
        for i in range(12): a = q.uniform(-.75, .75); v = q.uniform(1.6, 2.7); p = (math.sin(a) * v * T * .8, -.2 + math.cos(a) * v * T - 1.9 * T * T, .3); (muenze(s, p, .11, (90 + 500 * T, i * 40, 0)) if i % 3 else brillant(s, p, .12, (200 * T, 40 * i, 0)))
    return s


def e_funkeln(t):
    b = _flach()
    for i, (x, y, g) in enumerate(((40, 44, 20), (88, 34, 15), (78, 86, 22), (34, 92, 13))):
        q = max(0, math.sin(math.pi * ((t + i * .27) % 1))) ** 1.5 * g
        if q > 1: b.form(eckig([(x, y - q), (x + q * .2, y - q * .2), (x + q, y), (x + q * .2, y + q * .2), (x, y + q), (x - q * .2, y + q * .2), (x - q, y), (x - q * .2, y - q * .2)]), '#fff6c0', tief=0, w=1.3, ink='#c98a2a')
    return b


WIRKUNGEN = {                                                                       # Zeichner, Bilder, Schleife, Bilder je Sekunde, Einsatz
    'gischt': (e_gischt, 10, False, 14, 'Aufspritzendes Wasser: Ankunft an einer Insel, Seeschlange, Untergang'),
    'treffer': (e_treffer, 8, False, 16, 'Schlag im Kampf gegen Ungeheuer oder Piraten'),
    'goldregen': (e_goldregen, 14, False, 14, 'Miskhals erhalten: Karte 1e, 12, 13, Verkauf, Trophäe eintauschen'),
    'tod': (e_tod, 10, False, 10, 'Tod des Abenteurers (Wurf 1 bei Karte 21 oder gegen ein Ungeheuer)'),
    'blitz': (e_blitz, 10, False, 14, 'Unglück: Karte 2 und andere Verluste'),
    'rauch': (e_rauch, 10, False, 14, 'Etwas verschwindet: besiegte Figur, abgelegte Karten'),
    'taube': (e_taube, 10, True, 12, 'Erzählung: Taubenkarte in Nhill, Ayr oder Souan vorzeigen'),
    'sanduhr': (e_sanduhr, 16, True, 8, 'Karte 4: eine Runde aussetzen; auch als Warteanzeige'),
    'wind': (e_wind, 10, True, 12, 'Karte 5: sofort noch einmal am Zug'),
    'duell': (e_duell, 10, False, 14, 'Zweikampf: Karten werden ausgelegt'),
    'schatz': (e_schatz, 14, False, 12, 'Verlorenen Schatz oder Höhleninhalt nehmen'),
    'funkeln': (e_funkeln, 10, True, 10, 'Hervorhebung: neue Ware, gewonnene Trophäe'),
}
