"""Macht aus den Modellen in assets/models/ spielfertige für die App: app/assets/modelle/*.glb

Aufruf:  python3 packages/art/spielmodelle.py [Teilname ... | --fern]     braucht zusätzlich das Paket meshoptimizer

Feste Modelle kommen aus assets/models/. Verdeckte Innenflächen, Standwasser und Unterwasserteile fallen weg,
danach wird vereinfacht. Figuren entstehen aus denselben Formeln wie ihre Bilder: Jede Grundform wird ein Knochen,
seine Lage in jeder Haltung liefert die Formel selbst. So bewegt sich das Modell genau wie die gezeichnete Figur.
"""
import ctypes, json, math, os, struct, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import meshoptimizer as mo
from meshoptimizer._loader import lib as LIB
import modell, netz, glb, dinge, modelle
import wesen as w
from modell import M, Szene, KEIN_SCHATTEN, OHNE_TUSCHE, drehung
from bausatz import *
from motive import spielwuerfel

WURZEL = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
QUELLE = os.path.join(WURZEL, 'assets', 'models'); ZIEL = os.path.join(WURZEL, 'app', 'assets', 'modelle')
TAU = 2 * math.pi


# ---------------------------------------------------------------- Netze
def linear(c):
    """glTF erwartet Eckenfarben linear, die Palette ist sRGB."""
    c = np.clip(c, 0, 1); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def vereine(prims):
    V, N, C, F, G, Z = [], [], [], [], [], []; n = 0
    for p in prims:
        V.append(p['V']); N.append(p['N']); C.append(p['C'][:, :3]); F.append(np.asarray(p['F'], np.int64) + n); n += len(p['V'])
        G.append(np.full(len(p['V']), p.get('gruppe', 0))); Z.append(np.full(len(p['V']), 1 if p['mat'] == 1 else 0))
    return dict(V=np.concatenate(V).astype(np.float32), N=np.concatenate(N).astype(np.float32), C=np.concatenate(C).astype(np.float32), F=np.concatenate(F), G=np.concatenate(G), Z=np.concatenate(Z))


def nimm(m, F):
    """Behält nur die benutzten Ecken."""
    u, inv = np.unique(F.reshape(-1), return_inverse=True)
    return {**{k: m[k][u] for k in m if k != 'F'}, 'F': inv.reshape(-1, 3)}


# Die Python-Hülle dieser Funktion vergisst eine Angabe, deshalb der direkte Aufruf nach meshoptimizer.h
_p, _n = ctypes.c_void_p, ctypes.c_size_t
LIB.meshopt_simplifyWithAttributes.argtypes = [_p, _p, _n, _p, _n, _n, _p, _n, _p, _n, _p, _n, ctypes.c_float, ctypes.c_uint, _p]; LIB.meshopt_simplifyWithAttributes.restype = _n


def verschweisse(m):
    """Fasst Ecken gleicher Lage zusammen. Nur ein zusammenhängendes Netz lässt sich sauber vereinfachen."""
    k = np.column_stack([np.round(m['V'] * 2000), m['G'], m['Z']]).astype(np.int32)
    _, erst, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); F = inv[m['F']]
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; N = np.zeros((len(erst), 3)); np.add.at(N, inv, m['N'])
    return {**{k: m[k][erst] for k in m if k != 'F'}, 'N': (N / np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]).astype(np.float32), 'F': F}


def kanten(m, grad=38):
    """Gibt Hauskanten ihre Schärfe zurück: Weicht eine Ecke zu weit von der Fläche ab, gilt dort die Flächenrichtung."""
    V, F = m['V'], m['F']; n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    ecke = F.reshape(-1); N = m['N'][ecke]; fl = np.repeat(n, 3, 0); hart = (N * fl).sum(1) < math.cos(math.radians(grad)); N = np.where(hart[:, None], fl, N)
    k = np.column_stack([ecke, np.where(hart[:, None], np.round(N * 12), 99)]).astype(np.int32); _, erst, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    return {**{k: m[k][ecke[erst]] for k in m if k not in 'FN'}, 'N': N[erst].astype(np.float32), 'F': inv.reshape(-1, 3)}


def vereinfache(m, ziel, farbe=1.6, kleines=False, fehler=.05):
    """Quadrik-Vereinfachung, die Kanten in Richtung und Farbe achtet. Ohne `kleines` dürfen lose Kleinteile ganz verschwinden."""
    m = verschweisse(m)
    if len(m['F']) > ziel:
        attr = np.ascontiguousarray(np.column_stack([m['N'] * .3, m['C'] * farbe, m['Z'][:, None]]).astype(np.float32)); gew = np.ones(attr.shape[1], np.float32)
        idx = np.ascontiguousarray(m['F'].reshape(-1).astype(np.uint32)); aus = np.zeros_like(idx); lage = np.ascontiguousarray(m['V'])
        z = lambda a: a.ctypes.data; n = LIB.meshopt_simplifyWithAttributes(z(aus), z(idx), len(idx), z(lage), len(lage), 12, z(attr), attr.shape[1] * 4, z(gew), attr.shape[1], None, ziel * 3, fehler, 0 if kleines else 8, None)
        if n > ziel * 4.5: print('nur bis %d statt %d Dreiecke vereinfacht' % (n // 3, ziel))
        m = nimm(m, aus[:n].reshape(-1, 3).astype(np.int64))
    return kanten(m)


def teile(m):
    """Nummer des zusammenhängenden Teils je Dreieck."""
    F = m['F']; p = np.arange(len(m['V']))
    while True:
        q = p.copy(); [np.minimum.at(q, F[:, i], q[F].min(1)) for i in range(3)]; q = q[q]
        if (q == p).all(): return np.unique(p[F[:, 0]], return_inverse=True)[1].reshape(-1)
        p = q


def vereinfache_teile(m, ziel, farbe=.5, wenigstens=160, fehler=.05):
    """Vereinfacht jedes Teil für sich. Sonst opfert das gemeinsame Budget kleine Kuppeln, Zinnen und Palmenstämme zuerst."""
    m = verschweisse(m); V, F = m['V'], m['F']; t = teile(m); n = np.bincount(t)
    w = np.sqrt(np.bincount(t, np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1))); lo, hi = 0., 1e7
    budget = lambda x: np.minimum(n, np.maximum(wenigstens, x * w)).astype(int)
    for _ in range(50): x = (lo + hi) / 2; lo, hi = (x, hi) if budget(x).sum() < ziel else (lo, x)
    return vereine_netze([vereinfache(nimm(m, F[t == i]), int(b), farbe, True, fehler) for i, b in enumerate(budget(lo))])


def vereine_netze(l):
    n = np.cumsum([0] + [len(m['V']) for m in l]); return {**{k: np.concatenate([m[k] for m in l]) for k in l[0] if k != 'F'}, 'F': np.concatenate([m['F'] + a for m, a in zip(l, n)])}


def abstand_kleiner(s, P, tief):
    """Welche Punkte liegen tiefer als `tief` in irgendeiner Grundform? Prüft je Form nur Punkte in ihrer Hüllkugel."""
    P = np.asarray(P, float); drin = np.zeros(len(P), bool); polys = s.polys; start = np.cumsum([0] + [len(q) for q in polys]) if polys else np.zeros(1, int)
    alle = np.concatenate(polys) if polys else None; geschnitten = {int(a['gruppe']) for a in s.prims if a['op'] == 2}
    for a in s.prims:
        art = int(s.gruppen[int(a['gruppe'])][2]) & 0xff; typ = int(a['typ'])
        if art & 6 or a['op'] == 2 or typ in (6, 8, 11) or int(a['gruppe']) in geschnitten: continue
        c, r = a['bs'][:3], float(a['bs'][3]); nah = np.nonzero(~drin & (np.abs(P - c).max(1) < r))[0]
        if not len(nah): continue
        inv = a['inv'].reshape(3, 4); q = P[nah] @ inv[:, :3].T + inv[:, 3]; poly = alle[a['polya']:a['polya'] + a['polyn']] if a['polyn'] else None
        e, _ = netz.form_sdf(typ, np.asarray(a['p'], float), poly, np.array([a['dtyp'], *a['d']], float), q)
        drin[nah[e * float(a['skal']) < -tief]] = True
    return drin


# ---------------------------------------------------------------- GLB schreiben
class Glb:
    def __init__(self): self.bin, self.n, self.bv, self.ac, self.g = [], 0, [], [], {'nodes': [], 'meshes': [], 'animations': [], 'skins': []}
    def daten(self, a, typ, komp, ziel=None, norm=False, grenzen=False):
        b = np.ascontiguousarray(a).tobytes(); pad = -len(b) % 4
        self.bv.append({'buffer': 0, 'byteOffset': self.n, 'byteLength': len(b), **({'target': ziel} if ziel else {})}); self.bin.append(b + b'\0' * pad); self.n += len(b) + pad
        e = {'bufferView': len(self.bv) - 1, 'componentType': komp, 'count': len(a), 'type': typ}
        if norm: e['normalized'] = True
        if grenzen: x = np.asarray(a).reshape(len(a), -1); e['min'], e['max'] = x.min(0).tolist(), x.max(0).tolist()
        self.ac.append(e); return len(self.ac) - 1
    def netz(self, name, m, haut=None):
        """Je Material ein Primitiv: 0 matt, 1 Metallglanz."""
        prims = []
        for z in (0, 1):
            F = m['F'][m['Z'][m['F'][:, 0]] == z]
            if not len(F): continue
            q = nimm({k: m[k] for k in m}, F); F = q['F']
            idx = np.zeros(F.size, np.uint32); mo.optimize_vertex_cache(idx, np.ascontiguousarray(F.reshape(-1).astype(np.uint32)), vertex_count=len(q['V']))
            c = np.column_stack([linear(q['C']), np.ones(len(q['C']))])
            a = {'POSITION': self.daten(q['V'].astype('<f4'), 'VEC3', 5126, 34962, grenzen=True), 'NORMAL': self.daten(q['N'].astype('<f4'), 'VEC3', 5126, 34962), 'COLOR_0': self.daten(np.round(c * 65535).astype('<u2'), 'VEC4', 5123, 34962, True)}
            if haut: a['JOINTS_0'] = self.daten(q['J'].astype('<u2'), 'VEC4', 5123, 34962); a['WEIGHTS_0'] = self.daten(q['W'].astype('<f4'), 'VEC4', 5126, 34962)
            i = self.daten(idx.astype('<u2') if len(q['V']) < 65536 else idx.astype('<u4'), 'SCALAR', 5123 if len(q['V']) < 65536 else 5125, 34963)
            prims.append({'attributes': a, 'indices': i, 'material': z})
        self.g['meshes'].append({'name': name, 'primitives': prims}); return len(self.g['meshes']) - 1
    def schreibe(self, pfad, wurzeln):
        g = {k: v for k, v in self.g.items() if v}
        g.update(asset={'version': '2.0', 'generator': 'packages/art/spielmodelle.py'}, scene=0, scenes=[{'nodes': wurzeln}], accessors=self.ac, bufferViews=self.bv, buffers=[{'byteLength': self.n}],
                 materials=[{'name': 'matt', 'doubleSided': True, 'pbrMetallicRoughness': {'metallicFactor': 0., 'roughnessFactor': .9}}, {'name': 'glanz', 'doubleSided': True, 'pbrMetallicRoughness': {'metallicFactor': .55, 'roughnessFactor': .32}}])
        js = json.dumps(g, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); bn = b''.join(self.bin); os.makedirs(os.path.dirname(pfad), exist_ok=True)
        with open(pfad, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(bn)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(bn), 0x004E4942) + bn)
        return os.path.getsize(pfad)


# ---------------------------------------------------------------- Feste Modelle
FEST = {'spielplan/stadt-basra': 52000, 'spielplan/stadt-ayr': 34000, 'spielplan/stadt-bur': 36000, 'spielplan/stadt-nhill': 34000, 'spielplan/stadt-souan': 36000,
        **{'spielplan/hafen-klein-%d' % i: 10000 for i in range(1, 7)}, **{'spielplan/insel-gelb-%d' % i: 9000 for i in range(1, 7)}, **{'spielplan/insel-gruen-%d' % i: 4200 for i in range(1, 13)},
        **{'spielplan/insel-piraten-%d' % i: 6500 for i in range(1, 5)}, **{'spielplan/insel-' + n: 5000 for n in ('spinne', 'riese', 'geist', 'seeschlange', 'vulkan-1', 'vulkan-2')},
        'spielplan/hoehle-diebe': 9000, 'spielplan/hoehle-piraten': 9000, **{'spielplan/dschungel-%d' % i: 1700 for i in range(1, 5)}, **{'spielplan/palmen-%d' % i: 520 * i + 200 for i in range(1, 5)},
        **{'spielplan/busch-%d' % i: 260 for i in range(1, 4)}, **{'spielplan/kaktus-%d' % i: 420 for i in range(1, 3)}, **{'spielplan/klippe-%d' % i: 400 for i in range(1, 5)}, **{'spielplan/seefels-%d' % i: 420 for i in range(1, 4)},
        'spielplan/karawane': 5200, 'spielplan/zelte': 2400, 'spielplan/oase': 3600, 'spielplan/ruine': 3200, 'spielplan/duene': 300, 'spielplan/steg': 900, 'spielplan/wal': 1900, 'spielplan/fische': 1500, 'spielplan/fund': 2600,
        **{'spielplan/schiff-' + n: 9000 for n in ('stern', 'halbmond', 'kreuz', 'rad', 'kralle', 'totenkopf')}, **{'trophaeen/' + n: 6000 for n in ('spinne', 'riese', 'geist', 'seeschlange', 'pirat')},
        **{'waren/%s-1' % n: 500 for n in ('perle', 'diamant', 'elfenbein', 'ambra')}, 'effekte/schatz': 4200}


def fest(key):
    objekte, extras, _ = glb.lese(os.path.join(QUELLE, key + '.glb')); prims = [p for o in objekte if not o['extras'].get('wasser') and not o['extras'].get('nur_boden') for p in o['prims'] if p['mat'] != 2]
    m = vereine(prims); vorher = len(m['F']); s = modelle.baue_szene(key, extras['bildnummer'] - 1)
    weg = abstand_kleiner(s, m['V'], .012)
    if key.startswith('spielplan/'): weg |= m['V'][:, 1] < -.14                # liegt unter Wasser oder im Boden
    return vereinfache_teile(nimm(m, m['F'][~weg[m['F']].all(1)]), FEST[key]), vorher


# ---------------------------------------------------------------- Neue feste Modelle
def neu(name):
    s = Szene(64, 64)
    if name == 'wuerfel': spielwuerfel(s, (0, 0, 0), .5, oben=1); return s, 2600                                           # +y 1, −y 6, +z 2, −z 5, +x 4, −x 3
    if name == 'laterne': laterne(s, (0, 0, 0), 1.); return s, 3000
    if name == 'truhe':
        truhe(s, (0, 0, 0), .5, (0, 0, 0), 70, fuell=GOLD); return s, 3400
    if name == 'muenzen': goldhaufen(s, (0, 0, 0), .8, 34, 3); return s, 2600
    if name == 'muenze': muenze(s, (0, 0, 0), .5); return s, 220
    if name == 'becher':
        s.dreh((0, 0, 0), [(.3, 0), (.32, .04), (.08, .1), (.07, .42), (.3, .62), (.36, .95), (.33, .95), (.26, .66), (.02, .52)], M(GOLD, 'brokat', f2='#a86f1c', s=9, glanz=.7)); return s, 1400
    if name == 'zirkel':                                                       # Stechzirkel des Navigators
        g = M(GOLD, glanz=.7); st = M('#b9c2c8', glanz=.7)
        for x in (1, -1): s.kap((x * .02, .06, 0), (x * .3, .06, .75), .05, .035, g); s.kap((x * .3, .06, .75), (x * .5, .06, 1.35), .03, .006, st)
        s.zyl((0, 0, 0), .11, .11, .12, g, rund=.03); s.kap((0, .06, -.05), (0, .06, -.3), .035, .05, g); return s, 1400
    if name == 'kompass':
        g = M(GOLD, glanz=.7)
        s.zyl((0, 0, 0), .8, .86, .3, g, rund=.05); s.zyl((0, .29, 0), .7, .7, .03, '#f1e4c3'); s.ring((0, .33, 0), .76, .06, M('#f5d368', 'ringe', f2='#c98f2a', s=6, glanz=.6))
        for i in range(8): a = i * math.pi / 4; l = .56 if i % 2 == 0 else .36; s.stein((math.sin(a) * l * .5, .325, math.cos(a) * l * .5), .1, .02, .01, ('#2f5f8a', '#b8323a')[i % 2], 4, rot=(0, i * 45, 0))
        s.kap((0, .36, -.5), (0, .36, .02), .012, .05, '#c2272f'); s.kap((0, .36, .02), (0, .36, .5), .05, .012, '#f3ead2'); s.ell((0, .37, 0), .05, g); return s, 3000
    if name == 'rolle':                                                        # eingerolltes Ende der Seekarte
        s.kap((-1, .2, 0), (1, .2, 0), .2, .2, M('#e6cf9c', 'streifen', f2='#d9bd84', s=1.4)); [s.kap((x * .98, .2, 0), (x * 1.12, .2, 0), .11, .09, HOLZ_DUNKEL) for x in (1, -1)]; [s.ell((x * 1.16, .2, 0), .13, M(GOLD, glanz=.6)) for x in (1, -1)]; return s, 1200
    if name == 'wolke':
        r = random.Random(4)
        with s.gruppe(k=.5): [s.ell((r.uniform(-1.5, 1.5), r.uniform(-.12, .3), r.uniform(-.6, .6)), (r.uniform(.5, .95), r.uniform(.32, .55), r.uniform(.45, .7)), '#ffffff') for _ in range(9)]
        return s, 900
    if name == 'boje':                                                         # Seezeichen auf freien Feldern
        s.zyl((0, -.2, 0), .34, .26, .42, M(ROT, 'streifen', f2='#f3ead2', s=2.6), rund=.05); s.kap((0, .2, 0), (0, .85, 0), .04, .03, HOLZ_DUNKEL); s.ell((0, .9, 0), .1, M(GOLD, glanz=.6)); return s, 700
    raise KeyError(name)


NEU = ('wuerfel', 'laterne', 'truhe', 'muenzen', 'muenze', 'becher', 'zirkel', 'kompass', 'rolle', 'wolke', 'boje')


def netz_der_gruppen(s):
    """Wie netze_der_szene, merkt sich aber zu jeder Ecke ihre Gruppe."""
    alle = s.prims; prims = []
    for g in sorted({int(a['gruppe']) for a in alle}):
        if int(s.gruppen[g][2]) & 6: continue
        s.prims = [a for a in alle if int(a['gruppe']) == g]; s._familien, s._labels = {}, {}
        for o in netz.netze_der_szene(s, 'teil')[0]: prims += [dict(p, gruppe=g) for p in o['prims']]
    s.prims = alle; return vereine(prims)


# ---------------------------------------------------------------- Skelett
def kleinste_drehung(a, b):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); v = np.cross(a, b); c = float(a @ b)
    if c < -.9999: q = np.cross(a, (1, 0, 0) if abs(a[0]) < .8 else (0, 1, 0)); q /= np.linalg.norm(q); return 2 * np.outer(q, q) - np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)


class Mitschrift(Szene):
    """Merkt sich zu jeder Grundform den Rahmen, in dem sie steht, getrennt von ihrer eigenen Lage."""
    def __init__(self): super().__init__(64, 64); self.rahmen = []
    def _p(self, typ, p, mat, R, *a, **k):
        n = len(self.prims); super()._p(typ, p, mat, R, *a, **k)
        if len(self.prims) == n + 1 and len(self.rahmen) == n: self.rahmen.append(self.T[-1].copy())


BEZ, BLATT, KAP, ELL = 7, 8, 2, 0


def knochen_einer_form(a, T, ref=None):
    """Lage der Knochen einer Grundform als Liste (Ort, Drehung, Streckung). ref ist dieselbe Form in der Grundhaltung."""
    s = np.linalg.norm(T[:3, 0]); RT = T[:3, :3] / s; typ = int(a['typ']); p = np.asarray(a['p'], float); ort = lambda q: T[:3, :3] @ q + T[:3, 3]
    lage = np.linalg.inv(np.vstack([a['inv'].reshape(3, 4), [0, 0, 0, 1]]).astype(float)); innen = np.linalg.inv(T) @ lage
    if typ in (BEZ, BLATT):
        A, B, C = p[:3], p[3:6], p[6:9]; n = 5 if typ == BEZ else 2; aus = []; R = None
        for u in np.linspace(0, 1, n):
            q = A * (1 - u) ** 2 + 2 * B * u * (1 - u) + C * u * u; t = (B - A) * (1 - u) + (C - B) * u
            if R is None: R = kleinste_drehung(np.array((0, 1., 0)), t) if ref is None else kleinste_drehung(ref['p'][3:6].astype(float) - ref['p'][:3], t) @ kleinste_drehung(np.array((0, 1., 0)), ref['p'][3:6].astype(float) - ref['p'][:3])
            else: R = kleinste_drehung(vor, t) @ R
            vor = t; aus.append((ort(q), RT @ R, np.ones(3) * s))
        return aus
    R = innen[:3, :3] / np.linalg.norm(innen[:3, 0]); streck = np.ones(3)
    if typ == KAP:
        y = R[:, 1]
        if ref is not None: ri = ref['R']; R = kleinste_drehung(ri[:, 1], y) @ ri; streck = np.array((1, p[2] / ref['p'][2], 1))
    elif typ == ELL and ref is not None: streck = p[:3] / ref['p'][:3]
    return [(ort(innen[:3, 3]), RT @ R, streck * s)]


def innen_drehung(a, T):
    innen = np.linalg.inv(T) @ np.linalg.inv(np.vstack([a['inv'].reshape(3, 4), [0, 0, 0, 1]]).astype(float)); return innen[:3, :3] / np.linalg.norm(innen[:3, 0])


def quat(R):
    m = R; t = np.trace(m)
    if t > 0: r = math.sqrt(1 + t) * 2; q = ((m[2, 1] - m[1, 2]) / r, (m[0, 2] - m[2, 0]) / r, (m[1, 0] - m[0, 1]) / r, r / 4)
    else:
        i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3; r = math.sqrt(max(1e-12, 1 + m[i, i] - m[j, j] - m[k, k])) * 2; q = [0] * 4
        q[i] = r / 4; q[j] = (m[j, i] + m[i, j]) / r; q[k] = (m[k, i] + m[i, k]) / r; q[3] = (m[k, j] - m[j, k]) / r
    q = np.array(q); return q / np.linalg.norm(q)


def matrix(o, R, S): t = np.eye(4); t[:3, :3] = R * S; t[:3, 3] = o; return t


def anteile(s, m, ids):
    """Wie stark jede Grundform an jeder Ecke zieht: nach Abstand innerhalb der eigenen Gruppe, entlang von Kurven anteilig."""
    alle = np.concatenate(s.polys) if s.polys else None; W = np.zeros((len(m['V']), max(max(k) for k in ids.values()) + 1)); V = m['V'].astype(float)
    for g in np.unique(m['G']):
        ecken = np.nonzero(m['G'] == g)[0]; formen = [i for i in ids if int(s.prims[i]['gruppe']) == g]; D, T = [], []
        for i in formen:
            a = s.prims[i]; inv = a['inv'].reshape(3, 4); q = V[ecken] @ inv[:, :3].T + inv[:, 3]; poly = alle[a['polya']:a['polya'] + a['polyn']] if a['polyn'] else None
            e, _ = netz.form_sdf(int(a['typ']), np.asarray(a['p'], float), poly, np.zeros(5), q); D.append(e * float(a['skal']))
            T.append(netz.bezier_abstand(q, *np.asarray(a['p'], float)[:9].reshape(3, 3))[1] if int(a['typ']) in (BEZ, BLATT) else None)
        D = np.array(D); k = max(.012, max(float(s.prims[i]['k']) for i in formen) * .4); L = np.exp(-np.clip((D - D.min(0)) / k, 0, 40)); L /= L.sum(0)
        for i, l, t in zip(formen, L, T):
            n = len(ids[i])
            if t is None: W[ecken, ids[i][0]] += l
            else:
                x = np.clip(t, 0, 1) * (n - 1); j = np.minimum(x.astype(int), n - 2); f = x - j
                W[ecken, np.array(ids[i])[j]] += l * (1 - f); W[ecken, np.array(ids[i])[j + 1]] += l * f
    return W


def gleiche_formen(a, b):
    """Anfang und Ende, in denen zwei Haltungen dieselben Formen benutzen. Dazwischen liegt etwa das Auge, offen oder zu."""
    zeichen = lambda s: [(int(p['typ']), int(p['op']), s.mats[int(p['mat'])][0]) for p in s.prims]; x, y = zeichen(a), zeichen(b)
    if len(x) == len(y): return len(x), 0
    v = 0
    while v < min(len(x), len(y)) and x[v] == y[v]: v += 1
    h = 0
    while h < min(len(x), len(y)) - v and x[-1 - h] == y[-1 - h]: h += 1
    return v, h


def skelett(name, stelle, ablaeufe, ziel, zusatz=None, gleich=4e-3):
    """stelle(**haltung) baut die Figur, ablaeufe: Name -> (Dauer, Schleife, [Haltung, …]) in gleichen Abständen."""
    def baue(h):
        s = Mitschrift(); stelle(s, **h); return s
    grund = baue({}); zeiten = {n: [baue(h) for h in l] for n, (_, _, l) in ablaeufe.items()}
    andere = next((s for l in zeiten.values() for s in reversed(l) if len(s.prims) != len(grund.prims)), None)
    # Quellen: Grundhaltung und, falls Formen wechseln, der abweichende Block der anderen Haltung
    v, h = gleiche_formen(grund, andere) if andere else (len(grund.prims), 0); n0 = len(grund.prims)
    formen = [(grund, i) for i in range(n0)] + ([(andere, i) for i in range(v, len(andere.prims) - h)] if andere else [])

    def finde(s, f):
        """Dieselbe Form in Haltung s, sonst None."""
        q, i = formen[f]
        if q is grund:
            if len(s.prims) == n0: return i
            return i if i < v else len(s.prims) - (n0 - i) if i >= n0 - h else None
        return i if len(s.prims) == len(q.prims) else None

    netze = []
    for q, wahl in ((grund, range(n0)), (andere, range(v, len(andere.prims) - h) if andere else ())):
        if not len(wahl): continue
        gruppen = {int(q.prims[i]['gruppe']) for i in wahl}; m = netz_der_gruppen(q); m = nimm(m, m['F'][np.isin(m['G'][m['F'][:, 0]], list(gruppen))]); netze.append((q, wahl, m))
    summe = sum(len(m['F']) for _, _, m in netze); fertig = []; ref = {}
    alle_posen = [('ruhend', grund)] + [(n, s) for n, l in zeiten.items() for s in l]
    knochen = []; bind = []                                                    # je Knochen seine Lage in allen Posen
    for f, (q, i) in enumerate(formen):
        a = q.prims[i]; T = q.rahmen[i]; r = {'p': np.asarray(a['p'], float), 'R': innen_drehung(a, T)}; ruhig = knochen_einer_form(a, T, None if int(a['typ']) in (BEZ, BLATT) else r)
        bahnen = [[] for _ in ruhig]
        for _, s in alle_posen:
            j = finde(s, f)
            if j is None: [b.append(None) for b in bahnen]
            else: [b.append(x) for b, x in zip(bahnen, knochen_einer_form(s.prims[j], s.rahmen[j], r))]
        ref[f] = list(range(len(knochen), len(knochen) + len(ruhig))); knochen += bahnen; bind += [matrix(*x) for x in ruhig]
    # Eine Form, die in einer Haltung fehlt, schrumpft am Ort ihrer Vorgängerin auf nichts
    n_bild = len(alle_posen); lage = np.zeros((len(knochen), n_bild, 4, 4))
    for b, bahn in enumerate(knochen):
        anker_ = next(i for i, x in enumerate(bahn) if x is not None)
        for k, x in enumerate(bahn): lage[b, k] = matrix(*x) if x is not None else matrix(bahn[anker_][0], bahn[anker_][1], np.full(3, 1e-4))
    bewegung = lage @ np.linalg.inv(np.array(bind))[:, None]
    # Knochen mit gleicher Bewegung sind einer
    neu_, vertreter = np.zeros(len(knochen), int), []
    for b in range(len(knochen)):
        t = next((i for i, c in enumerate(vertreter) if np.abs(bewegung[b] - bewegung[c]).max() < gleich), None)
        if t is None: t = len(vertreter); vertreter.append(b)
        neu_[b] = t
    for q, wahl, m in netze:
        m = vereinfache_teile(m, max(200, round(ziel * len(m['F']) / summe)), 1.6, 60); f0 = 0 if q is grund else n0 - v
        ids = {i: ref[i if q is grund else n0 + i - v] for i in wahl}; W = anteile(q, m, {i: k for i, k in ids.items() if q.prims[i]['op'] != 2})  if q is grund else anteile_ab(q, m, ids)
        W2 = np.zeros((len(W), len(vertreter))); np.add.at(W2.T, neu_[:W.shape[1]] if q is grund else neu_[min(min(k) for k in ids.values()):][:W.shape[1]], W.T)
        J = np.argsort(-W2, 1)[:, :4]; G = np.take_along_axis(W2, J, 1); G[G < .02] = 0; G /= G.sum(1, keepdims=True); m['J'], m['W'] = J, G; fertig.append(m)
    n = 0
    ganz = {k: np.concatenate([m[k] for m in fertig]) for k in fertig[0] if k != 'F'}; F = []
    for m in fertig: F.append(m['F'] + n); n += len(m['V'])
    ganz['F'] = np.concatenate(F); K = len(vertreter)
    K, extra = zusatz(ganz, grund, K, ablaeufe) if zusatz else (K, None)
    g = Glb(); mi = g.netz(name, ganz, True); nodes = g.g['nodes']
    nodes.append({'name': name, 'mesh': mi, 'skin': 0})
    for b in range(K): nodes.append({'name': 'k%d' % b})
    nodes.append({'name': 'skelett', 'children': list(range(1, K + 1))}); wurzel = len(nodes) - 1
    nodes.append({'name': name + '-figur', 'children': [0, wurzel]})
    # Der Knochen ruht im Ursprung der Bindung: seine Lage ist die reine Bewegung ab der Grundhaltung um den Bindungsort
    orte = np.array([bind[c][:3, 3] for c in vertreter] + [e['ort'] for e in extra or []]); achsen = np.array([np.eye(3)] * len(vertreter) + [e.get('achsen', np.eye(3)) for e in extra or []])
    ibm = np.array([np.linalg.inv(matrix(o, R, 1)) for o, R in zip(orte, achsen)])
    g.g['skins'].append({'joints': list(range(1, K + 1)), 'skeleton': wurzel, 'inverseBindMatrices': g.daten(ibm.transpose(0, 2, 1).reshape(-1, 16).astype('<f4'), 'MAT4', 5126)})
    k0 = 1
    for ablauf, (dauer, schleife, l) in ablaeufe.items():
        nb = len(l); auswahl = list(range(k0, k0 + nb)); k0 += nb
        zeit = np.linspace(0, dauer, nb + 1 if schleife else nb).astype('<f4'); auswahl += auswahl[:1] if schleife else []
        ein = g.daten(zeit, 'SCALAR', 5126, grenzen=True); sampler, kanal = [], []

        def spur(b, pfad, werte, ruhe_wert):
            if np.abs(werte - ruhe_wert).max() < 1e-4 and np.abs(werte - werte[0]).max() < 1e-4 and pfad == 'scale': return
            sampler.append({'input': ein, 'output': g.daten(werte.astype('<f4'), 'VEC4' if pfad == 'rotation' else 'VEC3', 5126), 'interpolation': 'LINEAR'}); kanal.append({'sampler': len(sampler) - 1, 'target': {'node': b + 1, 'path': pfad}})
        for b, c in enumerate(vertreter):
            B = bewegung[c][auswahl]; o = np.einsum('kij,j->ki', B[:, :3, :3], bind[c][:3, 3]) + B[:, :3, 3]; Q, S = [], []
            for x in B[:, :3, :3]:
                # Streckung liegt in den Achsen der Bindung; für fast gleichmäßige Streckung genügt die polare Zerlegung
                U, sg, Vt = np.linalg.svd(x); R = U @ Vt
                if np.linalg.det(R) < 0: R = U @ np.diag((1, 1, -1)) @ Vt
                P = R.T @ x; Q.append(quat(R)); S.append(np.clip(np.diag(P), 1e-4, None))
            for i in range(1, len(Q)):
                if Q[i] @ Q[i - 1] < 0: Q[i] = -Q[i]
            spur(b, 'translation', o, orte[b]); spur(b, 'rotation', np.array(Q), np.array((0, 0, 0, 1.))); spur(b, 'scale', np.array(S), np.ones(3))
        for j, e in enumerate(extra or []):
            b = len(vertreter) + j; o, q, sk = e['bahn'](ablauf, len(auswahl)); spur(b, 'translation', o, orte[b]); spur(b, 'rotation', q, np.array((0, 0, 0, 1.))); spur(b, 'scale', sk, np.ones(3))
        g.g['animations'].append({'name': ablauf, 'samplers': sampler, 'channels': kanal})
    for b in range(K): nodes[b + 1].update(translation=orte[b].tolist(), rotation=quat(achsen[b]).tolist())
    return g, [len(nodes) - 1], ganz, K, summe


def anteile_ab(q, m, ids):
    """Wie anteile, aber die Knochennummern beginnen bei der kleinsten des Blocks."""
    klein = min(min(k) for k in ids.values()); return anteile(q, m, {i: [x - klein for x in k] for i, k in ids.items() if q.prims[i]['op'] != 2})


# ---------------------------------------------------------------- Figuren
def _kreis(n, **fest): return [dict(fest, t=TAU * i / n) for i in range(n)]
def _bahn(n, fn): return [fn(i / (n - 1)) for i in range(n)]
_schlag = dinge._schlag; _aus = lambda t: 1 - (1 - t) ** 2


def spinne(s, t=0., hieb=0., fall=0.):
    with s.an((0, 0, .9 * hieb)): w.spinne(s, t, hieb, fall)
def riese(s, t=0., hieb=0., fall=0.):
    with s.an((0, 0, .5 * hieb)): w.riese(s, t, hieb, fall)
def geist(s, t=0., hieb=0., fall=0.): w.geist(s, t, hieb, min(fall, .84))
def seeschlange(s, t=0., hieb=0., fall=0.):
    with s.an((0, 0, -.35), (0, 90, 0)): w.seeschlange(s, t, hieb, fall)
def pirat(s, t=0., hieb=0., fall=0.):
    with s.an((0, 0, .5 * hieb), (0, 0, 0), 1.25): w.pirat(s, t, hieb, fall)
def kumpan(s, t=0., hieb=0., fall=0.):
    f = fall; u = np.array([-.34 - .1 * f, 1.0 + .2 * hieb + .62 * f, .3 + .08 * hieb - .15 * f]); st = (-.1, 1, .45 + .5 * max(hieb, 0))
    p = mensch(s, (0, 0, 0), 0, 1.15, hemd='#5f7a8a', hose='#6a4a3a', schaerpe=ROT, hut='tuch', hutfarbe='#3f7a4a', bart='schnurr', handR=u, haltR=st, greifR=1 - .9 * f, handL=(.4 + .06 * f, .9 + .72 * f, .12 - .05 * f), greifL=.45 - .35 * f, ellR=(-.6, -.3, -.5), ellL=(.6, -.3, -.5), brauen=1 - 2 * f, augen='schmal', huefte=(0, .9 + .012 * math.sin(t + 1), 0))
    saebel(s, p['h-1'], np.array(st), .5)
def moewe(s, t=0., f='#f4f1ea', f2='#9aa4ad'): w.vogel(s, spann=1.7, schlag=.55 * math.sin(t), f=f, f2=f2, kopff=f, schnabel='#e8a53a', raub=False, hals=.2, klaue=False, schwanz=.8)
def taube(s, t=0.): w.taube(s, t)


def kapitaen(s, farbe, t):
    k = dict(dinge.KAPITAENE[farbe]); k.pop('mund', None)
    mensch(s, (-1.18, 1.2, 0), 90, .5, hose='#3a2f3c', schaerpe=GOLD, handL=(.42, 1.0, .35), handR=(-.3, .95 + .02 * math.sin(t), .3), huefte=(0, .92 + .012 * math.sin(t), 0), kopfdreh=(0, 14 * math.sin(t), 0), kopfgross=1.25, **k)


def feluke(farbe):
    f, wf, _ = dinge.SEGEL[farbe]
    def stelle(s, t=0., anker=0.):
        with s.an((0, 0, 0), (0, -90, 0)):
            dhau(s, (0, 0, 0), (0, 0, 0), 1., segel=f, flagge=f if farbe != 'weiss' else ROT, wappen=2, wappenfarbe=wf, bauch=.42); kapitaen(s, farbe, t); laterne(s, (-1.62, 1.18, 0), .28)
    return stelle


A_, B_ = np.array((-1.45, 1.35, .1)), np.array((1.35, 3.25, .1)); DREH = drehung((0, -90, 0))


def tuch(m, s, K, ablaeufe):
    """Zusatzknochen fürs Schiff: Das Segel bläht sich und wird zur Rah gerafft, die Flagge weht."""
    segel, flagge = [i for i, a in enumerate(s.prims) if int(a['typ']) == 6 and s.gruppen[int(a['gruppe'])][2] >> 8 == 0][:2]; alle = np.concatenate(s.polys)
    V = m['V'].astype(float); W = np.zeros((len(V), K + 5)); np.put_along_axis(W, m['J'], m['W'], 1); a = s.prims[segel]
    e = m['G'] == int(a['gruppe']); inv = a['inv'].reshape(3, 4); q = V[e] @ inv[:, :3].T + inv[:, 3]; tief = netz.poly2(alle[a['polya']:a['polya'] + a['polyn']].astype(float), q[:, 0], q[:, 1]); b = netz.stufe(0, 1, np.clip(-tief / a['p'][3], 0, 1))
    W[e] = 0; W[e, K] = 1 - b; W[e, K + 1] = b
    a = s.prims[flagge]; e = m['G'] == int(a['gruppe']); inv = a['inv'].reshape(3, 4); x = np.clip((V[e] @ inv[:, :3].T + inv[:, 3])[:, 0] / .58, 0, 1) * 2; j = np.minimum(x.astype(int), 1); z = np.nonzero(e)[0]
    W[e] = 0; W[z, K + 2 + j] = 1 - (x - j); W[z, K + 3 + j] = x - j
    J = np.argsort(-W, 1)[:, :4]; m['J'], m['W'] = J, np.take_along_axis(W, J, 1)
    rah = (B_ - A_) / np.linalg.norm(B_ - A_); quer = np.cross((0, 0, 1.), rah); R = DREH @ np.column_stack([rah, quer, (0, 0, 1.)]); mitte = DREH @ ((A_ + B_) / 2); wind = DREH @ np.array((0, 0, 1.)); Q = quat(R)
    n = lambda k: np.linspace(0, TAU, k)

    def segelbahn(bauch):
        def bahn(ablauf, k):
            # Raffen ist eine Stauchung quer zur Rah, deshalb steht der Knochen in deren Richtung.
            t = n(k); zu = ablauf == 'anker'; o = np.tile(mitte, (k, 1)) + ((.10 * np.sin(t))[:, None] * wind * bauch if not zu else -wind * .34 * bauch); return o, np.tile(Q, (k, 1)), np.tile((1, .07 if zu else 1, 1.), (k, 1))
        return bahn
    def flaggenbahn(i):
        fuss = DREH @ np.array((.35 + .29 * i, 3.1 + .15, 0.))
        def bahn(ablauf, k):
            t = n(k); staerke = .5 if ablauf == 'anker' else 1.; o = np.tile(fuss, (k, 1)) + (staerke * .09 * i * np.sin(2 * t - 1.3 * i))[:, None] * wind; winkel = staerke * .5 * (i > 0) * np.cos(2 * t - 1.3 * i); q = np.column_stack([0 * t, np.sin(winkel / 2), 0 * t, np.cos(winkel / 2)]); return o, q, np.ones((k, 3))
        return fuss, bahn
    extra = [{'ort': mitte, 'achsen': R, 'bahn': segelbahn(0)}, {'ort': mitte, 'achsen': R, 'bahn': segelbahn(1)}] + [dict(zip(('ort', 'bahn'), flaggenbahn(i))) for i in range(3)]
    return K + 5, extra


BILDER = dict(ruhe=(3.6, True, _kreis(16)), angriff=(1.15, False, _bahn(22, lambda t: dict(hieb=max(-.2, _schlag(t))))), besiegt=(1.5, False, _bahn(24, lambda t: dict(fall=_aus(t)))))
FIGUREN = {'spinne': (spinne, BILDER, 11000), 'riese': (riese, BILDER, 12000), 'geist': (geist, BILDER, 13000), 'seeschlange': (seeschlange, BILDER, 12000), 'pirat': (pirat, BILDER, 14000), 'kumpan': (kumpan, BILDER, 9000),
           'moewe': (moewe, dict(flug=(.9, True, _kreis(12))), 1400, .12), 'taube': (taube, dict(flug=(.6, True, _kreis(12))), 2600, .05)}
SCHIFFE = {'feluke-' + f: f for f in dinge.SEGEL}
SCHIFFSBILDER = dict(fahrt=(2.4, True, _kreis(16)), anker=(4.8, True, _kreis(16)))


# ---------------------------------------------------------------- Lauf
def arbeite(name):
    t0 = time.time(); ziel = os.path.join(ZIEL, name.split('/')[-1] + '.glb')
    if name in FEST or name in NEU:
        if name in FEST: m, vorher = fest(name); kurz = name.split('/')[-1] if not name.startswith('trophaeen/') else 'trophaee-' + name.split('/')[-1]
        else: s, n = neu(name); m = netz_der_gruppen(s); vorher = len(m['F']); weg = abstand_kleiner(s, m['V'], .01); m = vereinfache(nimm(m, m['F'][~weg[m['F']].all(1)]), n); kurz = name
        ziel = os.path.join(ZIEL, kurz + '.glb'); g = Glb(); g.g['nodes'].append({'name': kurz, 'mesh': g.netz(kurz, m)}); wurzeln = [0]; K = 0
    else:
        kurz = name
        if name in SCHIFFE: g, wurzeln, m, K, vorher = skelett(name, feluke(SCHIFFE[name]), SCHIFFSBILDER, 15000, tuch)
        else: fn, bilder, n, *gleich = FIGUREN[name]; g, wurzeln, m, K, vorher = skelett(name, fn, bilder, n, None, *gleich)
    return name, vorher, len(m['F']), len(m['V']), K, g.schreibe(ziel, wurzeln), time.time() - t0


def lese_spielmodell(pfad):
    """Liest eine fertige Datei zurück: Netz, Knoten und Haut."""
    b = open(pfad, 'rb').read(); n, = struct.unpack('<I', b[12:16]); g = json.loads(b[20:20 + n]); art = {5126: '<f4', 5125: '<u4', 5123: '<u2'}; breit = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
    def feld(i): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; k = breit[a['type']]; return np.frombuffer(b, art[a['componentType']], a['count'] * k, 28 + n + v['byteOffset']).reshape(-1, k)
    teile_ = []
    for z, p in ((p['material'], p) for m in g['meshes'] for p in m['primitives']):
        a = p['attributes']; c = feld(a['COLOR_0'])[:, :3] / 65535.; V = feld(a['POSITION']); gelenkig = 'JOINTS_0' in a
        J, W = (feld(a['JOINTS_0']), feld(a['WEIGHTS_0'])) if gelenkig else (np.zeros((len(V), 4), int), np.zeros((len(V), 4)))
        teile_.append(dict(V=V.astype(np.float32), N=feld(a['NORMAL']).astype(np.float32), C=np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055).astype(np.float32), F=feld(p['indices']).reshape(-1, 3).astype(np.int64),
                           G=J[np.arange(len(V)), W.argmax(1)] if gelenkig else np.zeros(len(V), int), Z=np.full(len(V), z), J=J, W=W))
    haut = None
    if g.get('skins'): q = g['skins'][0]; haut = dict(knoten=g['nodes'], wurzeln=g['scenes'][0]['nodes'], gelenke=q, bind=feld(q['inverseBindMatrices']))
    return vereine_netze(teile_), haut


def fernfassungen(name):
    """Gröbere Netze für den Blick aus der Ferne. Jedes Teil wird für sich vereinfacht, damit Masten, Türme und Federn bleiben.
    Haut und Knochen sind dieselben, deshalb kann die App das Netz im laufenden Spiel tauschen."""
    m, haut = lese_spielmodell(os.path.join(ZIEL, name + '.glb')); voll = len(m['F']); stufen = [voll]
    # Figuren bewegen sich, dort fällt ein fehlendes Teil auf: nur eine, feine Stufe
    ziele = [('fern', voll // 4, 40, .05)] if haut or 2500 <= voll < 6000 else [('mittel', voll // 4, 40, .05), ('fern', voll // 14, 14, .12)] if voll >= 6000 else []
    for kurz, ziel, wenigstens, fehler in ziele:
        q = vereinfache_teile(m, ziel, .5, wenigstens, fehler)
        if len(q['F']) > .7 * stufen[-1]: continue                              # lohnt nicht
        g = Glb(); netz_ = g.netz(name, q, haut)
        if haut: g.g['nodes'] = haut['knoten']; g.g['skins'] = [{**haut['gelenke'], 'inverseBindMatrices': g.daten(haut['bind'].astype('<f4'), 'MAT4', 5126)}]
        else: g.g['nodes'].append({'name': name, 'mesh': netz_})
        g.schreibe(os.path.join(ZIEL, '%s-%s.glb' % (name, kurz)), haut['wurzeln'] if haut else [0]); stufen.append(len(q['F']))
    if len(stufen) == 2 and len(ziele) == 2: os.replace(os.path.join(ZIEL, name + '-mittel.glb'), os.path.join(ZIEL, name + '-fern.glb')) if os.path.exists(os.path.join(ZIEL, name + '-mittel.glb')) else None
    return name, stufen, round(float(np.linalg.norm(m['V'].max(0) - m['V'].min(0)) / 2), 2)


def alle_fernfassungen(pool):
    # Nur was auf der Karte steht. Gerät auf dem Tisch, Würfel und Trophäen sieht man stets aus derselben Entfernung
    for f in os.listdir(ZIEL):
        if f.endswith(('-mittel.glb', '-fern.glb')): os.remove(os.path.join(ZIEL, f))
    namen = sorted(f[:-4] for f in os.listdir(ZIEL) if f.startswith(('stadt-', 'insel-', 'hafen-', 'hoehle-', 'schiff-', 'feluke-', 'palmen-', 'karawane.', 'zelte.', 'oase.', 'ruine.', *(n + '.' for n in FIGUREN if n != 'taube'))) and not f.endswith(('-mittel.glb', '-fern.glb')))
    aus = {n: [r, *s] for n, s, r in pool.map(fernfassungen, namen) if len(s) > 1}
    json.dump(aus, open(os.path.join(ZIEL, 'stufen.json'), 'w'), separators=(',', ':')); return aus


def umrisse():
    """Konvexe Hülle jedes Teils an der Wasserlinie, [x, z] in Modelleinheiten. Daraus rechnet die App Brandung und Küstenlinien."""
    aus = {}
    for f in sorted(os.listdir(ZIEL)):
        if not f.startswith(('insel-', 'hoehle-', 'seefels-', 'schiff-', 'wal.', 'klippe-')) or f.endswith(('-mittel.glb', '-fern.glb')): continue
        b = open(os.path.join(ZIEL, f), 'rb').read(); n, = struct.unpack('<I', b[12:16]); g = json.loads(b[20:20 + n]); P = []
        for p in (p for m in g['meshes'] for p in m['primitives']):
            a = g['accessors'][p['attributes']['POSITION']]; v = g['bufferViews'][a['bufferView']]
            P.append(np.frombuffer(b[28 + n:], '<f4', a['count'] * 3, v['byteOffset']).reshape(-1, 3))
        P = np.concatenate(P); Q = sorted({(round(float(x), 2), round(float(z), 2)) for x, y, z in P if -.12 < y < .08})
        if len(Q) < 3: continue
        def halb(Q):
            h = []
            for q in Q:
                while len(h) > 1 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0: h.pop()
                h.append(q)
            return h[:-1]
        aus[f[:-4]] = halb(Q) + halb(Q[::-1])
    json.dump(aus, open(os.path.join(ZIEL, 'umrisse.json'), 'w'), separators=(',', ':')); return len(aus)


if __name__ == '__main__':
    if sys.argv[1:] == ['--fern']:                                            # nur die gröberen Fassungen der vorhandenen Dateien
        with ProcessPoolExecutor(4) as pool: aus = alle_fernfassungen(pool)
        for n, z in aus.items(): print('%-26s' % n, z)
        sys.exit()
    wahl = sys.argv[1:]; alle = [n for n in (*FIGUREN, *SCHIFFE, *NEU, *FEST) if not wahl or any(x in n for x in wahl)]
    with ProcessPoolExecutor(6) as pool:
        zeilen = list(pool.map(arbeite, alle)); alle_fernfassungen(pool)
    for n, v, f, e, k, b, t in zeilen: print('%-26s %7d -> %6d Dreiecke %6d Ecken %3d Knochen %6d KB %5.1f s' % (n, v, f, e, k, b // 1024, t))
    print('%d Modelle, %d Dreiecke, %.1f MB' % (len(zeilen), sum(z[2] for z in zeilen), sum(z[5] for z in zeilen) / 1e6))
    print(umrisse(), 'Umrisse')
