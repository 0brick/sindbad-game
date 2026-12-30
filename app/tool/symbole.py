"""Schneidet das App-Symbol aus dem Titelbild und legt es für alle Plattformen ab: python tool/symbole.py"""
from pathlib import Path
from PIL import Image, ImageDraw

app = Path(__file__).parent.parent
bild = Image.open(app / 'assets/bilder/szenen/titel.webp').convert('RGB')
b, h = bild.size
# Das große Segel mit dem Halbmond, Maße als Anteil der Bildhöhe
x, y, s = (round(v * h) for v in (.075, .10, .72))
symbol = bild.crop((x, y, x + s, y + s)).resize((1024, 1024), Image.LANCZOS)


def rund(größe, radius=.2):
    maske = Image.new('L', (1024, 1024)); ImageDraw.Draw(maske).rounded_rectangle((0, 0, 1023, 1023), radius * 1024, fill=255)
    bild = symbol.convert('RGBA'); bild.putalpha(maske)
    return bild.resize((größe, größe), Image.LANCZOS)


def eckig(größe): return symbol.resize((größe, größe), Image.LANCZOS)


for g in (192, 512):
    rund(g).save(app / f'web/icons/Icon-{g}.png', optimize=True); eckig(g).save(app / f'web/icons/Icon-maskable-{g}.png', optimize=True)
rund(48).save(app / 'web/favicon.png', optimize=True)
for name, g in dict(mdpi=48, hdpi=72, xhdpi=96, xxhdpi=144, xxxhdpi=192).items():
    rund(g).save(app / f'android/app/src/main/res/mipmap-{name}/ic_launcher.png', optimize=True)
for datei in (app / 'ios/Runner/Assets.xcassets/AppIcon.appiconset').glob('*.png'):
    eckig(Image.open(datei).width).save(datei, optimize=True)
rund(256).save(app / 'windows/runner/resources/app_icon.ico', sizes=[(g, g) for g in (16, 24, 32, 48, 64, 128, 256)])
