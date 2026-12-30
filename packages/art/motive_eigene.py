"""Motive der eigenen Karten ab Typ 22, siehe docs/02-spielregeln.md. Ergänzt motive.MOTIVE beim Import."""
from motive import *
from bausatz import _heller


@motiv('teppich', 'Der fliegende Teppich', 'teppich', 'gruen')
def _(s=None):
    s = S((0, 1.2, 6), (0, 1.55, 0), 33, **ABEND)
    stadt(s, (0, -2.6, -9), 5.2, 1.6, 4, hoch=1.5, n=18)
    n = 15; oben = [(-1.42 + 2.84 * i / n, .13 * math.sin(i * .95)) for i in range(n + 1)]
    with s.an((0, .92, .1), (14, -16, 7)):
        with s.gruppe(k=.02):
            for (x, y), (x2, y2) in zip(oben, oben[1:]): s.box(((x + x2) / 2, (y + y2) / 2, 0), (.1, .028, .78), M(ROT, 'teppich', f2=GELB, f3=BLAU, s=4), rot=(0, 0, math.degrees(math.atan2(y2 - y, x2 - x))))
        for q in (-1, 1):
            for i in range(9): z = -.72 + i * .18; x, y = oben[-1 if q > 0 else 0]; s.bez((x, y, z), (x + q * .12, y + .02, z), (x + q * .2, y - .12, z), .022, .014, GOLD)
        mensch(s, (0, .06, -.12), 14, 1.12, hemd='#efe6d2', weste='#2f4f9a', hose=ROT, schaerpe=GELB, hut='turban', hutfarbe='#efe6d2', huefte=(0, .16, 0), fussL=(.34, 0, .4), fussR=(-.34, 0, .4), knieL=(1, .4, .5), knieR=(-1, .4, .5), handL=(.72, .95, .3), handR=(-.36, .22, .5), greifL=.1, greifR=.6, richtL=(.8, .6, .2), bart='spitz', mund=1, augen='offen', kopfdreh=(-6, 10, 0), kopfgross=1.1)
    for x, y, z, r in ((-1.5, .1, -.6, .42), (1.55, -.05, -1.2, .5), (-.4, -.25, .5, .38), (.75, -.3, .7, .34), (1.5, 3.1, -4, .55), (-1.7, 2.9, -5, .6)):
        with s.gruppe(KEIN_SCHATTEN, k=.18):
            for d, h, g in ((-.8, -.05, .62), (0, .12, 1), (.85, -.03, .7)): s.ell((x + d * r, y + h * r, z), (r * g, r * g * .62, r * .5), '#f7d3b4')
    return s


@motiv('magnetberg', 'Der Magnetberg', 'magnetberg', 'gruen')
def _(s=None):
    s = S((0, 2.0, 8), (0, 1.75, 0), 33, oben='#3a3f63', mitte='#8d6f86', unten='#e0a27a', wolken=.7, wolkenfarbe='#7b6480', sonnenfarbe='#ffe0b8', schattenfarbe=(.45, .38, .58), nebelfarbe='#a57f8c'); s.meer(-.55, '#5d93a0', '#2c5a72', amp=.16, freq=1.2)
    erz = M('#3d3a4c', 'fels', f2='#5f5a70', s=1.2, glanz=.35)
    with s.gruppe(k=.12): s.fels((.35, .2, -3.2), (1.9, 1.5, 1.2), erz, 3); s.fels((.5, 1.6, -3.3), (1.25, 1.5, .95), erz, 7); s.fels((.75, 3.0, -3.4), (.72, 1.25, .65), erz, 11); s.fels((-.75, .7, -3.0), (.8, 1.0, .7), erz, 5)
    r = random.Random(5)
    for i in range(26):                                                            # Nägel und Klingen haften am Berg
        a, y = r.uniform(-1.15, 1.15), r.uniform(.25, 3.3); w = 1.62 - .36 * y; x = .42 + math.sin(a) * w; z = -3.2 + math.cos(a) * w * .72
        s.kap((x, y, z), (x + math.sin(a) * .26, y + r.uniform(-.1, .14), z + .3), .024, .012, M('#c9d2da', glanz=.7))
        s.ell((x + math.sin(a) * .26, y, z + .31), .04, M('#c9d2da', glanz=.7))
    for x, y, z, w in ((-.35, 1.55, -1.9, 60), (1.2, 1.35, -1.95, -50), (.35, 2.55, -2.35, 20)): saebel(s, (x, y, z), (math.sin(math.radians(w)), math.cos(math.radians(w)), .1), .75)
    s.ell((.75, 4.3, -3.4), (.12, .12, .12), M('#ffe9a8', leucht=1.1), art=KEIN_SCHATTEN)
    for h in (.55, .85, 1.15): s.ring((.75, 4.3, -3.4), h, .018, M('#ffe9a8', leucht=1), rot=(90, 0, 0), art=KEIN_SCHATTEN | OHNE_TUSCHE)
    dhau(s, (-1.05, -.55, .6), (0, 28, 9), .72, segel='#efe6d2', wappen=3); dhau(s, (1.75, -.55, -.7), (0, 158, -8), .5, segel='#c8453f')
    for i in range(6): a = i / 5; s.kap((-.55 + a * .5, .55 + a * .9 + .06 * (i % 2), .4 - a * 1.9), (-.45 + a * .5, .68 + a * .9, .2 - a * 1.9), .022, .012, M('#c9d2da', glanz=.7))
    return s


@motiv('kalif', 'Das Urteil des Kalifen', 'kalif', 'gruen')
def _(s=None):
    s = S((0, 1.65, 6), (0, 1.35, 0), 32, **GOLDEN); s.boden((0, 0, 0), M('#c98f5a', 'raute', f2='#e8c88a', s=1.6)); s.box((0, 2.4, -1.7), (4, 3.4, .1), '#2c6f78')
    bogen(s, (0, .5, -1.5), 1.05, 2.45, .1, '#e6c27c', .3, 0, 'raute', '#c9873f')
    for y, h in ((.12, 1.6), (.34, 1.25)): s.box((0, y, -.75), (h, .12, .8), M('#a8323a', 'teppich', f2=GELB, f3=BLAU, s=4), rund=.02)
    kissen(s, (0, .98, -1.1), (.72, .56, .24), '#5a3f7c', GELB); kissen(s, (0, .56, -.72), (.66, .13, .42), GRUEN, GELB)
    p = mensch(s, (0, .56, -.62), 0, 1.18, haut='#c08a5c', hemd=brokat('#efe0b8', '#c79a3c', 10), hose='#efe6d2', weste='#5a3f7c', schaerpe=GELB, hut='krone', hutfarbe='#efe6d2', huefte=(0, .16, 0), fussL=(.32, 0, .42), fussR=(-.32, 0, .42), knieL=(1, .4, .5), knieR=(-1, .4, .5), handR=(-.7, .92, .3), richtR=(-.2, .25, .95), greifR=1, handL=(.6, .72, .5), greifL=.1, zeigtL=True, richtL=(.35, -.25, .9), bart='voll', bartfarbe='#d9d3cc', brauen=.7, mund=0, umhang='#5a3f7c')
    x, y, z = p['h-1']; g = M(GOLD, glanz=.6); s.kap((x, y - .12, z), (x, y + .5, z), .022, .022, g); s.kap((x - .34, y + .56, z), (x + .34, y + .4, z), .02, .02, g); s.ell((x, y + .53, z), .05, g)
    for q, h in ((-.34, .56), (.34, .4)):                                          # Waage, links leicht, rechts schwer
        for d in (-.13, .13): s.kap((x + q, y + h, z), (x + q + d, y + h - .42, z), .008, .008, g)
        with s.gruppe(): s.dreh((x + q, y + h - .5, z), [(.03, 0), (.13, .03), (.17, .09)], g)
    brillant(s, (x + .34, y + .05, z), .1, (10, 20, 0)); s.ell((x - .34, y + .17, z), .05, '#8fb6dc')
    mensch(s, (-.98, 0, .75), 128, .8, hemd='#9a8a70', rock='#8d7d66', schaerpe='#6b5a48', hut='turban', hutfarbe='#cdbfa4', handL=(.2, 1.25, .42), handR=(-.2, 1.25, .42), greifL=.1, greifR=.1, augen='offen', brauen=-.6, mund=.5, schuh=None)
    mensch(s, (1.0, 0, .75), -128, .84, hemd=brokat('#c8453f', '#e6ad3c', 9), rock='#2f4f9a', schaerpe=GELB, hut='turban', hutfarbe=GELB, handL=(.3, 1.5, .3), handR=(-.3, 1.5, .3), greifL=.05, greifR=.05, augen='offen', brauen=-1, mund=-.6, dick=.6, bart='voll')
    truhe(s, (0, 0, 1.25), .42, (0, 8, 0), auf=62, fuell=True); return s


@motiv('karawane', 'Die Karawane der Kaufleute', 'karawane', 'gelb')
def _(s=None):
    s = S((0, 1.6, 7), (0, 1.35, 0), 32, **GOLDEN); sandboden(s, '#dba24e', '#e9bd6c', amp=.22, freq=.45); [s.ell((x, -.7, z), (3.2, 1.5, 1.7), M('#d79a48', 'sand', f2='#e6b566', s=1)) for x, z in ((-3, -7), (3, -9))]
    with s.gruppe(KEIN_SCHATTEN | OHNE_TUSCHE): s.ell((-.9, 3.05, -14), (.95, .95, .1), M('#fff0b8', leucht=1))
    for x, z, g in ((1.5, -4.6, .62), (.1, -6.4, .5)):
        with s.an((x, 0, z), (0, 205, 0), g): w.kamel(s)
    with s.an((.35, 0, -.55), (0, 212, 0), 1.0):
        w.kamel(s)
        for q in (1, -1): krug(s, (.12, .92, q * .42), .42, '#9fb0b5'); sack(s, (-.26, .98, q * .42), .2, '#a3703f')
        stosszahn(s, (-.35, 1.62, .3), (.05, 1.95, .34), (.45, 1.72, .3), .06)
    p = mensch(s, (-.92, 0, .75), -4, 1.0, hemd='#efe6d2', rock='#3f6aa0', schaerpe=ROT, weste='#a8323a', hut='turban', hutfarbe=ROT, handL=(.44, 1.28, .22), greifL=1, handR=(-.42, .98, .35), greifR=.1, richtR=(-.3, .2, 1), bart='spitz', mund=1, augen='offen')
    s.bez(p['h1'], (-.55, .85, .4), (-.9, 1.62, .12), .014, .014, '#5a3a22')
    truhe(s, (.75, 0, 1.25), .42, (0, -14, 0), auf=68, fuell=True)
    for i in range(5): perle(s, (-.15 + .13 * i, .07, 1.62 + .06 * (i % 2)), .07)
    s.ell((.1, .1, 1.35), (.17, .13, .14), M('#b9874a', 'flecken', f2='#d9ab66', s=5), d=(KNITTER, .02, 8, 1)); return s


@motiv('hochzeit', 'Die Hochzeit des Sultans', 'hochzeit', 'gelb')
def _(s=None):
    s = S((0, 1.5, 5.6), (0, 1.25, 0), 32, **NACHT); s.boden((0, 0, 0), M('#8d5a6a', 'raute', f2='#b88a78', s=1.5)); s.box((0, 2, -2.2), (4, 3, .1), '#3a3566')
    bogen(s, (0, 0, -1.9), 1.15, 2.35, .1, '#c98f6a', .35, 0, 'raute', '#8f5a6a')
    for x in (-1.05, -.35, .35, 1.05): laterne(s, (x, 2.42 - .28 * abs(x), -.5), .42); s.kap((x, 2.8 - .28 * abs(x), -.5), (x, 3.6, -.5), .008, .008, '#1d1826')
    s.licht((0, 2.3, .9), (1.6, 1.15, .7), 5)
    mensch(s, (-.42, 0, 0), 22, 1.08, haut='#c08a5c', hemd=brokat('#efe0b8', '#c79a3c', 10), rock=brokat('#a8323a', '#e6ad3c', 9), weste='#a8323a', schaerpe=GELB, hut='krone', hutfarbe=ROT, handL=(.42, 1.08, .36), handR=(-.38, .92, .2), greifL=.5, bart='spitz', mund=1, augen='offen', umhang='#5a3f7c')
    mensch(s, (.46, 0, .04), -22, 1.0, haut=HAUT_HELL, hemd=brokat('#2c8c8f', '#e6ad3c', 9), rock=brokat('#2c8c8f', '#efd48a', 8), schaerpe=GELB, hut='turban', hutfarbe='#efe6d2', bart=None, handR=(-.42, 1.12, .38), handL=(.32, .95, .28), greifR=.5, mund=1, augen='offen', brauen=-.2, ohrring=True, wange=.5, umhang='#efe6d2')
    r = random.Random(8)
    for i in range(34): s.ell((r.uniform(-1.3, 1.3), r.uniform(.2, 2.6), r.uniform(-.2, 1.2)), (.045, .012, .032), r.choice(('#f08a9a', '#ffd9c0', '#f4c14a', '#e2546a')), rot=(r.uniform(-60, 60), 0, r.uniform(-60, 60)), art=KEIN_SCHATTEN)
    s.zyl((-.98, 0, 1.0), .32, .3, .34, M('#7a4526', 'planken', s=9)); krug(s, (-.98, .34, 1.0), .42, GOLD); goldhaufen(s, (.92, .1, 1.1), .42, 34, 2); [brillant(s, (.7 + .17 * i, .34 + .05 * (i % 2), 1.2), .08, (20 * i, 30, 15 * i)) for i in range(4)]
    return s


@motiv('sesam', 'Sesam, öffne dich', 'sesam', 'gelb')
def _(s=None):
    s = S((0, 1.55, 6), (0, 1.35, 0), 33, **ABEND); sandboden(s, '#a9754c', '#c08d5c', amp=.05)
    fels = fels_mat('#8a5f4c', '#b07f62', 1.1)
    s.box((0, 1.4, -2.7), (1.5, 1.7, .1), M('#c9762e', 'flecken', f2='#e09a3c', s=1.2, leucht=.35)); s.licht((-.1, 1.5, -1.2), (1.7, 1.15, .5), 3.4)
    with s.gruppe(k=.1): s.fels((-2.0, 1.2, -1.6), (1.15, 2.4, .9), fels, 3); s.fels((2.0, 1.2, -1.6), (1.15, 2.4, .9), fels, 8); s.fels((0, 3.65, -1.7), (2.2, 1.15, .95), fels, 5)
    for i, (x, h) in enumerate(((-.75, .8), (.1, 1.05), (.75, .8))): goldhaufen(s, (x, .15 + .28 * (i % 2), -1.95 + .1 * (i % 2)), h, 60, i)
    truhe(s, (.12, .55, -1.45), .44, (0, -12, 0), auf=65, fuell=True); krug(s, (-.35, .1, -1.05), .6, '#9aa0b8'); [perle(s, (.05 + .16 * i, .12, -.95), .08) for i in range(4)]
    with s.an((1.5, 0, -.72), (0, 14, 0)):                                        # Felsentür rollt zur Seite
        with s.gruppe(): s.zyl((0, 1.18, -.12), 1.12, 1.12, .26, fels_mat('#79523f', '#9c705a', 1.4), rot=(90, 0, 0), rund=.05)
        for h in (.42, .74): s.ring((0, 1.18, .15), h, .025, M('#ffd36a', leucht=.8), rot=(90, 0, 0), art=KEIN_SCHATTEN)
        for i in range(8): a = i * math.pi / 4; s.kap((math.cos(a) * .5, 1.18 + math.sin(a) * .5, .15), (math.cos(a) * .66, 1.18 + math.sin(a) * .66, .15), .02, .02, M('#ffd36a', leucht=.8), art=KEIN_SCHATTEN)
    mensch(s, (-.78, 0, .85), 152, 1.0, hemd='#3f6aa0', hose='#efe6d2', weste='#a8323a', schaerpe=GELB, hut='turban', hutfarbe='#efe6d2', handL=(.62, 1.72, .28), handR=(-.62, 1.72, .28), ellL=(1, -.3, 0), ellR=(-1, -.3, 0), greifL=.05, greifR=.05)
    for x, z in ((-.05, 1.2), (.25, .95), (.5, 1.4), (.1, 1.6), (.75, 1.1)): muenze(s, (x, .05, z), .07, (12, 0, 8))
    return s
