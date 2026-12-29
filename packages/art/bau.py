#!/usr/bin/env python3
"""Baut alle Spielgrafiken als einzelne SVG-Dateien nach assets/images und schreibt manifest.json.

Aufruf:  python3 packages/art/bau.py [Teilpfad ...]     z. B. bau.py karten/ figuren/spinne
Braucht: numpy, Pillow und das Programm resvg. Schriften: Liberation Sans, Nimbus Roman (nur beim Bau).
"""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor
from pinsel import Bild, palette, zuordnen, als_svg, rechteck
import karten, motive, zeichen, dinge, figuren, szenen
from requisiten import feluke

ZIEL = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'images'))
KARTE = (karten.BREITE, karten.HOEHE)


# --- Zeichner: liefern je Bild (Bild, Rasteroptionen)

def karte(satz, nr):
    titel, motiv, art, frage = (motive.GRUEN if satz == 'gruen' else motive.GELB)[nr]
    motive.W, motive.H = 204, 270
    b = Bild(*KARTE, sum(map(ord, ('g' if satz == 'gruen' else 'y') + nr)))
    karten.rahmen_innen(b)
    with b.maske(rechteck(karten.X0, karten.Y0, karten.KW, karten.YS - karten.Y0)):
        with b.bei(karten.X0, karten.Y0):
            motiv(b)
    b.z = .12
    karten.rahmen(b, art, frage)
    return b


def szene(name):
    motive.W, motive.H = szenen.W, szenen.H
    b = Bild(szenen.W, szenen.H, 9)
    szenen.SZENEN[name][0](b)
    return b


def ding(fn, w, h, *a):
    b = Bild(w, h, 5)
    getattr(dinge, fn)(b, *a)
    return b


def symbol(fn, w, h, *a):
    b = Bild(w, h, 5, zitter=.12)
    with b.bei(w / 2, h / 2, 1.05):
        getattr(zeichen, fn)(b, *a)
    return b


def ueberlagerung(art):
    return karten.ecke_taube() if art == 'taube' else karten.wert(art)


def schiff(farbe, t, lage):
    b = Bild(112, 104, 5)
    s = dinge.S
    if lage == 'fahrt':
        with b.bei(56, 88 + 1.2 * s(t)):
            feluke(b, 0, 0, 1, farbe, t, dreh=-2 + 2 * s(t, .25))
    elif lage == 'ruhe':
        with b.bei(56, 88 + .8 * s(t)):
            feluke(b, 0, 0, 1, farbe, t, bau=.25, dreh=1.2 * s(t, .25))
    else:                                               # Untergang: kentert und versinkt
        with b.maske(rechteck(-20, -60, 160, 152)):
            with b.bei(56 - 22 * t, 88 + 74 * t ** 1.4, 1, 62 * t ** .8):
                feluke(b, 0, 0, 1, farbe, t, wasser=False, crew=t < .3)
        from requisiten import gischt
        if t < .95:
            gischt(b, 56, 91, 84 * dinge.HUEB(.18 + t * .8))
        for k in range(3):                              # Wellenringe bleiben zurück
            r = 12 + 34 * t - k * 11
            if r > 4:
                b.linie(dinge.kreis(56, 92, r, r * .22, 14, 200 + k * 40, 340 + k * 40), 1.6, '#d9f0e6', spitz=False)
                b.linie(dinge.kreis(56, 92, r, r * .22, 14, 20 + k * 30, 170 + k * 30), 1.6, '#d9f0e6', spitz=False)
    return b


def figur(name, t, pose):
    return figuren.figur_bild(name, t, pose)


# --- Auftragsliste: (Pfad ohne Endung, Beschreibung, Zeichner, Argumente, Farben, Bilder, Extra)

A = []


def einzeln(pfad, text, fn, *a, farben=24, **x):
    A.append((pfad, text, fn, [a], farben, x))


def folge(pfad, text, fn, bilder, fps, schleife, *a, farben=28, phase=None, **x):
    """Bei Schleifen folgt auf das letzte Bild wieder das erste, sonst endet die Phase genau bei 1."""
    ts = [i / bilder if schleife else i / (bilder - 1) for i in range(bilder)]
    A.append((pfad, text, fn, [phase(t) for t in ts], farben, dict(x, fps=fps, schleife=schleife)))


def auftraege():
    for satz, typen in (('gruen', motive.GRUEN), ('gelb', motive.GELB)):
        for nr, (titel, _, art, frage) in typen.items():
            einzeln('karten/%s/%s' % (satz, nr), titel, karte, satz, nr, farben=48, typ=nr.lstrip('0'), ablehnbar=frage)
        einzeln('karten/rueckseite-%s' % satz, 'Rückseite: ' + ('unerforschte Welt' if satz == 'gruen' else 'bekannte Welt'), ding, 'kartenruecken', *KARTE, satz, farben=40)
    for n in range(1, 7):
        einzeln('karten/ecken/wert-%d' % n, 'Kartenwert %d, deckungsgleich über eine grüne Karte legen' % n, ueberlagerung, n, farben=8)
    einzeln('karten/ecken/taube', 'Taubensymbol, deckungsgleich über eine grüne Karte legen', ueberlagerung, 'taube', farben=8)

    sym = [('perle', 'perle', 'Perlen'), ('diamant', 'diamant', 'Diamanten'), ('elfenbein', 'elfenbein', 'Elfenbein'), ('ambra', 'ambra', 'Ambra'), ('feluke', 'feluke', 'Feluke'),
           ('geldbeutel', 'geldbeutel', 'Miskhals'), ('sanduhr', 'sanduhr', 'Eine Runde aussetzen'), ('hoehle-diebe', 'hoehle_diebe', 'Höhle der Diebe'),
           ('hoehle-piraten', 'hoehle_piraten', 'Höhle der Piraten'), ('totenkopf', 'totenkopf', 'Tödliche Gefahr'), ('schicksalswuerfel', 'wuerfel_schraeg', 'Diese Zahl besser nicht würfeln'),
           ('karten-verboten', 'karten_verboten', 'Alle Karten verlieren'), ('taube', 'taube', 'Abenteuer-Symbol'), ('wurfhand', 'wurfhand', 'Glücksspiel'), ('waage', 'waage', 'Verkaufen'),
           ('truhe', 'truhe', 'Waren werden zum verlorenen Schatz'), ('wellen', 'wellen', 'Sofort noch einmal am Zug'), ('pfeil', 'pfeil', 'Bewegung oder Verlust nach'),
           ('pfeil-zurueck', 'pfeil_zurueck', 'Zurück'), ('fragezeichen', 'fragezeichen', 'Karte darf abgelehnt werden')]
    for datei, fn, text in sym:
        einzeln('zeichen/' + datei, text, symbol, fn, 64, 56, farben=8)
    for n in range(1, 7):
        einzeln('zeichen/wuerfel-%d' % n, 'Mindestens %d würfeln' % n, symbol, 'wuerfel', 64, 56, n, zeichen.CREME, 16, farben=8)
        for zahl, name in ((2, 'paerchen'), (3, 'drilling')):
            einzeln('zeichen/%s-%d' % (name, n), '%s ab %d' % ('Pärchen' if zahl == 2 else 'Drilling', n), symbol, 'karten', 64, 56, n, zahl, farben=8)

    for name, k in dinge.WAREN.items():
        einzeln('waren/%s-1' % name, '%s, eine Ware' % name.capitalize(), ding, 'ware_einzeln', 48, 48, k)
        einzeln('waren/%s-5' % name, '%s, Kiste mit fünf Waren' % name.capitalize(), ding, 'ware_kiste', 72, 64, k, farben=32)
    for w in dinge.SCHEINE:
        einzeln('geld/%d' % w, '%s Miskhals' % format(w, ',').replace(',', '.'), ding, 'schein', 152, 76, w, farben=32, wert=w)
    for n in range(1, 7):
        einzeln('wuerfel/augen-%d' % n, 'Würfelergebnis %d' % n, ding, 'wuerfel_vorn', 48, 48, n, farben=12)
    folge('wuerfel/wurf', 'Rollender Würfel, danach augen-n zeigen', ding, 14, 16, False, phase=lambda t: ('wuerfel_wurf', 72, 80, t), farben=16, anker=[36, 73])
    for n, (text, _) in figuren.FIGUREN.items():
        einzeln('spielsteine/' + n, text + ': Stein auf dem Spielplan und Trophäe', ding, 'spielstein', 56, 56, n, farben=16)

    for f, adj in dinge.FARBEN.items():
        for lage, text, bilder, fps, sch in (('fahrt', 'fährt', 8, 10, True), ('ruhe', 'liegt vor Anker', 8, 5, True), ('untergang', 'geht unter', 10, 10, False)):
            folge('figuren/feluke-%s/%s' % (f, lage), '%s Feluke %s' % (adj.capitalize(), text), schiff, bilder, fps, sch, phase=lambda t, f=f, l=lage: (f, t, l), farben=32, anker=[56, 91], blick='rechts')
        einzeln('portraets/' + f, 'Kapitän der Feluke, Farbe ' + f, ding, 'portraet', 96, 96, f, farben=40)
    for n, (text, _) in figuren.FIGUREN.items():
        for lage, bilder, fps, sch in (('ruhe', 8, 7, True), ('angriff', 8, 12, False), ('besiegt', 10, 11, False)):
            folge('figuren/%s/%s' % (n, lage), '%s: %s' % (text, lage), figur, bilder, fps, sch, phase=lambda t, n=n, l=lage: (n, t, l), farben=36, anker=[figuren.FX, figuren.FY], blick='links')

    p = 'spielplan/'
    folge(p + 'wasser', 'Meer, nahtlos kachelbar', ding, 8, 5, True, phase=lambda t: ('wasser', 96, 96, t), farben=8, kachel=True)
    for i in range(1, 7):
        einzeln(p + 'insel-gruen-%d' % i, 'Grüne Insel (unerforschte Welt)', ding, 'insel_gruen', 112, 104, i, farben=36, anker=[56, 77])
    for i in range(1, 5):
        einzeln(p + 'insel-gelb-%d' % i, 'Gelbe Insel (bekannte Welt)', ding, 'insel_gelb', 112, 104, i, farben=36, anker=[56, 77])
    for i in range(1, 4):
        einzeln(p + 'hafen-klein-%d' % i, 'Kleiner gelber Hafen (bekannte Welt)', ding, 'hafen_klein', 112, 104, i, farben=36, anker=[56, 77])
    for i in range(1, 5):
        einzeln(p + 'insel-piraten-%d' % i, 'Totenkopf-Insel, Schlupfwinkel der Piraten', ding, 'insel_pirat', 112, 104, i, farben=36, anker=[56, 77])
    for n in ('spinne', 'riese', 'geist', 'seeschlange'):
        einzeln(p + 'insel-' + n, 'Ungeheuer-Insel: ' + figuren.FIGUREN[n][0], ding, 'insel_ungeheuer', 136, 116, n, farben=40, anker=[68, 86])
    for n in ('basra', 'nhill', 'ayr', 'souan', 'bur'):
        einzeln(p + 'stadt-' + n, 'Großer Hafen ' + n.capitalize(), ding, 'hafen_gross', 200, 160, n, farben=48, anker=[100, 118])
    einzeln(p + 'hoehle-diebe', 'Höhle der Diebe, zupackende Hand', ding, 'hoehle', 176, 136, 'diebe', farben=40, anker=[88, 102])
    einzeln(p + 'hoehle-piraten', 'Höhle der Piraten, großer Totenschädel', ding, 'hoehle', 176, 136, 'piraten', farben=40, anker=[88, 102])
    for i, r in enumerate(('o', 'so', 's', 'sw', 'w', 'nw', 'n', 'no')):
        einzeln(p + 'seeweg-pfeil-' + r, 'Seeweg, Fahrtrichtung ' + r.upper(), ding, 'seepfeil', 28, 28, i * 45, farben=6, anker=[14, 14])
    einzeln(p + 'seeweg-punkt', 'Seeweg, Wegpunkt zwischen den Feldern', ding, 'seepunkt', 16, 16, farben=6, anker=[8, 8])
    einzeln(p + 'kompassrose', 'Kompassrose', ding, 'kompass', 104, 112, farben=24, anker=[52, 60])
    folge(p + 'feld-waehlbar', 'Ring um ein Feld, das man erreichen kann', ding, 8, 10, True, phase=lambda t: ('markierung', 128, 64, t), farben=6, anker=[64, 32])
    folge(p + 'feld-aktiv', 'Ring um das Schiff, das am Zug ist', ding, 8, 10, True, phase=lambda t: ('markierung', 128, 64, t, '#ffffff'), farben=6, anker=[64, 32])

    for n, (fn, sch, fps, text) in dinge.WIRKUNGEN.items():
        folge('effekte/' + n, text, ding, 12 if n in ('sanduhr', 'schatz', 'goldregen') else 8, fps, sch, phase=lambda t, fn=fn.__name__: (fn, 96, 96, t), farben=24)
    for n, (_, musik, text) in szenen.SZENEN.items():
        einzeln('szenen/' + n, text, szene, n, farben=56, musik=musik)

    einzeln('ui/tafel', 'Pergamenttafel, border-image-slice 24', ding, 'tafel', 96, 96, farben=20, schnitt=24)
    for s in ('normal', 'aktiv', 'gedrueckt', 'gesperrt'):
        einzeln('ui/knopf-' + s, 'Knopf, Zustand %s, border-image-slice 14 18' % s, ding, 'knopf', 120, 40, s, farben=14, schnitt=[14, 18])
    einzeln('ui/logo', 'Schriftzug SINDBAD', ding, 'logo', 420, 120, farben=28)


def bauen(i):
    pfad, text, fn, bilder, farben, extra = A[i]
    r = []
    for a in bilder:
        b = fn(*a)
        glatt = pfad.startswith(('spielplan/wasser', 'karten/ecken', 'zeichen/', 'ui/tafel'))
        # Animationen bekommen wenig Korn, damit die Flächen zwischen den Bildern nicht flimmern
        r.append(b.rastern(korn=0 if glatt else 2.5 if 'fps' in extra else 4, ruhe=karten.PAPIER if pfad.startswith('karten') else None))
    pal = palette(r, farben)
    h, w = r[0].shape[:2]
    eintrag = {'text': text, 'breite': w, 'hoehe': h}
    dateien = []
    for k, x in enumerate(r):
        d = pfad + ('/%02d.svg' % (k + 1) if 'fps' in extra else '.svg')
        ziel = os.path.join(ZIEL, d)
        os.makedirs(os.path.dirname(ziel), exist_ok=True)
        with open(ziel, 'w') as f:
            f.write(als_svg(zuordnen(x, pal), pal, text))
        dateien.append(d)
    if 'fps' in extra:
        eintrag['bilder'] = dateien
    else:
        eintrag['datei'] = dateien[0]
    eintrag.update(extra)
    return pfad, eintrag


auftraege()

if __name__ == '__main__':
    wahl = [i for i, a in enumerate(A) if len(sys.argv) < 2 or any(a[0].startswith(x) for x in sys.argv[1:])]
    with ProcessPoolExecutor() as ex:
        neu = dict(ex.map(bauen, wahl))
    mf = os.path.join(ZIEL, 'manifest.json')
    alt = json.load(open(mf)) if len(sys.argv) > 1 and os.path.exists(mf) else {}
    alt.update(neu)
    ordnung = {a[0]: i for i, a in enumerate(A)}
    alt = {k: alt[k] for k in sorted((k for k in alt if k in ordnung), key=ordnung.get)}
    json.dump(alt, open(mf, 'w'), ensure_ascii=False, indent=1)
    print('%d Assets, %d Dateien' % (len(neu), sum(len(e.get('bilder', [0])) for e in neu.values())))
