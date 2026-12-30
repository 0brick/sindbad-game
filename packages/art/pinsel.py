"""Flache Zeichnungen: Tuschelinie, Fläche, Schraffur, Schrift. Für Symbole, Kartenfelder und Bedienelemente.

Gezeichnet wird in Zielpixeln. `Bild.pixel` rendert groß über resvg, `modell.vektor` macht daraus glatte Pfade ohne Schriften.
"""
import math, random, subprocess, tempfile, os
from contextlib import contextmanager
import numpy as np
from PIL import Image

INK = '#1d1620'


def rgb(c):
    c = c.lstrip('#')
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def hexa(t):
    return '#%02x%02x%02x' % tuple(max(0, min(255, int(round(v)))) for v in t)


def mix(a, b, t):
    a, b = rgb(a), rgb(b)
    return hexa([a[i] + (b[i] - a[i]) * t for i in range(3)])


def dunkel(c, t=.3):
    return mix(c, '#2a1a3c', t)      # Schatten kippen ins Violette, wie auf der Originalkarte


def hell(c, t=.3):
    return mix(c, '#fff3cf', t)      # Lichter kippen ins Warme


def kreis(x, y, rx, ry=None, n=14, a0=0, a1=360):
    ry = rx if ry is None else ry
    voll = abs(a1 - a0) >= 360
    m = n if voll else n - 1
    return [(x + rx * math.cos(math.radians(a0 + (a1 - a0) * i / m)),
             y + ry * math.sin(math.radians(a0 + (a1 - a0) * i / m))) for i in range(n)]


def eckig(pts):
    return [(p[0], p[1], 1) for p in pts]


def rechteck(x, y, w, h):
    return eckig([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])


def _cr(p0, p1, p2, p3, n):
    out = []
    for i in range(n):
        t = i / n
        out.append(tuple(.5 * (2 * p1[k] + (p2[k] - p0[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t
                               + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * t ** 3) for k in (0, 1)))
    return out


def kurve(pts, zu):
    """Glatte Kurve durch die Punkte; ein drittes Element 1 macht den Punkt zur Ecke."""
    n = len(pts)
    ecke = [len(p) > 2 and p[2] for p in pts]
    P = [(p[0], p[1]) for p in pts]
    out = []
    for i in range(n if zu else n - 1):
        a, b = P[i], P[(i + 1) % n]
        vor = a if ecke[i] or (not zu and i == 0) else P[i - 1]
        nach = b if ecke[(i + 1) % n] or (not zu and i == n - 2) else P[(i + 2) % n]
        d = math.dist(a, b)
        if ecke[i] and ecke[(i + 1) % n]:
            m = max(1, int(d / 5))
            out += [(a[0] + (b[0] - a[0]) * j / m, a[1] + (b[1] - a[1]) * j / m) for j in range(m)]
        else:
            out += _cr(vor, a, b, nach, max(4, min(60, int(d * 1.3))))
    if not zu:
        out.append(P[-1])
    return out


def pfad(pts, zu=True):
    return 'M' + 'L'.join('%.2f %.2f' % p for p in pts) + ('Z' if zu else '')


class Bild:
    def __init__(s, w, h, seed=1, zitter=.35, strich=1.15):
        s.w, s.h, s.z, s.strich = w, h, zitter, strich
        s.r = random.Random(seed)
        s.el, s.defs, s.n = [], [], 0
        s.M = (1, 0, 0, 1, 0, 0)

    # --- Koordinaten
    @contextmanager
    def bei(s, x=0, y=0, g=1, dreh=0, spiegel=False, gy=None):
        alt = s.M
        c, q = math.cos(math.radians(dreh)), math.sin(math.radians(dreh))
        gx, gy = (-g if spiegel else g), (g if gy is None else gy)
        a, b, cc, d, e, f = alt
        m = (c * gx, q * gx, -q * gy, c * gy, x, y)
        s.M = (a * m[0] + cc * m[1], b * m[0] + d * m[1], a * m[2] + cc * m[3], b * m[2] + d * m[3],
               a * m[4] + cc * m[5] + e, b * m[4] + d * m[5] + f)
        yield s
        s.M = alt

    def t(s, pts):
        a, b, c, d, e, f = s.M
        return [((a * p[0] + c * p[1] + e, b * p[0] + d * p[1] + f) + tuple(p[2:])) for p in pts]

    def mass(s):
        a, b, c, d, _, _ = s.M
        return math.sqrt(abs(a * d - b * c))

    def _w(s, pts):
        """Handzittern: langsam wandernde Abweichung statt Rauschen."""
        if not s.z:
            return pts
        ox = oy = 0
        out = []
        for x, y in pts:
            ox = ox * .7 + s.r.uniform(-1, 1) * s.z * .6
            oy = oy * .7 + s.r.uniform(-1, 1) * s.z * .6
            out.append((x + ox, y + oy))
        return out

    # --- Tusche
    def _tusche(s, P, w, farbe, zu=False, spitz=False):
        if zu:
            P = P + [P[0]]
        n = len(P)
        if n < 2:
            return
        phase, weg, L = s.r.uniform(0, 6), 0, max(1e-6, sum(math.dist(P[i], P[i + 1]) for i in range(n - 1)))
        teile = []
        for i in range(n - 1):
            weg += math.dist(P[i], P[i + 1])
            druck = .92 + .2 * math.sin(phase + weg * .13)
            if spitz:
                druck *= .3 + .9 * math.sin(math.pi * min(1, max(0, weg / L * .92 + .06)))
            teile.append('<path d="%s" stroke-width="%.2f"/>' % (pfad(P[i:i + 2], False), max(.3, w * druck)))
        s.el.append('<g fill="none" stroke="%s" stroke-linecap="round" stroke-linejoin="round">%s</g>' % (farbe, ''.join(teile)))

    def linie(s, pts, w=None, farbe=INK, spitz=True):
        s._tusche(s._w(kurve(s.t(pts), False)), w or s.strich, farbe, spitz=spitz)

    def _clip(s, d, regel='nonzero', innen=None):
        s.n += 1
        extra = ' clip-path="url(#c%d)"' % innen if innen else ''
        s.defs.append('<clipPath id="c%d"%s><path d="%s" clip-rule="%s"/></clipPath>' % (s.n, extra, d, regel))
        return s.n

    def form(s, pts, farbe, tief=None, licht=None, schraff=0, ink=INK, w=None, schatten=None, winkel=55, zu=True, deck=1):
        """Fläche mit Schattenkante rechts unten, Lichtkante links oben, Schraffur im Schatten und Tuschekontur."""
        P = s._w(kurve(s.t(pts), True))
        d = pfad(P)
        op = '' if deck == 1 else ' opacity="%s"' % deck
        s.el.append('<path d="%s" fill="%s"%s/>' % (d, farbe, op))
        if tief is None:
            xs, ys = [p[0] for p in P], [p[1] for p in P]
            tief = min(7, .17 * min(max(xs) - min(xs), max(ys) - min(ys)))
        c = s._clip(d) if (tief or licht or schraff) else 0
        gross = 'M-999-999H1999V1999H-999Z'
        if tief:
            q = gross + pfad([(x - tief, y - tief * .75) for x, y in P])
            s.el.append('<path d="%s" fill="%s" fill-rule="evenodd" clip-path="url(#c%d)"%s/>' % (q, schatten or dunkel(farbe), c, op))
            if schraff:
                k = s._clip(q, 'evenodd', c)
                s._schraffur(P, k, schraff, winkel, dunkel(farbe, .72))
        if licht is None:
            licht = tief * .45
        if licht:
            q = gross + pfad([(x + licht, y + licht) for x, y in P])
            s.el.append('<path d="%s" fill="%s" fill-rule="evenodd" clip-path="url(#c%d)"%s/>' % (q, hell(farbe), c, op))
        if ink:
            s._tusche(P, w or s.strich, ink, True)
        return P

    def _schraffur(s, P, k, abstand, winkel, farbe):
        xs, ys = [p[0] for p in P], [p[1] for p in P]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        r = math.hypot(max(xs) - min(xs), max(ys) - min(ys)) / 2 + 2
        c, q = math.cos(math.radians(winkel)), math.sin(math.radians(winkel))
        out, v = [], -r
        while v < r:
            j = s.r.uniform(-.25, .25) * abstand
            out.append('M%.1f %.1fL%.1f %.1f' % (cx - q * (v + j) - c * r, cy + c * (v + j) - q * r, cx - q * (v - j) + c * r, cy + c * (v - j) + q * r))
            v += abstand
        s.el.append('<path d="%s" stroke="%s" stroke-width=".75" fill="none" clip-path="url(#c%d)"/>' % (''.join(out), farbe, k))

    def flaeche(s, pts, farbe, deck=1):
        s.el.append('<path d="%s" fill="%s" opacity="%s"/>' % (pfad(s._w(kurve(s.t(pts), True))), farbe, deck))

    def punkte(s, x, y, w, h, n, farbe=INK, r=.6):
        for _ in range(n):
            px, py = s.t([(x + s.r.random() * w, y + s.r.random() * h)])[0]
            s.el.append('<circle cx="%.1f" cy="%.1f" r="%.2f" fill="%s"/>' % (px, py, r * s.r.uniform(.6, 1.3), farbe))

    def verlauf(s, stufen, x=0, y=0, w=None, h=None, deck=1):
        s.n += 1
        w, h = w or s.w, h or s.h
        (x0, y0), (x1, y1) = s.t([(x, y), (x + w, y + h)])
        s.defs.append('<linearGradient id="g%d" x2="0" y2="1">%s</linearGradient>' % (s.n, ''.join(
            '<stop offset="%s" stop-color="%s"/>' % st for st in stufen)))
        s.el.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="url(#g%d)" opacity="%s"/>' % (min(x0, x1), y0, abs(x1 - x0), y1 - y0, s.n, deck))

    def schein(s, x, y, r, farbe, deck=.8):
        s.n += 1
        (x, y), = s.t([(x, y)])
        s.defs.append('<radialGradient id="g%d"><stop offset="0" stop-color="%s" stop-opacity="%s"/><stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>' % (s.n, farbe, deck, farbe))
        s.el.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="url(#g%d)"/>' % (x, y, r * s.mass(), s.n))

    def text(s, x, y, txt, g, farbe=INK, anker='middle', schrift='Liberation Sans', dick='bold', rand=None):
        (x, y), = s.t([(x, y)])
        r = ' stroke="%s" stroke-width="%s" stroke-linejoin="round" paint-order="stroke"' % rand if rand else ''
        s.el.append('<text x="%.1f" y="%.1f" font-family="%s" font-weight="%s" font-size="%.2f" text-anchor="%s" fill="%s"%s>%s</text>' % (
            x, y, schrift, dick, g * s.mass(), anker, farbe, r, txt))

    @contextmanager
    def maske(s, pts):
        k = s._clip(pfad(kurve(s.t(pts), True)))
        s.el.append('<g clip-path="url(#c%d)">' % k)
        yield
        s.el.append('</g>')

    @contextmanager
    def gruppe(s, deck):
        s.el.append('<g opacity="%s">' % deck)
        yield
        s.el.append('</g>')

    def svg(s):
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d"><defs>%s</defs>%s</svg>' % (s.w, s.h, ''.join(s.defs), ''.join(s.el)))

    def pixel(s, fein):
        """RGBA in fein-facher Größe."""
        with tempfile.TemporaryDirectory() as tmp:
            a, b = os.path.join(tmp, 'a.svg'), os.path.join(tmp, 'a.png')
            open(a, 'w').write(s.svg())
            subprocess.run(['resvg', '-w', str(s.w * fein), a, b], check=True, capture_output=True)
            return np.ascontiguousarray(np.asarray(Image.open(b).convert('RGBA')))
