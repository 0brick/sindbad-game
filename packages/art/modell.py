"""Modelliert Szenen aus Grundformen, lässt sie von strahl.c zeichnen und schreibt SVG-Pfade.

Achsen: x rechts, y oben, z zum Betrachter. Ein Mensch ist etwa 1.8 hoch.
"""
import ctypes, math, os, subprocess, tempfile
from contextlib import contextmanager
import numpy as np

GROB = int(os.environ.get('GROB', 0))                                            # Vorschau: GROB=2 rechnet nur mit halber Feinheit
ORT = os.path.dirname(os.path.abspath(__file__))
f4, i4 = 'f4', 'i4'
PRIM = np.dtype([('typ', i4), ('op', i4), ('mat', i4), ('polya', i4), ('polyn', i4), ('dtyp', i4), ('gruppe', i4), ('frei', i4),
                 ('k', f4), ('skal', f4), ('inv', f4, 12), ('p', f4, 12), ('d', f4, 4), ('bs', f4, 4)])
GRUPPE = np.dtype([('a', i4), ('n', i4), ('art', i4), ('frei', i4), ('bs', f4, 4)])
MAT = np.dtype([('c1', f4, 3), ('c2', f4, 3), ('c3', f4, 3), ('muster', i4), ('s', f4), ('par', f4), ('glanz', f4), ('leucht', f4), ('tusche', f4), ('schraff', f4)])
BLICK = np.dtype([('B', i4), ('H', i4), ('hintergrund', i4), ('nlicht', i4), ('seed', i4), ('spiegel', i4),
                  ('ort', f4, 3), ('ziel', f4, 3), ('fov', f4), ('ortho', f4), ('schub', f4, 2),
                  ('sonne', f4, 3), ('sonnenfarbe', f4, 3), ('schattenfarbe', f4, 3), ('nebelfarbe', f4, 3), ('nebel', f4), ('nebelstart', f4),
                  ('oben', f4, 3), ('mitte', f4, 3), ('unten', f4, 3), ('wolken', f4), ('wolkenfarbe', f4, 3),
                  ('gestirn', f4, 4), ('gestirnfarbe', f4, 3), ('sterne', f4), ('licht', f4, (6, 7)),
                  ('tuschefarbe', f4, 3), ('strich', f4), ('schraffur', f4), ('fern', f4), ('hoehe', f4)])

MUSTER = {n: i for i, n in enumerate(['', 'streifen', 'laengs', 'schach', 'ziegel', 'planken', 'punkte', 'brokat', 'fenster', 'sterne', 'spirale', 'zacken',
                                      'maserung', 'wasser', 'sand', 'gras', 'raute', 'fell', 'fels', 'flecken', 'ringe', 'schuppen', 'bauch', 'kacheln', 'teppich'])}
FALTEN, KNITTER, WICKEL, HAAR, RINGE, WELLE, FELSEN, BLATTWERK = range(1, 9)      # Verformungen
KEIN_SCHATTEN, WASSER, FAENGER, OHNE_TUSCHE, SCHAUM_AUS = 1, 2, 4, 8, 16


def _lib():
    quelle = os.path.join(ORT, 'strahl.c')
    ziel = os.path.join(tempfile.gettempdir(), f'sindbad-strahl-{os.getuid()}-{int(os.path.getmtime(quelle))}.so')
    if not os.path.exists(ziel):
        halb = f'{ziel}.{os.getpid()}'
        subprocess.run(['gcc', '-Ofast', '-march=native', '-fopenmp', '-shared', '-fPIC', '-w', quelle, '-o', halb, '-lm'], check=True)
        os.replace(halb, ziel)
    l = ctypes.CDLL(ziel)
    l.pfade.restype = ctypes.c_void_p
    l.pfade.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_float, ctypes.c_float]
    l.loesche.argtypes = [ctypes.c_void_p]
    return l


LIB = _lib()
zeiger = lambda a: a.ctypes.data_as(ctypes.c_void_p)


def rgb(c):
    if isinstance(c, str):
        c = c.lstrip('#')
        c = ''.join(x * 2 for x in c) if len(c) == 3 else c
        return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return tuple(c)


class M:
    """Material. muster siehe MUSTER; f2/f3 sind die Musterfarben, s die Dichte."""
    def __init__(self, f, muster='', f2=None, f3=None, s=1., par=0., glanz=0., leucht=0., tusche=1., schraff=1.):
        self.w = (rgb(f), rgb(f2 or f), rgb(f3 or f2 or f), MUSTER[muster], s, par, glanz, leucht, tusche, schraff)


def drehung(rot):
    """Eulerwinkel in Grad: erst z, dann x, dann y."""
    x, y, z = (math.radians(a) for a in rot)
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])


def aus_y(d):
    """Drehmatrix, die die y-Achse auf d legt."""
    d = np.array(d, float); d /= np.linalg.norm(d) + 1e-12
    h = np.array([1., 0, 0]) if abs(d[0]) < .8 else np.array([0, 0, 1.])
    x = np.cross(d, np.cross(h, d)); x /= np.linalg.norm(x)
    return np.column_stack([x, d, np.cross(x, d)])


class Szene:
    def __init__(self, B, H, fein=2, ss=1, **o):
        self.B, self.H_, self.fein, self.ss = B, H, min(fein, GROB or fein), 1 if GROB else ss
        self.prims, self.gruppen, self.mats, self.polys, self.lichter = [], [], [], [], []
        self.mi, self.T, self.S, self._g = {}, [np.eye(4)], [1.], None
        self.o = dict(ort=(0, 1.2, 6), ziel=(0, 1, 0), fov=35, ortho=0, schub=(0, 0), sonne=(-.5, .62, .75), sonnenfarbe='#fff6e0', schattenfarbe=(.5, .47, .66),
                      nebelfarbe='#cfe0e4', nebel=0, nebelstart=8, oben='#5aa7c8', mitte='#a9d3d6', unten='#f3e6c2', wolken=0, wolkenfarbe='#fff8ea',
                      gestirn=(0, 0, 0, 0), gestirnfarbe='#fff3c8', sterne=0, tuschefarbe='#1d1626', strich=.72, fern=0, schraffur=.5, hintergrund=1, seed=1, spiegel=1, auslauf=0)
        self.o.update(o)

    # ---- Aufbau
    @contextmanager
    def an(self, pos=(0, 0, 0), rot=(0, 0, 0), skal=1., m=None):
        t = np.eye(4); t[:3, :3] = (m if m is not None else drehung(rot)) * skal; t[:3, 3] = pos
        self.T.append(self.T[-1] @ t); self.S.append(self.S[-1] * skal)
        try: yield self
        finally: self.T.pop(); self.S.pop()

    @contextmanager
    def gruppe(self, art=0, k=0.):
        """Formen einer Gruppe bilden ein Objekt; mit k>0 fließen sie ineinander."""
        if self._g is not None: yield self; return                      # verschachtelt: gehört zur äußeren
        self._g, self._k = len(self.gruppen), k
        self.gruppen.append([len(self.prims), 0, art])
        try: yield self
        finally:
            self.gruppen[self._g][1] = len(self.prims) - self.gruppen[self._g][0]; self._g = None

    def welt(self, p): return (self.T[-1] @ np.array([*p, 1.]))[:3]

    def _mat(self, m):
        m = m if isinstance(m, M) else M(m)
        if m.w not in self.mi: self.mi[m.w] = len(self.mats); self.mats.append(m.w)
        return self.mi[m.w]

    def _p(self, typ, p, mat, R, pos=(0, 0, 0), rot=(0, 0, 0), mitte=(0, 0, 0), k=None, op=None, d=None, poly=None, m=None, art=0):
        if self._g is None:
            with self.gruppe(art): return self._p(typ, p, mat, R, pos, rot, mitte, k, op, d, poly, m)
        t = np.eye(4); t[:3, :3] = m if m is not None else drehung(rot); t[:3, 3] = pos
        w = self.T[-1] @ t; s = self.S[-1]
        k = self._k if k is None else k
        a = np.zeros((), PRIM); a['typ'] = typ; a['mat'] = self._mat(mat); a['skal'] = s; a['k'] = k * s
        a['op'] = {'weg': 2, 'nur': 3, None: 1 if k > 0 else 0}[op]
        a['inv'] = np.linalg.inv(w)[:3].reshape(12)
        a['p'][:len(p)] = p
        if d: a['dtyp'] = d[0]; a['d'][:len(d) - 1] = d[1:]
        a['bs'] = (*(w @ np.array([*mitte, 1.]))[:3], (R + (abs(d[1]) * 1.2 if d else 0)) * s)
        if poly is not None: a['polya'] = sum(len(q) for q in self.polys); a['polyn'] = len(poly); self.polys.append(np.array(poly, f4))
        a['gruppe'] = self._g
        self.prims.append(a)

    def ell(self, pos, r, mat, rot=(0, 0, 0), **o):
        r = (r, r, r) if np.isscalar(r) else r
        self._p(0, r, mat, max(r), pos, rot, **o)
    def box(self, pos, h, mat, rot=(0, 0, 0), rund=.01, **o): self._p(1, (*h, min(rund, min(h) * .9)), mat, math.hypot(*h), pos, rot, **o)
    def kap(self, a, b, r1, r2, mat, **o):
        """Verjüngter Stab mit runden Enden von a nach b."""
        a, b = np.array(a, float), np.array(b, float); h = max(np.linalg.norm(b - a), abs(r1 - r2) * 1.02 + 1e-3)
        self._p(2, (r1, r2, h), mat, h / 2 + max(r1, r2), a, mitte=(0, h / 2, 0), m=aus_y(b - a), **o)
    def ring(self, pos, R, r, mat, rot=(0, 0, 0), bogen=180, **o): self._p(3, (R, r, math.radians(bogen) if bogen < 180 else 9), mat, R + r, pos, rot, **o)
    def zyl(self, pos, r1, r2, h, mat, rot=(0, 0, 0), rund=.01, **o):
        """Kegelstumpf; pos ist die Mitte des Bodens, h die Höhe."""
        R = drehung(rot)
        self._p(4, (r1, r2, h / 2, min(rund, min(r1, r2, h / 2) * .9)), mat, math.hypot(h / 2, max(r1, r2)), np.array(pos) + R @ np.array([0, h / 2, 0]), rot, **o)
    def dreh(self, pos, profil, mat, rot=(0, 0, 0), rund=.0, **o):
        """Drehkörper aus Halbprofil [(r, y), …], unten nach oben, Enden werden zur Achse geschlossen."""
        q = [(0, profil[0][1])] * (profil[0][0] > 1e-4) + list(profil) + [(0, profil[-1][1])] * (profil[-1][0] > 1e-4)
        ys = [y for _, y in q]; m = (min(ys) + max(ys)) / 2
        self._p(5, (rund,), mat, max(math.hypot(r, y - m) for r, y in q) + rund, pos, rot, mitte=(0, m, 0), poly=q, **o)
    def platte(self, pos, umriss, dick, mat, rot=(0, 0, 0), rund=.0, bauch=0., weich=.4, wappen=(0, 0, 0, 0), **o):
        """Flache Form aus Umriss in x/y; bauch wölbt sie wie ein Segel."""
        u = np.array(umriss, float); m = (u.min(0) + u.max(0)) / 2
        self._p(6, (dick, rund, bauch, weich, *wappen), mat, np.linalg.norm(u - m, axis=1).max() + dick + rund + abs(bauch), pos, rot, mitte=(*m, bauch / 2), poly=u, **o)
    def bez(self, a, b, c, r0, r1, mat, flach=1., **o):
        """Schlauch entlang einer Kurve a–b–c (b ist der Zugpunkt)."""
        a, b, c = (np.array(x, float) for x in (a, b, c))
        if np.linalg.norm(a - 2 * b + c) < .02 * np.linalg.norm(c - a) + 1e-3: b = b + np.array([.017, .013, .011]) * (np.linalg.norm(c - a) + .05)
        m = (a + 2 * b + c) / 4; P = np.array([a, b, c, (a + b) / 2, (b + c) / 2])
        self._p(7, (*a, *b, *c, r0, r1, flach), mat, max(np.linalg.norm(x - m) for x in (a, c, (a + b) / 2, (b + c) / 2)) + max(r0, r1), mitte=m, **o)
    def blatt(self, a, b, c, breit, mat, dick=.008, fieder=0, **o):
        a, b, c = (np.array(x, float) for x in (a, b, c))
        if np.linalg.norm(a - 2 * b + c) < .02 * np.linalg.norm(c - a) + 1e-3: b = b + np.array([.01, .02, .013]) * (np.linalg.norm(c - a) + .05)
        m = (a + 2 * b + c) / 4
        self._p(8, (*a, *b, *c, breit, dick, fieder), mat, max(np.linalg.norm(x - m) for x in (a, c, (a + b) / 2, (b + c) / 2)) + breit * 1.2, mitte=m, **o)
    def fels(self, pos, r, mat, seed=0, rot=(0, 0, 0), flaechen=16, d=(FELSEN, .05, 2.2), **o):
        r = (r, r, r) if np.isscalar(r) else r
        d = (d[0], d[1] * min(1.5, max(r)), d[2] / max(.4, max(r)), seed * 1.7) if d else None
        self._p(9, (*r, flaechen, seed), mat, max(r) * 1.25, pos, rot, d=d, **o)
    def stein(self, pos, r, oben, unten, mat, seiten=6, kappe=0, rot=(0, 0, 0), **o): self._p(13, (r, oben, unten, seiten, kappe), mat, max(r * 1.2, oben, unten), pos, rot, **o)
    def rumpf(self, pos, L, B, H, schwung, mat, rot=(0, 0, 0), spitz=2.6, **o): self._p(10, (L, B, H, schwung, spitz), mat, math.hypot(L, max(H, schwung * 1.25), B), pos, rot, **o)
    def boden(self, pos, mat, amp=0., freq=1., art_=0, phase=0., rot=(0, 0, 0), **o): self._p(11, (amp, freq, art_, phase), mat, 1e7, pos, rot, **o)
    def zinnen(self, pos, h, mat, breit=.12, hoch=.08, rot=(0, 0, 0), **o): self._p(12, (*h, breit, hoch), mat, math.hypot(*h), pos, rot, **o)
    def licht(self, pos, farbe, weit): self.lichter.append((*self.welt(pos), *rgb(farbe), weit * self.S[-1]))
    def meer(self, y=0., hell='#4fa3a6', dunkel='#2f7f8b', schaum='#f3f7ee', amp=.08, freq=1.1, phase=0., s=1., art=0):
        with self.gruppe(WASSER | KEIN_SCHATTEN | art): self.boden((0, y, 0), M(dunkel, f2=hell, f3=schaum, s=s), amp, freq, 1, phase)

    # ---- Zeichnen
    def bild(self):
        """RGBA in Überabtastung, uint8."""
        f = self.fein * self.ss; b = np.zeros((), BLICK); o = self.o
        b['B'], b['H'], b['hoehe'] = self.B * f, self.H_ * f, self.H_
        for k in ('ort', 'ziel', 'ortho', 'schub', 'nebel', 'nebelstart', 'wolken', 'gestirn', 'sterne', 'strich', 'schraffur', 'hintergrund', 'seed', 'spiegel'): b[k] = o[k]
        for k in ('sonnenfarbe', 'schattenfarbe', 'nebelfarbe', 'oben', 'mitte', 'unten', 'wolkenfarbe', 'gestirnfarbe', 'tuschefarbe'): b[k] = rgb(o[k])
        b['fern'] = o['fern'] or 2.2 * np.linalg.norm(np.subtract(o['ort'], o['ziel'])); s = np.array(o['sonne'], float); b['sonne'] = s / np.linalg.norm(s); b['fov'] = math.radians(o['fov'])
        b['nlicht'] = len(self.lichter[:6])
        for i, l in enumerate(self.lichter[:6]): b['licht'][i] = l
        p = np.array(self.prims, PRIM); m = np.array(self.mats, MAT)
        g = np.zeros(len(self.gruppen), GRUPPE)
        for i, (a, n, art) in enumerate(self.gruppen):
            g[i]['a'], g[i]['n'], g[i]['art'] = a, n, art
            q = [x['bs'] for x in p[a:a + n] if x['op'] < 2]
            if not q: g[i]['bs'] = (0, -1e5, 0, 0); continue
            q = np.array(q); lo = (q[:, :3] - q[:, 3:]).min(0); hi = (q[:, :3] + q[:, 3:]).max(0); c = (lo + hi) / 2
            r = (np.linalg.norm(q[:, :3] - c, axis=1) + q[:, 3]).max() + p[a:a + n]['k'].max()
            g[i]['bs'] = (*c, r)
        q = np.concatenate(self.polys or [np.zeros((1, 2), f4)]).astype(f4)
        aus = np.empty((self.H_ * f, self.B * f, 4), np.uint8)
        LIB.lade(zeiger(p), len(p), zeiger(g), len(g), zeiger(m), zeiger(q), zeiger(b)); LIB.zeichne(zeiger(aus))
        if o['auslauf']:                                                               # Schaum und Schatten enden rund statt am Bildrand
            h, w = aus.shape[:2]; y, x = np.mgrid[0:h, 0:w]; u, v = (x + .5) / w * 2 - 1, (y + .5) / h; m = o['auslauf']; v = np.where(v < m, (v - m) / m, (v - m) / (1 - m)); a = np.arctan2(v, u)
            r = (np.abs(u) ** 2.6 + np.abs(v) ** 2.6) ** (1 / 2.6); g = .93 + .035 * np.sin(5 * a + o['seed']) + .025 * np.sin(11 * a + 2 * o['seed']); aus[(r > g) & (aus[..., 3] < 250)] = 0
        return aus


def vektor(bilder, B, H, fein, ss, farben=40, klein=7, glatt=3, tol=.3, titel=''):
    """Wandelt Bilder gleicher Größe mit gemeinsamer Farbtafel in SVG-Texte um."""
    farben = min(farben, 250); tafel = np.zeros((farben, 4), f4)
    alle = np.ascontiguousarray(np.concatenate([b.reshape(-1, 4) for b in bilder])) if len(bilder) > 1 else np.ascontiguousarray(bilder[0].reshape(-1, 4))
    LIB.farbtafel(zeiger(alle), len(alle), zeiger(tafel), farben, 10)
    aus = []
    for b in bilder:
        f = np.empty((H * fein, B * fein), np.int16); b = np.ascontiguousarray(b)
        LIB.zuordnen(zeiger(b), B * fein, H * fein, ss, zeiger(tafel), farben, zeiger(f))
        if klein: LIB.entflecken(zeiger(f), B * fein, H * fein, klein)
        z = LIB.pfade(zeiger(f), B * fein, H * fein, farben, glatt, tol, 10 / fein); text = ctypes.string_at(z).decode(); LIB.loesche(z)
        n = np.bincount(np.maximum(f, 0).ravel(), minlength=farben); teile = []
        for zeile in text.splitlines():
            i, d = zeile.split(' ', 1); i = int(i); c, a = tafel[i][:3], tafel[i][3] / 382.5
            h = '#%02x%02x%02x' % tuple(int(round(min(255, max(0, x)))) for x in c)
            teile.append((a > .9, -n[i], f'<path fill="{h}" stroke="{h}" d="{d}"/>' if a > .9 else f'<path fill="{h}" fill-opacity="{a:.2f}" d="{d}"/>'))
        aus.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {B} {H}" width="{B}" height="{H}"><title>{titel}</title>'
                   f'<g transform="scale(.1)" stroke-width="3" stroke-linejoin="round">' + ''.join(t[2] for t in sorted(teile)) + '</g></svg>')
    return aus


def svg(szenen, titel='', farben=40, **o):
    szenen = szenen if isinstance(szenen, (list, tuple)) else [szenen]; s = szenen[0]
    return vektor([x.bild() for x in szenen], s.B, s.H_, s.fein, s.ss, farben, titel=titel, **o)


def flach(bild, titel='', farben=8, fein=8, deck=True):
    """Flache Zeichnung (pinsel.Bild) mit exakten Farben und sauberen Kanten als SVG."""
    p = bild.pixel(fein).reshape(-1, 4).astype(np.int32); p[p[:, 3] < 128] = 0; p[p[:, 3] >= 128, 3] = 255
    v, n = np.unique(p @ np.array([1 << 16, 1 << 8, 1, 1 << 24]), return_counts=True); v = v[np.argsort(-n)][:farben]
    t = np.stack([v >> 16 & 255, v >> 8 & 255, v & 255, v >> 24], 1); r = np.empty(len(p), np.int32); g = t * [1, 1, 1, 3]
    for i in range(0, len(p), 1 << 18): q = p[i:i + (1 << 18)] * [1, 1, 1, 3]; r[i:i + (1 << 18)] = ((q[:, None] - g[None]) ** 2).sum(2).argmin(1)
    b = np.ascontiguousarray(t[r].astype(np.uint8).reshape(bild.h * fein, bild.w * fein, 4))
    return vektor([b], bild.w, bild.h, fein, 1, len(v), klein=12, glatt=3, tol=.45, titel=titel)[0]
