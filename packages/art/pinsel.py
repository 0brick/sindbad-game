"""Zeichenwerkzeug: Tuschelinie, Aquarellfläche, Schraffur und der Export als Pixel-SVG.

Gezeichnet wird in Zielpixeln. `Bild.rastern` rendert vierfach vergrößert über resvg,
verkleinert, legt Papierkorn darüber und `als_svg` fasst gleichfarbige Pixel zu Pfaden zusammen.
"""
import math, random, subprocess, tempfile, os
from contextlib import contextmanager
import numpy as np
from PIL import Image

INK = '#1d1620'
SS = 4  # Überabtastung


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
            out += _cr(vor, a, b, nach, max(2, min(24, int(d / 2.2))))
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
        phase = s.r.uniform(0, 6)
        teile = []
        for i in range(0, n - 1, 2):
            u = i / max(1, n - 1)
            druck = .82 + .28 * math.sin(phase + i * .33) + s.r.uniform(-.08, .08)
            if spitz:
                druck *= .35 + .85 * math.sin(math.pi * min(1, max(0, u * .92 + .06)))
            teile.append('<path d="%s" stroke-width="%.2f"/>' % (pfad(P[i:i + 3], False), max(.3, w * druck)))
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

    def rastern(s, korn=4, seed=7, ruhe=None):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = os.path.join(tmp, 'a.svg'), os.path.join(tmp, 'a.png')
            open(a, 'w').write(s.svg())
            subprocess.run(['resvg', '-w', str(s.w * SS), a, b], check=True, capture_output=True)
            im = np.asarray(Image.open(b).convert('RGBA')).astype(float)
        im = im.reshape(s.h, SS, s.w, SS, 4)
        al = im[..., 3:4] / 255
        A = al.mean((1, 3))
        F = (im[..., :3] * al).sum((1, 3)) / np.maximum(al.sum((1, 3)), 1e-6)
        if korn:
            k = _korn(s.w, s.h, seed)[..., None] * korn
            if ruhe:    # der Papierrand bleibt fast glatt
                k = np.where(np.abs(F - np.array(rgb(ruhe))).max(-1, keepdims=True) < 6, k * .15, k)
            F = F + k
        # Tuschelinien nach dem Verkleinern wieder kräftigen
        lum = F.mean(-1, keepdims=True)
        F = np.where(lum < 88, F * (.55 + .45 * lum / 88), F)
        return np.dstack([np.clip(F, 0, 255), (A[..., 0] >= .5) * 255.])


def _korn(w, h, seed):
    """Pigmentflecken: weiches Rauschen in zwei Größen."""
    g = np.random.default_rng(seed)
    out = np.zeros((h, w))
    for zelle, st in ((26, 1.), (7, .65)):
        k = Image.fromarray(g.standard_normal((h // zelle + 3, w // zelle + 3)).astype('f4'))
        k = k.resize(((w // zelle + 3) * zelle, (h // zelle + 3) * zelle), Image.BICUBIC)
        out += np.asarray(k)[:h, :w] * st
    return out


BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .47


def palette(raster, farben):
    """Gemeinsame Palette für ein Bild oder alle Frames einer Animation."""
    px = np.concatenate([r[r[..., 3] > 0][:, :3] for r in raster]).astype(int)
    grob = px >> 2
    _, erste, zahl = np.unique(grob[:, 0] * 4096 + grob[:, 1] * 64 + grob[:, 2], return_index=True, return_counts=True)
    # Wurzel der Häufigkeit: kleine Farbtupfer behalten eine eigene Farbe
    q = np.repeat(px[erste], np.ceil(np.sqrt(zahl) * 1.5).astype(int), axis=0)
    p = Image.fromarray(q[None].astype('uint8')).quantize(farben, method=Image.MEDIANCUT, kmeans=3)
    pal = np.array(p.getpalette()[:farben * 3]).reshape(-1, 3)
    return np.unique(pal, axis=0)


def zuordnen(r, pal, dither=0):
    h, w = r.shape[:2]
    F = r[..., :3].copy()
    if dither:
        F += np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w, None] * dither
    g = np.array([.55, 1, .4])  # grobe Wahrnehmungsgewichtung
    d = (((F[:, :, None] - pal[None, None]) ** 2) * g).sum(-1)
    idx = d.argmin(-1)
    idx[r[..., 3] == 0] = -1
    # einzelne Ausreißerpixel an die Umgebung angleichen
    if not dither:
        P = np.pad(idx, 1, constant_values=-2)
        n = [P[:-2, 1:-1], P[2:, 1:-1], P[1:-1, :-2], P[1:-1, 2:]]
        allein = (n[0] != idx) & (n[1] != idx) & (n[2] != idx) & (n[3] != idx) & (n[0] == n[1]) & (n[2] == n[3]) & (n[0] == n[2]) & (n[0] >= 0) & (idx >= 0)
        idx = np.where(allein, n[0], idx)
    return idx


def _umriss(m):
    """Außenkanten einer Pixelmaske als geschlossene Züge."""
    P = np.pad(m, 1)
    kanten = {}
    def add(ys, xs, dx0, dy0, dx1, dy1):
        for y, x in zip(ys.tolist(), xs.tolist()):
            kanten.setdefault((x + dx0, y + dy0), []).append((x + dx1, y + dy1))
    i = P[1:-1, 1:-1]
    add(*np.nonzero(i & ~P[:-2, 1:-1]), 0, 0, 1, 0)
    add(*np.nonzero(i & ~P[1:-1, 2:]), 1, 0, 1, 1)
    add(*np.nonzero(i & ~P[2:, 1:-1]), 1, 1, 0, 1)
    add(*np.nonzero(i & ~P[1:-1, :-2]), 0, 1, 0, 0)
    teile, letzter = [], None
    while kanten:
        start = next(iter(kanten))
        zug, cur, richt = [start], start, None
        while True:
            opt = kanten[cur]
            j = 0
            if len(opt) > 1 and richt:   # an Berührungsecken rechts abbiegen: Pixel bleiben getrennt
                for k, o in enumerate(opt):
                    if (o[0] - cur[0], o[1] - cur[1]) == (-richt[1], richt[0]):
                        j = k
            nxt = opt.pop(j)
            if not opt:
                del kanten[cur]
            r = (nxt[0] - cur[0], nxt[1] - cur[1])
            if r == richt:
                zug[-1] = nxt
            else:
                zug.append(nxt)
            richt, cur = r, nxt
            if cur == start:
                break
        s = 'M%d %d' % zug[0] if letzter is None else 'm%d %d' % (zug[0][0] - letzter[0], zug[0][1] - letzter[1])
        for a, b in zip(zug, zug[1:-1]):
            s += 'h%d' % (b[0] - a[0]) if a[1] == b[1] else 'v%d' % (b[1] - a[1])
        teile.append(s + 'z')
        letzter = zug[0]
    return ''.join(teile).replace(' -', '-')


def als_svg(idx, pal, titel):
    h, w = idx.shape
    werte, zahl = np.unique(idx[idx >= 0], return_counts=True)
    out = []
    voll = (idx >= 0).all()
    for k, i in enumerate(werte[np.argsort(-zahl)]):
        d = 'M0 0h%dv%dh-%dz' % (w, h, w) if voll and k == 0 else _umriss(idx == i)
        out.append('<path fill="%s" d="%s"/>' % (hexa(pal[i]), d))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" shape-rendering="crispEdges">'
            '<title>%s</title>%s</svg>\n' % (w, h, w, h, titel, ''.join(out)))
