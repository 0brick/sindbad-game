#!/usr/bin/env python3
"""Baut alle Spielgrafiken als einzelne SVG-Dateien nach assets/images und schreibt manifest.json.

Aufruf:  python3 packages/art/bau.py [Teilpfad ...]     z. B. bau.py karten/ figuren/spinne
         python3 packages/art/bau.py --teil 2/6         nur das zweite von sechs Sechsteln
Braucht: numpy, Pillow, einen C-Compiler und das Programm resvg. Schriften: Liberation Sans, Nimbus Roman (nur beim Bau).
"""
import fcntl, functools, json, os, sys
os.environ.setdefault('OMP_NUM_THREADS', '2')
from concurrent.futures import ProcessPoolExecutor
import modell
from pinsel import Bild
import bedien, dinge, karten, motive, motive_eigene, plan, szenen, zeichen

ZIEL = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'images'))
A, REZEPTE = {}, {}                                                                 # Pfad -> (Text, Zeichner je Bild, Farben, Angaben)
P = functools.partial


def einzeln(pfad, text, fn, *a, farben=32, **x): A[pfad] = (text, [P(fn, *a)], farben, x)


def folge(pfad, text, fn, bilder, fps, schleife, farben=40, **x):
    """`fn(t)`; bei Schleifen folgt auf das letzte Bild wieder das erste, sonst endet t genau bei 1."""
    A[pfad] = (text, [P(fn, i / (bilder if schleife else bilder - 1)) for i in range(bilder)], farben, dict(x, fps=fps, schleife=schleife))


def symbol(fn, *a):
    b = Bild(64, 56, 3, zitter=.08)
    with b.bei(32, 28, 1.05): getattr(zeichen, fn)(b, *a)
    return b


def anker(b, h, unten): return [b // 2, round(h * (1 - unten))]
def _t(fn, *vor): return lambda t: fn(*vor, t)                                     # Zeit als letztes Argument


# ================================================================ Karten
TYP = {'karten-verlieren': '2', 'tauben-verlieren': '3', 'aussetzen': '4', 'nochmal': '5', 'tausch-perlen-diamanten': '6', 'tausch-diamanten-perlen': '7', 'schiff-vor': '8', 'schiff-zurueck': '9', 'hoehle-diebe': '10', 'hoehle-piraten': '11',
       'stadt-nhill': '12', 'stadt-souan': '13', 'raub-perlen-diamanten': '14a', 'raub-ambra-elfenbein': '14b', 'verlust-elfenbein': '15a', 'verlust-perlen-diamanten': '15b', 'verlust-ambra-elfenbein': '15c', 'verlust-perlen': '15d', 'verlust-ambra': '15e', 'verlust-diamanten': '15f',
       'diebstahl-ambra-elfenbein': '16a', 'diebstahl-diamanten': '16b', 'diebstahl-geld': '16c', 'diebstahl-elfenbein': '16d', 'diebstahl-perlen': '16e', 'diebstahl-ambra': '16f', 'ueberfahrt-piraten': '17', 'ueberfahrt-diebe': '18', 'gluecksspiel-perlen-diamanten': '19a', 'gluecksspiel-ambra-elfenbein': '19b',
       'markt': '20a', 'verkauf-perlen': '20b', 'verkauf-diamanten': '20c', 'verkauf-elfenbein': '20d', 'verkauf-ambra': '20e', 'gefahr-elfenbein-18': '21a', 'gefahr-ambra-9': '21b', 'gefahr-ambra-6': '21c', 'gefahr-diamanten-5': '21d', 'gefahr-diamanten-7': '21e', 'gefahr-perlen': '21f', 'gefahr-perlen-diamant': '21g', 'gefahr-elfenbein-12': '21h',
       'teppich': '24', 'magnetberg': '25', 'kalif': '26', 'karawane': '28', 'hochzeit': '29', 'sesam': '30'}
GEWINN = {'nest': '1a-1', 'pelikane': '1a-2', 'versunkene-truhe': '1b-1', 'stosszaehne-am-strand': '1b-2', 'verbundener-fuss': '1b-4', 'gerippe': '1c-2', 'rappe': '1c-2', 'rochen': '1d-5', 'kerzengasse': '1e',
          'flaschengeist': '22', 'schwimmer': '23', 'affe-am-wrack': '27', 'wasserfall': '27', 'raeuber-in-kruegen': '31'}      # Motiv → Feld: Funde laut Foto, dazu Motive für eigene Karten
FOTO = {'versunkene-truhe': (4, 0), 'nest': (3, 0), 'grube': (5, 0), 'vulkan': (6, 1), 'stosszaehne-am-strand': (4, 0), 'gerippe': (1, 0), 'wasserfall': (5, 0), 'affe-am-wrack': (5, 0), 'verbundener-fuss': (1, 0), 'alter-vom-meer': (5, 1), 'piratenduell': (1, 0),
        'flaschengeist': (5, 1), 'rappe': (1, 0), 'meergeist': (6, 1), 'vogel-roch': (6, 1), 'harpyie': (2, 1), 'schwimmer': (2, 0), 'riesenaffe': (6, 0), 'rochen': (4, 0)}   # Wert und Taube laut Foto
MENGE = {'1a': '1a-2', '1b': '1b-5', '1c': '1c-3', '1d': '1d-10', '1e': '1e'}      # Mengen wie in backend/src/rules/cards.ts
STAPEL = {'gruen': '1a 1b 1c 1d 1e 2 3 4 5 8 9 10 11 12 13 14a 14b 21a 21b 21c 21d 21e 21f 21g 21h 22 23 24 25 26 27', 'gelb': '4 5 6 7 15a 15b 15c 15d 15e 15f 16a 16b 16c 16d 16e 16f 17 18 19a 19b 20a 20b 20c 20d 20e 28 29 30 31'}


def kartenteile():
    feld = {n: GEWINN.get(n) or TYP[m[1]] for n, m in motive.MOTIVE.items()}; typ = {n: f.split('-')[0] for n, f in feld.items()}
    for n, (titel, _, satz, beleg, fn) in motive.MOTIVE.items():
        w = FOTO.get(n); einzeln('karten/motive/' + n, titel, fn, farben=56, lage=[18, 18], typ=typ[n], stapel=satz, feld='karten/felder/' + feld[n], beleg=beleg, **({'foto': {'wert': w[0], 'taube': bool(w[1])}} if w and satz == 'gruen' else {}))
    for k, v in karten.FELDER.items(): einzeln('karten/felder/' + k, 'Symbolfeld Typ ' + k, karten.feld, v, farben=8, lage=[18, 288], typ=k.split('-')[0])
    einzeln('karten/rahmen', 'Papierrand mit Kontur, liegt über Motiv und Symbolfeld', karten.rahmen, farben=4)
    for n in range(1, 7): einzeln('karten/ecken/wert-%d' % n, 'Kartenwert %d, linke Ecke' % n, karten.wert, n, farben=4)
    einzeln('karten/ecken/frage', 'Karte darf abgelehnt werden, rechte Ecke', karten.ecke_frage, farben=4); einzeln('karten/ecken/taube', 'Abenteuer zum Erzählen, rechte Ecke', karten.ecke_taube, farben=5)
    for s, t in (('gruen', 'unerforschte Welt'), ('gelb', 'bekannte Welt')): einzeln('karten/rueckseite-' + s, 'Rückseite: ' + t, karten.rueckseite, s, farben=6)
    einzeln('karten/ablage', 'Leerer Kartenplatz', bedien.ablage, farben=6)
    for satz, typen in STAPEL.items():
        for t in typen.split():                                                    # eigene Farbe zuerst, sonst das Motiv des anderen Stapels
            eigene = [n for n in typ if typ[n] == t and motive.MOTIVE[n][2] == satz]; m = eigene or [n for n in typ if typ[n] == t]
            REZEPTE['karten/%s/%s' % (satz, t)] = {'text': 'Karte Typ %s, %s' % (t, 'unerforschte Welt' if satz == 'gruen' else 'bekannte Welt'), 'breite': karten.BREITE, 'hoehe': karten.HOEHE, 'typ': t, 'ablehnbar': t[:2] in ('17', '18', '19', '20', '21', '30'),
                'motive': ['karten/motive/' + n for n in m], 'feld': 'karten/felder/' + MENGE.get(t, t)}


# ================================================================ Alles übrige
def material():
    for n, t in (('perle', 'Perle'), ('diamant', 'Diamant'), ('elfenbein', 'Elfenbein'), ('ambra', 'Ambra')):
        einzeln('waren/%s-1' % n, t + ', eine Ware', dinge.ware, n, 1); einzeln('waren/%s-5' % n, t + ', Kiste mit fünf Waren', dinge.ware, n, 5)
    for w in dinge.SCHEINE: einzeln('geld/%d' % w, '%s Miskhals' % format(w, ',').replace(',', '.'), dinge.schein, w, farben=14, wert=w)
    for n in range(1, 7): einzeln('wuerfel/augen-%d' % n, 'Würfelergebnis %d' % n, dinge.augen, n, farben=20, anker=anker(96, 96, .22))
    folge('wuerfel/wurf', 'Rollender Würfel, danach augen-n mit gleichem Anker zeigen', dinge.wurf, 14, 16, False, farben=20, anker=anker(208, 128, .22))
    for n, t in dinge.FIGUREN.items():
        einzeln('spielsteine/' + n, t + ': Figur auf dem Spielplan', dinge.spielstein, n, anker=anker(128, 136, .2)); einzeln('trophaeen/' + n, t + ': Trophäe, 250.000 Miskhals', dinge.trophaee, n)
        for lage, bilder, fps, schl in (('ruhe', 8, 7, True), ('angriff', 10, 14, False), ('besiegt', 10, 11, False)):
            folge('figuren/%s/%s' % (n, lage), '%s: %s' % (t, lage), P(lambda n, l, t: dinge.kaempfer(n, t, l), n, lage), bilder, fps, schl, anker=dinge.BUEHNE[2], blick='links')
    for f, (_, _, adj) in dinge.SEGEL.items():
        for lage, t, bilder, fps, schl in (('fahrt', 'fährt', 8, 9, True), ('ruhe', 'liegt vor Anker', 8, 5, True), ('untergang', 'geht unter', 10, 10, False)):
            folge('figuren/feluke-%s/%s' % (f, lage), '%s Feluke %s' % (adj, t), P(lambda f, l, t: dinge.feluke(f, t, l), f, lage), bilder, fps, schl, anker=anker(136, 136, .27), blick='rechts')
        einzeln('portraets/' + f, 'Kapitän der Feluke, Farbe ' + f, dinge.portraet, f, farben=48); einzeln('portraets/rahmen-' + f, 'Goldring in Spielerfarbe, über das Porträt legen', dinge.rahmen_rund, f, farben=20)
    for n, (fn, bilder, schl, fps, t) in dinge.WIRKUNGEN.items(): folge('effekte/' + n, t, fn, bilder, fps, schl, farben=28)


def spielplan():
    p = 'spielplan/'
    def teil(name, text, fn, *a, b, h, unten, farben=40, **x): einzeln(p + name, text, fn, *a, farben=farben, anker=anker(b, h, unten), **x)
    A[p + 'wasser'] = ('Meer, nahtlos kachelbar', [P(plan.flaeche, 'wasser', i / 8) for i in range(8)], 6, dict(fps=5, schleife=True, kachel=True))
    for n, t in (('sand', 'Wüste'), ('dschungel', 'Dschungel')): einzeln(p + 'boden-' + n, t + ', nahtlos kachelbar', plan.flaeche, n, farben=6, kachel=True)
    for i in range(12): teil('insel-gruen-%d' % (i + 1), 'Grüne Insel (unerforschte Welt)', plan.insel_gruen, i, b=128, h=112, unten=.32)
    for i in (1, 2): teil('insel-vulkan-%d' % i, 'Grüne Insel mit Vulkan, dazu spielplan/rauch über dem Krater', plan.vulkan, i, b=128, h=128, unten=.32)
    folge(p + 'rauch', 'Rauchfahne für die Vulkaninseln', plan.rauch, 8, 7, True, farben=16, anker=anker(80, 96, .04))
    for i in range(6): teil('insel-gelb-%d' % (i + 1), 'Gelbe Insel (bekannte Welt)', plan.insel_gelb, i, b=136, h=136, unten=.28)
    for i in range(6): teil('hafen-klein-%d' % (i + 1), 'Kleiner gelber Hafen auf dem Festland', plan.hafen_gelb, i, b=160, h=136, unten=.3)
    teil('steg', 'Anlegesteg nach rechts, vom Programm gedreht', plan.steg, b=72, h=72, unten=.5)
    for i in range(4): teil('insel-piraten-%d' % (i + 1), 'Totenkopf-Insel, Schlupfwinkel der Piraten', plan.insel_piraten, i, b=136, h=120, unten=.36)
    for i, n in enumerate(('spinne', 'riese', 'geist', 'seeschlange')): teil('insel-' + n, 'Ungeheuer-Insel, dazu spielsteine/' + n, plan.insel_ungeheuer, i, b=168, h=128, unten=.4)
    for n in ('basra', 'nhill', 'ayr', 'souan', 'bur'):
        teil('stadt-' + n, 'Großer Hafen %s: Häuser hinter dem Hafenbecken' % n.capitalize(), plan.stadt_teil, n, b=320, h=224, unten=.22, farben=56)
        for o in ('unten', 'oben'): einzeln(p + 'bogen-%s-%s' % (n, o), 'Hafenbogen %s, Öffnung nach %s' % (n.capitalize(), o), plan.hafenbogen, n.upper(), o == 'oben', farben=8, anker=[100, 100])
    einzeln(p + 'bogen-leer', 'Hafenbogen ohne Namen für erfundene Städte', plan.hafenbogen, '', False, farben=8, anker=[100, 100])
    for n, t in (('diebe', 'Höhle der Diebe, zupackende Hand'), ('piraten', 'Höhle der Piraten, großer Totenschädel')): teil('hoehle-' + n, t, plan.hoehle, n, b=280, h=224, unten=.36, farben=48)
    for i in range(4): teil('klippe-%d' % (i + 1), 'Felsen an der Küste', plan.klippe, i, b=136, h=96, unten=.3)
    for i in range(3): teil('seefels-%d' % (i + 1), 'Fels im Meer', plan.seefels, i, b=56, h=56, unten=.38)
    for art, zahl, b, h in (('palmen', 4, 136, 104), ('dschungel', 4, 136, 104), ('busch', 3, 56, 48), ('kaktus', 2, 48, 56)):
        for i in range(1, zahl + 1): teil('%s-%d' % (art, i), 'Bewuchs auf dem Festland: ' + art, plan.gewaechs, art, i, b=b, h=h, unten=.22)
    for n in ('karawane', 'zelte', 'oase', 'ruine', 'duene'): teil(n, 'Schmuck auf dem Festland: ' + n, plan.beiwerk, n, b=136, h=104, unten=.28)
    for n in plan.ZIERSCHIFFE: teil('schiff-' + n, 'Schiff als Schmuck, Segelzeichen ' + n, plan.zierschiff, n, b=112, h=112, unten=.3)
    for n, t in (('wal', 'Wal taucht auf'), ('fische', 'Springende Fische')): folge(p + n, t, P(plan.meerestier, n), 10, 8, True, farben=20, anker=anker(112, 80, .3))
    einzeln(p + 'kompassrose', 'Kompassrose', plan.kompassrose, farben=10, anker=[80, 96])
    for n, t, g in (('pfeil', 'Fahrtrichtung, zeigt nach rechts, vom Programm gedreht', 32), ('punkt', 'Wegpunkt', 16)): einzeln(p + 'seeweg-' + n, t, plan.seeweg, n, farben=2, anker=[g // 2, g // 2])
    einzeln(p + 'preisschild', 'Pergamentfähnchen für Warenpreise', plan.preisschild, farben=5, schnitt=[12, 20]); einzeln(p + 'erzaehlort', 'Hier kann man Abenteuer erzählen', plan.erzaehlort, farben=5, anker=[36, 32]); einzeln(p + 'rand-ecke', 'Eckbeschlag des Planrands, links oben', plan.rand_ecke, farben=6); einzeln(p + 'fund', 'Verlorener Schatz auf einer Insel', plan.fund, anker=anker(56, 56, .22))
    for n, f, t in (('waehlbar', '#ffd84a', 'Feld, das man erreichen kann'), ('aktiv', '#ffffff', 'Feld des Spielers am Zug'), ('gefahr', '#f0564a', 'Feld mit Ungeheuer oder Piraten in Reichweite')): folge(p + 'feld-' + n, t, P(lambda f, t: plan.ring(t, f), f), 8, 10, True, farben=4, anker=[80, 56])


SYMBOLE = [('perle', 'perle', 'Perlen'), ('diamant', 'diamant', 'Diamanten'), ('elfenbein', 'elfenbein', 'Elfenbein'), ('ambra', 'ambra', 'Ambra'), ('feluke', 'feluke', 'Feluke'), ('geldbeutel', 'geldbeutel', 'Miskhals'), ('sanduhr', 'sanduhr', 'Eine Runde aussetzen'), ('hoehle-diebe', 'hoehle_diebe', 'Höhle der Diebe'),
           ('hoehle-piraten', 'hoehle_piraten', 'Höhle der Piraten'), ('totenkopf', 'totenkopf', 'Tödliche Gefahr'), ('schicksalswuerfel', 'wuerfel_schraeg', 'Diese Zahl besser nicht würfeln'), ('karten-verboten', 'karten_verboten', 'Alle Karten verlieren'), ('taube', 'taube', 'Abenteuer-Symbol'), ('wurfhand', 'wurfhand', 'Glücksspiel'),
           ('waage', 'waage', 'Verkaufen'), ('truhe', 'truhe', 'Waren werden zum verlorenen Schatz'), ('wellen', 'wellen', 'Sofort noch einmal am Zug'), ('pfeil', 'pfeil', 'Bewegung oder Verlust nach'), ('pfeil-zurueck', 'pfeil_zurueck', 'Zurück'), ('fragezeichen', 'fragezeichen', 'Karte darf abgelehnt werden')]


def bedienung():
    for d, fn, t in SYMBOLE: einzeln('zeichen/' + d, t, symbol, fn, farben=8)
    for n in range(1, 7):
        einzeln('zeichen/wuerfel-%d' % n, 'Mindestens %d würfeln' % n, symbol, 'wuerfel', n, zeichen.CREME, 16, farben=8)
        for zahl, name in ((2, 'paerchen'), (3, 'drilling')): einzeln('zeichen/%s-%d' % (name, n), '%s ab %d' % ('Pärchen' if zahl == 2 else 'Drilling', n), symbol, 'karten', n, zahl, farben=8)
    for n, (fn, musik, t) in szenen.SZENEN.items(): einzeln('szenen/' + n, t, fn, farben=56, musik=musik)
    u = 'ui/'; einzeln(u + 'logo', 'Schriftzug SINDBAD', bedien.logo, farben=14); einzeln(u + 'zierleiste', 'Trennlinie unter Überschriften', bedien.zierleiste, farben=6)
    einzeln(u + 'hintergrund', 'Kartentisch: Hintergrund für Wartebereich, Einstellungen, Endabrechnung', bedien.tisch, farben=56)
    for n, t in (('pergament', 'Tafel für Text und Formulare'), ('holz', 'Tafel für Karten und Waren'), ('dunkel', 'Tafel für Hinweise über dem Spielplan')): einzeln(u + 'tafel-' + n, t, bedien.tafel, n, farben=26, schnitt=40)
    for n, f in (('rot', '#b8323a'), ('blau', '#2f5f96'), ('gruen', '#2f7a50')): einzeln(u + 'band-' + n, 'Schriftband für Überschriften und Ansagen', bedien.band, f, farben=16, schnitt=[0, 72])
    for a in bedien.KNOPF:
        for z in bedien.ZUSTAENDE: einzeln(u + 'knopf-%s-%s' % (a, z), 'Knopf %s, Zustand %s' % (a, z), bedien.knopf, a, z, farben=18, schnitt=[24, 28])
    for z in bedien.ZUSTAENDE: einzeln(u + 'knopf-rund-' + z, 'Runder Knopf für ein Symbol, Zustand ' + z, bedien.knopf_rund, z, farben=16)
    for an, n in ((True, 'an'), (False, 'aus')): einzeln(u + 'schalter-' + n, 'Schalter ' + n, bedien.schalter, an, farben=16); einzeln(u + 'haken-' + n, 'Auswahlkästchen ' + n, bedien.haken, an, farben=12); einzeln(u + 'reiter-' + n, 'Karteireiter ' + n, bedien.reiter, an, farben=14, schnitt=[20, 24, 0, 24])
    for n in ('schiene', 'fuellung', 'knopf'): einzeln(u + 'regler-' + n, 'Schieberegler: ' + n, bedien.regler, n, farben=14)
    for n in ('rahmen', 'fuellung'): einzeln(u + 'balken-' + n, 'Fortschritt, Zuglänge: ' + n, bedien.balken, n, farben=14)
    for n in ('normal', 'aktiv', 'fehler'): einzeln(u + 'eingabe-' + n, 'Eingabefeld, Zustand ' + n, bedien.eingabe, n, farben=14, schnitt=20)
    for n in ('leer', 'gefuellt', 'aktiv'): einzeln(u + 'codefeld-' + n, 'Ein Zeichen des Raumcodes, ' + n, bedien.codefeld, n, farben=14)
    for n in ('besetzt', 'frei'): einzeln(u + 'sitz-' + n, 'Platz im Wartebereich, ' + n, bedien.sitz, n, farben=24, schnitt=[28, 28, 28, 92])
    for n, f in (('rot', '#c23a38'), ('blau', '#2f6f96'), ('gruen', '#2f8a5a'), ('dunkel', '#3a3044')): einzeln(u + 'plakette-' + n, 'Zähler; Zahl setzt das Programm', bedien.plakette, f, farben=12)
    folge(u + 'laden', 'Warteanzeige: Kompassnadel sucht den Kurs', bedien.laden, 16, 14, True, farben=20); folge(u + 'am-zug', 'Zeiger über dem Schiff am Zug', bedien.am_zug, 12, 12, True, farben=12)
    einzeln(u + 'sieg', 'Lorbeer und Pokal', bedien.banner, True); einzeln(u + 'niederlage', 'Lorbeer und Wrack', bedien.banner, False)
    einzeln(u + 'zeiger-pfeil', 'Mauszeiger', bedien.zeiger, 'pfeil', farben=4, anker=[5, 4]); einzeln(u + 'zeiger-hand', 'Mauszeiger über Anklickbarem', bedien.zeiger, 'hand', farben=4, anker=[16, 4])
    for n, (t, _) in bedien.SYMBOLE.items(): einzeln(u + 'symbole/' + n, t, bedien.symbol, n, farben=10)


def zeichne(fns, farben, titel):
    """Zeichner liefern pinsel.Bild (flach), modell.Szene oder (Pixel, B, H, fein); Rückgabe: SVG-Texte, Breite, Höhe."""
    r = [fn() for fn in fns]; e = r[0]
    if isinstance(e, Bild): return [modell.flach(b, titel, farben) for b in r], e.w, e.h
    if isinstance(e, modell.Szene): return modell.vektor([s.bild() for s in r], e.B, e.H_, e.fein, e.ss, farben, titel=titel), e.B, e.H_
    if isinstance(e, tuple): return modell.vektor([x[0] for x in r], *e[1:], 1, farben, titel=titel), e[1], e[2]
    return modell.vektor(r, 256, 256, 2, 1, farben, klein=6, titel=titel), 256, 256


def bauen(pfad):
    text, fns, farben, extra = A[pfad]; bilder, b, h = zeichne(fns, farben, text); dateien = []
    for k, x in enumerate(bilder):
        d = pfad + ('/%02d.svg' % (k + 1) if 'fps' in extra else '.svg'); ziel = os.path.join(ZIEL, d); os.makedirs(os.path.dirname(ziel), exist_ok=True); open(ziel, 'w').write(x); dateien.append(d)
    return pfad, {'text': text, 'breite': b, 'hoehe': h, **({'bilder': dateien} if 'fps' in extra else {'datei': dateien[0]}), **extra}


def manifest(neu):
    """Ergänzt das Manifest; gesperrt, damit mehrere Teilläufe gleichzeitig schreiben können."""
    mf = os.path.join(ZIEL, 'manifest.json')
    with open(mf, 'a+') as f:
        fcntl.flock(f, fcntl.LOCK_EX); f.seek(0); alt = json.loads(f.read() or '{}'); alt.update(neu); alt.update(REZEPTE); alt = {k: alt[k] for k in [*A, *REZEPTE] if k in alt}
        f.seek(0); f.truncate(); json.dump(alt, f, ensure_ascii=False, indent=1); f.write('\n')


kartenteile(); material(); spielplan(); bedienung()

if __name__ == '__main__':
    arg = sys.argv[1:]; wahl = list(A)
    if arg[:1] == ['--teil']: i, n = map(int, arg[1].split('/')); wahl = wahl[i - 1::n]
    elif arg: wahl = [k for k in A if any(k.startswith(x) for x in arg)]
    wahl.sort(key=lambda k: -len(A[k][1]))
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 4) // 3)) as ex: neu = dict(ex.map(bauen, wahl))
    manifest(neu); print('%d Assets, %d Dateien' % (len(neu), sum(len(e.get('bilder', [0])) for e in neu.values())))
