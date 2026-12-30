"""Baukasten: Menschen, Schiffe, Gebäude, Pflanzen und Waren aus den Grundformen von modell.py."""
import math, random
import numpy as np
from modell import M, FALTEN, KNITTER, WICKEL, HAAR, RINGE, WELLE, FELSEN, BLATTWERK, KEIN_SCHATTEN, OHNE_TUSCHE, drehung

HAUT, HAUT_DUNKEL, HAUT_HELL = '#c98d5e', '#8a5638', '#e2b184'
HOLZ, HOLZ_DUNKEL, GOLD = '#8c5a36', '#5c3825', '#e8b23a'
ROT, BLAU, GRUEN, GELB, WEISS, VIOLETT, TUERKIS = '#b8323a', '#2f4f9a', '#2f7d54', '#e6ad3c', '#efe6d2', '#6d3f7e', '#2c8c8f'
STEIN, SAND = '#b39a7c', '#e5bd72'


def fels_mat(f=STEIN, hell=None, s=1.6): return M(f, 'fels', f2=hell or _heller(f, 1.18), s=s)
def _heller(f, k):
    if len(f) == 4: f = '#' + ''.join(c * 2 for c in f[1:])
    f = f.lstrip('#'); return '#' + ''.join('%02x' % min(255, int(int(f[i:i + 2], 16) * k)) for i in (0, 2, 4))
def brokat(f, f2, s=9): return M(f, 'brokat', f2=f2, s=s)
def holz(f=HOLZ, s=8, par=0): return M(f, 'planken', s=s, par=par)
def gelenk(a, ziel, l1, l2, pol):
    """Zwei-Knochen-Gelenk: liefert Knie/Ellbogen und das erreichbare Ende."""
    a, z, pol = (np.array(x, float) for x in (a, ziel, pol)); d = z - a; l = np.linalg.norm(d); L = min(max(l, abs(l1 - l2) + .01), (l1 + l2) * .995); d = d / (l + 1e-9)
    c = (l1 * l1 + L * L - l2 * l2) / (2 * L); h = math.sqrt(max(l1 * l1 - c * c, 0)); p = pol - d * pol.dot(d); p /= np.linalg.norm(p) + 1e-9
    return a + d * c + p * h, a + d * L


# ---------------------------------------------------------------- Menschen
def kopf(s, haut=HAUT, bart='spitz', bartfarbe='#1d1512', hut='turban', hutfarbe=ROT, hut2=None, augen='schmal', brauen=0., nase=1., breit=1., mund=0., haar=None, ohrring=False, wange=0., iris='#2a1a12', blick=(0, 0), hutmat=None):
    """Kopf in Kopfradien um den Ursprung, blickt nach +z. brauen>0 böse, <0 besorgt; mund>0 lacht, <0 offen."""
    b = breit
    with s.gruppe(k=.28):
        s.ell((0, .1, -.05), (.9 * b, 1.02, .98), haut); s.ell((0, -.55, .24), (.6 * b, .56, .6), haut)
        s.ell((.45 * b, -.2, .52), (.32, .28, .3), haut, k=.2); s.ell((-.45 * b, -.2, .52), (.32, .28, .3), haut, k=.2)
        s.ell((0, .32, .72), (.62 * b, .16, .24), haut, k=.16)
        s.bez((0, .2, .86), (0, .02, 1.12 + .3 * nase), (0, -.2, 1.02 + .12 * nase), .1, .15 * (.7 + .3 * nase), haut, k=.1)
        s.ell((.12, -.2, .98), .09, haut, k=.06); s.ell((-.12, -.2, .98), .09, haut, k=.06)
        s.kap((0, -.7, -.12), (0, -1.5, -.2), .46, .52, haut, k=.2)
        if mund < 0: s.ell((0, -.5, .84), (.2, -.2 * mund, .2), '#4a1420', op='weg', k=.03)
    dk = _heller(haut, .72)
    for x in (-1, 1):
        with s.gruppe(k=.08): s.ell((x * .93 * b, -.02, -.05), (.12, .27, .19), haut); s.ell((x * .98 * b, .0, .02), (.07, .15, .1), _heller(haut, .8), k=.02)
        o = {'offen': .21, 'schmal': .15, 'zu': 0}[augen]
        if o:                                                              # Augapfel, Iris, Lichtpunkt, Lid
            with s.gruppe(OHNE_TUSCHE | KEIN_SCHATTEN): s.ell((x * .35 * b, .06, .84), (.23, o, .16), M('#fbf4e6', schraff=0, leucht=.4))
            with s.gruppe(OHNE_TUSCHE | KEIN_SCHATTEN): s.ell((x * .35 * b + .08 * blick[0], .06 + .05 * blick[1], .955), (.1, min(.115, o * .95), .06), M(iris, schraff=0))
            with s.gruppe(OHNE_TUSCHE | KEIN_SCHATTEN): s.ell((x * .35 * b + .08 * blick[0] - .035, .1 + .05 * blick[1], 1.0), .028, M('#ffffff', leucht=1))
            with s.gruppe(OHNE_TUSCHE | KEIN_SCHATTEN): s.bez((x * .1 * b, .06 + o * .35, .95), (x * .35 * b, .1 + o * 1.5, 1.06), (x * .6 * b, .06 + o * .3, .8), .045, .04, M('#2a1816', schraff=0)); s.bez((x * .14 * b, .04 - o * .5, .93), (x * .35 * b, .02 - o * 1.2, 1.0), (x * .56 * b, .05 - o * .4, .8), .02, .016, M(dk, schraff=0))
        else:
            with s.gruppe(OHNE_TUSCHE | KEIN_SCHATTEN): s.bez((x * .14 * b, .1, .95), (x * .35 * b, -.06, 1.02), (x * .56 * b, .1, .82), .035, .03, M('#2a1816', schraff=0))
        with s.gruppe(OHNE_TUSCHE | KEIN_SCHATTEN): s.bez((x * .1 * b, .37 - brauen * .12, 1.0), (x * .36 * b, .54 + brauen * .02, 1.03), (x * .7 * b, .36 + brauen * .1, .74), .075, .03, M(haar or bartfarbe, schraff=0))
        if ohrring and x > 0: s.ring((x * .97 * b, -.4, .02), .11, .03, M(GOLD, glanz=.8), rot=(90, 90, 0))
    if mund > 0 and bart != 'voll': 
        with s.gruppe(): s.bez((-.26, -.42, .84), (0, -.42 - .35 * mund, 1.0), (.26, -.42, .84), .03, .03, '#5a1f22')
    elif mund == 0 and not bart:
        with s.gruppe(): s.bez((-.2, -.47, .83), (0, -.45, .9), (.2, -.47, .83), .035, .03, '#7a3530')
    f = M(bartfarbe, 'fell', f2=_heller(bartfarbe, 1.7), s=5, schraff=0); h = (HAAR, .05, 6, 0, .3)
    if bart in ('spitz', 'schnurr', 'voll', 'lang'):
        with s.gruppe(k=.05):
            for x in (-1, 1): s.bez((x * .02, -.34, 1.03), (x * .3, -.4, 1.02), (x * .56, -.24 - .1 * (bart == 'lang'), .8), .085, .015, f)
    if bart in ('spitz', 'lang'):
        with s.gruppe(k=.1): s.bez((0, -.72, .78), (0, -1.0, .95), (0, -1.35 - .6 * (bart == 'lang'), .8), .2, .03, f, d=h); 
    if bart == 'voll':
        with s.gruppe(k=.22):
            s.ell((0, -.85, .42), (.7 * b, .55, .5), f, d=(HAAR, .08, 5, 0, .3)); s.ell((0, -1.25, .5), (.45 * b, .5, .36), f, d=(HAAR, .08, 5, 0, .3))
            for x in (-1, 1): s.bez((x * .85 * b, .1, .1), (x * .9 * b, -.4, .3), (x * .5 * b, -.8, .5), .1, .22, f, d=h)
    hm = hutmat or M(hutfarbe, schraff=.7)
    if hut == 'turban':
        with s.gruppe(k=.12):
            s.ell((0, .84, -.1), (1.2 * b, .48, 1.14), hm, rot=(-12, 0, 0), d=(WICKEL, .1, 3.4, 0, .35)); s.ell((0, 1.18, -.16), (.9 * b, .44, .88), hm, rot=(-12, 0, 0), d=(WICKEL, .09, 3.6, 1, .4))
            s.ell((0, 1.56, -.2), .2, hut2 or hm)
        with s.gruppe(): s.stein((0, 1.0, 1.02), .13, .17, .17, M('#7fd3d8', glanz=.9), 4); s.ring((0, 1.0, 1.0), .15, .035, M(GOLD, glanz=.7), rot=(90, 0, 0))
    elif hut == 'tuch':
        with s.gruppe(k=.1):
            s.ell((0, .42, -.12), (1.0 * b, .74, 1.02), hm, rot=(-12, 0, 0), d=(FALTEN, .03, 9, 0, 1)); s.ell((0, -.6, 0), (1.4, 1.6, .95), hm, op='weg', rot=(-12, 0, 0), k=.02)
            s.ell((.75, .15, -.85), .2, hm); s.bez((.75, .15, -.9), (1.2, .0, -1.1), (1.25, -.55, -1.2), .13, .04, hm, flach=2)
    elif hut == 'fes':
        with s.gruppe(): s.zyl((0, .5, -.1), .82, .62, .85, hm, rot=(-8, 0, 0), rund=.06); s.bez((0, 1.38, -.2), (.5, 1.5, -.2), (.75, .8, -.1), .03, .06, GOLD)
    elif hut == 'spitz':
        with s.gruppe(): s.dreh((0, .42, -.08), [(1.06, 0), (.98, .12), (.72, .75), (.36, 1.6), (.05, 2.45)], hm, rot=(-14, 0, -8)); 
        with s.gruppe(k=.05): s.ring((0, .5, -.06), 1.0, .09, hut2 or GOLD, rot=(-10, 0, 0))
    elif hut == 'krone':
        with s.gruppe(k=.12): s.ell((0, .82, -.1), (1.16 * b, .46, 1.1), hm, rot=(-12, 0, 0), d=(WICKEL, .1, 3.4, 0, .35)); s.ell((0, 1.14, -.14), (.82, .38, .8), hm, d=(WICKEL, .1, 3.6, 1, .4))
        with s.gruppe(): s.zinnen((0, 1.6, -.15), (.36, .22, .36), M(GOLD, glanz=.7), .16, .22); s.ell((0, 1.95, -.15), .1, M(ROT, glanz=.8))
    elif hut == 'kapuze':
        with s.gruppe(k=.15): s.ell((0, .2, -.15), (1.12, 1.15, 1.08), hm, d=(FALTEN, .04, 7, 0, 1)); s.ell((0, -1.1, -.25), (1.1, .6, .9), hm); s.ell((0, -.05, .95), (.72, .82, .9), hm, op='weg', k=.05)
    elif hut == 'maske':
        with s.gruppe(k=.1): s.ell((0, .1, -.06), (1.0, 1.12, 1.07), hm, d=(WICKEL, .05, 4, 0, .3)); s.ell((0, .1, .9), (.7, .2, .5), hm, op='weg', k=.03)
        with s.gruppe(): s.ell((0, -.52, .26), (.72, .56, .8), hm, d=(FALTEN, .03, 9, 0, 1))
    if haar and hut in (None, 'tuch'):
        with s.gruppe(k=.1): s.ell((0, .35, -.25), (1.0, .92, .98), M(haar, 'fell', f2=_heller(haar, 1.5), s=4), d=(HAAR, .07, 5, 0, .4)); s.ell((0, -.35, .75), (.95, .9, .7), haar, op='weg', k=.05)


def hand(s, p, richt, haut, greift=.5, seite=1, r=.05, zeigt=False):
    """Hand am Punkt p, Finger zeigen nach richt; greift 0 flach … 1 Faust."""
    from modell import aus_y
    m = aus_y(richt)
    with s.an(p, m=m, skal=r / .05), s.gruppe(k=.018):
        s.ell((0, .045, 0), (.046, .058, .026), haut)
        for i, x in enumerate((-.033, -.011, .011, .033)):
            l = (.052, .06, .056, .042)[i]; g = 0 if zeigt and i == 0 else greift
            a = (x, .092, 0); w = g * 1.75; b = (x * 1.08, a[1] + l * .55 * math.cos(w * .55), l * .55 * math.sin(w * .55)); c = (x * 1.08, b[1] + l * .6 * math.cos(w * 1.35), b[2] + l * .6 * math.sin(w * 1.35))
            s.kap(a, b, .0135, .0125, haut, k=.006); s.kap(b, c, .0125, .0105, haut, k=.004)
        s.bez((-seite * .035, .025, .008), (-seite * .085, .05, .03), (-seite * .07, .1, .04 + .02 * greift), .017, .012, haut, k=.012)


def mensch(s, pos=(0, 0, 0), dreh=0, gross=1., haut=HAUT, hemd=WEISS, hose=ROT, weste=None, schaerpe=GELB, rock=None, schuh=GRUEN, frei=False, dick=0., aermel=1.,
           huefte=(0, .93, 0), lehnen=(0, 0, 0), kopfdreh=(0, 0, 0), handL=(.42, .85, .1), handR=(-.42, .85, .1), fussL=(.15, 0, .02), fussR=(-.15, 0, 0), fussdreh=(12, -12),
           ellL=(.5, -.3, -.8), ellR=(-.5, -.3, -.8), knieL=(.25, .1, 1), knieR=(-.25, .1, 1), greifL=.45, greifR=.45, zeigtR=False, zeigtL=False, richtL=None, richtR=None, kopfgross=1., umhang=None, sitz=False, **k):
    """Mensch, blickt nach +z. L ist +x (rechts im Bild, wenn er uns ansieht). Hände/Füße sind Zielpunkte."""
    with s.an(pos, (0, dreh, 0), gross):
        H = np.array(huefte, float); R = drehung(lehnen); o = lambda x, y, z: H + R @ np.array([x, y, z])
        hm = hemd if isinstance(hemd, M) else M(hemd); ho = hose if isinstance(hose, M) else M(hose); d = dick
        haende = {}
        with s.gruppe(k=.06):                                              # Hose
            s.ell(H + (0, .0, 0), (.185 + d * .16, .15 + d * .05, .15 + d * .16), ho)
            for x, f, kn in ((1, fussL, knieL), (-1, fussR, knieR)):
                a = H + (x * .1, -.03, 0); f = np.array(f, float) + (0, .085, 0); q, e = gelenk(a, f, .44, .42, kn)
                haende['f%d' % x] = (q, e)
                if rock is None:
                    s.kap(a, q, .13 + d * .05, .115 + d * .03, ho, d=(FALTEN, .012, 7, x, 2)); s.kap(q, q + (e - q) * .74, .118 + d * .02, .085, ho, d=(FALTEN, .012, 7, x, 2))
        for x, w in ((1, fussdreh[0]), (-1, fussdreh[1])):                 # Unterschenkel und Schnabelschuhe
            q, e = haende['f%d' % x]
            with s.gruppe(k=.03): s.kap(q + (e - q) * .5, e, .055, .042, haut)
            rr = drehung((0, w, 0)); t = lambda *v: e + rr @ np.array(v, float)
            if schuh:
                with s.gruppe(k=.03): s.ell(t(0, -.035, .05), (.052, .045, .11), schuh, rot=(0, w, 0)); s.bez(t(0, -.05, .1), t(0, -.06, .25), t(0, .05, .23), .04, .012, schuh); s.ring(t(0, .0, .0), .045, .018, schuh)
            else:
                with s.gruppe(k=.03): s.ell(t(0, -.04, .06), (.045, .038, .11), haut, rot=(0, w, 0)); s.ell(t(0, -.055, .15), (.05, .024, .035), haut)
        if rock is not None:                                               # bodenlanges Gewand
            L = H[1] - .06; w = .27 + d * .22
            with s.gruppe(k=.05):
                if sitz: s.ell(H + (0, -.02, .16), (.4 + d * .1, .2, .38 + d * .1), rock, d=(FALTEN, .02, 9, 0, 1))
                else: s.dreh((H[0], .04, H[2]), [(w * 1.12, 0), (w * 1.1, .05), (w * .95, L * .4), (.19 + d * .2, L * .85), (.16 + d * .17, L)], rock, d=(FALTEN, .028, 9, 1, .8))
        tm = lambda f: R @ np.eye(3)
        def rumpf(m, a=0., frei_=False, dd=(KNITTER, .012, 6, 0)):
            s.ell(o(0, .06, .01 + d * .06), (.17 + d * .2 + a, .16 + d * .1, .125 + d * .22 + a), m, d=dd, k=.1)
            s.ell(o(0, .3, .0), (.205 + d * .08 + a, .22, .135 + d * .08 + a), m, d=dd, k=.1)
            s.kap(o(-.17, .43, 0), o(.17, .43, 0), .078 + a, .078 + a, m, k=.08)
        with s.gruppe(k=.1): rumpf(haut if frei else hm, dd=None if frei else (KNITTER, .012, 6, 0)); s.kap(o(0, .44, 0), o(0, .56, .01), .07, .06, haut if frei else hm, k=.06)
        if weste is not None:
            with s.gruppe(k=.09): rumpf(weste, .02, dd=None); s.ell(o(0, .2, .2), (.085 + d * .1, .5, .16 + d * .2), weste, op='weg', rot=lehnen, k=.02)
        if schaerpe is not None:
            with s.gruppe(k=.04): s.ell(o(0, .04, .01 + d * .06), (.19 + d * .2, .085, .15 + d * .22), schaerpe, rot=lehnen, d=(WICKEL, .014, 26, 0, .5)); s.bez(o(.12, .02, .13), o(.2, -.05, .2), o(.17, -.26, .17), .045, .03, schaerpe, flach=1.8)
        for x, h, pol, g, ri, z in ((1, handL, ellL, greifL, richtL, zeigtL), (-1, handR, ellR, greifR, richtR, zeigtR)):       # Arme
            a = o(x * .235, .42, 0); q, e = gelenk(a, h, .29, .27, pol)
            am = haut if frei or aermel == 0 else hm
            with s.gruppe(k=.045):
                s.kap(a, q, .078, .062, am, d=None if am is haut else (KNITTER, .012, 9, x))
                if aermel >= 1 and not frei: s.kap(q, q + (e - q) * .82, .068, .078 if aermel > 1 else .058, am, d=(KNITTER, .012, 9, x))
                elif frei or aermel == 0: s.kap(q, e, .056, .04, haut)
            if aermel and not frei:
                with s.gruppe(k=.03): s.kap(q + (e - q) * .3, e, .045, .036, haut)
            hand(s, e, ri if ri is not None else (e - q), haut, g, x, zeigt=z)
            haende['h%d' % x] = e
        if umhang:
            with s.gruppe(k=.05): s.dreh(o(0, -.55, -.07), [(.34, 0), (.3, .4), (.22, .9), (.12, 1.02)], umhang, rot=lehnen, d=(FALTEN, .03, 8, 0, 1)); s.ell(o(0, .2, .32), (.26, 1.1, .3), umhang, op='weg', rot=lehnen)
        with s.an(o(0, .72, .03), np.array(lehnen) * .3 + np.array(kopfdreh), .155 * kopfgross): kopf(s, haut=haut, **k)
        return {n: s.welt(p) for n, p in haende.items() if n[0] == 'h'}


# ---------------------------------------------------------------- Pflanzen
def palme(s, pos, h=2.2, neig=.4, seed=0, gruen='#3f8f4a', wedel=10, laub=1.):
    r = random.Random(seed); x, y, z = pos; t = np.array([x + neig, y + h, z])
    with s.gruppe(): s.bez(pos, (x + neig * .15, y + h * .55, z), t, .085 * h / 2.2 + .02, .05 * h / 2.2 + .012, M('#9a7450', 'ringe', f2='#7f5c3e', s=11), d=(RINGE, .012, 60, 0))
    for i in range(wedel):
        w = i * 6.2832 / wedel + r.random() * .4; l = laub * h * .42 * (.85 + .3 * r.random()); st = .25 + .3 * r.random(); c, q = math.cos(w), math.sin(w)
        g = M(_heller(gruen, .82 + .4 * r.random()), schraff=.4)
        with s.gruppe(): s.blatt(t, t + (c * l * .6, l * st, q * l * .6), t + (c * l * 1.08, -l * (.35 + .3 * r.random()), q * l * 1.08), l * .2, g, .006, fieder=9)
    with s.gruppe():
        for i in range(3): s.ell(t + (math.cos(i * 2.1) * .07 * h / 2, -.05, math.sin(i * 2.1) * .07 * h / 2), .055 * h / 2, '#6b4527')


def busch(s, pos, r=.4, seed=0, f='#4f9148', f2=None, n=5, art=0):
    q = random.Random(seed); m = M(f, 'flecken', f2=f2 or _heller(f, 1.25), s=5 / r)
    with s.gruppe(art, k=.1 * r):
        for i in range(n): w = i * 2.4; a = r * .55 * (i > 0); s.ell((pos[0] + a * math.cos(w), pos[1] + r * (.45 + .35 * q.random()), pos[2] + a * math.sin(w) * .7), r * (.45 + .2 * q.random()), m, d=(KNITTER, r * .16, 5 / r, seed + i))


def farn(s, pos, l=.8, n=7, f='#2f7a45', seed=0, breit=.09, fieder=0, faecher=(20, 160)):
    r = random.Random(seed)
    for i in range(n):
        w = math.radians(faecher[0] + (faecher[1] - faecher[0]) * (i + .5) / n + r.uniform(-7, 7)); z = r.uniform(-.35, .5); L = l * r.uniform(.75, 1.1); c, q = math.cos(w), math.sin(w)
        with s.gruppe(): s.blatt(pos, np.array(pos) + (c * L * .45, q * L * .8 + .1 * L, z * L * .4), np.array(pos) + (c * L * 1.05, q * L * .55, z * L), breit * l / .8, M(_heller(f, r.uniform(.75, 1.25)), schraff=.4), .006, fieder=fieder)


def gras(s, pos, l=.25, n=9, f='#5f9a44', seed=0, breit=.25):
    r = random.Random(seed)
    with s.gruppe():
        for i in range(n): x = r.uniform(-breit, breit); w = r.uniform(-.6, .6); L = l * r.uniform(.6, 1.15); a = np.array(pos) + (x, 0, r.uniform(-.1, .1)); s.blatt(a, a + (w * L * .2, L * .6, 0), a + (w * L, L, .05), .022 * L / .25, _heller(f, r.uniform(.8, 1.2)), .004)


# ---------------------------------------------------------------- Waren und Gerät
def perle(s, p, r=.08, f='#8fb6dc'): s.ell(p, r, M(f, glanz=.75, schraff=.3))
def diamant(s, p, r=.12, rot=(0, 0, 0), f='#d9f1f4'): 
    with s.gruppe(): s.stein(p, r, r * 1.35, r * 1.45, M(f, glanz=.9, schraff=.25), 4, rot=(rot[0], rot[1] + 28, rot[2]))
def brillant(s, p, r=.12, rot=(0, 0, 0), f='#cdeef5'):
    with s.gruppe(): s.stein(p, r, r * 1.0, r * 1.15, M(f, glanz=.95, schraff=.2), 8, r * .42, rot=rot)
def stosszahn(s, a, b, c, r=.09, f='#f4ead2'):
    with s.gruppe(): s.bez(a, b, c, r, r * .12, M(f, glanz=.45)); 
    a, b = np.array(a, float), np.array(b, float); n = (a - b) / np.linalg.norm(a - b)
    with s.gruppe(): s.kap(a + n * r * .3, a - n * r * .7, r * 1.06, r * 1.04, '#b98a4e')
def krug(s, p, h=.6, f='#9fa3b5', rot=(0, 0, 0), band=None):
    k = h / .6
    with s.an(p, rot, k):
        with s.gruppe(k=.02):
            s.dreh((0, 0, 0), [(.09, 0), (.11, .02), (.1, .04), (.17, .16), (.2, .28), (.18, .4), (.1, .48), (.085, .53), (.13, .58), (.125, .6)], M(f, 'zacken' if band else '', f2=band, s=12, par=5, glanz=.35))
            s.zyl((0, .56, 0), .09, .09, .1, '#2a2230', op='weg', k=0)
        for x in (-1, 1):
            with s.gruppe(): s.bez((x * .11, .53, 0), (x * .32, .56, 0), (x * .185, .33, 0), .022, .022, f)
def sack(s, p, r=.3, f='#a3703f', rot=(0, 0, 0), band='#e8c56a', offen=False):
    with s.an(p, rot, r / .3):
        with s.gruppe(k=.05): s.ell((0, .24, 0), (.3, .26, .28), M(f, 'raute', f2=_heller(f, .88), s=9), d=(FALTEN, .012, 8, 0, 1.5)); s.dreh((0, .42, 0), [(.12, 0), (.07, .08), (.075, .1), (.15, .2)], f, d=(FALTEN, .02, 7, 0, 1))
        with s.gruppe(): s.ring((0, .5, 0), .08, .022, band)
def muenze(s, p, r=.05, rot=(0, 0, 0)): s.zyl(p, r, r, r * .28, M(GOLD, glanz=.6), rot=rot, rund=.005)
def goldhaufen(s, p, r=.4, n=40, seed=0):
    q = random.Random(seed)
    with s.gruppe(k=.02): s.ell(p, (r, r * .42, r * .7), M('#d99c2b', glanz=.4), d=(KNITTER, .03, 14, 0))
    for i in range(n):
        w, a = q.uniform(0, 6.28), math.sqrt(q.random()) * 1.12; x, z = a * math.cos(w), a * math.sin(w); h = r * .42 * math.sqrt(max(0, 1 - a * a))
        with s.gruppe(): muenze(s, (p[0] + x * r, p[1] + h, p[2] + z * r * .7), .055, (q.uniform(-50, 50), 0, q.uniform(-50, 50)))
def truhe(s, p, b=.5, rot=(0, 0, 0), auf=0, f='#7a4526', fuell=None):
    with s.an(p, rot, b / .5):
        h = M(f, 'planken', s=9)
        with s.gruppe(): s.box((0, .2, 0), (.5, .2, .3), h, rund=.02); s.box((0, .32, 0), (.45, .2, .25), '#2c1a14', op='weg')
        with s.an((0, .4, -.3), (-auf, 0, 0)), s.gruppe():
            s.zyl((-.5, 0, .3), .3, .3, 1.0, h, rot=(0, 0, -90), rund=.02); s.box((0, -.3, .3), (.6, .3, .4), f, op='weg')
            if auf: s.zyl((-.45, -.02, .3), .25, .25, .9, '#2c1a14', rot=(0, 0, -90), op='weg')
            for x in (-.36, .36): s.zyl((x - .035, 0, .3), .312, .312, .07, M('#caa04a', glanz=.4), rot=(0, 0, -90)); s.box((x, -.34, .3), (.05, .335, .4), f, op='weg')
        with s.gruppe():
            for x in (-.36, .36): s.box((x, .2, .302), (.035, .2, .012), M('#caa04a', glanz=.4))
            for x in (-.5, .5):
                for y in (.03, .37): s.box((x * .97, y, .3), (.05, .035, .02), M('#caa04a', glanz=.4))
        with s.gruppe(): s.box((0, .36, .315), (.075, .085, .025), M(GOLD, glanz=.6), rund=.02); s.ell((0, .35, .345), .018, '#2c1a14')
        if fuell: 
            goldhaufen(s, (0, .36, 0), .42, 26, 3)
            for i in range(5): brillant(s, (-.3 + i * .15, .53 + .04 * (i % 2), .08 * (i % 3)), .075, (25 * i, 0, 30 * i - 40))
def fass(s, p, h=.6, rot=(0, 0, 0)):
    with s.an(p, rot, h / .6), s.gruppe():
        s.dreh((0, 0, 0), [(.17, 0), (.21, .15), (.225, .3), (.21, .45), (.17, .6)], M(HOLZ, 'laengs', f2='#7d4e2e', s=12))
        for y, r in ((.08, .2), (.22, .222), (.38, .222), (.52, .2)): s.ring((0, y, 0), r - .008, .018, '#4a4350')
def laterne(s, p, h=.35, an=True):
    with s.an(p, skal=h / .35):
        with s.gruppe(): s.dreh((0, 0, 0), [(.07, 0), (.09, .02), (.06, .04)], GOLD); s.dreh((0, .24, 0), [(.09, 0), (.06, .06), (.015, .1)], GOLD); s.ring((0, .37, 0), .03, .008, GOLD, rot=(90, 0, 0))
        with s.gruppe(art=KEIN_SCHATTEN): s.dreh((0, .04, 0), [(.055, 0), (.075, .1), (.055, .2)], M('#ffd873', leucht=1.2 if an else 0))
        for i in range(4):
            with s.gruppe(): w = i * 1.571 + .4; s.bez((.06 * math.cos(w), .03, .06 * math.sin(w)), (.1 * math.cos(w), .14, .1 * math.sin(w)), (.06 * math.cos(w), .25, .06 * math.sin(w)), .007, .007, GOLD)
def teppich(s, p, b=1., t=.7, rot=(0, 0, 0), f=ROT, f2=GELB, f3=BLAU):
    with s.gruppe(): s.box(p, (b, .015, t), M(f, 'teppich', f2=f2, f3=f3, s=4), rot=rot)
def kissen(s, p, r=(.35, .16, .3), f=GRUEN, f2=GELB, rot=(0, 0, 0)):
    with s.gruppe(k=.04): s.box(p, r, brokat(f, f2, 7), rot=rot, rund=min(r) * .85, d=(KNITTER, .02, 5, 0))
def saebel(s, p, richt, l=.75, griff=True):
    from modell import aus_y
    with s.an(p, m=aus_y(richt), skal=l / .75):
        with s.gruppe(): s.platte((0, 0, 0), [(-.03, .08), (.03, .08), (.05, .3), (.12, .52), (.26, .72), (.13, .66), (.01, .53), (-.045, .32)], .006, M('#dfe6ea', glanz=.7, schraff=.3))
        with s.gruppe(k=.01): s.kap((0, -.09, 0), (0, .07, 0), .022, .02, '#4a2a1e'); s.box((0, .075, 0), (.07, .012, .025), M(GOLD, glanz=.6)); s.ell((0, -.1, 0), .03, M(GOLD, glanz=.6))


# ---------------------------------------------------------------- Schiffe
def dhau(s, pos=(0, 0, 0), rot=(0, 0, 0), gross=1., segel='#f3ead2', streifen=None, wappen=0, wappenfarbe=ROT, holzfarbe='#8a5430', flagge=ROT, deck=True, fracht=False, gerefft=False, art=0, bauch=.35, ruder=0):
    """Arabische Dhau, Bug in +x, Wasserlinie y=0, etwa 3.4 lang."""
    h = M(holzfarbe, 'planken', s=9); tau = .018 if s.o['ortho'] else .008          # klein gezeichnet brauchen Taue mehr Stärke
    with s.an(pos, rot, gross):
        with s.gruppe(art):
            s.rumpf((0, .36, 0), 1.7, .5, .66, .5, h, spitz=2.4); s.rumpf((0, .5, 0), 1.6, .42, .5, .5, HOLZ_DUNKEL, op='weg', spitz=2.4)
        with s.gruppe(art):                                                # Achterkastell mit Fensterband
            s.box((-1.25, .82, 0), (.36, .3, .34), M(holzfarbe, 'fenster', f2='#2a1c22', s=5.2, par=.9), rot=(0, 0, 6)); s.box((-1.27, 1.17, 0), (.42, .04, .4), M(GOLD, schraff=.6), rot=(0, 0, 6))
        with s.gruppe(art):
            for i in range(5): s.kap((-1.62 + i * .17, 1.2 + .018 * i, .36), (-1.62 + i * .17, 1.36 + .018 * i, .36), .016, .016, HOLZ_DUNKEL)
            s.kap((-1.66, 1.36, .36), (-.9, 1.44, .36), .022, .022, HOLZ_DUNKEL)
        with s.gruppe(art):                                                # Zierleiste folgt dem Deckssprung
            s.bez((-1.62, .8, .1), (-.2, .28, .92), (1.62, .98, .05), .032, .032, M(GOLD, schraff=.6)); s.kap((1.5, .85, 0), (2.05, 1.15, 0), .05, .025, holzfarbe)
        with s.gruppe(art): s.kap((.15, .2, 0), (.35, 3.1, 0), .06, .035, '#6b4329')
        a, b = np.array((-1.45, 1.35, .1)), np.array((1.35, 3.25, .1))
        with s.gruppe(art): s.kap(a, b, .035, .02, '#6b4329')
        if gerefft:
            with s.gruppe(art, k=.05): s.bez(a + (.1, 0, .02), (-.05, 2.1, .1), b, .09, .05, segel, d=(KNITTER, .03, 8, 0))
        else:
            sm = M(segel, 'streifen' if streifen else '', f2=streifen, f3=wappenfarbe, s=2.2, schraff=.7)
            with s.gruppe(art): s.platte((0, 0, .15), [(-1.42, 1.33), (-.4, 2.02), (.6, 2.7), (1.33, 3.2), (1.27, 2.2), (1.12, 1.0), (.2, .98), (-.7, 1.1)], .012, sm, bauch=bauch, weich=.6, wappen=(.35, 1.72, .5, wappen))
        with s.gruppe(art | OHNE_TUSCHE):
            for p, q in (((.33, 2.95, 0), (1.9, 1.1, 0)), ((.33, 2.95, 0), (-1.6, 1.3, 0)), ((.33, 2.9, 0), (.7, .5, .42)), ((1.12, 1.0, .2), (.9, .55, .35))): s.kap(p, q, tau, tau, '#2a1c1a')
        if flagge:
            with s.gruppe(art): s.platte((.35, 3.1, 0), [(0, .02), (.3, .1), (.58, 0), (.5, .13), (.58, .27), (.28, .33), (0, .26)], .008, flagge)
        if fracht:
            with s.gruppe(art, k=.02): s.ell((.75, .6, 0), .17, '#b08a55'); s.ell((.45, .55, .1), .16, '#a57a4a')


def boot(s, pos=(0, 0, 0), rot=(0, 0, 0), gross=1., f='#7a4c2f'):
    with s.an(pos, rot, gross):
        with s.gruppe(): s.rumpf((0, .28, 0), 1.35, .4, .42, .34, M(f, 'planken', s=8), spitz=2.2); s.rumpf((0, .37, 0), 1.27, .34, .36, .34, HOLZ_DUNKEL, op='weg', spitz=2.2)
        with s.gruppe():
            for x in (-.6, 0, .6): s.box((x, .27, 0), (.07, .02, .33), '#9a6a42')


# ---------------------------------------------------------------- Bauten
ZWIEBEL = [(.62, 0), (.8, .12), (.98, .36), (1.0, .58), (.88, .82), (.6, 1.08), (.3, 1.28), (.12, 1.46), (.05, 1.7)]
RUND = [(1.0, 0), (.98, .22), (.88, .48), (.68, .72), (.4, .89), (.12, .97), (.04, 1.05)]
SPITZ = [(1.0, 0), (.96, .3), (.78, .7), (.5, 1.1), (.22, 1.45), (.04, 1.8)]
def kuppel(s, p, r, f, muster='', f2=None, form=ZWIEBEL, spitze='mond', n=10, par=0):
    q = [(x * r, y * r) for x, y in form]; h = q[-1][1]; m = f if isinstance(f, M) else M(f, muster, f2=f2, s=n, par=par or 1.2 / r, glanz=.3)
    with s.gruppe(): s.dreh(p, q, m)
    if spitze:
        x, y, z = p; g = M(GOLD, glanz=.6)
        with s.gruppe():
            s.kap((x, y + h - .05 * r, z), (x, y + h + .38 * r, z), .03 * r + .006, .02 * r + .004, g); s.ell((x, y + h + .12 * r, z), .09 * r, g)
            if spitze == 'mond': s.ring((x, y + h + .6 * r, z), .2 * r, .045 * r + .003, g, rot=(90, 0, 60), bogen=130)
            else: s.ell((x, y + h + .4 * r, z), .07 * r + .004, g)
def haus(s, p, h, f='#e8cf98', rot=0, fenster=4., zinne=.0, tuer=False, dach=None, par=.8):
    """Quader mit Bogenfenstern; h = halbe Maße, p = Mitte des Bodens."""
    x, y, z = p; m = M(f, 'fenster', f2='#4a3238', s=fenster, par=par)
    with s.gruppe():
        if zinne: s.zinnen((x, y + h[1], z), h, m, zinne, zinne * .7, rot=(0, rot, 0))
        else: s.box((x, y + h[1], z), h, m, rot=(0, rot, 0)); s.box((x, y + 2 * h[1], z), (h[0] * 1.05, .02 + h[1] * .02, h[2] * 1.05), dach or _heller(f, 1.1), rot=(0, rot, 0))
    if tuer:
        with s.an((x, y, z), (0, rot, 0)), s.gruppe(): s.platte((0, 0, h[2] + .005), [(-.09, 0), (.09, 0), (.09, .2), (.05, .28), (0, .33), (-.05, .28), (-.09, .2)], .02, '#6b3f2a')
def minarett(s, p, h=2., r=.12, f='#efdcae', kf=TUERKIS, muster='', f2=None):
    x, y, z = p
    with s.gruppe(): s.zyl(p, r, r * .82, h, M(f, muster, f2=f2, s=8, par=4 / h * 1.5)); s.zyl((x, y + h * .72, z), r * 1.05, r * 1.45, r * .7, _heller(f, 1.05)); s.zyl((x, y + h * .72 + r * .7, z), r * 1.5, r * 1.5, r * .35, M(_heller(f, .85), 'laengs', f2=f, s=9)); s.zyl((x, y + h, z), r * 1.05, r * 1.25, r * .5, _heller(f, 1.05))
    kuppel(s, (x, y + h + r * .5, z), r * .95, kf, form=ZWIEBEL)
def bogen(s, p, b=.5, h=1.2, t=.2, f='#e2c58c', rahmen=.18, rot=0, muster='', f2=None):
    """Hufeisenbogen in einer Wandscheibe."""
    u = [(-b * .92, 0), (b * .92, 0), (b, h * .55), (b * .97, h * .72), (b * .75, h * .88), (b * .4, h * .97), (0, h * 1.08), (-b * .4, h * .97), (-b * .75, h * .88), (-b * .97, h * .72), (-b, h * .55)]
    with s.an(p, (0, rot, 0)):
        with s.gruppe(): s.box((0, h * .6 + rahmen * .5, 0), (b + rahmen, h * .6 + rahmen * .5, t), M(f, muster, f2=f2, s=4)); s.platte((0, 0, 0), u, t * 1.5, f, op='weg')
        with s.gruppe(): s.platte((0, 0, t), [(x * 1.14, max(y * 1.05, 0)) for x, y in u], .03, M(GOLD, schraff=.5)); s.platte((0, 0, t), u, .2, GOLD, op='weg')
def stadt(s, p, b=3., t=1.2, seed=0, farben=('#ecd9a4', '#e3c07a', '#f3e6c0', '#dba56a'), kuppeln=(TUERKIS, ROT, GELB, '#8a5aa0', GRUEN), hoch=1., n=16, fenster=5., nacht=False):
    """Häusermeer mit Kuppeln und Minaretten, vorn niedrig, hinten hoch."""
    r = random.Random(seed); x0, y0, z0 = p
    for i in range(n):
        u = (i + .5) / n * 2 - 1; zz = r.uniform(-1, 1); x = x0 + u * b + r.uniform(-.15, .15) * b / 3; z = z0 + zz * t; w = r.uniform(.17, .32) * hoch ** .5; h = hoch * r.uniform(.25, .55) * (1.45 - .6 * zz) * (1.25 - .55 * abs(u))
        f = r.choice(farben); q = r.uniform(-14, 14)
        haus(s, (x, y0, z), (w, h, w * .9), f, q, fenster / hoch ** .5, zinne=.1 * hoch if r.random() < .4 else 0)
        if r.random() < .62: kuppel(s, (x, y0 + 2 * h, z), w * r.uniform(.6, .85), kf := r.choice(kuppeln), r.choice(('', 'laengs', 'spirale', 'raute', 'zacken', 'punkte')), f2=_heller(kf, 1.45), form=r.choice((ZWIEBEL, ZWIEBEL, RUND, SPITZ)), n=8)
    for i in range(max(2, n // 6)): minarett(s, (x0 + r.uniform(-.85, .85) * b, y0, z0 - t * r.uniform(.2, 1)), hoch * r.uniform(1.7, 2.3), .1 * hoch ** .5, r.choice(farben), r.choice(kuppeln), 'streifen' if r.random() < .5 else '', '#d08a5a')
