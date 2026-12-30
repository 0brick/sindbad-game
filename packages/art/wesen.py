"""Tiere und Ungeheuer. Vierbeiner blicken nach +x, stehen auf y=0; t und Haltungswerte steuern Animationen."""
import math, random
import numpy as np
from modell import M, FALTEN, KNITTER, WICKEL, HAAR, RINGE, WELLE, FELSEN, KEIN_SCHATTEN, OHNE_TUSCHE, drehung
from bausatz import _heller, hand, gelenk, kopf, mensch, GOLD, HAUT, ROT, dhau, saebel

A = lambda *v: np.array(v, float)


def auge(s, p, r=.05, f='#f4c430', richt=(0, 0, 1), schlitz=False, zu=False, weiss=False):
    p = A(*p); d = A(*richt); d /= np.linalg.norm(d); g = OHNE_TUSCHE | KEIN_SCHATTEN
    s.ell(p, r * 1.12, M('#1d1512', schraff=0), art=g)
    if zu: return
    s.ell(p + d * r * .25, r, M(f, schraff=0, leucht=.5), art=g)
    from modell import aus_y
    s._p(0, (r * (.22 if schlitz else .5), r * .3, r * (.75 if schlitz else .5)), M('#140d10', schraff=0), r, p + d * r * 1.1, m=aus_y(d), art=g)
    s.ell(p + d * r * 1.2 + A(-r * .3, r * .35, 0), r * .22, M('#ffffff', leucht=1), art=g)


def bein(s, a, b, c, r1, r2, r3, m, huf=None, k=.06):
    """Bein Hüfte–Knie–Fuß."""
    s.kap(a, b, r1, r2, m, k=k); s.kap(b, c, r2, r3, m, k=k * .6)
    if huf: s.ell(A(*c) + (r3 * .3, -r3 * .1, 0), (r3 * 1.45, r3 * .9, r3 * 1.25), huf, k=k * .3)


def elefant(s, t=0, f='#8d8a96'):
    m = M(f, 'flecken', f2='#a19ea8', s=3); d = (KNITTER, .025, 5, 0)
    with s.gruppe(k=.16):
        s.ell((0, 1.15, 0), (.82, .62, .52), m, d=d); s.ell((.68, 1.4, 0), (.4, .42, .36), m, d=d); s.ell((.7, 1.66, 0), (.26, .24, .26), m)
        for x, z, v in ((-.5, .28, .06), (-.5, -.28, -.08), (.42, .28, -.08), (.42, -.28, .1)): s.kap((x, .9, z), (x + v, .12, z), .23, .17, m, d=(WELLE, .01, 22, 0))
        s.bez((1.0, 1.4, 0), (1.42, .9 + .1 * math.sin(t), .05), (1.5 + .1 * math.sin(t), 1.55 + .15 * math.sin(t), .12), .17, .065, m, d=(RINGE, .012, 70, 0), k=.1)
        s.bez((-.8, 1.3, 0), (-1.0, 1.1, 0), (-1.0, .75, .1), .05, .03, m, k=.05)
    for z in (1, -1):
        with s.gruppe(k=.05): s.ell((.45, 1.42, z * .4), (.36, .46, .05), M(f, 'flecken', f2='#b3a0a8', s=3), rot=(0, z * 32, 8), d=(FALTEN, .02, 6, 0, 1))
        with s.gruppe(): s.bez((.92, 1.18, z * .2), (1.25, .85, z * .3), (1.55, 1.12, z * .3), .075, .012, M('#f4ead2', glanz=.4))
    auge(s, (.96, 1.5, .27), .045, '#f0b030', (.5, 0, .9))
    for x, z in ((-.42, .42), (-.52, .42), (.4, .4), (.5, .4)):
        s.ell((x, .06, z), (.04, .05, .03), '#e8dcc6')


def panther(s, t=0, f='#2b2a3a', sprung=0.):
    m = M(f, 'flecken', f2='#3b3a50', s=5, glanz=.35)
    with s.gruppe(k=.12):
        s.ell((-.45, .78, 0), (.36, .3, .23), m); s.ell((.1, .8, 0), (.5, .24, .21), m); s.ell((.5, .84, 0), (.3, .29, .24), m); s.bez((.6, .9, 0), (.85, 1.02, 0), (.95, 1.08, .04), .2, .17, m)
        for x, z, kx, fx in ((-.55, .16, -.75, -.6), (-.5, -.16, -.62, -.42), (.55, .16, .62, .78 + .3 * sprung), (.5, -.16, .42, .52)): bein(s, (x, .72, z), (kx, .4, z), (fx, .06, z), .17, .09, .055, m, f, .1)
        s.bez((-.75, .85, 0), (-1.25, .7, 0), (-1.2, 1.25 + .1 * math.sin(t), .1), .065, .035, m, k=.06)
    with s.an((1.05, 1.12, .05), (0, -38, 0)):
        with s.gruppe(k=.07):
            s.ell((0, .02, 0), (.2, .19, .19), m); s.ell((.17, -.04, 0), (.13, .09, .11), m)
            s.ell((.14, -.17, 0), (.14, .045, .085), m, rot=(0, 0, -14), k=.05); s.ell((.2, -.1, 0), (.14, .045, .075), '#7a1f2c', op='weg', rot=(0, 0, -7), k=.01)
            for z in (1, -1): s.ell((-.06, .19, z * .13), (.05, .085, .06), m, k=.04)
        s.ell((.2, -.125, 0), (.1, .012, .045), '#d1495b', rot=(0, 0, -10)); s.ell((.3, -.01, 0), (.025, .025, .04), '#120c12')
        for z in (.055, -.055): s.kap((.25, -.08, z), (.255, -.15, z), .015, .003, '#fbf4e2'); s.kap((.21, -.17, z), (.215, -.12, z), .012, .003, '#fbf4e2')
        for z in (1, -1): auge(s, (.15, .06, z * .115), .034, '#f7d23a', (.85, .1, z * .55), True)


def schlange(s, punkte, r, f='#5c9a42', f2='#e8c84a', bauch='#e6d9a0', kopf_richt=(1, 0, .3), offen=.6, zunge=True, muster='schuppen', kopfgross=1.):
    """Schlangenleib entlang weicher Kurve durch Punkte; der letzte Punkt trägt den Kopf."""
    P = [A(*p) for p in punkte]; n = len(P) - 1; m = M(f, muster, f2=f2, s=7, glanz=.35)
    with s.gruppe(k=r * .15):
        for i in range(1, n):
            a = P[0] if i == 1 else (P[i - 1] + P[i]) / 2; c = P[n] if i == n - 1 else (P[i] + P[i + 1]) / 2
            q = lambda u: r * min(1, .18 + 2.6 * u) * (1 - .25 * max(0, u - .7) / .3)
            s.bez(a, P[i], c, q((i - 1) / (n - 1)), q(i / (n - 1)), m)
    from modell import aus_y
    d = A(*kopf_richt); d /= np.linalg.norm(d); w = -math.degrees(math.atan2(d[2], d[0])); h = math.degrees(math.asin(d[1])); R = r * 1.55 * kopfgross
    with s.an(P[-1], (0, w, h), R):
        with s.gruppe(k=.25):
            s.ell((.15, .15, 0), (.85, .5, .72), m); s.ell((.95, .1 + .1 * offen, 0), (.7, .3, .52), m, rot=(0, 0, 14 * offen)); s.ell((-.4, 0, 0), (.6, .55, .55), m)
            s.ell((.8, -.3 - .3 * offen, 0), (.75, .16, .46), m, rot=(0, 0, -32 * offen), k=.1)
        with s.gruppe(): s.ell((.75, -.14 - .1 * offen, 0), (.62, .05 + .16 * offen, .4), '#8c2233')
        for z in (1, -1):
            auge(s, (.55, .42, z * .47), .15, '#f6d032', (.4, .2, z * .9), True)
            if offen > .2: s.bez((1.3, .1 + .22 * offen, z * .28), (1.42, -.15, z * .28), (1.25, -.42, z * .28), .07, .008, '#fbf6e6')
        if zunge:
            with s.gruppe(): s.bez((.9, -.2 * offen, 0), (1.7, -.2 * offen, 0), (2.1, .02, 0), .06, .045, '#c8283c'); s.bez((2.08, .02, 0), (2.3, .06, .05), (2.5, .2, .14), .045, .01, '#c8283c'); s.bez((2.08, .02, 0), (2.3, 0, -.05), (2.5, -.12, -.14), .045, .01, '#c8283c')


def kobra(s, t=0, f='#5f8f3e'):
    m = M(f, 'schuppen', f2='#7fae4a', s=6, glanz=.3)
    with s.gruppe(k=.03):
        for i, (R, y) in enumerate(((.62, .14), (.52, .37), (.4, .58))): s.ring((.03 * i, y, 0), R, .15 - .012 * i, M(f, 'flecken', f2='#46742f', s=5, glanz=.3), rot=(4, i * 40, 3))
    with s.gruppe(k=.1): s.bez((-.25, .6, 0), (-.42, 1.1, -.1), (.02, 1.45, .0), .15, .13, m); s.kap((.02, 1.4, 0), (.04, 2.05, .1), .13, .1, m)
    with s.gruppe(k=.06): s.ell((.03, 1.72, .02), (.42, .44, .075), M(f, 'flecken', f2='#46742f', s=5)); 
    with s.gruppe(): s.ell((.03, 1.68, .07), (.17, .44, .06), M('#efe0a0', 'streifen', f2='#d9b95e', s=11)); 
    for x in (1, -1): s.ring((.03 + x * .24, 1.82, .085), .06, .018, '#2a2418', rot=(90, 0, 0))
    with s.an((.05, 2.1, .16)):
        with s.gruppe(k=.08): s.ell((0, .04, 0), (.17, .13, .18), m); s.ell((0, .0, .2), (.12, .075, .16), m); s.ell((0, -.09, .17), (.1, .025, .15), m, rot=(18, 0, 0), k=.03)
        s.ell((0, -.05, .22), (.085, .03, .12), '#8c2233')
        for x in (1, -1): auge(s, (x * .115, .075, .14), .04, '#f7c92e', (x * .7, .1, .8), True); s.bez((x * .05, -.03, .33), (x * .05, -.09, .35), (x * .05, -.14, .32), .013, .003, '#fbf6e6')
        with s.gruppe(): s.bez((0, -.05, .3), (0, -.08, .45), (0, -.03, .52), .012, .01, '#c8283c'); s.bez((0, -.03, .52), (.03, 0, .56), (.06, 0, .6), .01, .004, '#c8283c'); s.bez((0, -.03, .52), (-.03, 0, .56), (-.06, 0, .6), .01, .004, '#c8283c')


def vogel(s, spann=1.6, schlag=.4, f='#a4552f', f2='#7a3a24', kopff='#c9743e', schnabel=GOLD, bauch=None, raub=True, hals=.25, klaue=True, schwanz=1., n=9, vorn=.25, schopf=False):
    """Fliegender Vogel, Leib entlang x, Kopf in +x; schlag −1…1 Flügelstellung. Flügel weisen nach ±z."""
    m = M(f, 'schuppen' if raub else '', f2=f2, s=8); r = random.Random(4)
    with s.gruppe(k=.12):
        s.ell((0, 0, 0), (.42, .2, .19), m, rot=(0, 0, 10)); s.bez((.3, .06, 0), (.45 + hals * .3, .1, 0), (.5 + hals * .6, .2 + hals * .3, 0), .13, .09, bauch or f); s.ell((.56 + hals * .6, .24 + hals * .3, 0), (.14, .12, .11), kopff, k=.05)
    K = A(.56 + hals * .6, .24 + hals * .3, 0)
    with s.gruppe(k=.02):
        if raub: s.bez(K + (.1, .02, 0), K + (.27, .06, 0), K + (.27, -.1, 0), .055, .008, schnabel); s.bez(K + (.1, -.05, 0), K + (.18, -.06, 0), K + (.22, -.08, 0), .03, .008, schnabel)
        else: s.kap(K + (.1, .0, 0), K + (.3, -.05, 0), .045, .008, schnabel)
    for z in (1, -1): auge(s, K + (.06, .035, z * .085), .026, '#f7d23a', (.4, .1, z))
    if schopf:
        for i in range(4): s.blatt(K + (-.05, .08, 0), K + (-.2, .2 + i * .04, 0), K + (-.32 - i * .02, .1 + i * .07, 0), .03, kopff)
    for z in (1, -1):                                                      # Arm- und Handschwingen in zwei Lagen
        h = lambda u: A(.1 + .1 * u, .08 + math.sin(schlag * 1.2) * u * spann * .8 - .28 * u * u * (1 - abs(schlag)), z * (.12 + u * spann * math.cos(schlag * .9)))
        with s.gruppe(k=.04):
            for i in range(5): s.kap(h(i / 5), h((i + 1) / 5), .085 - .012 * i, .075 - .012 * i, m)
        for i in range(n):
            u = (i + .7) / n; p = h(u); L = spann * (.5 + .32 * u) * (1 if u < .9 else .9); q = u ** 1.7 * 1.05
            e = p + A(-math.cos(q) * L, -.12 * L * (1 - u) - .02, z * math.sin(q) * L * .8) + A(0, math.sin(schlag) * .22 * L * u, 0)
            with s.gruppe(): s.blatt(p, (p + e) / 2 + (0, .06 * L, 0), e, .085 * spann / 1.6 * 1.2, M(_heller(f2 if u > .45 else f, r.uniform(.85, 1.15)), schraff=.5, tusche=.45), .008)
        for i in range(n - 2):
            u = (i + .7) / n; p = h(u); L = spann * .3; q = u ** 1.7
            with s.gruppe(): s.blatt(p + (0, .03, 0), p + A(-.5 * L, .08, z * .1), p + A(-math.cos(q) * L, .0, z * math.sin(q) * L * .8), .075 * spann / 1.6 * 1.2, M(_heller(f, r.uniform(1.0, 1.25)), tusche=.4), .01)
    for i in range(5): z = (i - 2) * .14; s.blatt((-.35, -.02, 0), (-.6, .02, z * .5), (-.75 * schwanz - .25, -.06, z * schwanz), .075, M(_heller(f2, 1 + .08 * (i % 2)), tusche=.5))
    if klaue:
        for z in (.09, -.09):
            with s.gruppe(k=.02):
                s.kap((.02, -.12, z), (.1, -.36, z), .06, .03, '#d9a13a')
                for a in (-.5, .1, .7): s.bez((.1, -.36, z), (.1 + .14 * math.cos(a), -.36 - .04, z + .06 * (a - .1)), (.1 + .13 * math.cos(a), -.5, z + .08 * (a - .1)), .022, .006, '#3a2a22')


def flug(kopf, oben):
    """Drehmatrix für Vögel: Blickrichtung und Rückenrichtung in Bildkoordinaten."""
    k = A(*kopf); k /= np.linalg.norm(k); o = A(*oben); o -= k * o.dot(k); o /= np.linalg.norm(o); return np.column_stack([k, o, np.cross(k, o)])


def harpyie(s, schlag=.5):
    """Vogelfrau von vorn: Gesicht, Federkleid, ausgebreitete Schwingen, Krallenfüße. Nullpunkt in der Brust."""
    f, g = '#f0e8d8', '#c9c0cc'; r = random.Random(7); m = M('#e6d8bc', 'schuppen', f2='#cbb893', s=11)
    with s.gruppe(k=.1): s.ell((0, 0, 0), (.24, .32, .2), m); s.ell((0, -.35, -.02), (.2, .28, .18), m); s.kap((0, .25, 0), (0, .42, .03), .09, .08, '#d6a27a', k=.05)
    for q in (1, -1):
        h = lambda u: A(q * (.2 + 1.55 * u), .16 + 1.0 * math.sin(u * 2.0) * schlag + .12 * u, -.05 - .15 * u)
        with s.gruppe(k=.05): [s.kap(h(i / 5), h((i + 1) / 5), .1 - .014 * i, .086 - .014 * i, f) for i in range(5)]
        for i in range(12):
            u = (i + .5) / 12; p = h(u); w = -1.57 + q * (.12 + 1.35 * u ** 1.6); L = .75 + .5 * u - .25 * u ** 6; e = p + A(math.cos(w), math.sin(w), -.05) * L
            with s.gruppe(): s.blatt(p, (p + e) / 2 + A(q * .05, 0, .05), e, .1, M(_heller(g if i % 2 else '#b3a8bc', r.uniform(.9, 1.12)), schraff=.4, tusche=.5), .008)
        for i in range(9):
            u = (i + .5) / 9; p = h(u) + A(0, 0, .05); w = -1.57 + q * (.12 + 1.2 * u ** 1.6); e = p + A(math.cos(w), math.sin(w), 0) * .45
            with s.gruppe(): s.blatt(p, (p + e) / 2 + A(0, 0, .06), e, .09, M(_heller(f, r.uniform(.95, 1.06)), tusche=.5), .01)
        with s.gruppe(k=.03):
            s.kap((q * .1, -.55, .02), (q * .13, -.95, .08), .07, .045, '#d9a13a')
            for a in (-.6, 0, .6): s.bez((q * .13, -.95, .08), (q * .13 + a * .12, -1.02, .22), (q * .13 + a * .14, -1.15, .2), .03, .008, '#c4882c')
    for i in range(5): x = (i - 2) * .1; s.blatt((x * .4, -.5, -.12), (x * 1.5, -.85, -.18), (x * 2.6, -1.25, -.2), .09, M(_heller(g, .95 + .05 * (i % 2)), tusche=.5))
    with s.an((0, .62, .06), (14, 0, 0), .2): kopf(s, haut='#d6a27a', hut=None, haar='#6a3420', bart=None, augen='offen', brauen=1.1, iris='#c8861c')
    for i in range(9): w = .2 + i * .34; s.blatt((math.cos(w) * .12, .74 + math.sin(w) * .08, 0), (math.cos(w) * .26, .86 + math.sin(w) * .12, -.05), (math.cos(w) * .38, .74 + math.sin(w) * .22, -.1), .05, _heller('#7a3c24', .9 + .06 * (i % 3)))


def taube(s, t=0, f='#f4efe6'):
    vogel(s, .85, math.sin(t), f, '#d6d4dc', f, '#e39a62', raub=False, hals=.05, klaue=False, schwanz=.8, n=7)


def krake(s, t=0, f='#a63c6a', arme=8, gross=1.):
    m = M(f, 'punkte', f2=_heller(f, 1.3), s=9, par=5, glanz=.4)
    with s.an(skal=gross):
        with s.gruppe(k=.18): s.ell((0, 1.15, -.1), (.55, .7, .5), m, rot=(-12, 0, 0), d=(KNITTER, .03, 4, 0)); s.ell((0, .55, 0), (.42, .3, .38), m)
        for x in (1, -1): 
            with s.gruppe(k=.05): s.ell((x * .24, .72, .33), (.15, .13, .12), _heller(f, .85))
            auge(s, (x * .24, .72, .4), .1, '#f6e8b0', (x * .2, 0, 1), True)
            with s.gruppe(): s.bez((x * .08, .78, .48), (x * .24, .88, .53), (x * .42, .9, .38), .04, .025, _heller(f, .6))
        for i in range(arme):
            w = math.pi * (-.08 + 1.16 * i / (arme - 1)); c, q = math.cos(w), abs(math.sin(w)); ph = t + i * 1.3
            a = A(c * .3, .42, q * .25); b = A(c * .95, -.05 + .15 * math.sin(ph), q * .55 + .1); e = A(c * 1.35, .25 + .2 * math.sin(ph + 1), q * .7 + .1); g = A(c * (1.25 + .15 * math.cos(ph)), .75 + .2 * math.sin(ph + 1), q * .6 + .15)
            with s.gruppe(k=.03):
                s.bez(a, b, e, .15, .085, m); s.bez(e, 2 * e - (b + e) / 2, g, .085, .025, m)
            with s.gruppe():
                for j in range(6): u = .25 + .13 * j; p = a * (1 - u) ** 2 + b * 2 * u * (1 - u) + e * u * u; s.ell(p + A(0, -.05 + .03 * j / 6, .11 - .06 * u), (.04 - .02 * u, .04 - .02 * u, .025), '#f0c4c4')


def skorpion(s, t=0, f='#a5432c', stich=0.):
    m = M(f, 'ringe', f2=_heller(f, .75), s=1, glanz=.45); g = M(f, glanz=.45); d = _heller(f, .7)
    with s.gruppe(k=.03):
        for i in range(5): s.ell((-.32 + i * .15, .16, 0), (.12, .09 + .012 * (2 - abs(i - 2)), .13 + .022 * (2 - abs(i - 2))), g)
        s.ell((.42, .17, 0), (.16, .1, .15), g)
    p = A(-.4, .18, 0)
    with s.gruppe(k=.025):
        for i in range(6):
            w = 2.7 - i * (.5 + .1 * stich); q = p + A(math.cos(w), math.sin(w), 0) * .17; s.kap(p, q, .06, .085 - .006 * i, g, k=.012); p = q
        e = p + A(math.cos(-.35), math.sin(-.35), 0) * .13; s.ell(e, .07, d)
    s.bez(e, e + A(.13, .02, 0), e + A(.16, -.14, 0), .04, .004, '#2a1518')
    for z in (1, -1):
        with s.gruppe(k=.04):
            s.kap((.48, .16, z * .1), (.68, .22, z * .32), .05, .045, g); s.kap((.68, .22, z * .32), (.95, .2, z * .3), .05, .07, g); s.ell((1.05, .2, z * .3), (.17, .08, .1), g)
            s.bez((1.15, .22, z * .35), (1.35, .22, z * .42), (1.45, .2, z * .27), .05, .012, g); s.bez((1.12, .2, z * .25), (1.3, .2, z * .14), (1.42, .2, z * .21), .045, .01, g)
        for i in range(4):
            x = -.15 + i * .16; v = .06 * math.sin(t + i * 1.7 + z)
            with s.gruppe(k=.01): s.kap((x, .14, z * .12), (x - .06 + v, .3, z * .34), .032, .025, d); s.kap((x - .06 + v, .3, z * .34), (x - .14 + v * 2, .0, z * .56), .025, .01, d)
        auge(s, (.52, .245, z * .05), .022, '#f2d23c', (.7, .7, z * .4))


def krokodil(s, t=0, f='#5d7d3c', offen=.5):
    m = M(f, 'schuppen', f2='#7d9b4c', s=6); b = '#d9cf92'
    with s.gruppe(k=.08):
        s.ell((0, .25, 0), (.75, .2, .3), m); s.bez((-.6, .25, 0), (-1.2, .22, .15), (-1.75, .2 + .05 * math.sin(t), -.15), .2, .03, m); s.ell((.75, .3, 0), (.3, .18, .22), m)
    with s.gruppe(k=.05): s.ell((1.25, .34 + .16 * offen, 0), (.55, .075, .17), m, rot=(0, 0, 16 * offen)); s.ell((1.68, .42 + .28 * offen, 0), (.12, .08, .12), m)
    with s.gruppe(k=.05): s.ell((1.2, .2, 0), (.55, .06, .16), M(b), rot=(0, 0, -4))
    with s.gruppe(): s.ell((1.05, .27, 0), (.45, .06, .12), '#a83a44')
    with s.gruppe():
        for i in range(8):
            for z in (1, -1): x = .95 + i * .095; s.kap((x, .24, z * (.145 - .004 * i)), (x, .31, z * (.14 - .004 * i)), .022, .003, '#fbf6e6'); y = .3 + .15 * offen + (x - 1.2) * .28 * offen; s.kap((x, y, z * (.155 - .004 * i)), (x, y - .07, z * (.15 - .004 * i)), .022, .003, '#fbf6e6')
    for z in (1, -1):
        with s.gruppe(k=.03): s.ell((.8, .48, z * .13), .075, m)
        auge(s, (.83, .5, z * .165), .045, '#f2cf32', (.3, .1, z), True)
        for x, v in ((.42, .12), (-.4, -.1)):
            with s.gruppe(k=.05): s.kap((x, .2, z * .24), (x - .05, .1, z * .46), .11, .07, m); s.kap((x - .05, .1, z * .46), (x + .12 + v, .03, z * .5), .065, .05, m)
    with s.gruppe(k=.02):
        for i in range(13): x = .6 - i * .16; s.stein((x, .43 - max(0, -x - .4) * .17, .0), .055, .09, .02, '#46602e', 4)
        for i in range(8): x = .45 - i * .15; s.stein((x, .4, .13), .045, .07, .02, '#46602e', 4)


def kamel(s, t=0, f='#c89455', last=True):
    m = M(f, 'fell', f2=_heller(f, 1.12), s=4)
    with s.gruppe(k=.12):
        s.ell((0, 1.12, 0), (.62, .34, .3), m); s.ell((-.02, 1.5, 0), (.26, .26, .2), m); s.bez((.5, 1.15, 0), (1.0, .95, 0), (1.0, 1.75, 0), .17, .1, m)
        for x, z, v in ((-.42, .17, -.04), (-.42, -.17, .08), (.42, .17, .08), (.42, -.17, -.06)): bein(s, (x, 1.0, z), (x + v, .55, z), (x + v * .6, .05, z), .15, .075, .05, m, _heller(f, .8), .08)
        s.bez((-.58, 1.2, 0), (-.8, 1.1, 0), (-.75, .75, .05), .04, .025, m, k=.04)
    with s.an((1.02, 1.8, 0)), s.gruppe(k=.06):
        s.ell((.05, .02, 0), (.18, .12, .11), m); s.ell((.25, -.04, 0), (.13, .085, .085), m); s.ell((.27, -.1, 0), (.11, .035, .07), _heller(f, .85), k=.02)
        for z in (1, -1): s.ell((-.08, .12, z * .08), (.03, .07, .03), m, k=.03)
    for z in (1, -1): auge(s, (1.15, 1.85, z * .095), .028, '#3a2418', (.3, 0, z)); s.bez((1.08, 1.88, z * .1), (1.15, 1.92, z * .115), (1.21, 1.87, z * .1), .012, .012, '#5a3a22')
    if last:
        with s.gruppe(k=.04): s.box((-.02, 1.36, 0), (.36, .1, .33), M(ROT, 'teppich', f2='#e6ad3c', f3='#2f4f9a', s=6), rund=.08); s.box((-.02, 1.15, .33), (.32, .2, .02), M(ROT, 'raute', f2='#e6ad3c', s=6))


def pferd(s, t=0, f='#3a2f3c', steig=0.):
    m = M(f, 'flecken', f2=_heller(f, 1.25), s=3, glanz=.3); h = M('#1c1622', 'fell', f2='#3a3242', s=6)
    with s.gruppe(k=.11):
        s.ell((0, 1.05, 0), (.6, .28, .24), m, rot=(0, 0, 8)); s.ell((-.45, 1.05, 0), (.28, .3, .24), m); s.bez((.45, 1.15, 0), (.8, 1.35, 0), (.82, 1.75, 0), .23, .12, m)
        bein(s, (-.48, .95, .14), (-.6, .55, .14), (-.5, .06, .14), .16, .08, .05, m, '#191418', .08); bein(s, (-.45, .95, -.14), (-.4, .5, -.14), (-.32, .06, -.14), .16, .08, .05, m, '#191418', .08)
        bein(s, (.45, .95, .13), (.85, .8, .13), (.68, .42, .13), .14, .075, .05, m, '#191418', .08); bein(s, (.42, .95, -.13), (.45, .5, -.13), (.42, .06, -.13), .14, .075, .05, m, '#191418', .08)
    with s.an((.86, 1.82, 0), (0, 0, -52)), s.gruppe(k=.07):
        s.ell((.02, 0, 0), (.17, .14, .1), m); s.ell((.24, -.01, 0), (.19, .085, .075), m); s.ell((.36, -.01, 0), (.08, .075, .07), _heller(f, .8), k=.03)
        for z in (1, -1): s.ell((-.12, .12, z * .06), (.08, .035, .025), m, rot=(0, 0, 30), k=.03)
    for z in (1, -1): auge(s, (.92, 1.82, z * .095), .028, '#e8c27a', (.2, 0, z))
    with s.gruppe(k=.05):
        for i in range(7): u = i / 6; p = A(.78 - .3 * u, 1.92 - .65 * u, 0); s.bez(p, p + (-.18, .03, .03), p + (-.2, -.24, .09), .055, .015, h, d=(HAAR, .02, 12, 0, .3))
    with s.gruppe(k=.04): s.bez((-.7, 1.18, 0), (-1.15, 1.25, 0), (-1.0, .5, .1), .08, .03, h, d=(HAAR, .03, 9, 0, .3)); s.bez((-.7, 1.18, 0), (-1.25, 1.1, 0), (-1.15, .55, -.05), .07, .03, h)
    with s.gruppe(k=.03): s.box((-.05, 1.3, 0), (.24, .06, .25), M(ROT, 'raute', f2=GOLD, s=8), rund=.05); s.ell((-.24, 1.4, 0), (.05, .1, .17), '#7a3a22'); s.ell((.14, 1.38, 0), (.04, .09, .08), '#7a3a22')
    with s.gruppe(): s.kap((.96, 1.62, .09), (.5, 1.3, .24), .014, .014, GOLD); s.ring((.98, 1.62, 0), .095, .015, GOLD, rot=(0, 0, 38))


def affe(s, t=0, f='#6b4a34', gesicht='#d9a878', handL=(.35, .6, .3), handR=(-.3, .3, .3), blick=0, schwanz=True, gross=1.):
    """Sitzender Affe, blickt nach +z."""
    m = M(f, 'fell', f2=_heller(f, 1.3), s=5); d = (HAAR, .02, 9, 0, .5)
    with s.an(skal=gross):
        with s.gruppe(k=.1):
            s.ell((0, .3, 0), (.21, .25, .19), m, d=d); s.ell((0, .5, .03), (.18, .17, .15), m, d=d)
            for x in (1, -1): bein(s, (x * .13, .16, .05), (x * .27, .3, .24), (x * .22, .04, .32), .11, .075, .045, m, gesicht, .06)
        for x, h in ((1, handL), (-1, handR)):
            q, e = gelenk((x * .17, .56, .03), h, .27, .27, (x, -.4, -.3))
            with s.gruppe(k=.05): s.kap((x * .17, .56, .03), q, .075, .055, m, d=d); s.kap(q, e, .055, .04, m, d=d)
            hand(s, e, A(*h) - q, gesicht, .6, x, .045)
        with s.an((0, .78, .07), (0, blick, 0)):
            with s.gruppe(k=.06): s.ell((0, .02, 0), (.17, .17, .16), m, d=d); s.ell((0, -.06, .1), (.1, .075, .09), gesicht); s.ell((.055, .04, .11), (.065, .065, .06), gesicht); s.ell((-.055, .04, .11), (.065, .065, .06), gesicht)
            for x in (1, -1):
                with s.gruppe(k=.02): s.ell((x * .18, .02, .0), (.03, .07, .055), gesicht)
                auge(s, (x * .055, .05, .16), .028, '#f4ead8', (x * .1, 0, 1)); s.ell((x * .015, -.03, .187), .01, '#3a2018')
            with s.gruppe(): s.bez((-.05, -.085, .175), (0, -.12, .2), (.05, -.085, .175), .008, .008, '#5a2a20')
        if schwanz:
            with s.gruppe(k=.02): s.bez((0, .15, -.15), (.5, -.05, -.2), (.55, .4, -.15), .035, .03, m); s.bez((.55, .4, -.15), (.6, .75, -.1), (.42, .7, -.1), .03, .022, m)


def riesenaffe(s, t=0, f='#6a4030', hoch=1.):
    """Oberkörper eines gewaltigen Affen mit erhobenem Felsen, blickt nach +x."""
    m = M(f, 'fell', f2=_heller(f, 1.35), s=3); d = (HAAR, .05, 5, 0, .4)
    with s.gruppe(k=.25):
        s.ell((-.2, .5, 0), (.75, .8, .6), m, d=d); s.ell((.1, 1.25, 0), (.55, .5, .55), m, d=d)
        s.bez((.2, 1.45, .4), (1.15, 1.75, .3), (.85, 2.6 * hoch, .1), .26, .17, m, d=d); s.bez((.1, 1.4, -.4), (.7, .8, -.4), (1.1, .5, -.2), .26, .16, m, d=d)
    with s.an((.42, 1.85, .3), (0, -38, -4), 1.05):
        with s.gruppe(k=.12): s.ell((-.08, .1, 0), (.34, .38, .3), m, d=d); s.ell((.14, -.02, 0), (.22, .24, .24), '#b98a6c'); s.ell((.28, -.12, 0), (.18, .16, .19), '#b98a6c'); s.ell((.2, .16, 0), (.16, .07, .22), '#a5775c', k=.06)
        with s.gruppe(): s.ell((.36, -.2, 0), (.12, .05, .14), '#4a1520')
        for z in (1, -1): auge(s, (.3, .09, z * .1), .045, '#f2b632', (1, 0, z * .3)); s.ell((.46, -.05, z * .04), .02, '#2a1512'); s.ell((-.06, .1, z * .3), (.06, .1, .05), '#b98a6c')
        with s.gruppe():
            for z in (-.08, .08): s.kap((.44, -.17, z), (.45, -.24, z), .022, .004, '#fbf6e6')
    hand(s, (.85, 2.6 * hoch, .1), (.0, 1, .1), '#8a5f4a', .3, 1, .17)
    hand(s, (1.12, .48, -.2), (.6, -.5, .2), '#8a5f4a', .5, 1, .15)


def wal(s, t=0, f='#4f7f9a'):
    m = M(f, 'flecken', f2='#6496ae', s=2, glanz=.4)
    with s.gruppe(k=.2): s.ell((.2, .25, 0), (1.25, .55, .6), m); s.bez((-.8, .25, 0), (-1.6, .1, 0), (-2.0, .75 + .15 * math.sin(t), 0), .38, .08, m)
    with s.gruppe(k=.05): s.ell((.45, .02, 0), (1.05, .42, .56), M('#e6e2d2', 'streifen', f2='#c2c4c0', s=9))
    for z in (1, -1):
        with s.gruppe(k=.05): s.bez((-1.95, .75, 0), (-2.15, 1.05, z * .25), (-2.35, 1.0, z * .6), .1, .03, m, flach=1)
        auge(s, (1.05, .3, z * .5), .06, '#f4ead8', (.4, .1, z)); 
        with s.gruppe(k=.05): s.bez((.3, .0, z * .5), (.1, -.2, z * .9), (-.25, -.15, z * 1.05), .14, .04, m)
    with s.gruppe(): s.bez((1.42, .15, .1), (1.15, .06, .62), (.7, .16, .6), .022, .022, '#22303c')


def rochen(s, t=0, f='#6a7a58'):
    m = M(f, 'flecken', f2='#8f9a6a', s=6)
    with s.gruppe(k=.1): s.ell((0, 0, 0), (.45, .12, .32), m); s.bez((0, 0, .2), (.05, .05 + .1 * math.sin(t), .6), (-.15, .15 * math.sin(t), .95), .12, .02, m); s.bez((0, 0, -.2), (.05, .05 + .1 * math.sin(t), -.6), (-.15, .15 * math.sin(t), -.95), .12, .02, m)
    with s.gruppe(): s.bez((-.4, 0, 0), (-1.0, .05, .1), (-1.5, -.1, -.1), .04, .008, _heller(f, .7))
    for z in (1, -1): auge(s, (.28, .1, z * .12), .035, '#f2d23c', (.3, .8, z * .4))


def fisch(s, p, l=.3, f='#e0913c', f2='#f4d58a', rot=0):
    with s.an(p, (0, rot, 0), l / .3):
        with s.gruppe(k=.03): s.ell((0, 0, 0), (.16, .085, .04), M(f, 'laengs' if 0 else 'streifen', f2=f2, s=14)); s.platte((-.13, 0, 0), [(0, 0), (-.12, .09), (-.08, 0), (-.12, -.09)], .008, f); s.platte((0, .06, 0), [(-.07, 0), (.05, .02), (-.05, .08)], .006, f)
        auge(s, (.09, .02, .035), .018, '#fbf6e6')


def katze(s, t=0, f='#d08a3c'):
    m = M(f, 'streifen', f2=_heller(f, .78), s=9)
    with s.gruppe(k=.08):
        s.ell((0, .42, 0), (.34, .15, .13), M(f, 'fell', f2=_heller(f, .8), s=5)); s.ell((.3, .5, 0), (.14, .15, .12), f)
        for x, z, v in ((-.26, .08, -.05), (-.24, -.08, .05), (.26, .07, .12), (.24, -.07, .02)): bein(s, (x, .36, z), (x + v * .5, .2, z), (x + v, .03, z), .075, .045, .03, f, _heller(f, 1.3), .04)
        s.bez((-.32, .47, 0), (-.7, .4, 0), (-.62, .85 + .05 * math.sin(t), .05), .04, .028, m, k=.03)
    with s.an((.45, .66, .04), (0, -40, 0)):
        with s.gruppe(k=.035):
            s.ell((0, 0, 0), (.13, .12, .13), f); s.ell((.1, -.04, 0), (.06, .045, .06), '#f4e4c4')
            for z in (1, -1): s.kap((-.02, .08, z * .075), (-.03, .18, z * .1), .045, .01, f, k=.02)
        for z in (1, -1): auge(s, (.1, .03, z * .058), .026, '#9fd04a', (.9, .1, z * .4), True)
        s.ell((.16, -.025, 0), .015, '#a5404a')


def elster(s, f='#23222e'):
    """Sitzende Elster, blickt nach −x."""
    with s.gruppe(k=.07): s.ell((0, .3, 0), (.15, .24, .13), '#f3ecdc', rot=(0, 0, -24)); s.ell((-.06, .5, 0), (.12, .15, .11), f); s.ell((-.1, .64, 0), (.1, .095, .09), f, k=.04)
    with s.gruppe(k=.04): s.ell((.06, .34, .1), (.1, .22, .05), M(f, 'schuppen', f2='#3d4a6a', s=12), rot=(0, 0, -30)); s.bez((.1, .2, 0), (.25, .0, 0), (.42, -.28, .02), .06, .025, M(f, glanz=.4))
    with s.gruppe(): s.kap((-.18, .64, 0), (-.32, .6, 0), .032, .006, '#17131a')
    auge(s, (-.13, .665, .078), .02, '#f6efdc', (-.3, 0, 1))
    with s.gruppe():
        for x in (-.03, .04): s.kap((x, .1, .05), (x - .01, -.06, .06), .012, .012, '#1a1518')


def pelikan(s, t=0, f='#f1e2cc', auf=0.):
    """Schwimmender Pelikan, blickt nach −x, Wasserlinie y=0."""
    m = M(f, 'fell', f2='#e2c6a4', s=4)
    with s.gruppe(k=.1): s.ell((.1, .2, 0), (.6, .3, .3), m, rot=(0, 0, 8)); s.bez((-.35, .25, 0), (-.7, .35, 0), (-.42, .95, 0), .15, .075, f); s.ell((-.45, 1.02, 0), (.13, .11, .1), f, k=.05)
    with s.gruppe(k=.03): s.bez((-.52, 1.0, 0), (-.85, .85, 0), (-1.15, .35, 0), .065, .025, '#e0a050'); s.bez((-.52, .92, 0), (-.7, .55, 0), (-1.1, .36, 0), .1, .02, '#d9803c')
    for z in (1, -1):
        auge(s, (-.5, 1.06, z * .085), .022, '#2a1a18', (-.3, 0, z))
        for i in range(8):
            u = i / 7; p = A(-.1 + .1 * u, .42 - .05 * u, z * .26)
            with s.gruppe(): s.blatt(p, p + A(.35, .16 - .1 * u, z * .08), p + A(.75 - .12 * u, .22 - .3 * u, z * .05), .075, M(_heller(f, 1.0 - .05 * (i % 3)), tusche=.5))
    for i in range(3): s.blatt((-.38, 1.1, 0), (-.25, 1.2 + .03 * i, 0), (-.15 + .02 * i, 1.12 + .06 * i, 0), .025, f)


def schildkroete(s, t=0):
    """Schildkröte mit Turban und Fliegerbrille, blickt nach −x."""
    g = M('#7fae5a', 'flecken', f2='#96c06a', s=6)
    with s.gruppe(k=.05): s.ell((.05, .42, 0), (.5, .34, .4), M('#6d4a2c', 'raute', f2='#c99a52', s=4, glanz=.35)); 
    with s.gruppe(k=.04): s.ell((.05, .25, 0), (.52, .12, .41), '#d9c07c')
    with s.gruppe(k=.08):
        s.bez((-.38, .3, 0), (-.6, .32, 0), (-.68, .62, 0), .14, .11, g); s.ell((-.74, .72, 0), (.18, .17, .16), g)
        for z in (1, -1): s.kap((-.25, .2, z * .3), (-.38, .06, z * .38), .11, .09, g); s.kap((.35, .2, z * .3), (.45, .06, z * .36), .11, .09, g)
        s.bez((.5, .25, 0), (.65, .22, 0), (.72, .32, 0), .06, .015, g)
    with s.gruppe(): s.bez((-.9, .66, .1), (-.8, .57, .17), (-.68, .63, .16), .012, .012, '#2f4a24')
    for z in (1, -1):
        with s.gruppe(): s.ring((-.83, .77, z * .115), .065, .02, GOLD, rot=(90, z * 30, 0))
        auge(s, (-.82, .77, z * .1), .05, '#f7f0dc', (-.5, 0, z * .85))
    with s.gruppe(k=.02): s.ell((-.7, .89, 0), (.21, .1, .19), ROT, rot=(0, 0, 10), d=(WICKEL, .025, 18, 0, .35)); s.ell((-.68, .97, 0), (.15, .08, .14), ROT, d=(WICKEL, .02, 18, 0, .35)); s.ell((-.67, 1.05, 0), .04, GOLD)


# ---------------------------------------------------------------- Die vier Ungeheuer und der Pirat, Blick nach −x (gedreht im Bild)
def spinne(s, t=0, hieb=0., fall=0., f='#3a2f4a'):
    """Riesenspinne, blickt nach +z; fall 0…1 kippt und krümmt die Beine."""
    m = M(f, 'fell', f2='#5a4870', s=4); d = (HAAR, .03, 9, 0, .6); y = .62 - .12 * fall + .02 * math.sin(t)
    with s.an((0, y, 0), (-14 - 26 * hieb, 0, 180 * fall)):
        with s.gruppe(k=.08): s.ell((0, .22, -.62), (.52, .46, .58), m, d=d); s.ell((0, .02, .1), (.32, .24, .32), m, d=d)
        with s.gruppe(): s.platte((0, .5, -.42), [(-.12, .2), (.12, .2), (.02, .02), (.13, -.18), (-.13, -.18), (-.02, .02)], .03, M('#d8323c', schraff=.3), rot=(-52, 0, 0), rund=.02)
        for x, yy, r in ((.09, .12, .075), (-.09, .12, .075), (.2, .15, .05), (-.2, .15, .05), (.06, .23, .04), (-.06, .23, .04), (.15, .25, .032), (-.15, .25, .032)): s.ell((x, yy, .36 - (abs(x) + yy) * .28), r, M('#e2303a', glanz=.9, leucht=.6), art=KEIN_SCHATTEN)
        for x in (1, -1):
            with s.gruppe(k=.02): s.ell((x * .09, -.08, .38), (.08, .11, .09), M('#6a5580', 'fell', f2=f, s=5)); s.bez((x * .09, -.15, .43), (x * .1, -.3, .5), (x * .03, -.38 - .05 * hieb, .44), .045, .006, M('#f2e6cc', glanz=.5))
        for x in (1, -1):
            for i in range(4):
                w = (.95, .35, -.3, -.85)[i]; v = math.sin(t * 1 + i * 1.6 + x) * .04; hz = hieb * (1 if i == 0 else .15)
                a = A(x * .22, .02, .15 - i * .07); kn = A(x * (.78 + .08 * (1 - abs(w))) * (1 - .35 * fall), .62 + v + .45 * hz + .1 * fall, w * .75 + .5 * hz); e = A(x * (1.22 - .12 * abs(w)) * (1 - .75 * fall), -y + .05 + 1.0 * hz + (1.35 * fall if fall else 0) + max(v, 0), w * 1.2 + .55 * hz)
                with s.gruppe(k=.03): s.kap(a, kn, .075, .055, m, d=(HAAR, .015, 14, 0, .5)); s.kap(kn, (kn + e) / 2 + A(x * .05, .06, 0), .055, .038, M('#6a5580', 'fell', f2=f, s=6)); s.kap((kn + e) / 2 + A(x * .05, .06, 0), e, .038, .012, m)


def riese(s, t=0, hieb=0., fall=0., f='#c08457'):
    """Einäugiger Riese mit Keule, etwa 2.6 hoch, blickt nach +z."""
    at = .025 * math.sin(t); fell = M('#8a5f38', 'fell', f2='#a87a4a', s=4); h = M(f, 'flecken', f2=_heller(f, 1.08), s=3)
    with s.an((-.25 * fall, .46 * fall, 0), (0, 0, 82 * fall)):
        with s.gruppe(k=.14):
            s.ell((0, 1.05 + at * .4, .05), (.52, .5 + at, .44), h); s.ell((0, 1.6 + at, 0), (.62, .42, .36), h); s.ell((.24, 1.68 + at, .24), (.24, .17, .14), h, k=.06); s.ell((-.24, 1.68 + at, .24), (.24, .17, .14), h, k=.06)
            for x in (1, -1): s.kap((x * .28, .75, 0), (x * .33, .42, .06), .23, .17, h); s.kap((x * .33, .42, .06), (x * .34, .12, 0), .17, .13, h, k=.05)
        for x in (1, -1):
            with s.gruppe(k=.04):
                s.ell((x * .36, .08, .12), (.14, .09, .24), h)
                for i in range(4): s.ell((x * .36 + (i - 1.5) * .065, .06, .33 - .012 * i * x), .045, h, k=.02)
        with s.gruppe(k=.06): s.dreh((0, .5, .02), [(.5, 0), (.53, .1), (.52, .3), (.47, .42)], fell, d=(HAAR, .05, 6, 0, .5)); 
        with s.gruppe(): s.ell((0, .98, .05), (.53, .06, .46), '#5a3825'); s.ell((0, .97, .5), .075, M('#f0e6cc'), k=.02)
        w = 1.0 - 1.9 * hieb                                               # Keulenarm (im Bild links)
        sh = A(-.6, 1.78 + at, 0); el = sh + A(-.5 * math.cos(w * .5 + .1), .42 * math.sin(w), .25 + .2 * hieb); ha = el + A(-.12 - .25 * hieb, .42 * math.sin(w * 1.1 + .25), .35 * hieb + .1)
        r = A(-.35 - .5 * hieb, 1.0 * math.sin(w + .35), .25 + .55 * hieb); r /= np.linalg.norm(r)
        g = min(1, 1.3 * fall); el = el + g * (sh + A(-.02, .42, .36) - el); ha = ha + g * (sh + A(.12, .7, .72) - ha); r = r + g * (A(.05, .9, .45) - r); r /= np.linalg.norm(r)      # im Fallen über den Kopf gestreckt
        with s.gruppe(k=.1): s.kap(sh, el, .21, .15, h); s.kap(el, ha, .16, .1, h)
        with s.gruppe(k=.04): s.kap(ha - r * .22, ha + r * .3, .05, .08, '#7a4d2c'); s.kap(ha + r * .3, ha + r * 1.0, .09, .2, M('#7a4d2c', 'maserung', s=7), d=(KNITTER, .03, 6, 0))
        with s.gruppe():
            for i in range(7): u = .6 + .07 * i; q = drehung((0, i * 100, 0)) @ A(1, 0, 0); q = q - r * q.dot(r); q /= np.linalg.norm(q); s.kap(ha + r * u + q * .14, ha + r * u + q * .3, .04, .004, '#efe4c8')
        from modell import aus_y
        hand(s, ha - A(.0, .06, 0), A(.2, .8, .4), f, .95, -1, .13)
        sh = A(.6, 1.78 + at, 0); el = sh + A(.32, -.45, -.05); ha = el + A(.02 - .1 * hieb, -.4 + .15 * hieb, .25)
        with s.gruppe(k=.1): s.kap(sh, el, .21, .15, h); s.kap(el, ha, .16, .1, h)
        hand(s, ha, A(0, -1, .3), f, .7, 1, .13)
        with s.an((0, 2.18 + at, .12), (4 + 14 * hieb, 0, 5 * math.sin(t * .5)), .31):
            with s.gruppe(k=.3):
                s.ell((0, .12, -.1), (.95, .95, .95), h); s.ell((0, -.5, .25), (.82, .55, .7), h); s.ell((0, .42, .66), (.68, .2, .3), h, k=.15); s.ell((0, -.18, 1.0), (.26, .2, .24), h, k=.1); s.ell((0, -.62, .86), (.46, .2, .2), '#4a1622', op='weg', k=.04); s.kap((0, -.8, -.2), (0, -1.3, -.3), .8, .9, h)
            for i, x in enumerate((-.3, -.12, .1, .3)): s.kap((x, -.8 if i % 2 else -.45, .92), (x, -.58 if i % 2 else -.62, .96), .085, .05, '#f4ead0')
            for x in (1, -1):
                with s.gruppe(k=.08): s.ell((x * .98, .0, -.05), (.17, .34, .2), h); s.kap((x * 1.0, .2, -.05), (x * 1.25, .5, -.1), .1, .02, h)
            if fall < .5:
                with s.gruppe(KEIN_SCHATTEN): s.ell((0, .2, .82), (.36, .33 - .06 * hieb, .22), M('#fbf3e0', schraff=0))
                with s.gruppe(KEIN_SCHATTEN | OHNE_TUSCHE): s.ell((-.02, .18, 1.0), (.16, .16, .08), M('#c8862a', schraff=0)); 
                with s.gruppe(KEIN_SCHATTEN | OHNE_TUSCHE): s.ell((-.02, .18, 1.07), (.08, .085, .04), M('#170f12', schraff=0))
                with s.gruppe(KEIN_SCHATTEN | OHNE_TUSCHE): s.ell((-.09, .27, 1.08), .035, M('#fff', leucht=1))
            else:
                with s.gruppe(OHNE_TUSCHE): s.kap((-.2, .4, 1.0), (.2, .0, 1.0), .05, .05, '#2a1512'); s.kap((.2, .4, 1.0), (-.2, .0, 1.0), .05, .05, '#2a1512')
            with s.gruppe(): s.bez((-.52, .5 + .1 * hieb, .8), (0, .66 - .18 * hieb, 1.15), (.52, .5 + .1 * hieb, .8), .11, .11, '#3a2218', d=(HAAR, .04, 9, 0, .5))
            with s.gruppe():
                for i in range(9): x = (i - 4) * .17; s.bez((x, .95 - x * x * .4, -.1), (x * 1.2, 1.3 - x * x * .4, -.15), (x * 1.5, 1.6 - x * x * .5, -.3), .11, .01, '#3a2218')
            s.ring((1.02, -.42, 0), .16, .04, M(GOLD, glanz=.7), rot=(90, 30, 0))


def geist(s, t=0, hieb=0., fort=0., f='#3f86b4', lampe=True):
    """Geist der Lampe, blickt nach +z; fort 0…1 zieht ihn in die Lampe zurück."""
    g = 1 - .93 * fort; m = M(f, 'flecken', f2=_heller(f, 1.2), s=2.5, glanz=.25); fl = .05 * math.sin(t)
    if lampe:
        gm = M(GOLD, 'brokat', f2='#a86f1c', s=12, glanz=.7)
        with s.gruppe(k=.03): s.dreh((-.1, 0, 0), [(.16, 0), (.2, .03), (.08, .09), (.07, .13), (.3, .24), (.33, .31), (.2, .4), (.1, .42)], gm); s.bez((.12, .28, 0), (.5, .26, 0), (.6, .47, 0), .1, .04, gm)
        with s.gruppe(): s.bez((-.38, .36, 0), (-.75, .5, 0), (-.4, .2, 0), .03, .03, gm); s.dreh((-.1, .42, 0), [(.12, 0), (.08, .05), (.03, .07), (.045, .11), (0.01, .15)], gm)
    b = A(.6, .5, 0)
    rauch = M(_heller(f, 1.05), 'flecken', f2=_heller(f, 1.4), s=2)
    with s.gruppe(k=.12): s.bez(b, b + A(.35, .3 * g, 0), b + A(-.15 + fl, .55 * g, 0), .05, .15 * g + .02, rauch); s.bez(b + A(-.15 + fl, .55 * g, 0), b + A(-.75 + fl, .75 * g, 0), b + A(-.45, 1.05 * g, 0), .15 * g + .02, .26 * g + .01, rauch, d=(KNITTER, .03 * g, 5, t))
    with s.an(b + A(-.45, (1.05 + fl) * g, 0), (6 * hieb, 0, 3 * math.sin(t * .5)), g):
        with s.gruppe(k=.14):
            s.ell((0, .12, 0), (.3, .25, .22), m); s.ell((0, .55, 0), (.44, .36, .28), m); s.ell((.17, .62, .19), (.19, .14, .11), m, k=.05); s.ell((-.17, .62, .19), (.19, .14, .11), m, k=.05); s.kap((0, .8, 0), (0, 1.0, .02), .13, .12, m)
        with s.gruppe(k=.03): s.ell((0, .1, .0), (.34, .1, .27), ROT, d=(WICKEL, .02, 24, 0, .4)); s.bez((.15, .08, .24), (.24, -.05, .32), (.2, -.32, .25), .05, .02, ROT, flach=1.6)
        for x in (1, -1):
            sh = A(x * .46, .74, 0); el = sh + A(x * (.3 - .1 * hieb), -.12 + .42 * hieb, .08 + .1 * hieb); ha = el + A(x * (.08 + .06 * hieb), .36 - .1 * hieb, .15 + .45 * hieb)
            with s.gruppe(k=.08): s.ell(sh, (.18, .17, .16), m); s.kap(sh, el, .14, .105, m); s.kap(el, ha, .11, .065, m)
            with s.gruppe(): s.zyl(el + (ha - el) * .6, .1, .09, .12, M(GOLD, 'zacken', f2='#a86f1c', s=8, par=9, glanz=.6), rot=(12 + 40 * hieb, 0, x * -14))
            hand(s, ha, A(0, 1 - .9 * hieb, .3 + .8 * hieb), f, .25 + .25 * hieb, -x, .1)
        with s.an((0, 1.17, .08), (0, 0, 0), .23): kopf(s, haut=f, bart='lang', bartfarbe='#1c1a2a', hut='turban', hutfarbe='#8a2f7a', hut2=GOLD, augen='offen', iris='#d8a020', brauen=1.2, nase=1.3, mund=.0, ohrring=True)


def seeschlange(s, t=0, hieb=0., sinkt=0., f='#2f8f74', f2='#e9b53a'):
    """Seeschlange, blickt nach −x, Wasserlinie y=0."""
    m = M(f, 'schuppen', f2=_heller(f, 1.35), s=6, glanz=.4); d = -2.5 * sinkt; w = .08 * math.sin(t); v = -.75 * hieb
    P0, P1, P2 = A(.35, -.4 + d, 0), A(.8 + w, 1.2 + d, 0), A(-.1 + w + v * .4, 1.65 + d - .35 * hieb, .05)
    P3, P4 = A(-.55 + w + v * .7, 1.9 + d - .5 * hieb, .08), A(-.72 + v, 1.62 + d - .55 * hieb, .1)
    kurve = lambda a, b, c, u: a * (1 - u) ** 2 + b * 2 * u * (1 - u) + c * u * u
    with s.gruppe(k=.08):
        s.bez(P0, P1, P2, .34, .25, m); s.bez(P2, P3, P4, .25, .2, m)
        s.bez((.9, -.3 + d, -.1), (1.3, 1.05 + d + w, -.1), (1.75, -.35 + d, -.1), .27, .22, m); s.bez((2.0, -.3 + d, -.15), (2.3, .65 + d - w, -.15), (2.6, -.3 + d, -.15), .18, .12, m)
    with s.gruppe(k=.02): s.bez(P0 + A(-.13, 0, .1), P1 + A(-.32, -.05, .1), P2 + A(-.03, -.18, .06), .24, .13, M('#e8dc9c', 'ringe', f2='#c9b56a', s=9))
    for i in range(12):                                                    # Rückenkamm
        u = i / 11; p = kurve(P0, P1, P2, u) if u < .75 else kurve(P2, P3, P4, (u - .75) * 3); g = kurve(P0, P1, P2, min(1, u + .02)) - kurve(P0, P1, P2, min(.98, u)) if u < .75 else A(-.5, .3, 0)
        g /= np.linalg.norm(g) + 1e-6; n = A(g[1], -g[0], 0); p = p + n * .24
        with s.gruppe(): s.blatt(p, p + n * .2 - g * .02, p + n * .3 - g * .22, .085, f2, .015)
    for x0, y0, h in ((1.15, .34, .2), (1.3, .4, .22), (1.47, .34, .2), (2.24, .18, .14), (2.36, .16, .14)):
        with s.gruppe(): s.blatt((x0, y0 + d + w, -.1), (x0 + .05, y0 + h + d + w, -.1), (x0 + .15, y0 + h * 1.3 + d + w, -.1), .07, f2, .015)
    auf = .35 + .65 * hieb
    with s.an(P4 + A(-.02, .06, 0), (0, 14, 8 - 6 * hieb), .33):
        with s.gruppe(k=.25):
            s.ell((0, .15, 0), (.8, .62, .62), m); s.ell((-.95, .1 + .1 * auf, 0), (.75, .32, .46), m, rot=(0, 0, -10 * auf)); s.ell((-1.5, .28 + .16 * auf, 0), (.25, .2, .36), m, k=.12)
            s.ell((-.75, -.42 - .3 * auf, 0), (.8, .17, .4), m, rot=(0, 0, 26 * auf), k=.12)
        with s.gruppe(): s.ell((-.7, -.16 - .12 * auf, 0), (.68, .08 + .16 * auf, .34), '#8e2436')
        with s.gruppe(): s.bez((-.4, -.2 - .1 * auf, 0), (-1.1, -.25 - .1 * auf, 0), (-1.5, -.05 - .3 * auf, .05), .12, .03, '#d9475a')
        with s.gruppe():
            for i in range(6):
                for z in (1, -1): x = -.55 - i * .19; s.kap((x, .0 + .13 * auf + .02 * i * auf, z * .33), (x - .03, -.24 + .1 * auf, z * .33), .06, .005, '#fbf6e6'); s.kap((x, -.36 - .36 * auf - .04 * auf * i, z * .3), (x - .02, -.18 - .3 * auf - .04 * auf * i, z * .3), .05, .005, '#fbf6e6')
        for z in (1, -1):
            with s.gruppe(k=.08): s.ell((-.32, .56, z * .36), (.3, .16, .17), m)
            auge(s, (-.35, .42, z * .52), .16, '#f7d52e', (-.45, .1, z * .85), True, zu=sinkt > .3); s.ell((-1.6, .4 + .16 * auf, z * .18), .05, '#143a30')
            with s.gruppe(): s.bez((.2, .6, z * .35), (.9, 1.0, z * .5), (1.3, 1.6, z * .45), .16, .02, M('#f0dfb0', 'ringe', f2='#cfae6c', s=6))
            for i in range(4): s.blatt((.35, .0 - .1 * i, z * .5), (.9, .1 - .22 * i, z * .85), (1.25, .15 - .38 * i, z * .95), .17, f2, .02)


def pirat(s, t=0, hieb=0., fall=0.):
    """Piratenhauptmann mit Säbel in der Hand, die im Bild links liegt."""
    at = .012 * math.sin(t)
    with s.an((-.35 * fall, .1 * fall, 0), (0, 0, 84 * fall)):
        hz = 1.62 - .42 * hieb; h = (-.5 - .22 * hieb, hz + at, .3 + .25 * hieb)
        p = mensch(s, (0, 0, 0), 18 + 14 * hieb, 1., haut='#b47c50', hemd=M('#b8323a', 'streifen', f2='#e8dcc0', s=6), hose='#2f2c44', weste='#3a2b3a', schaerpe=GOLD, schuh='#5a3424', huefte=(0, .9 + at, 0), lehnen=(6 * hieb, 12 * hieb, 0),
                   handR=h, ellR=(-1, -.2, -.3), richtR=(-.2, 1, .3), greifR=1, handL=(.4, .95 + at, .12), ellL=(.7, 0, -.8), greifL=.9, fussL=(.24, 0, -.05), fussR=(-.22 - .15 * hieb, 0, .15 + .25 * hieb), fussdreh=(35, -25),
                   hut='tuch', hutfarbe='#2b2636', bart='voll', brauen=1.2, augen='schmal' if fall < .5 else 'zu', ohrring=True, nase=1.2, kopfgross=1.1, kopfdreh=(4, -20, 0))
        with s.an(p['h-1'] - s.welt((0, 0, 0)) if False else (0, 0, 0)): pass
    w = p['h-1']; T, S_ = s.T, s.S; s.T, s.S = [np.eye(4)], [1.]           # Säbel in Weltkoordinaten an der Hand
    r = drehung((0, 0, 84 * fall)) @ A(-.25 - .85 * hieb, 1 - .85 * hieb, .15 + .1 * hieb)
    sk = np.linalg.norm(T[-1][:3, 0]); R = T[-1][:3, :3] / sk
    saebel(s, w + R @ (r / np.linalg.norm(r)) * .05 * sk, R @ r, .95 * sk); s.T, s.S = T, S_
