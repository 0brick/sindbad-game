"""Erzeugt alle Geräusche des Spiels aus Formeln: python klaenge.py [name …]

Schreibt app/assets/klaenge/<name>.ogg (Opus, 48 kHz). Braucht numpy und ffmpeg.
Keine Aufnahmen, keine Lizenzen: Jeder Klang entsteht aus Rauschen, Schwingungen und Filtern.
"""
import os, subprocess, sys
import numpy as np

R = 48000
ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../app/assets/klaenge')
rng = np.random.default_rng(7)


def t(s): return np.arange(int(s * R)) / R
def rausch(s): return rng.standard_normal(int(s * R))


def band(x, unten, oben, weich=.25):
    """Bandfilter im Frequenzbereich mit weichen Flanken (in Oktaven)."""
    X = np.fft.rfft(x); f = np.maximum(np.fft.rfftfreq(len(x), 1 / R), 1e-3); o = np.log2(f)
    g = 1 / (1 + np.exp(-(o - np.log2(unten)) / weich)) / (1 + np.exp((o - np.log2(oben)) / weich))
    return np.fft.irfft(X * g, len(x))


def huelle(s, an, ab, form=1.):
    x = t(s); return np.minimum(1, x / max(an, 1e-4)) * np.exp(-np.maximum(0, x - an) / ab) ** form


def moden(s, liste):
    """Klingender Körper: (Frequenz, Stärke, Abklingzeit)"""
    x = t(s); return sum(a * np.sin(2 * np.pi * f * x + rng.uniform(0, 6)) * np.exp(-x / d) for f, a, d in liste)


def raum(x, s=.9, anteil=.22, hell=5000):
    """Kleiner Nachhall aus abklingendem Rauschen, links und rechts verschieden."""
    n = int(s * R); aus = []
    for _ in range(2):
        h = band(rng.standard_normal(n), 180, hell) * np.exp(-np.arange(n) / R / (s / 5)); h /= np.sqrt((h ** 2).sum())
        m = len(x) + n; aus.append(np.pad(x, (0, n)) + anteil * np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(h, m), m) * 1.4)
    return np.stack(aus)


def lege(gesamt, *teile):
    aus = np.zeros(int(gesamt * R))
    for ab, x in teile:
        i = int(ab * R); n = min(len(x), len(aus) - i)
        if n > 0: aus[i:i + n] += x[:n]
    return aus


def gleit(f):  # Phase aus einem Frequenzverlauf
    return 2 * np.pi * np.cumsum(f) / R


def holz(ton, s=.16, hart=1.):
    k = moden(s, [(ton * q, a, d) for q, a, d in ((1, 1, .030), (2.42, .55, .016), (4.1, .35, .009), (6.8, .2, .005))])
    return k + hart * band(rausch(s), 1500, 9000) * np.exp(-t(s) / .0035) * .5


def muenze(ton, s=.7): return moden(s, [(ton * q, a, d) for q, a, d in ((1, .8, .26), (1.52, .5, .20), (2.31, .65, .15), (3.18, .4, .09), (4.6, .25, .05))]) * .5 + band(rausch(s), 5000, 15000) * np.exp(-t(s) / .004) * .3


def stimme(f, s, formanten, rau=.0, hauch=.1):
    """Singender oder knurrender Laut: Pulsfolge durch Resonanzen"""
    ph = gleit(f + rau * f * band(rausch(s), 8, 60) * 6); q = sum(np.sin(k * ph) / k ** .8 for k in range(1, 26)) + hauch * rausch(s)
    return sum(a * band(q, m / 1.22, m * 1.22, .12) for m, a in formanten)


def schlag(d=.10): return band(rausch(d), 250, 2200) * np.sin(np.pi * t(d) / d) ** 2  # Flügelschlag, Segelflattern


K = {}
def klang(f): K[f.__name__] = f; return f


@klang
def wurf_1(): return raum(holz(310), .35, .12)
@klang
def wurf_2(): return raum(holz(385), .35, .12)
@klang
def wurf_3(): return raum(holz(255), .35, .12)
@klang
def wurf_liegt(): return raum(lege(.4, (0, holz(280) * .8), (.055, holz(300) * .4), (.095, holz(320) * .2)), .4, .14)
@klang
def schuetteln(): return raum(lege(.12, (0, holz(520, .07, .6) * .6), (.03, holz(610, .06, .5) * .4)), .25, .10)
@klang
def karte(): x = t(.26); return raum(band(rausch(.26), 1300, 9000) * (np.sin(np.pi * np.minimum(1, x / .17)) ** 1.5 * .7 + np.exp(-((x - .185) / .010) ** 2) * 1.5), .3, .08)
@klang
def karte_wenden(): x = t(.34); return raum(band(rausch(.34), 700, 6500) * (np.exp(-((x - .07) / .04) ** 2) * .7 + np.exp(-((x - .22) / .018) ** 2) * 1.3), .3, .10)
@klang
def knopf(): return raum(holz(640, .09, .5) * .7 + band(rausch(.09), 200, 700) * np.exp(-t(.09) / .012), .2, .06)
@klang
def muenzen(): return raum(lege(1.5, *((.06 * i + rng.uniform(0, .05), muenze(rng.uniform(2100, 3600)) * rng.uniform(.4, 1)) for i in range(11))), .7, .16, 9000)
@klang
def muenze_eins(): return raum(lege(.8, (0, muenze(2700)), (.07, muenze(3050) * .5)), .6, .16, 9000)
@klang
def funkeln(): return raum(lege(1.6, *((.075 * i, moden(.9, [(f, .5, .28), (f * 2.76, .16, .12)])) for i, f in enumerate((1175, 1397, 1760, 2093, 2349, 2794)))), 1.2, .35, 9000)
@klang
def schatz(): return raum(lege(2.2, (0, stimme(np.linspace(170, 330, int(.55 * R)), .55, [(900, 1.), (2300, .5)], .5, .4) * .25 * huelle(.55, .15, .3)), (.45, holz(150, .3) * 1.4), *((.55 + .055 * i + rng.uniform(0, .03), muenze(rng.uniform(1900, 3300)) * .5) for i in range(14))), .9, .22, 9000)
@klang
def platschen(): x = t(1.1); return raum(band(rausch(1.1), 260, 5200) * (x / .05) * np.exp(1 - x / .05) * .4 + band(rausch(1.1), 500, 3500) * huelle(1.1, .10, .28) * .5 + lege(1.1, *((rng.uniform(.15, .8), np.sin(gleit(np.linspace(f, f * 1.7, int(.05 * R)))) * huelle(.05, .003, .018) * .28) for f in rng.uniform(500, 1300, 12))), .6, .15)
@klang
def segel(): x = t(1.); return raum(lege(1., *((.09 * i ** 1.1 + .02, schlag(.11) * (1 - .09 * i)) for i in range(8))) + band(rausch(1.), 200, 1600) * np.sin(np.pi * x) ** 2 * .35, .5, .12)
@klang
def wind(): x = t(3.); w = band(rausch(3.), 280, 1500); return raum((w * (.6 + .4 * np.sin(2 * np.pi * .8 * x)) + np.sin(gleit(620 + 170 * np.sin(2 * np.pi * .55 * x) + 60 * band(rausch(3.), .5, 4) * 8)) * .05) * np.sin(np.pi * x / 3) ** 1.3, .8, .3)
@klang
def donner():
    x = t(3.4); knall = band(rausch(3.4), 900, 9000) * huelle(3.4, .002, .05) * 1.6
    roll = band(rausch(3.4), 32, 260) * (np.exp(-x / .5) + .6 * np.exp(-((x - .7) / .28) ** 2) + .4 * np.exp(-((x - 1.5) / .4) ** 2)) * 3.2
    return raum(knall + roll, 1.8, .4, 2500)
@klang
def taube(): x = lambda f, s: stimme(np.interp(t(s), [0, s * .35, s], [f, f * 1.16, f * .94]), s, [(420, 1.), (760, .35)], .06, .05) * np.sin(np.pi * t(s) / s) ** .8; return raum(lege(2.1, (0, x(330, .24) * .7), (.30, x(370, .62)), (1.02, x(325, .40) * .7), *((1.35 + .085 * i, schlag(.075) * .5) for i in range(8))), .8, .22)
@klang
def moewe(): x = lambda f, s: stimme(np.interp(t(s), [0, .06 * s / .3, s], [f * .72, f, f * .62]), s, [(1500, 1.), (2900, .8), (4300, .3)], .10, .25) * huelle(s, .02, s * .5); return raum(lege(2.2, (0, x(920, .42)), (.52, x(980, .30) * .8), (.86, x(1000, .28) * .75), (1.18, x(960, .28) * .6), (1.5, x(900, .34) * .45)), 1.4, .5)
@klang
def spinne(): x = t(1.5); return raum(band(rausch(1.5), 2600, 11000) * (.5 + .5 * np.sin(2 * np.pi * 31 * x)) ** 3 * huelle(1.5, .2, .5) * 1.1 + lege(1.5, *((.045 * i + rng.uniform(0, .02), holz(rng.uniform(800, 1500), .05, 1.) * .35) for i in range(18))), .8, .2)
@klang
def riese(): s = 1.9; f = np.interp(t(s), [0, .35, 1.2, s], [62, 84, 74, 46]); return raum(np.tanh(stimme(f, s, [(330, 1.2), (620, 1.), (1250, .5), (2400, .25)], .55, .5) * 1.8) * huelle(s, .14, .75) + band(rausch(s), 30, 110) * huelle(s, .1, .6) * 1.5, 1.3, .3, 3000)
@klang
def geist(): s = 2.4; x = t(s); f = 290 + 150 * np.sin(2 * np.pi * .42 * x) + 14 * np.sin(2 * np.pi * 5.4 * x); return raum((stimme(f, s, [(480, 1.), (1050, .7), (2600, .3)], .03, .35) + stimme(f * 1.505, s, [(700, .5), (1900, .3)], .04, .3)) * np.sin(np.pi * x / s) ** .8, 1.8, .7, 6000)
@klang
def seeschlange(): s = 2.; f = np.interp(t(s), [0, .3, 1.1, s], [105, 172, 138, 70]); return raum(np.tanh(stimme(f, s, [(520, 1.), (1150, .8), (2700, .5)], .35, .7) * 1.5) * huelle(s, .12, .7) + band(rausch(s), 3000, 9000) * huelle(s, .4, .4) * .35, 1.2, .3)
@klang
def pirat(): x = lambda f, s: stimme(np.interp(t(s), [0, s * .3, s], [f, f * 1.25, f * .8]), s, [(640, 1.), (1080, .8), (2500, .35)], .22, .25) * np.sin(np.pi * np.minimum(1, t(s) / s)) ** .6; return raum(lege(1.7, (0, x(135, .50)), (.05, x(172, .55) * .7), (.10, x(112, .52) * .8), (.75, klinge() * .8)), .9, .25)
def klinge(): return moden(.9, [(f, a, d) for f, a, d in ((2140, .6, .20), (3370, .7, .16), (5230, .6, .12), (7410, .4, .07), (9100, .25, .04))]) + band(rausch(.9), 2500, 14000) * np.exp(-t(.9) / .012)
@klang
def schwert(): return raum(lege(1.2, (0, klinge()), (.11, klinge() * .5)), .8, .22, 10000)
@klang
def treffer(): return raum(lege(.8, (0, band(rausch(.5), 60, 420) * huelle(.5, .002, .07) * 3.5), (0, klinge() * .4), (.02, holz(130, .3) * 1.2)), .7, .25)
@klang
def niederlage(): s = 1.6; f = np.interp(t(s), [0, .25, s], [150, 128, 44]); return raum(np.tanh(stimme(f, s, [(420, 1.), (900, .7), (2100, .3)], .3, .5) * 1.4) * huelle(s, .05, .55) + lege(s, (.75, band(rausch(.6), 35, 200) * huelle(.6, .004, .13) * 4)), 1.1, .3)
@klang
def verlust(): return raum(lege(1., (0, holz(170, .3) * 1.1), (.13, holz(140, .3) * .9), (.05, band(rausch(.7), 200, 1800) * huelle(.7, .05, .16) * .7)), .8, .25)
@klang
def glocke(): return raum(moden(2.6, [(f, a, d) for f, a, d in ((740, .9, .9), (1486, .55, .6), (1790, .5, .45), (2280, .3, .32), (3890, .18, .15))]) * .6 + band(rausch(2.6), 2500, 9000) * np.exp(-t(2.6) / .004) * .5, 1.6, .3, 7000)
@klang
def untergang(): x = t(3.2); b = lege(3.2, *((rng.uniform(.5, 2.8), np.sin(gleit(np.linspace(f, f * 2.1, int(.09 * R)))) * huelle(.09, .005, .03) * .4) for f in rng.uniform(140, 520, 46))); knarz = stimme(np.interp(x, [0, 1.6, 3.2], [58, 96, 40]), 3.2, [(300, 1.), (760, .7)], .8, .2) * np.sin(np.pi * np.minimum(1, x / 1.7)) ** 2 * .6; return raum(b + knarz + band(rausch(3.2), 120, 1500) * huelle(3.2, .5, .9) * .5, 1.2, .3)
@klang
def papier(): x = t(1.3); g = np.clip(band(rausch(1.3), 3, 24) * 14, 0, 2); return raum(band(rausch(1.3), 900, 8500) * (.25 + g) * np.sin(np.pi * x / 1.3) ** .7 * .6, .4, .1)
@klang
def meer():
    """Endlos: vier Wellen je Durchlauf, Anfang und Ende passen aneinander."""
    s = 24.; n = int(s * R); x = np.arange(n) / R; aus = []
    for seite in (0, 1):
        def kreis(u, o, w=.35): X = np.fft.rfft(rng.standard_normal(n)); f = np.maximum(np.fft.rfftfreq(n, 1 / R), 1e-3); l = np.log2(f); return np.fft.irfft(X / (1 + np.exp(-(l - np.log2(u)) / w)) / (1 + np.exp((l - np.log2(o)) / w)), n)
        welle = sum(np.maximum(0, np.cos(2 * np.pi * (x / s * k + p + .03 * seite))) ** e * a for k, p, e, a in ((3, .1, 5, 1.), (4, .55, 7, .7), (5, .3, 9, .45)))
        aus.append(kreis(70, 420) * 1.6 * (.5 + .5 * welle) + kreis(500, 5200) * (.10 + .55 * welle) * .9 + kreis(3500, 12000) * welle ** 2 * .16)
    return np.stack(aus)


def schreibe(name):
    x = np.atleast_2d(K[name]()); x = x / np.abs(x).max() * .82
    if name != 'meer': k = int(.02 * R); x[:, -k:] *= np.linspace(1, 0, k)
    os.makedirs(ZIEL, exist_ok=True); weg = os.path.join(ZIEL, name + '.ogg')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(R), '-ac', '2', '-i', '-', '-c:a', 'libopus', '-b:a', '80k', '-map_metadata', '-1', '-fflags', '+bitexact', weg], input=x.T.astype('<f4').tobytes(), check=True)
    print(f'{name:14} {x.shape[1] / R:5.2f} s  {os.path.getsize(weg) / 1024:6.1f} KB  mittlere Lautheit {20 * np.log10(np.sqrt((x ** 2).mean())):6.1f} dB')


if __name__ == '__main__':
    K = {n: f for n, f in K.items()}
    for name in sys.argv[1:] or K: schreibe(name)
