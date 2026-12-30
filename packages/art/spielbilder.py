"""Rastert die SVG-Bilder für die App: app/assets/bilder/*.webp in doppelter Auflösung, dazu karten.json.

Aufruf:  python3 packages/art/spielbilder.py [Teilpfad ...]     braucht resvg und Pillow

Die Zeichnungen bestehen aus zehntausenden Pfaden. Flutter müsste sie bei jedem Öffnen neu zerlegen, als WebP kosten sie nichts.
"""
import io, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

WURZEL = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BILDER = os.path.join(WURZEL, 'assets', 'images'); ZIEL = os.path.join(WURZEL, 'app', 'assets', 'bilder')
M = json.load(open(os.path.join(BILDER, 'manifest.json')))
UNNOETIG = ('ui/hintergrund', 'ui/zeiger', 'ui/laden', 'ui/am-zug', 'karten/ablage',
            *(f'szenen/{n}' for n in ('kampf', 'hoehle', 'bekannte', 'unerforschte', 'wagnis', 'gluecksspiel', 'zweikampf', 'sieg')))          # ersetzt die 3D-Szene oder ein Animationsmodell


def gebraucht(k, e):
    return 'datei' in e and k.split('/')[0] in ('ui', 'karten', 'zeichen', 'geld', 'waren', 'portraets', 'szenen', 'trophaeen') and not k.startswith(UNNOETIG)


def bild(k):
    e = M[k]; faktor = 2.4 if k.startswith('szenen/') else 2
    png = subprocess.run(['resvg', '--zoom', str(faktor), os.path.join(BILDER, e['datei']), '-c'], capture_output=True, check=True).stdout
    b = Image.open(io.BytesIO(png)).convert('RGBA'); pfad = os.path.join(ZIEL, k + '.webp'); os.makedirs(os.path.dirname(pfad), exist_ok=True)
    if b.getextrema()[3][0] == 255: b = b.convert('RGB')
    b.save(pfad, quality=82, alpha_quality=90, method=5); return os.path.getsize(pfad)


if __name__ == '__main__':
    wahl = [k for k, e in M.items() if gebraucht(k, e) and (len(sys.argv) < 2 or any(x in k for x in sys.argv[1:]))]
    with ThreadPoolExecutor(6) as pool: groessen = list(pool.map(bild, wahl))
    rezepte = {k.removeprefix('karten/'): {'motive': [m.removeprefix('karten/motive/') for m in e['motive']], 'feld': e['feld'].removeprefix('karten/felder/')} for k, e in M.items() if 'motive' in e}
    schnitte = {k.removeprefix('ui/'): e['schnitt'] for k, e in M.items() if k.startswith('ui/') and 'schnitt' in e}
    json.dump({'karten': rezepte, 'schnitte': schnitte}, open(os.path.join(ZIEL, 'karten.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    print('%d Bilder, %.1f MB' % (len(wahl), sum(groessen) / 1e6))
