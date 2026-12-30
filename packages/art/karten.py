"""Kartenschichten: Symbolfeld, Rahmen, Ecken, Rückseiten; vermessen an den Fotos der Originalkarten.

Jede Schicht ist einzeln, das Programm setzt die Karte zusammen: Motiv, Feld, Rahmen, Wertecke, rechte Ecke.
"""
from pinsel import *
import zeichen as z

BREITE, HOEHE = 240, 376
X0, Y0, X1, Y1, YS = 18, 18, 222, 358, 288      # Innenrahmen; YS trennt Bild und Symbolfeld
BLAU, GRUEN, ROT, GELB = '#4a97d2', '#2f9a72', '#cf5497', '#f2e04c'          # ROT ist im Original Magenta
PAPIER = '#f6ead6'
KW, KH = X1 - X0, Y1 - YS


def rund(x, y, w, h, r):
    p = []
    for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        p += [(cx + r * math.cos(math.radians(a + k * 15)), cy + r * math.sin(math.radians(a + k * 15)), 1) for k in range(7)]
    return p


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
    b.linie([(X0 + x, Y1), (X0 + x + w, YS)], 1.6, spitz=False)
    _s(b, z.wuerfel, x + w * .28, 19, GELB, .95, wurf)
    _s(b, z.karten, x + w * .7, 51, GELB, .82, paar, 2)


WARE = {'P': z.perle, 'D': z.diamant, 'E': z.elfenbein, 'A': z.ambra, 'M': z.geldbeutel}


def feld(art):
    """Das Symbolfeld einer Karte, 204 x 70. `art` ist ein Tupel aus Bauform und Werten, siehe FELDER."""
    b = Bild(KW, KH, 3, zitter=.1)
    with b.bei(-X0, -YS):
        _feld_inhalt(b, art)
        b.linie([(X0 - 2, YS + .5), (X1 + 2, YS + .5)], 1.7, spitz=False)
    return b


def _feld_inhalt(b, art):
    a, *v = art
    if a == 'gewinn':                                  # 1a-1e
        _feld(b, 0, KW, GRUEN)
        n, w = v
        if w == 'M':
            _s(b, z.geldbeutel, 62, 35, GRUEN, 1.1); _t(b, 128, 43, n, 22)
        else:
            _t(b, 80, 43, n, 23); _s(b, WARE[w], 122, 35, GRUEN, 1.15)
    elif a == 'karten-weg':                            # 2
        _feld(b, 0, KW, ROT)
        _s(b, z.karten_verboten, 50, 35, ROT)
        b.linie([(X0 + 92, Y1 - 13), (X0 + 154, YS + 9)], 2, spitz=False)
        _s(b, z.wuerfel_schraeg, 104, 22, ROT, .95)
        _s(b, z.karten, 155, 48, ROT, .9, 1, 2)
    elif a == 'tauben-weg':                            # 3
        _feld(b, 0, KW, ROT)
        _s(b, z.taube, 102, 36, ROT, 1.2)
        b.linie([(X0, YS), (X1, Y1)], 1.7, spitz=False)
        b.linie([(X1, YS), (X0, Y1)], 1.7, spitz=False)
    elif a == 'aussetzen':                             # 4
        _feld(b, 0, KW, ROT); _s(b, z.sanduhr, 102, 35, ROT, 1.2)
    elif a == 'nochmal':                               # 5
        _feld(b, 0, KW, BLAU); _s(b, z.wellen, 102, 35, BLAU, 1.25)
    elif a == 'tausch':                                # 6, 7
        _feld(b, 0, 102, ROT); _feld(b, 102, 102, GRUEN); _trenn(b, 102)
        _s(b, WARE[v[0]], 48, 35, ROT, 1.1); _s(b, WARE[v[1]], 156, 35, GRUEN, 1.1)
        _s(b, z.pfeil, 103, 35, GRUEN, 1.1)
    elif a == 'schiff':                                # 8-11
        _feld(b, 0, KW, BLAU); _s(b, z.feluke, 46, 36, BLAU, 1.1)
        if v[0] == 'vor':
            _s(b, z.pfeil, 100, 35, BLAU, 1.05); _s(b, z.feluke, 156, 36, BLAU, 1.1)
        elif v[0] == 'zurueck':
            _s(b, z.pfeil_zurueck, 102, 34, BLAU)
            with b.bei(X0 + 158, YS + 36, 1.1, spiegel=True):
                z.feluke(b, BLAU)
        else:
            _s(b, z.pfeil, 98, 35, BLAU, 1.05)
            _s(b, z.hoehle_diebe if v[0] == 'diebe' else z.hoehle_piraten, 156, 35, BLAU, 1.25)
    elif a == 'stadt':                                 # 12, 13
        _feld(b, 0, 140, BLAU); _feld(b, 140, KW - 140, GRUEN); _trenn(b, 140)
        _s(b, z.feluke, 30, 35, BLAU, .95); _s(b, z.pfeil, 66, 35, BLAU, .9)
        _t(b, 106, 41, v[0], 16.5)
        _s(b, z.geldbeutel, 172, 24, GRUEN, .88); _t(b, 172, 61, v[1], 15.5)
    elif a == 'raub':                                  # 14
        _feld(b, 0, 104, ROT); _feld(b, 104, KW - 104, GELB); _trenn(b, 104)
        _s(b, WARE[v[0][0]], 24, 19, ROT, .72); _s(b, WARE[v[0][1]], 24, 51, ROT, .72)
        _s(b, z.pfeil, 51, 34, ROT, .85); _s(b, z.hoehle_piraten, 80, 36, ROT, .74)
        _rettung(b, 104, KW - 104, 3, 3)
    elif a == 'verlust':                               # 15
        _feld(b, 0, KW, ROT)
        if len(v[0]) == 1:
            _s(b, WARE[v[0]], 38, 35, ROT, 1.1)
        else:
            _s(b, WARE[v[0][0]], 22, 27, ROT, .9); _s(b, WARE[v[0][1]], 58, 42, ROT, .9)
        _s(b, z.pfeil, 92, 35, ROT); _s(b, z.truhe, 153, 35, ROT, 1.3)
    elif a == 'diebstahl':                             # 16
        _feld(b, 0, 142, ROT); _feld(b, 142, KW - 142, GELB); _trenn(b, 142)
        if len(v[0]) == 1:
            _s(b, WARE[v[0]], 30, 35, ROT, 1.0)
        else:
            _s(b, WARE[v[0][0]], 18, 24, ROT, .78); _s(b, WARE[v[0][1]], 40, 47, ROT, .74)
        _s(b, z.pfeil, 66, 35, ROT, .9); _s(b, z.hoehle_diebe, 109, 35, ROT)
        _s(b, z.karten, 173, 35, GELB, .92, 1, 3)
    elif a == 'ueberfahrt':                            # 17, 18
        _feld(b, 0, 98, ROT); _feld(b, 98, KW - 98, BLAU); _trenn(b, 98, True)
        _t(b, 46, 42, v[0], 20)
        _s(b, z.feluke, 128, 35, BLAU, .8); _s(b, z.pfeil, 154, 35, BLAU, .6)
        _s(b, z.hoehle_diebe if v[1] == 'diebe' else z.hoehle_piraten, 181, 36, BLAU, .7)
    elif a == 'gluecksspiel':                          # 19
        _feld(b, 0, 82, ROT); _feld(b, 82, 34, GELB); _feld(b, 116, KW - 116, GRUEN); _trenn(b, 82); _trenn(b, 116)
        for x, f, augen in ((0, ROT, (1, 2, 3)), (118, GRUEN, (4, 5, 6))):
            _s(b, WARE[v[0][0]], x + 23, 21, f, .82); _s(b, WARE[v[0][1]], x + 51, 21, f, .8)
            for k, n in enumerate(augen):
                _s(b, z.wuerfel, x + 17 + k * 24, 55, f, 1, n)
        _t(b, 190, 28, 'x2', 14)
        _s(b, z.wurfhand, 101, 36, GELB, .78)
    elif a == 'markt':                                 # 20a
        for x, w, f in ((0, 38, GRUEN), (38, 26, ROT), (64, 50, GRUEN), (114, 26, ROT), (140, 64, GRUEN)):
            _feld(b, x, w, f)
        for x in (38, 64, 114, 140):
            _trenn(b, x)
        _s(b, z.waage, 19, 34, GRUEN, .78)
        for x, y, w, p in ((51, 18, 'P', '4.000'), (51, 52, 'D', '20.000'), (127, 18, 'A', '16.000'), (127, 52, 'E', '8.000')):
            _s(b, WARE[w], x, y, ROT, .68)
            b.linie([(X0 + x + 11, YS + y - 2), (X0 + x + 17, YS + y - 2)], 1.4, spitz=False); b.linie([(X0 + x + 11, YS + y + 2), (X0 + x + 17, YS + y + 2)], 1.4, spitz=False)
            _t(b, x + (62 if x < 100 else 75), y + 5, p, 12.5, 'end')
    elif a == 'verkauf':                               # 20b-e
        _feld(b, 0, 48, GRUEN); _feld(b, 48, 48, ROT); _feld(b, 96, KW - 96, GRUEN); _trenn(b, 48); _trenn(b, 96, True)
        _s(b, z.waage, 24, 35, GRUEN, .9); _s(b, WARE[v[0]], 72, 35, ROT); _t(b, 156, 42, v[1], 21)
    elif a == 'gefahr':                                # 21
        _feld(b, 0, 66, ROT); _feld(b, 66, 64, GRUEN); _feld(b, 130, KW - 130, GELB); _trenn(b, 66); _trenn(b, 130, True)
        _s(b, z.totenkopf, 21, 20, ROT, .9); _s(b, z.wuerfel_schraeg, 47, 52, ROT, .95)
        w = v[0]
        if len(w) == 1:
            n, x = w[0]
            _t(b, 96, 23, n, 19); _s(b, WARE[x], 96, 46, GRUEN, .86 if x == 'P' else .92 if x == 'D' else .82)
        else:
            for (n, x), y in zip(w, (19, 51)):
                _t(b, 80, y + 6, n, 18); _s(b, WARE[x], 104, y, GRUEN, .72)
        _rettung(b, 134, KW - 134, v[1], v[2])
    # Eigene Karten
    elif a == 'wunsch':                                # 22
        _feld(b, 0, 68, GRUEN); _feld(b, 68, 68, GELB); _feld(b, 136, KW - 136, BLAU); _trenn(b, 68); _trenn(b, 136)
        _t(b, 20, 42, v[0], 21); _s(b, z.diamant, 44, 35, GRUEN, .95)
        _t(b, 86, 42, '+%d' % v[1], 19); _s(b, z.karte, 115, 35, GELB, 1.5)
        _s(b, z.wellen, 170, 35, BLAU, .8)
    elif a == 'tauchen':                               # 23
        _feld(b, 0, 52, GELB); _feld(b, 52, 92, GRUEN); _feld(b, 144, KW - 144, ROT); _trenn(b, 52); _trenn(b, 144)
        _s(b, z.wurfhand, 26, 36, GELB, .9)
        _s(b, z.wuerfel, 71, 35, GRUEN, 1.05, 6); _s(b, z.pfeil, 92, 35, GRUEN, .6); _t(b, 108, 42, 6, 19); _s(b, z.perle, 128, 35, GRUEN, .66)
        _s(b, z.wuerfel, 160, 35, ROT, 1.05, 1); _s(b, z.pfeil, 176, 35, ROT, .4); _t(b, 192, 42, 0, 20)
    elif a == 'teppich':                               # 24
        _feld(b, 0, KW, BLAU); _s(b, z.feluke, 40, 36, BLAU, 1.1); _s(b, z.pfeil, 88, 35, BLAU)
        _t(b, 148, 32, 'STADT', 16.5); _t(b, 148, 56, 'NACH WAHL', 11.5)
    elif a == 'magnet':                                # 25
        _feld(b, 0, KW, BLAU); _s(b, z.feluke, 24, 36, BLAU, .8); _s(b, z.pfeil, 59, 35, BLAU, .7); _s(b, z.feluke, 102, 35, BLAU, 1.25); _s(b, z.pfeil_zurueck, 146, 35, BLAU, .7)
        with b.bei(X0 + 180, YS + 36, .8, spiegel=True):
            z.feluke(b, BLAU)
    elif a == 'urteil':                                # 26
        _feld(b, 0, 76, ROT); _feld(b, 76, 52, GELB); _feld(b, 128, KW - 128, GRUEN); _trenn(b, 76); _trenn(b, 128)
        _s(b, z.diamant, 24, 24, ROT, .75); _s(b, z.diamant, 48, 24, ROT, .75); _s(b, z.diamant, 24, 49, ROT, .75); _s(b, z.diamant, 48, 49, ROT, .75)
        _s(b, z.waage, 102, 35, GELB, .9); _s(b, z.diamant, 153, 36, GRUEN, .85); _s(b, z.diamant, 180, 36, GRUEN, .85)
    elif a == 'affen':                                 # 27
        _feld(b, 0, 134, ROT); _feld(b, 134, KW - 134, GELB); _trenn(b, 134)
        _t(b, 26, 43, '½', 26); _s(b, z.pfeil, 58, 35, ROT, .85); _s(b, z.truhe, 100, 35, ROT, 1.05)
        _rettung(b, 134, KW - 134, v[0], v[1])
    elif a == 'mischung':                              # 28
        _feld(b, 0, KW, GRUEN)
        for k, (n, w) in enumerate(v[0]): x = KW * (k + .5) / len(v[0]); _t(b, x - 14, 42, n, 20); _s(b, WARE[w], x + 11, 35, GRUEN, .74)
    elif a == 'fest':                                  # 29
        _feld(b, 0, KW, GRUEN); _trenn(b, 102)
        for x, name, menge in ((0, 'DU', v[0]), (102, 'ALLE ANDEREN', v[1])):
            _t(b, x + 51, 16, name, 10.5)
            for k, (n, w) in enumerate(menge): _t(b, x + 18 + k * 46, 50, n, 19); _s(b, WARE[w], x + 39 + k * 46, 43, GRUEN, .66)
    elif a == 'sesam':                                 # 30
        _feld(b, 0, 62, ROT); _feld(b, 62, 72, BLAU); _feld(b, 134, KW - 134, GELB); _trenn(b, 62); _trenn(b, 134)
        _s(b, z.wuerfel, 14, 35, ROT, .95, 1); _s(b, z.pfeil, 29, 35, ROT, .4); _s(b, z.truhe, 46, 36, ROT, .56)
        _s(b, z.pfeil, 78, 35, BLAU, .55); _s(b, z.hoehle_diebe, 109, 35, BLAU, .74)
        _rettung(b, 134, KW - 134, v[0], v[1])
    elif a == 'raeuber':                               # 31
        _feld(b, 0, KW, ROT); _s(b, z.feluke, 24, 27, ROT, .72); _s(b, z.feluke, 52, 46, ROT, .72); _t(b, 84, 43, '½', 24)
        _s(b, z.pfeil, 114, 35, ROT, .9); _s(b, z.hoehle_diebe, 164, 35, ROT, 1.2)


PD, AE = 'PD', 'AE'
FELDER = {                                             # Kartentyp aus docs/02-spielregeln.md: Bauform
    '2': ('karten-weg',), '3': ('tauben-weg',), '4': ('aussetzen',), '5': ('nochmal',), '6': ('tausch', 'P', 'D'), '7': ('tausch', 'D', 'P'),
    '8': ('schiff', 'vor'), '9': ('schiff', 'zurueck'), '10': ('schiff', 'diebe'), '11': ('schiff', 'piraten'),
    '12': ('stadt', 'NHILL', '20.000'), '13': ('stadt', 'SOUAN', '30.000'), '14a': ('raub', PD), '14b': ('raub', AE),
    '15a': ('verlust', 'E'), '15b': ('verlust', PD), '15c': ('verlust', AE), '15d': ('verlust', 'P'), '15e': ('verlust', 'A'), '15f': ('verlust', 'D'),
    '16a': ('diebstahl', AE), '16b': ('diebstahl', 'D'), '16c': ('diebstahl', 'M'), '16d': ('diebstahl', 'E'), '16e': ('diebstahl', 'P'), '16f': ('diebstahl', 'A'),
    '17': ('ueberfahrt', '40.000', 'piraten'), '18': ('ueberfahrt', '50.000', 'diebe'), '19a': ('gluecksspiel', PD), '19b': ('gluecksspiel', AE),
    '20a': ('markt',), '20b': ('verkauf', 'P', '8.000'), '20c': ('verkauf', 'D', '40.000'), '20d': ('verkauf', 'E', '16.000'), '20e': ('verkauf', 'A', '32.000'),
    '21a': ('gefahr', [(18, 'E')], 5, 5), '21b': ('gefahr', [(9, 'A')], 5, 5), '21c': ('gefahr', [(6, 'A')], 4, 4), '21d': ('gefahr', [(5, 'D')], 4, 4),
    '21e': ('gefahr', [(7, 'D')], 5, 5), '21f': ('gefahr', [(12, 'P')], 3, 2), '21g': ('gefahr', [(7, 'P'), (1, 'D')], 3, 3), '21h': ('gefahr', [(12, 'E')], 4, 4),
    '22': ('wunsch', 3, 3), '23': ('tauchen',), '24': ('teppich',), '25': ('magnet',), '26': ('urteil',), '27': ('affen', 4, 3),
    '28': ('mischung', [(3, 'P'), (1, 'D'), (2, 'E'), (1, 'A')]), '29': ('fest', [(6, 'P'), (2, 'E')], [(3, 'P'), (1, 'E')]), '30': ('sesam', 4, 3), '31': ('raeuber',)}
for _typ, _w in (('1a', 'D'), ('1b', 'E'), ('1c', 'A'), ('1d', 'P')):
    for _n in range(1, 6):                             # die Menge wechselt im Original von Karte zu Karte
        FELDER['%s-%d' % (_typ, _n)] = ('gewinn', _n, _w)
FELDER['1d-10'] = ('gewinn', 10, 'P')
FELDER['1e'] = ('gewinn', '50.000', 'M')


def rahmen():
    """Papierrand mit Kontur und Loch für Motiv und Feld; liegt über beiden."""
    b = Bild(BREITE, HOEHE, 3, zitter=0)
    aussen, innen = pfad(kurve(rund(0, 0, BREITE, HOEHE, 17), True)), pfad(kurve(rund(X0, Y0, KW, Y1 - Y0, 12), True))
    b.el.append('<path d="%s%s" fill="%s" fill-rule="evenodd"/>' % (aussen, innen, PAPIER))
    b.el.append('<path d="%s" fill="none" stroke="%s" stroke-width="1.5"/>' % (innen, INK))
    return b


def _ecke(b, rechts, g=46):
    x = X1 if rechts else X0
    q = -1 if rechts else 1
    b.form([(x, Y0 + g, 1), (x, Y0 + 12), (x + q * 3.5, Y0 + 3.5), (x + q * 12, Y0), (x + q * g, Y0, 1)], PAPIER, tief=0, w=1.5)


def wert(n):
    b = Bild(BREITE, HOEHE, 3, zitter=0); _ecke(b, False); b.text(X0 + 13, Y0 + 22, n, 20)
    return b


def ecke_frage():
    b = Bild(BREITE, HOEHE, 3, zitter=0); _ecke(b, True); b.text(X1 - 13, Y0 + 23, '?', 23)
    return b


def ecke_taube():
    b = Bild(BREITE, HOEHE, 3, zitter=.05); _ecke(b, True, 50)
    with b.bei(X1 - 17, Y0 + 14, .6):
        z.taube(b, PAPIER)
    return b


def rueckseite(satz):
    """Farbiges Feld im Papierrand, schwarze Dhau, darunter der Schriftzug."""
    b = Bild(BREITE, HOEHE, 3, zitter=.12)
    f = {'gruen': '#1f8a5c', 'gelb': '#f0cf3a'}[satz]
    b.flaeche(rund(0, 0, BREITE, HOEHE, 17), PAPIER)
    b.form(rund(X0, Y0, KW, Y1 - Y0, 12), f, tief=0, w=1.4)
    b.linie(rund(X0 + 7, Y0 + 7, KW - 14, Y1 - Y0 - 14, 8) + rund(X0 + 7, Y0 + 7, KW - 14, Y1 - Y0 - 14, 8)[:1], .9, spitz=False)
    with b.bei(BREITE / 2, 168, 1):
        for q in ([(-86, 66), (-50, 62), (-20, 67), (20, 62), (54, 67), (88, 62)], [(-60, 75), (-24, 72), (8, 76), (46, 72)], [(-30, 84), (4, 81), (34, 84)]):
            b.linie(q, 2.2)
        b.form([(-66, 18, 1), (-46, 20, 1), (-43, 32), (0, 36), (44, 28), (76, 8, 1), (62, 40), (46, 60, 1), (-42, 60, 1), (-58, 44)], INK, tief=0)
        for x in (-55, -30, -14, 2, 18):
            b.flaeche(rechteck(x, 40, 6, 6), f)
        b.flaeche(eckig([(-68, 4), (-40, 8), (-42, 24), (-64, 22)]), INK)
        for x in (-61, -53):
            b.flaeche([(x, 18, 1), (x, 12), (x + 2.4, 10), (x + 4.6, 12), (x + 4.6, 18, 1)], f)
        b.linie([(-8, 36), (2, -84)], 5, spitz=False)
        b.form([(-44, -100, 1), (-10, -46), (62, 18, 1), (12, 25), (-38, 22, 1), (-26, -34)], f, tief=0, w=2.2)
        b.linie([(-52, -112), (-2, -36), (72, 26)], 4.2, spitz=False)
        b.linie([(-28, -58), (-19, -14), (-23, 22)], 1.1); b.linie([(4, -30), (10, 0), (8, 24)], 1.1)
        b.linie([(2, -82), (74, 10)], 1.1, spitz=False); b.linie([(0, -80), (-60, 12)], 1.1, spitz=False)
        b.form([(2, -92, 1), (14, -98), (28, -92, 1), (24, -86), (28, -80, 1), (14, -84), (2, -78, 1)], INK, tief=0)
    b.text(BREITE / 2, 306, 'SINDBAD', 36, schrift='Nimbus Roman')
    for q in (-1, 1):
        b.linie([(BREITE / 2 + q * 12, 324), (BREITE / 2 + q * 40, 321), (BREITE / 2 + q * 74, 324)], 1.8)
    b.flaeche(eckig([(BREITE / 2, 317), (BREITE / 2 + 6, 323), (BREITE / 2, 329), (BREITE / 2 - 6, 323)]), INK)
    return b
