#!/usr/bin/env python3
"""Prüft die gebauten Grafiken gegen Manifest und Spielregeln. Aufruf: python3 packages/art/pruefen.py"""
import json, os, re, sys
import xml.etree.ElementTree as ET
from bau import ZIEL
import motive

M = json.load(open(os.path.join(ZIEL, 'manifest.json')))
fehler = []


def pruefe(ok, text):
    if not ok:
        fehler.append(text)


genannt = set()
for name, e in M.items():
    dateien = e.get('bilder') or [e['datei']]
    genannt.update(dateien)
    inhalt = []
    for d in dateien:
        p = os.path.join(ZIEL, d)
        if not os.path.exists(p):
            fehler.append('fehlt: ' + d)
            continue
        roh = open(p).read()
        wurzel = ET.fromstring(roh)
        tags = {k.tag.split('}')[1] for k in wurzel.iter()}
        pruefe(tags <= {'svg', 'title', 'path'}, '%s enthält %s' % (d, tags))      # keine Schriften, Bilder, Skripte
        pruefe(wurzel.get('viewBox') == '0 0 %d %d' % (e['breite'], e['hoehe']), 'Größe falsch: ' + d)
        pruefe('path' in tags, 'leeres Bild: ' + d)
        inhalt.append(re.sub(r'<title>.*?</title>', '', roh))
    if 'bilder' in e:
        pruefe(len(set(inhalt[:-1])) == len(inhalt) - 1 and inhalt[-1] not in inhalt[1:-1], 'doppelte Bilder in ' + name)   # Anfang = Ende ist erlaubt
        pruefe(e['fps'] > 0 and isinstance(e['schleife'], bool), 'Angaben fehlen: ' + name)

vorhanden = {os.path.relpath(os.path.join(r, f), ZIEL) for r, _, fs in os.walk(ZIEL) for f in fs if f.endswith('.svg')}
pruefe(vorhanden == genannt, 'nicht im Manifest: %s' % sorted(vorhanden - genannt)[:5])

# Vollständigkeit nach docs/02-spielregeln.md
soll = {'gruen': '1a 1b 1c 1d 1e 2 3 4 5 8 9 10 11 12 13 14a 14b 21a 21b 21c 21d 21e 21f 21g 21h',
        'gelb': '4 5 6 7 15a 15b 15c 15d 15e 15f 16a 16b 16c 16d 16e 16f 17 18 19a 19b 20a 20b 20c 20d 20e'}
for satz, typen in soll.items():
    ist = [e['typ'] for n, e in M.items() if n.startswith('karten/%s/' % satz)]
    pruefe(ist == typen.split(), 'Kartentypen %s: %s' % (satz, ist))
    fragen = {e['typ'] for n, e in M.items() if n.startswith('karten/%s/' % satz) and e['ablehnbar']}
    pruefe(fragen == {t for t in typen.split() if re.match(r'(17|18|19|20|21)', t)}, 'Fragezeichen %s' % satz)
gefahr = {n: a[1:] for n, (_, _, a, _) in motive.GRUEN.items() if a[0] == 'gefahr'}
pruefe(gefahr == {'21a': ([(18, 'E')], 5, 5), '21b': ([(9, 'A')], 5, 5), '21c': ([(6, 'A')], 4, 4), '21d': ([(5, 'D')], 4, 4),
                  '21e': ([(7, 'D')], 5, 5), '21f': ([(12, 'P')], 3, 2), '21g': ([(7, 'P'), (1, 'D')], 3, 3), '21h': ([(12, 'E')], 4, 4)}, 'Werte Typ 21')
musik = open(os.path.join(ZIEL, '..', '..', 'packages', 'music', 'src', 'manifest.ts')).read()
themen = set(re.findall(r"^  '([\w-]+)': \{ title: '[^']*', seconds", musik, re.M))
pruefe({e['musik'] for e in M.values() if 'musik' in e} == themen, 'Musikthemen ohne Szene oder umgekehrt')

print('\n'.join(fehler) or 'In Ordnung: %d Assets, %d SVG-Dateien' % (len(M), len(genannt)))
sys.exit(bool(fehler))
