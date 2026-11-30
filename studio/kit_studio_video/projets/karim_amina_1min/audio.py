# -*- coding: utf-8 -*-
"""Bande son « Aurore de verre » : voix (pistes calées), musique originale numpy, effets sonores, mixage."""
import subprocess, math, os, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter
import film as Fm  # film du dossier courant
SR = 48000; T = Fm.TOTAL; N = int(T * SR) + SR; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + '/audio/'
rng = np.random.default_rng(11)
def f(m): return 440 * 2 ** ((m - 69) / 12)
def env(n, a=.005, r=None, dec=None):
    t = np.arange(n) / SR; e = np.minimum(1, t / a)
    if dec: e *= np.exp(-t * dec)
    if r: e *= np.minimum(1, (t[-1] - t) / r + 1e-9)
    return e
def bp(x, lo, hi, o=2):
    b, a = butter(o, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)
def lp(x, fc, o=2):
    b, a = butter(o, fc / (SR / 2)); return lfilter(b, a, x)
def hp(x, fc, o=2):
    b, a = butter(o, fc / (SR / 2), 'high'); return lfilter(b, a, x)
class Track:
    def __init__(s): s.L = np.zeros(N); s.R = np.zeros(N)
    def add(s, sig, t, g=1.0, pan=0.0):
        a = int(t * SR)
        if a >= N or a + len(sig) <= 0: return
        if a < 0: sig = sig[-a:]; a = 0
        sig = sig[:N - a]; s.L[a:a + len(sig)] += sig * g * (1 - pan) ; s.R[a:a + len(sig)] += sig * g * (1 + pan)
    def write(s, path, peak=.8):
        m = max(np.abs(s.L).max(), np.abs(s.R).max(), 1e-9); st = np.stack([s.L, s.R], 1) / m * peak
        wavfile.write(path, SR, st.astype(np.float32))
# ======================= VOIX =======================
def voice():
    v = np.zeros(N)
    for i, (k, _) in enumerate(Fm.VOTXT):
        sr, x = wavfile.read(f'{HERE}/vo/{k}.wav'); x = x.astype(np.float64) / 32768.0
        if x.ndim > 1: x = x.mean(1)
        a = int(Fm.VOT[i][0] * SR); v[a:a + len(x)] += x[:N - a]
    wavfile.write(OUT + 'voix_brute.wav', SR, (v / max(1e-9, np.abs(v).max()) * .9).astype(np.float32))
    chain = 'highpass=f=75,equalizer=f=3000:t=q:w=1:g=-2,equalizer=f=9500:t=q:w=1:g=-2,deesser=i=0.3,acompressor=threshold=-20dB:ratio=2:attack=8:release=120,loudnorm=I=-16:TP=-2:LRA=9'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT + 'voix_brute.wav', '-af', chain, '-ar', str(SR), OUT + 'voix.wav'], check=True)
# ======================= MUSIQUE (enjouée, claire : 104 BPM, si bémol majeur) =======================
BPM = 104; BEAT = 60 / BPM; BAR = 4 * BEAT
CHORDS = [(46, [58, 62, 65, 70]), (43, [55, 58, 62, 67]), (39, [55, 58, 63, 67]), (41, [57, 60, 65, 69])]  # Bb Gm Eb F
def auto(t, pts): return float(np.interp(t, [p[0] for p in pts], [p[1] for p in pts]))
def music():
    tr = Track(); END = T; S = Fm.S; kar, pri, met, con, abo = S('karim'), S('prix'), S('methode'), S('contact'), S('abo')
    for b in range(int(T / BAR) + 2):
        s = b * BAR; root, ch = CHORDS[b % 4]
        # piano doux (accords répétés en croches)
        g = auto(s, [(0, .7), (kar, .9), (con, 1), (END - 3, .7), (END, 0)])
        for k in range(8):
            if k in (1, 5): continue
            n = int(.9 * SR); t = np.arange(n) / SR
            sig = sum((np.sin(2 * np.pi * f(m) * t) + .3 * np.sin(4 * np.pi * f(m) * t) * np.exp(-t * 6)) for m in ch[1:]) * np.exp(-t * 4.5) * env(n, .004)
            tr.add(sig, s + k * BEAT / 2, .016 * g * (1 if k % 4 == 0 else .65), pan=-.15)
        # pizzicato (synthé pincé) en mélodie
        gp = auto(s, [(0, 0), (kar - .5, 0), (kar + 1, 1), (abo, .8), (END, 0)])
        if gp > 0:
            pat = [ch[3] + 12, ch[2] + 12, ch[3] + 12, ch[1] + 24, ch[3] + 12, ch[2] + 12, ch[1] + 12, ch[2] + 12]
            for k, m in enumerate(pat):
                if k in (3, 7) and b % 2: continue
                n = int(.5 * SR); t = np.arange(n) / SR; fr = f(m)
                sig = (np.sin(2 * np.pi * fr * t) + .5 * np.sin(2 * np.pi * fr * 2 * t) * np.exp(-t * 20)) * np.exp(-t * 9) * env(n, .002)
                tr.add(sig, s + k * BEAT / 2, .05 * gp, pan=.3 if k % 2 else -.3)
        # basse ronde
        gb = auto(s, [(0, 0), (kar - .3, 0), (kar + .5, 1), (END - 2, 0)])
        if gb > 0:
            for k, ln in [(0, .9), (1.5, .4), (2, .9), (3, .4), (3.5, .4)]:
                n = int(BEAT * ln * SR); tt = np.arange(n) / SR
                tr.add((np.sin(2 * np.pi * f(root) * tt) + .3 * np.sin(4 * np.pi * f(root) * tt)) * env(n, .006, .05), s + k * BEAT, .13 * gb)
    for k in range(int(T / BEAT) + 1):
        s = k * BEAT; bi = k % 4
        gk = auto(s, [(0, 0), (kar - .3, 0), (kar + .3, 1), (abo + 6, 1), (END - 1.5, 0)])
        if gk > 0:
            n = int(.3 * SR); tt = np.arange(n) / SR
            if bi in (0, 2): tr.add(np.sin(2 * np.pi * (50 + 90 * np.exp(-tt * 32)) * tt) * np.exp(-tt * 10), s, .32 * gk)
            if bi in (1, 3): n2 = int(.2 * SR); tr.add(bp(rng.standard_normal(n2), 1000, 6000) * np.exp(-np.arange(n2) / SR * 26), s, .08 * gk, .1)
            for q in range(2): n3 = int(.04 * SR); tr.add(hp(rng.standard_normal(n3), 7500) * np.exp(-np.arange(n3) / SR * 90), s + q * BEAT / 2 + BEAT / 4 * q, .025 * gk, .4)
    for st in [kar, pri, met, con]:
        n = int(1.6 * SR); tt = np.arange(n) / SR; tr.add(bp(rng.standard_normal(n), 1500, 7000) * (tt / tt[-1]) ** 2.5, st - 1.6, .04)
    n = int(4 * SR); tt = np.arange(n) / SR
    for m in [58, 62, 65, 70, 74]: tr.add(np.sin(2 * np.pi * f(m) * tt) * np.exp(-tt * 1.0) * env(n, .01), END - 4.2, .04)
    fo = int(2.5 * SR); e = int(END * SR); tr.L[e - fo:e] *= np.linspace(1, 0, fo); tr.R[e - fo:e] *= np.linspace(1, 0, fo); tr.L[e:] = 0; tr.R[e:] = 0
    fi = int(.4 * SR); tr.L[:fi] *= np.linspace(0, 1, fi); tr.R[:fi] *= np.linspace(0, 1, fi)
    tr.L = lp(tr.L, 12000); tr.R = lp(tr.R, 12000); tr.write(OUT + 'musique_brute.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT + 'musique_brute.wav', '-af', 'loudnorm=I=-22:TP=-3:LRA=11', '-ar', str(SR), OUT + 'musique.wav'], check=True)
# ======================= EFFETS =======================
def whoosh(d=.75, lo=400, hi=5000):
    n = int(d * SR); x = rng.standard_normal(n) * np.sin(np.linspace(0, np.pi, n)) ** 2; return bp(x, lo, hi)
def ting(m=88, d=1.2):
    n = int(d * SR); t = np.arange(n) / SR; fr = f(m)
    return (np.sin(2 * np.pi * fr * t) + .4 * np.sin(2 * np.pi * fr * 2.76 * t) * np.exp(-t * 9) + .2 * np.sin(2 * np.pi * fr * 5.4 * t) * np.exp(-t * 16)) * np.exp(-t * 4) * env(n, .002)
def tick(): n = int(.025 * SR); return hp(rng.standard_normal(n), 3000) * np.exp(-np.arange(n) / SR * 260)
def relay(): n = int(.06 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * 1800 * t) * .4 + hp(rng.standard_normal(n), 2000)) * np.exp(-t * 120)
def stamp():
    n = int(.45 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * (70 + 90 * np.exp(-t * 40)) * t) * np.exp(-t * 12) + .5 * lp(rng.standard_normal(n), 2500) * np.exp(-t * 35)
def bell():
    n = int(2.0 * SR); t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * 880 * r * t) * np.exp(-t * dk) * a for r, dk, a in [(1, 2.5, 1), (2.4, 4, .5), (3.9, 6, .3), (5.2, 9, .2)])
def pop():
    n = int(.18 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * (500 + 900 * t / t[-1]) * t) * np.exp(-t * 25)
def click(): n = int(.04 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * 2500 * t) + hp(rng.standard_normal(n), 4000)) * np.exp(-t * 180)
def sfx():
    tr = Track(); wt = Fm.wt; S = Fm.S
    for a, b, n in Fm.SC[1:]: tr.add(whoosh(.55, 700, 5000), a - .15, .3)
    tr.add(ting(94, 2.0), .2, .3)
    ev = [(wt(0, 'Deux') - .25, 86), (wt(0, 'identiques') - .25, 89), (wt(0, 'Le même') - .25, 93),
          (wt(1, 'la nuit') - .25, 88), (wt(2, 'congélateur') - .25, 88), (wt(2, 'climatisation') - .25, 91),
          (wt(3, 'batterie') - .5, 86), (wt(3, 'puissance') - .5, 89), (wt(4, 'Le prix seul') - .3, 84)]
    ev += [(wt(4, 'trois prix') - .1 + i * .2, 86 + i * 3) for i in range(3)]
    ev += [(wt(5, w) - .3, 88 + k * 2) for k, w in enumerate(['un,', 'Deux', 'Trois'])]
    for t, m in ev: tr.add(ting(m), t, .16, pan=rng.uniform(-.3, .3))
    base = S('contact')
    for k in range(17): tr.add(tick(), base + .9 + 1.1 * k / 17, .25)
    for i, val in enumerate(['+269 487 10 26  ·  +269 337 07 33', 'serviceclientsoifasolair@gmail.com', 'www.soifasolair.com']):
        st = base + 1.8 + i * .45
        for k in range(0, len(val), 2): tr.add(tick(), st + .8 * k / len(val), .18, pan=rng.uniform(-.2, .2))
    clk = wt(7, 'Abonnez'); lk = wt(7, 'aimez'); sh = wt(7, 'partagez')
    tr.add(click(), clk, .5); tr.add(bell(), clk + .05, .22); tr.add(pop(), lk, .4)
    for k in range(6): tr.add(ting(96 + k % 3 * 2, .4), lk + .05 + k * .05, .06, pan=rng.uniform(-.5, .5))
    tr.add(whoosh(1.3, 800, 7000) * np.linspace(.3, 1, int(1.3 * SR)), sh, .35)
    tr.write(OUT + 'effets_bruts.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT + 'effets_bruts.wav', '-af', 'loudnorm=I=-24:TP=-4:LRA=15', '-ar', str(SR), OUT + 'effets.wav'], check=True)
# ======================= MIXAGE =======================
def mix():
    fc = ('[1:a]asplit=2[v1][v2];[0:a][v1]sidechaincompress=threshold=0.04:ratio=6:attack=25:release=350:makeup=1[md];'
          '[md][v2][2:a]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=0.8:level=false,'
          f'loudnorm=I=-16:TP=-1.5:LRA=11,atrim=0:{T},aresample=48000[out]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT + 'musique.wav', '-i', OUT + 'voix.wav', '-i', OUT + 'effets.wav',
                    '-filter_complex', fc, '-map', '[out]', '-c:a', 'pcm_s16le', OUT + 'mix.wav'], check=True)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    voice(); music(); sfx(); mix(); print('audio OK', T)
