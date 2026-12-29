"""Ungeheuer und Piraten als Kampffiguren. `t` läuft von 0 bis 1 durch die Phase, Standpunkt ist (0, 0)."""
from pinsel import *
from requisiten import *
from motive import pirat

S = lambda t, ph=0: math.sin((t + ph) * 2 * math.pi)
HUEB = lambda t: math.sin(math.pi * t)                     # hin und zurück
SCHLAG = lambda t: math.sin(math.pi * t ** .62)            # schnell vor, langsam zurück


def spinne(b, t, pose):
    f, bein = '#5a4660', '#6d5672'
    ang = SCHLAG(t) if pose == 'angriff' else 0
    tot = t if pose == 'besiegt' else 0
    heb = 2 * S(t) if pose == 'ruhe' else 0
    zieh = 1 - .55 * tot
    u = min(1, tot * 1.5)
    with b.bei(-22 * ang + 26 * u, -86 * u - 18 * HUEB(u), 1, 180 * u):
        hoch = -46 + heb - 6 * ang
        for vorn in (0, 1):
            for i in range(4):
                for s in (-1, 1):
                    if (i % 2 == 0) != bool(vorn):
                        continue
                    w = 2.5 * S(t, i * .25 + (s > 0) * .5) if pose == 'ruhe' else 0
                    x1 = s * (26 + i * 13) * zieh
                    fuss = (s * (34 + i * 17) * zieh, -6 * tot - (3 if i == 1 else 0))
                    knie = (x1 + s * 6, hoch - 26 - i * 3 + w + tot * 18)
                    if ang and s < 0 and i > 1:           # vordere Beine schlagen zu
                        knie = (x1 - 6, hoch - 34 - 14 * ang)
                        fuss = (-62 - 12 * ang, -12 - 46 * ang)
                    farbe = bein if vorn else dunkel(bein, .3)
                    schlauch(b, [(s * 8, hoch + 6), knie, (knie[0] + (fuss[0] - knie[0]) * .55, (knie[1] + fuss[1]) / 2 - 4), fuss], 8, 3, farbe, tief=2)
                    m = (knie[0], knie[1])
                    for k in range(3):
                        b.linie([(m[0] + s * k * 2, m[1] + 2 + k * 6), (m[0] + s * (6 + k * 2), m[1] - 1 + k * 6)], .9)
        b.form([(-4, hoch - 8), (6, hoch - 34), (34, hoch - 42), (56, hoch - 24), (56, hoch + 2), (36, hoch + 16), (12, hoch + 12)], f, tief=9, schraff=2.6, w=1.5)
        b.form(eckig([(26, hoch - 34), (36, hoch - 22), (28, hoch - 12), (38, hoch), (24, hoch + 2), (18, hoch - 12), (26, hoch - 22)]), '#c23c3c', tief=1.4)
        for i in range(9):
            b.linie([(20 + i * 4, hoch - 38 + abs(i - 4) * 1.2), (21 + i * 4, hoch - 43 + abs(i - 4) * 1.2)], 1)
        b.form([(-30, hoch - 6), (-22, hoch - 20), (-4, hoch - 22), (8, hoch - 8), (4, hoch + 10), (-14, hoch + 14), (-28, hoch + 8)], hell(f, .1), tief=6, schraff=2.6, w=1.4)
        for x, y, r in ((-24, -8, 4), (-14, -11, 5), (-19, -1, 2.6), (-27, 0, 2), (-9, -2, 2.4), (-4, -11, 2.2)):
            if tot > .5:
                b.linie([(x - r, hoch + y - r), (x + r, hoch + y + r)], 1.1), b.linie([(x + r, hoch + y - r), (x - r, hoch + y + r)], 1.1)
            else:
                b.form(kreis(x, hoch + y, r), '#e8483c', tief=r * .4, w=.9), b.flaeche(kreis(x - r * .3, hoch + y - r * .3, r * .3, n=6), '#fff')
        for x, d in ((-24, 20 + 24 * ang), (-13, -10 - 24 * ang)):
            with b.bei(x, hoch + 8, 1, d):
                b.form([(-3.4, 0, 1), (-4, 8), (0, 18, 1), (4, 8), (3.4, 0, 1)], '#efe0c0', tief=1.6, w=1.1)
        if ang > .3:
            for i in range(3):
                b.flaeche(kreis(-34 - i * 7, hoch + 24 + i * 5, 2.4 - i * .5), '#9ad05a')


def riese(b, t, pose):
    h, fell = '#c98d62', '#8a6a4a'
    ang = SCHLAG(t) if pose == 'angriff' else 0
    tot = t if pose == 'besiegt' else 0
    a = 1.6 * S(t) if pose == 'ruhe' else 0
    kipp = 84 * tot ** 1.6 + (S(t, .25) if pose == 'ruhe' else 0)
    with b.bei(-10 * ang - 78 * tot ** 1.6, -36 * tot ** 1.6, 1, kipp):
        for x in (-19, 17):
            schlauch(b, [(x * .8, -48), (x, -24), (x, -6)], 22, 17, h, tief=4, schraff=3)
            b.form([(x - 18, 0, 1), (x - 17, -8), (x - 6, -13), (x + 8, -11), (x + 10, 0, 1)], h, tief=3)
            for k in range(3):
                b.linie([(x - 14 + k * 4, -1), (x - 13 + k * 4, -5)], .8)
        schlauch(b, [(26, -98 + a), (44, -78 + a), (42, -54 + a)], 19, 14, dunkel(h, .15), tief=4, schraff=3)
        b.form(kreis(42, -50 + a, 9), dunkel(h, .1), tief=3)
        b.form([(-32, -104 + a), (-10, -114 + a), (16, -113 + a), (34, -102 + a), (36, -76 + a), (28, -48), (0, -40), (-28, -48), (-36, -78 + a)], h, tief=11, schraff=3.2, w=1.6)
        b.linie([(-22, -88 + a), (-8, -84 + a), (0, -88 + a), (10, -84 + a), (22, -88 + a)], 1.1)
        b.linie([(0, -86 + a), (1, -66)], .9), b.flaeche(kreis(0, -60, 1.7), INK)
        b.form([(-32, -56, 1), (0, -48), (33, -58, 1), (32, -40), (26, -26, 1), (18, -34, 1), (10, -22, 1), (0, -34, 1), (-10, -22, 1), (-18, -34, 1), (-27, -26, 1)], fell, tief=5, schraff=2.4)
        with b.bei(-6 - 4 * ang, -116 + a, 1, -6 * ang):
            b.form([(-22, 4), (-24, -18), (-16, -36), (2, -42), (20, -34), (25, -14), (20, 6), (0, 13)], h, tief=8, schraff=3, w=1.5)
            for s in (-1, 1):
                b.form([(s * 23, -20), (s * 32, -24), (s * 31, -10), (s * 23, -8)], h, tief=1.6)
            b.form([(-15, -39, 1), (-8, -52), (-2, -44), (4, -56), (8, -43), (18, -48), (17, -36, 1), (0, -42)], '#4a3030', tief=3)
            if tot > .45:
                b.linie([(-11, -22), (9, -8)], 2.2), b.linie([(9, -22), (-11, -8)], 2.2)
            else:
                b.form(kreis(-2, -16, 12, 10), '#fff6e0', tief=3, w=1.4)
                b.form(kreis(-5 - 2 * ang, -15, 5), '#c98a2a', tief=1.4), b.flaeche(kreis(-5.4 - 2 * ang, -15, 2.4), INK), b.flaeche(kreis(-7, -17, 1.2, n=6), '#fff')
                b.linie([(-17, -25 + 3 * ang), (-2, -29 + 7 * ang), (13, -25 + 3 * ang)], 3.4, '#4a3030', spitz=False)
            b.form([(-7, -4), (-3, -8), (3, -4), (0, 0), (-5, 0)], dunkel(h, .1), tief=1.4)
            m = 4 + 6 * ang
            b.form([(-14, 3), (-2, 2), (12, 3), (9, 3 + m), (-10, 3 + m)], '#5a2030', tief=0)
            for x in (-9, 0, 8):
                b.form(rechteck(x - 2, 2, 4, 4.4), '#fff6e0', tief=0, w=.7)
        keule = 158 + 2 * a - 104 * ang + 26 * max(0, math.sin(2 * math.pi * t * 1.6)) * (pose == 'angriff' and t < .32)
        ell = polar((-28, -96 + a), -38 - 26 * ang, 26)
        hand = polar(ell, -120 + 60 * ang, 22)
        with b.bei(hand[0], hand[1], .95, keule):
            b.form([(-4, -8, 1), (-6, 20), (-11, 44), (-8, 60), (4, 64), (12, 54), (10, 38), (5, 18), (4, -8, 1)], '#8a5a34', tief=5, schraff=2.6, w=1.4)
            for x, y in ((-7, 48), (6, 44), (0, 56)):
                b.form(eckig([(x - 3, y), (x + 3, y), (x, y - 7)]), '#cfd2cf', tief=0, w=.9)
        schlauch(b, [(-28, -98 + a), ell, hand], 21, 14, h, tief=4, schraff=3)
        b.form(kreis(hand[0], hand[1], 9), h, tief=3)


def geist(b, t, pose):
    with b.bei(4, 0, .9):
        _geist(b, t, pose)


def _geist(b, t, pose):
    h = '#4f9fb8'
    ang = SCHLAG(t) if pose == 'angriff' else 0
    tot = t if pose == 'besiegt' else 0
    a = 3 * S(t) if pose == 'ruhe' else 0
    g = max(.12, 1 - tot * .95)
    # Wunderlampe
    b.form([(14, 0, 1), (12, -4), (4, -8), (10, -16), (26, -18), (44, -15), (52, -20), (60, -26, 1), (58, -16), (48, -8), (38, -4), (36, 0, 1)], '#dba93a', tief=4, schraff=2.4, w=1.4)
    b.linie([(10, -15), (0, -14), (-1, -7), (8, -7)], 2.6, INK, spitz=False), b.linie([(10, -15), (0, -14), (-1, -7), (8, -7)], 1.1, '#dba93a', spitz=False)
    b.form([(18, -17, 1), (26, -24), (34, -17, 1)], '#dba93a', tief=1.6), b.flaeche(kreis(26, -25, 1.8), '#c23c3c')
    b.schein(56, -28, 16, '#bdeaf0', .7)
    with b.bei(56, -26, g):
        with b.gruppe(.94):
            x0, y0 = -58 - 14 * ang, -46 + a + 4 * ang
            schlauch(b, [(0, 0), (10 + 3 * S(t, .2), -14), (-6, -26), (-34 + 3 * S(t, .5), -18), (x0 + 6, y0 + 4), (x0, y0 - 14)], 4, 40, h, tief=6, schraff=3, w=1.4)
            for i in range(3):
                b.linie([(x0 - 6 + i * 9, y0 + 2), (x0 + 4 + i * 9, y0 + 10), (x0 + 18 + i * 8, y0 + 14)], 1, hell(h, .5))
            schlauch(b, [(x0 + 24, y0 - 46), (x0 + 44, y0 - 34), (x0 + 38 + 6 * ang, y0 - 56 - 10 * ang)], 15, 10, dunkel(h, .15), tief=3)
            b.form([(x0 - 26, y0 - 52), (x0 - 8, y0 - 60), (x0 + 12, y0 - 60), (x0 + 29, y0 - 50), (x0 + 27, y0 - 30), (x0 + 17, y0 - 10), (x0 - 14, y0 - 10), (x0 - 26, y0 - 30)], h, tief=9, schraff=3, w=1.5)
            b.linie([(x0 - 18, y0 - 38), (x0 - 7, y0 - 34), (x0, y0 - 38), (x0 + 8, y0 - 34), (x0 + 19, y0 - 38)], 1)
            b.form([(x0 - 19, y0 - 16, 1), (x0, y0 - 12), (x0 + 21, y0 - 17, 1), (x0 + 18, y0 - 6), (x0, y0 - 2), (x0 - 17, y0 - 6)], '#c9443a', tief=3)
            kx, ky = x0 - 1 - 5 * ang, y0 - 74
            b.form([(kx - 14, ky + 8), (kx - 17, ky - 8), (kx - 10, ky - 20), (kx + 4, ky - 23), (kx + 16, ky - 14), (kx + 17, ky + 4), (kx + 8, ky + 16), (kx - 6, ky + 17)], h, tief=6, schraff=2.8, w=1.4)
            schlauch(b, [(kx + 2, ky - 22), (kx + 6, ky - 34), (kx + 20, ky - 36), (kx + 26, ky - 22 + 3 * S(t))], 7, 3, '#241a2c', tief=1)
            b.form(kreis(kx + 3, ky - 24, 5, 3.4), '#dba93a', tief=1.2)
            for s, ex in ((-1, -8), (1, 5)):
                b.form([(kx + ex - 5, ky - 4 + (s > 0) * -3, 1), (kx + ex, ky - 6), (kx + ex + 5, ky - 4 - (s < 0) * -3 + 0, 1), (kx + ex, ky + 1)], '#ffe45a', tief=0, w=1)
                b.flaeche(kreis(kx + ex, ky - 3, 1.7), INK)
            b.linie([(kx - 15, ky - 12), (kx - 3, ky - 6)], 2.4, spitz=False), b.linie([(kx + 13, ky - 12), (kx + 1, ky - 6)], 2.4, spitz=False)
            m = 3 + 7 * ang
            b.form([(kx - 9, ky + 4, 1), (kx - 1, ky + 6), (kx + 9, ky + 3, 1), (kx + 5, ky + 5 + m), (kx - 5, ky + 6 + m)], '#3a1a30', tief=0)
            b.linie([(kx - 8, ky + 5), (kx + 8, ky + 4)], 2, '#fff6e0', spitz=False)
            b.form([(kx - 4, ky + 13, 1), (kx - 1, ky + 28, 1), (kx + 5, ky + 13, 1)], '#241a2c', tief=0)
            hand = (x0 - 40 - 18 * ang, y0 - 44 - 22 * ang + a)
            schlauch(b, [(x0 - 22, y0 - 48), (x0 - 40 - 4 * ang, y0 - 28 - 20 * ang), hand], 16, 11, h, tief=3.4)
            b.linie([(x0 - 42 - 8 * ang, y0 - 38 - 16 * ang), (x0 - 34 - 8 * ang, y0 - 32 - 22 * ang)], 4, '#dba93a', spitz=False)
            for d in (-36, -12, 12, 36):
                e = polar(hand, -100 + d - 30 * ang, 15)
                schlauch(b, [hand, e], 6, 3, h, tief=1, w=1)
            b.form(kreis(*hand, 7), h, tief=2)
            if ang > .25:
                b.schein(hand[0] - 16, hand[1] - 2, 24 * ang, '#ffe45a', 1)
                for d in (-60, -100, -140):
                    p, q = polar(hand, d, 16), polar(hand, d + 8, 24)
                    b.linie([p, q, polar(hand, d - 4, 30)], 1.6, '#fff6c0')
    if tot > .2:
        for i in range(7):
            u = (i / 7 + tot) % 1
            wolke(b, 56 - 40 * u * (1 - tot) + 14 * math.sin(i * 2), -30 - 60 * u, .5 * (1.1 - u), '#bfe0e6')


def seeschlange(b, t, pose):
    f = '#3f8f6a'
    ang = SCHLAG(t) if pose == 'angriff' else 0
    tot = t if pose == 'besiegt' else 0
    a = 2.5 * S(t) if pose == 'ruhe' else 0
    with b.maske(rechteck(-120, -200, 240, 197)):
        with b.bei(0, 96 * tot, 1, 14 * tot):
            for x, r, ph in ((58, 17, .5), (30, 23, .25)):
                y = 1.8 * S(t, ph)
                p = [(x - r, 8), (x - r * .8, -r * .9 + y), (x, -r * 1.7 + y), (x + r * .8, -r * .9 + y), (x + r, 8)]
                schlauch(b, p, 17 if r > 20 else 13, 15 if r > 20 else 11, f, tief=5, schraff=2.6, w=1.4)
                for k in (-1, 0, 1):
                    xx, yy = x + k * r * .55, -r * 1.7 + y - 6 + abs(k) * r * .42
                    b.form(eckig([(xx - 6, yy + 3), (xx + 1, yy - 8), (xx + 6, yy + 3)]), '#e0a03a', tief=1.4, w=1)
            hx, hy = -34 - 26 * ang, -88 + a + 34 * ang
            hals = [(-8, 10), (6, -22), (-2, -50 + a), (hx + 26, hy - 6), (hx + 12, hy + 2)]
            schlauch(b, hals, 27, 17, f, tief=7, schraff=2.8, w=1.5)
            P = kurve(hals, False)
            for i in range(3, len(P) - 4, 6):
                b.linie([(P[i][0] - 9, P[i][1] + 1), (P[i][0] - 2, P[i][1] + 3)], 1.6, '#dcd69a')
                b.form(eckig([(P[i][0] + 9, P[i][1] - 4), (P[i][0] + 18, P[i][1] - 6), (P[i][0] + 10, P[i][1] + 5)]), '#e0a03a', tief=1, w=1)
            with b.bei(hx, hy, 1, -8 + 16 * ang):
                for d in (-18, 2):
                    b.form([(12, -6, 1), (24, -14 + d), (36, -14 + d * 1.2, 1), (26, -4 + d * .7), (14, 4, 1)], '#e0a03a', tief=2, w=1.1)
                auf = 6 + 12 * ang + 2 * max(0, S(t)) * (pose == 'ruhe')
                b.form([(12, 6, 1), (-10, 8), (-32, 8 + auf * .8, 1), (-30, 14 + auf), (-8, 18 + auf * .4), (14, 14)], f, tief=3)
                b.form([(8, 4, 1), (-28, 7 + auf * .5, 1), (-6, 13)], '#a8323a', tief=0, w=.9)
                b.linie([(-10, 10), (-30, 8 + auf * .5), (-40, 4 + auf * .4)], 1.8, '#e0483a')
                b.form([(16, 8, 1), (18, -8), (6, -20), (-10, -18), (-22, -8), (-38, -6), (-42, 2), (-36, 8, 1), (-14, 5)], f, tief=5, schraff=2.6, w=1.5)
                for x in (-33, -25, -17):
                    b.form(eckig([(x - 2.6, 5), (x + 2.6, 5), (x - .5, 13)]), '#fff6e0', tief=0, w=.8)
                b.flaeche(kreis(-36, -2, 1.5), INK)
                if tot > .4:
                    b.linie([(-10, -14), (0, -5)], 1.8), b.linie([(0, -14), (-10, -5)], 1.8)
                else:
                    b.form(kreis(-5, -9, 5.4, 4.6), '#ffd84a', tief=0, w=1.2), b.linie([(-6, -13), (-6, -5)], 2, spitz=False)
                    b.linie([(-15, -13), (-3, -17), (6, -13)], 2.6, dunkel(f, .6), spitz=False)
    for i in range(3):      # Wasser um die Schlingen
        x = (-10, 30, 60)[i]
        for k in range(3):
            w = (22 - k * 5 + 4 * S(t, i * .3 + k * .2)) * (1 + .5 * HUEB(tot))
            b.linie([(x - w, -2 + k * 3), (x, -3.5 + k * 3), (x + w, -2 + k * 3)], 1.6 - k * .3, '#d9f0e6' if k % 2 == 0 else dunkel(MEER, .45))
    if tot > .15:
        gischt(b, 10, -4, 90 * HUEB(tot * .8 + .1))


def piraten(b, t, pose):
    ang = SCHLAG(t) if pose == 'angriff' else 0
    tot = t if pose == 'besiegt' else 0
    a = S(t) if pose == 'ruhe' else 0
    klinge = lambda b: saebel(b, 200 + 88 * ang + 5 * a, 1.1)
    with b.bei(8 - 22 * ang - 62 * tot ** 1.5, -14 * tot ** 1.5, 1, 80 * tot ** 1.5):
        pirat(b, 4, 0, 1.1, True, arme=((96 + 3 * a + 44 * math.sin(3 * math.pi * t) * (pose == 'angriff') * .6, 142 - 50 * ang + 4 * a), (-44 - 3 * a, 40)), halten=klinge if tot < .4 else None, neig=5 * ang + (1.2 * S(t, .25) if pose == 'ruhe' else 0), beine=(18 + 14 * ang, -18 - 8 * ang))
    if tot >= .4:
        with b.bei(-44, -26 - 22 * HUEB(min(1, (tot - .4) * 1.7)), 1, 90 + 300 * tot):
            saebel(b, 0, 1)
        for i in range(3):
            x = 52 + 14 * math.cos(tot * 12 + i * 2.1)
            b.form(eckig([(x - 4, -44), (x, -50), (x + 4, -44), (x, -38)]), '#ffe45a', tief=0, w=.8)


FIGUREN = {
    'spinne': ('Große Spinne', spinne), 'riese': ('Einäugiger Riese', riese), 'geist': ('Böser Geist der Lampe', geist),
    'seeschlange': ('Riesige Seeschlange', seeschlange), 'pirat': ('Pirat', piraten),
}
FB, FH, FX, FY = 272, 208, 152, 192


def figur_bild(name, t, pose):
    b = Bild(FB, FH, 11)
    with b.bei(FX, FY):
        FIGUREN[name][1](b, t, pose)
    return b
