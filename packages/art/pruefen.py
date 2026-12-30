#!/usr/bin/env python3
"""Prüft die gebauten Grafiken gegen Manifest, Bauliste und Spielregeln. Aufruf: python3 packages/art/pruefen.py"""
import json, os, re, sys
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor

ZIEL = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'images'))
ERLAUBT = {'svg': {'viewBox', 'width', 'height'}, 'title': set(), 'g': {'transform', 'stroke-width', 'stroke-linejoin'}, 'path': {'d', 'fill', 'stroke', 'fill-opacity'}}   # keine Schriften, Bilder, Skripte
ZAHL = re.compile(r'-?\d*\.?\d+'); PFAD = re.compile(r'^[MmLlHhVvCcSsQqTtZz\d\s,.\-]*$')


def datei(a):
    d, b, h = a; p = os.path.join(ZIEL, d); f = []
    if not os.path.exists(p): return ['fehlt: ' + d], None
    roh = open(p).read(); w = ET.fromstring(roh); pfade = 0
    for k in w.iter():
        t = k.tag.split('}')[1]; pfade += t == 'path'
        if t not in ERLAUBT or set(k.attrib) - ERLAUBT[t]: f.append('%s enthält <%s %s>' % (d, t, set(k.attrib)))
        if t == 'path' and not PFAD.match(k.get('d')): f.append('ungültiger Pfad in ' + d)
    if w.get('viewBox') != '0 0 %d %d' % (b, h): f.append('Größe falsch: ' + d)
    if not pfade: f.append('leeres Bild: ' + d)
    if not (w.find('{*}title') is not None and w.find('{*}title').text): f.append('ohne Titel: ' + d)
    return f, hash(re.sub(r'<title>.*?</title>', '', roh))


def main():
    import bau, motive
    M = json.load(open(os.path.join(ZIEL, 'manifest.json'))); fehler = []
    def pruefe(ok, text): ok or fehler.append(text)
    pruefe(set(M) == {*bau.A, *bau.REZEPTE}, 'Manifest und Bauliste weichen ab: %s' % sorted(set(M) ^ {*bau.A, *bau.REZEPTE})[:8])
    bilder = {n: e for n, e in M.items() if 'datei' in e or 'bilder' in e}; liste = [(d, e['breite'], e['hoehe']) for e in bilder.values() for d in e.get('bilder') or [e['datei']]]
    with ProcessPoolExecutor() as ex: summe = dict(zip([d for d, *_ in liste], ex.map(datei, liste, chunksize=16)))
    for f, _ in summe.values(): fehler.extend(f)
    for n, e in bilder.items():
        if 'bilder' in e:
            s = [summe[d][1] for d in e['bilder']]; pruefe(len(set(s)) >= len(s) - 1, 'doppelte Bilder in ' + n); pruefe(e['fps'] > 0 and isinstance(e['schleife'], bool), 'Angaben fehlen: ' + n)
        if 'anker' in e: pruefe(0 <= e['anker'][0] <= e['breite'] and 0 <= e['anker'][1] <= e['hoehe'], 'Anker außerhalb: ' + n)
    da = {os.path.relpath(os.path.join(r, f), ZIEL) for r, _, fs in os.walk(ZIEL) for f in fs if f.endswith('.svg')}
    pruefe(da == set(summe), 'nicht im Manifest: %s' % sorted(da - set(summe))[:8])

    # Karten: jedes Rezept vollständig, Fragezeichen und Werte laut Anleitung S. 12–16
    for n, e in M.items():
        if 'motive' in e:
            pruefe(e['motive'] and all(m in bilder for m in e['motive']) and e['feld'] in bilder, 'Rezept unvollständig: ' + n)
            pruefe(e['ablehnbar'] == bool(re.match(r'(17|18|19|20|21|30)', e['typ'])), 'Fragezeichen: ' + n)
    import karten
    gefahr = {n: v[1:] for n, v in karten.FELDER.items() if v[0] == 'gefahr'}
    pruefe(gefahr == {'21a': ([(18, 'E')], 5, 5), '21b': ([(9, 'A')], 5, 5), '21c': ([(6, 'A')], 4, 4), '21d': ([(5, 'D')], 4, 4), '21e': ([(7, 'D')], 5, 5), '21f': ([(12, 'P')], 3, 2), '21g': ([(7, 'P'), (1, 'D')], 3, 3), '21h': ([(12, 'E')], 4, 4)}, 'Werte Typ 21')
    pruefe(sum(m[3] == 'foto' for m in motive.MOTIVE.values()) == 31, 'Zahl der Motive nach Foto')
    # Farbige Teile vollständig, ein Bühnenbild je Musikthema
    for f in ('rot', 'blau', 'gelb', 'gruen', 'weiss'): pruefe(all(k in M for k in ('portraets/' + f, 'portraets/rahmen-' + f, *('figuren/feluke-%s/%s' % (f, l) for l in ('fahrt', 'ruhe', 'untergang')))), 'Spielerfarbe unvollständig: ' + f)
    musik = open(os.path.join(ZIEL, '..', '..', 'packages', 'music', 'src', 'manifest.ts')).read(); themen = set(re.findall(r"^  '([\w-]+)': \{ title: '[^']*', seconds", musik, re.M))
    pruefe({e['musik'] for e in M.values() if 'musik' in e} == themen, 'Musikthemen ohne Szene oder umgekehrt')
    print('\n'.join(fehler[:40]) or 'In Ordnung: %d Einträge, %d SVG-Dateien, %.0f MB' % (len(M), len(summe), sum(os.path.getsize(os.path.join(ZIEL, d)) for d in summe) / 1e6)); sys.exit(bool(fehler))


if __name__ == '__main__': main()
