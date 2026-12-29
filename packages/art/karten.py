"""Kartenrahmen und Symbolfelder, vermessen am Foto der Originalkarte und an der Anleitung S. 12-16."""
from pinsel import *
import zeichen as z

BREITE, HOEHE = 240, 376
X0, Y0, X1, Y1, YS = 18, 18, 222, 358, 288      # Innenrahmen; YS trennt Bild und Symbolfeld
BLAU, GRUEN, ROT, GELB = '#5fa9c8', '#43ab86', '#d8604a', '#f0c750'
PAPIER = '#f8ecd9'
KW, KH = X1 - X0, Y1 - YS


def rund(x, y, w, h, r):
    p = []
    for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        p += [(cx + r * math.cos(math.radians(a + k * 15)), cy + r * math.sin(math.radians(a + k * 15)), 1) for k in range(7)]
    return p


def rahmen_innen(b):
    b.flaeche(rund(0, 0, BREITE, HOEHE, 17), PAPIER)


def _feld(b, x, w, farbe):
    b.flaeche(rechteck(X0 + x, YS, w, KH), farbe)


def _trenn(b, x, gleich=False, farbe=INK):
    if gleich:
        b.linie([(X0 + x, YS), (X0 + x, YS + 21)], 1.6, spitz=False)
        b.linie([(X0 + x, Y1 - 21), (X0 + x, Y1)], 1.6, spitz=False)
        for d in (-3.5, 3.5):
            b.linie([(X0 + x - 9, YS + 35 + d), (X0 + x + 9, YS + 35 + d)], 2, spitz=False)
    else:
        b.linie([(X0 + x, YS), (X0 + x, Y1)], 1.6, spitz=False)


def _s(b, fn, x, y, f, g=1, *a, **k):
    with b.bei(X0 + x, YS + y, g):
        fn(b, *a, f=f, **k)


def _t(b, x, y, txt, g=20, anker='middle'):
    b.text(X0 + x, YS + y, txt, g, anker=anker)


def _rettung(b, x, w, wurf, paar):
    """Gelbes Feld: Würfelzahl oder Kartenpärchen, durch eine Schräge getrennt."""
    b.linie([(X0 + x + 4, Y1 - 3), (X0 + x + w, YS + 1)], 1.5, spitz=False)
    _s(b, z.wuerfel, x + w * .3, 20, GELB, 1, wurf)
    _s(b, z.karten, x + w * .68, 52, GELB, .85, paar, 2)


WARE = {'P': z.perle, 'D': z.diamant, 'E': z.elfenbein, 'A': z.ambra, 'M': z.geldbeutel}


def feld(b, art):
    """`art` ist ein Tupel aus Bauform und Werten, siehe TYPEN in motive.py."""
    a, *v = art
    if a == 'gewinn':                                  # 1a-1e
        _feld(b, 0, KW, GRUEN)
        n, w = v
        if w == 'M':
            _s(b, z.geldbeutel, 62, 35, GRUEN, 1.05)
            _t(b, 128, 43, n, 23)
        else:
            _t(b, 82, 43, n, 23)
            _s(b, WARE[w], 120, 35, GRUEN, 1.05)
    elif a == 'karten-weg':                            # 2
        _feld(b, 0, 98, ROT); _feld(b, 98, KW - 98, GELB)
        _s(b, z.karten_verboten, 48, 35, ROT)
        _trenn(b, 98)
        b.linie([(X0 + 116, Y1 - 8), (X0 + 178, YS + 8)], 1.8, spitz=False)
        _s(b, z.wuerfel_schraeg, 123, 22, GELB)
        _s(b, z.karten, 175, 50, GELB, .9, 1, 2)
    elif a == 'tauben-weg':                            # 3
        _feld(b, 0, KW, ROT)
        _s(b, z.taube, 102, 35, ROT, 1.3)
        b.linie([(X0, YS), (X1, Y1)], 1.8, spitz=False)
        b.linie([(X1, YS), (X0, Y1)], 1.8, spitz=False)
    elif a == 'aussetzen':                             # 4
        _feld(b, 0, KW, ROT); _s(b, z.sanduhr, 102, 35, ROT, 1.2)
    elif a == 'nochmal':                               # 5
        _feld(b, 0, KW, BLAU); _s(b, z.wellen, 102, 35, BLAU, 1.25)
    elif a == 'tausch':                                # 6, 7
        _feld(b, 0, 102, ROT); _feld(b, 102, 102, GRUEN); _trenn(b, 102)
        _s(b, WARE[v[0]], 48, 35, ROT); _s(b, WARE[v[1]], 156, 35, GRUEN)
        _s(b, z.pfeil, 105, 35, GRUEN, 1.1)
    elif a == 'schiff':                                # 8-11
        _feld(b, 0, KW, BLAU); _s(b, z.feluke, 48, 35, BLAU, 1.1)
        if v[0] == 'vor':
            _s(b, z.pfeil, 100, 35, BLAU, 1.1); _s(b, z.feluke, 156, 35, BLAU, 1.1)
        elif v[0] == 'zurueck':
            _s(b, z.pfeil_zurueck, 102, 35, BLAU)
            with b.bei(X0 + 156, YS + 35, 1.1, spiegel=True):
                z.feluke(b, BLAU)
        else:
            _s(b, z.pfeil, 100, 35, BLAU, 1.1)
            _s(b, z.hoehle_diebe if v[0] == 'diebe' else z.hoehle_piraten, 157, 35, BLAU, 1.25)
    elif a == 'stadt':                                 # 12, 13
        _feld(b, 0, 140, BLAU); _feld(b, 140, KW - 140, GRUEN); _trenn(b, 140)
        _s(b, z.feluke, 29, 35, BLAU); _s(b, z.pfeil, 64, 35, BLAU, .85)
        _t(b, 106, 41, v[0], 17)
        _s(b, z.geldbeutel, 172, 24, GRUEN, .88); _t(b, 172, 61, v[1], 16)
    elif a == 'raub':                                  # 14
        _feld(b, 0, 108, ROT); _feld(b, 108, KW - 108, GELB); _trenn(b, 108)
        _s(b, WARE[v[0][0]], 21, 20, ROT, .75); _s(b, WARE[v[0][1]], 25, 51, ROT, .72)
        _s(b, z.pfeil, 50, 35, ROT, .8); _s(b, z.hoehle_piraten, 80, 37, ROT, .85)
        _rettung(b, 108, KW - 108, 3, 3)
    elif a == 'verlust':                               # 15
        _feld(b, 0, KW, ROT)
        if len(v[0]) == 1:
            _s(b, WARE[v[0]], 46, 35, ROT, 1.1)
        elif v[0] == 'PD':
            _s(b, z.perle, 25, 23, ROT, .85); _s(b, z.diamant, 62, 42, ROT, .95)
        else:
            _s(b, z.ambra, 24, 33, ROT); _t(b, 48, 42, '+', 22); _s(b, z.elfenbein, 74, 36, ROT, .95)
        _s(b, z.pfeil, 111, 35, ROT); _s(b, z.truhe, 160, 35, ROT, 1.15)
    elif a == 'diebstahl':                             # 16
        _feld(b, 0, 140, ROT); _feld(b, 140, KW - 140, GELB); _trenn(b, 140)
        if len(v[0]) == 1:
            _s(b, WARE[v[0]], 28, 35, ROT); _s(b, z.pfeil, 64, 35, ROT, .9)
        else:
            _s(b, z.ambra, 17, 28, ROT, .9); _t(b, 35, 37, '+', 18); _s(b, z.elfenbein, 49, 48, ROT, .72); _s(b, z.pfeil, 71, 31, ROT, .8)
        _s(b, z.hoehle_diebe, 109, 36, ROT)
        _s(b, z.karten, 172, 35, GELB, .92, 1, 3)
    elif a == 'ueberfahrt':                            # 17, 18
        _feld(b, 0, 98, ROT); _feld(b, 98, KW - 98, BLAU); _trenn(b, 98, True)
        _t(b, 46, 42, v[0], 20)
        _s(b, z.feluke, 130, 35, BLAU, .82); _s(b, z.pfeil, 156, 35, BLAU, .6)
        _s(b, z.hoehle_diebe if v[1] == 'diebe' else z.hoehle_piraten, 182, 36, BLAU, .76)
    elif a == 'gluecksspiel':                          # 19
        _feld(b, 0, 82, ROT); _feld(b, 82, 34, GELB); _feld(b, 116, KW - 116, GRUEN); _trenn(b, 82); _trenn(b, 116)
        for x, f, augen in ((0, ROT, (1, 2, 3)), (118, GRUEN, (4, 5, 6))):
            _s(b, WARE[v[0][0]], x + 23, 21, f, .82); _s(b, WARE[v[0][1]], x + 51, 21, f, .8)
            for k, n in enumerate(augen):
                _s(b, z.wuerfel, x + 17 + k * 24, 55, f, 1, n)
        _t(b, 190, 28, 'x2', 14)
        _s(b, z.wurfhand, 100, 36, GELB, .85)
    elif a == 'markt':                                 # 20a
        _feld(b, 0, 46, GELB); _feld(b, 46, KW - 46, GRUEN); _trenn(b, 46); b.linie([(X0 + 124, YS), (X0 + 124, Y1)], 1.4, spitz=False)
        _s(b, z.waage, 23, 35, GELB, .85)
        for x, y, w, p in ((60, 18, 'P', '4.000'), (60, 52, 'D', '20.000'), (138, 18, 'A', '16.000'), (138, 52, 'E', '8.000')):
            _s(b, WARE[w], x, y, GRUEN, .66); _t(b, x + 14, y + 5, '=' + p, 13, 'start')
    elif a == 'verkauf':                               # 20b-e
        _feld(b, 0, 48, GELB); _feld(b, 48, KW - 48, GRUEN); _trenn(b, 48); _trenn(b, 106, True)
        _s(b, z.waage, 24, 35, GELB, .9); _s(b, WARE[v[0]], 74, 35, GRUEN); _t(b, 160, 42, v[1], 21)
    elif a == 'gefahr':                                # 21
        _feld(b, 0, 66, ROT); _feld(b, 66, 64, GRUEN); _feld(b, 130, KW - 130, GELB); _trenn(b, 66); _trenn(b, 130, True)
        _s(b, z.totenkopf, 22, 20, ROT, .95); _s(b, z.wuerfel_schraeg, 49, 53, ROT, .95)
        w = v[0]
        if len(w) == 1:
            n, x = w[0]
            if x == 'D' or x == 'P':
                _t(b, 95, 23, n, 20); _s(b, WARE[x], 95, 46, GRUEN, .85 if x == 'P' else .92)
            else:
                _t(b, 80 if n < 10 else 83, 40, n, 20); _s(b, WARE[x], 106, 36, GRUEN, .78 if x == 'E' else .92)
        else:
            for (n, x), y in zip(w, (19, 51)):
                _t(b, 80, y + 6, n, 18); _s(b, WARE[x], 103, y, GRUEN, .72)
        _rettung(b, 134, KW - 134, v[1], v[2])


def rahmen(b, art, frage):
    """Papierrand, Feld und Konturen; liegt über dem Motiv."""
    aussen = pfad(kurve(rund(0, 0, BREITE, HOEHE, 17), True))
    innen = pfad(kurve(rund(X0, Y0, KW, Y1 - Y0, 12), True))
    k = b._clip(innen)
    b.el.append('<g clip-path="url(#c%d)">' % k)
    feld(b, art)
    b.linie([(X0, YS), (X1, YS)], 1.7, spitz=False)
    if frage:
        ecke_rechts(b)
        b.text(X1 - 12, Y0 + 21, '?', 23)
    b.el.append('</g>')
    b.el.append('<path d="%s%s" fill="%s" fill-rule="evenodd"/>' % (aussen, innen, PAPIER))
    b.el.append('<path d="%s" fill="none" stroke="%s" stroke-width="1.5"/>' % (innen, INK))


def ecke_rechts(b):
    b.flaeche(eckig([(X1 - 42, Y0), (X1, Y0), (X1, Y0 + 42)]), PAPIER)
    b.linie([(X1 - 42, Y0), (X1, Y0 + 42)], 1, spitz=False)


def wert(n):
    b = Bild(BREITE, HOEHE, 3, zitter=0)
    k = b._clip(pfad(kurve(rund(X0, Y0, KW, Y1 - Y0, 12), True)))
    b.el.append('<g clip-path="url(#c%d)">' % k)
    b.flaeche(eckig([(X0, Y0), (X0 + 46, Y0), (X0, Y0 + 46)]), PAPIER)
    b.linie([(X0 + 46, Y0), (X0, Y0 + 46)], 1, spitz=False)
    b.text(X0 + 12, Y0 + 22, n, 21)
    b.el.append('</g>')
    b.linie([(X0, Y0 + 46), (X0, Y0 + 12), (X0 + 3.5, Y0 + 3.5), (X0 + 12, Y0), (X0 + 46, Y0)], 1.5, spitz=False)
    return b


def ecke_taube():
    b = Bild(BREITE, HOEHE, 3, zitter=0)
    k = b._clip(pfad(kurve(rund(X0, Y0, KW, Y1 - Y0, 12), True)))
    b.el.append('<g clip-path="url(#c%d)">' % k)
    b.flaeche(eckig([(X1 - 50, Y0), (X1, Y0), (X1, Y0 + 50)]), PAPIER)
    b.linie([(X1 - 50, Y0), (X1, Y0 + 50)], 1, spitz=False)
    with b.bei(X1 - 18, Y0 + 15, .62):
        z.taube(b, PAPIER)
    b.el.append('</g>')
    b.linie([(X1 - 50, Y0), (X1 - 12, Y0), (X1 - 3.5, Y0 + 3.5), (X1, Y0 + 12), (X1, Y0 + 50)], 1.5, spitz=False)
    return b
