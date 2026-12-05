# -*- coding: utf-8 -*-
"""Bande son « Aurore de verre » : voix (pistes calées), musique originale numpy, effets sonores, mixage."""
import subprocess, math, os, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter
import film as Fm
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
# ======================= MUSIQUE =======================
BPM = 88; BEAT = 60 / BPM; BAR = 4 * BEAT
CHORDS = [(41, [53, 56, 60, 65]), (37, [49, 53, 56, 61]), (44, [51, 56, 60, 63]), (39, [51, 55, 58, 63])]  # Fm Db Ab Eb
def S(n): return Fm.S(n)[0]
def auto(t, pts): return float(np.interp(t, [p[0] for p in pts], [p[1] for p in pts]))
def music():
    tr = Track(); hook, c1, c2, c3, c4, ben, con, abo = S('hook'), S('c1'), S('c2'), S('c3'), S('c4'), S('benefice'), S('contact'), S('abo')
    END = T
    nb = int(T / BAR) + 2
    for b in range(nb):
        s = b * BAR; root, ch = CHORDS[b % 4]
        # ---- nappe (pad chaud, légèrement désaccordé) ----
        n = int(BAR * 1.2 * SR); t = np.arange(n) / SR; e = np.minimum(1, t / .9) * np.minimum(1, (t[-1] - t) / .7)
        g = auto(s, [(0, .55), (hook, .45), (c1, .7), (c3, .8), (con, 1.0), (END - 4, .8), (END, 0)])
        for m in ch:
            fr = f(m); sig = sum(np.sin(2 * np.pi * fr * dt * t + ph) / (h ** 1.3) for h, (dt, ph) in zip([1, 2, 3], [(1, 0), (1.004, .5), (.997, 1.3)]))
            sig *= (.85 + .15 * np.sin(2 * np.pi * .2 * t + m))
            tr.add(lp(sig, 2600) * e, s, .02 * g, pan=-.25 if m % 2 else .25)
        # ---- basse ----
        gb = auto(s, [(0, 0), (c1 - .5, 0), (c1 + 1, 1), (con + 10, 1), (abo, .7), (END - 2, 0)])
        if gb > 0:
            for k, ln in [(0, 1.3), (1.5, .45), (2, 1.3), (3.5, .4)]:
                n = int(BEAT * ln * SR); tt = np.arange(n) / SR
                sig = np.sin(2 * np.pi * f(root) * tt) + .25 * np.sin(2 * np.pi * f(root) * 2 * tt)
                tr.add(sig * env(n, .008, .06) * np.exp(-tt * 1.2), s + k * BEAT, .12 * gb)
        # ---- arpège de verre (FM) ----
        ga = auto(s, [(0, .5), (hook - .2, .5), (hook, 0), (hook + 3, 0), (c1, .9), (ben, 1), (con, .8), (END - 3, .6), (END, 0)])
        if ga > 0:
            pat = [ch[0] + 12, ch[2] + 12, ch[1] + 24, ch[3] + 12, ch[2] + 24, ch[1] + 12, ch[3] + 24, ch[2] + 12]
            for k, m in enumerate(pat):
                n = int(1.4 * SR); tt = np.arange(n) / SR; fr = f(m)
                sig = np.sin(2 * np.pi * fr * tt + 1.6 * np.exp(-tt * 6) * np.sin(2 * np.pi * fr * 3.5 * tt)) * np.exp(-tt * 3.2)
                tr.add(sig * env(n, .002), s + k * BEAT / 2, .045 * ga * (1 if k % 2 == 0 else .7), pan=.35 if k % 2 else -.35)
    # ---- percussions ----
    for k in range(int(T / BEAT) + 1):
        s = k * BEAT; bi = k % 4
        gk = auto(s, [(0, 0), (c2 - .3, 0), (c2 + .5, .8), (c3, 1), (con + 14, 1), (abo - .5, 0), (END, 0)])
        if gk > 0 and bi in (0, 2):
            n = int(.35 * SR); tt = np.arange(n) / SR; tr.add(np.sin(2 * np.pi * (46 + 80 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9), s, .3 * gk)
        gh = auto(s, [(0, 0), (c3 - .3, 0), (c3 + 1, 1), (con + 14, 1), (abo - .5, 0)])
        if gh > 0:
            for q in range(2):
                n = int(.05 * SR); x = hp(rng.standard_normal(n), 7000) * np.exp(-np.arange(n) / SR * 80); tr.add(x, s + q * BEAT / 2, .03 * gh * (1 if q else .6), .45)
        gc = auto(s, [(0, 0), (c4 - .3, 0), (c4 + 1, 1), (con + 14, 1), (abo - .5, 0)])
        if gc > 0 and bi in (1, 3):
            n = int(.22 * SR); x = bp(rng.standard_normal(n), 900, 5000) * np.exp(-np.arange(n) / SR * 22); tr.add(x, s, .07 * gc, -.15)
    # ---- montées (risers) avant chaque chapitre + impacts ----
    for st in [c1, c2, c3, c4, ben, con]:
        n = int(2.2 * SR); tt = np.arange(n) / SR; x = rng.standard_normal(n); x = bp(x, 1500, 7000) * (tt / tt[-1]) ** 2.5
        tr.add(x, st - 2.2, .05)
    for st in [hook, c1, c2, c3, c4]:
        n = int(3 * SR); tt = np.arange(n) / SR; tr.add(np.sin(2 * np.pi * (38 + 50 * np.exp(-tt * 18)) * tt) * np.exp(-tt * 2.4), st + .05, .45)
    # ---- final : accord tenu + scintillement ----
    n = int(4.5 * SR); tt = np.arange(n) / SR
    for m in [56, 60, 63, 68, 72]: tr.add(np.sin(2 * np.pi * f(m) * tt) * np.exp(-tt * .9) * env(n, .01), END - 4.6, .04)
    fo = int(3 * SR); e = int(END * SR); tr.L[e - fo:e] *= np.linspace(1, 0, fo); tr.R[e - fo:e] *= np.linspace(1, 0, fo); tr.L[e:] = 0; tr.R[e:] = 0
    fi = int(.6 * SR); tr.L[:fi] *= np.linspace(0, 1, fi); tr.R[:fi] *= np.linspace(0, 1, fi)
    tr.L = lp(tr.L, 12000); tr.R = lp(tr.R, 12000)
    tr.write(OUT + 'musique_brute.wav')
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
    tr = Track(); wt = Fm.wt
    for a, b, n in Fm.SC[1:]:
        if n in Fm.SWEEP: tr.add(whoosh(.8, 300, 6000), a - .2, .5)
        else: tr.add(whoosh(.5, 900, 4000), a - .1, .18)
    tr.add(ting(91, 2.5), .45, .35); tr.add(ting(96, 2.5), 1.05, .25)          # logo
    ev = []
    ev += [(wt(2, 'Trois prix') - .1 + i * .16, 84 + i * 3) for i in range(3)]
    ev += [(wt(3, w) - .35, 86) for w in ('surface', 'pièces', 'toiture')]
    ev += [(wt(4, w) - .3, 84) for w in ('soir', 'consomme', 'coucher', 'soleil')]
    ev += [(wt(5, w) - .3, 88) for w in ('congélateur', 'climatisation', 'pompe', 'pleine')]
    ev += [(wt(12, w) - .25, 80) for w in ('grand', 'juste')]
    ev += [(wt(13, 'Pourtant') - .2 + i * .18, 84 + i * 3) for i in range(3)]
    ev += [(wt(14, w) - .35, 86) for w in ('qualité', 'protections', 'câblage', 'installation', 'suivi')]
    ev += [(wt(17, w) - .35, 88) for w in ('visitent', 'listent', 'dessinent')]
    ev += [(wt(18, w) - .25, 90) for w in ('fourniture', "l'installation", 'entretien', 'suivi')]
    ev += [(wt(20, w) - .35, 86) for w in ('partenaires', 'stock', 'réponse')]
    ev += [(wt(19, 'Ni plus') - .25, 93), (wt(19, 'ni moins') - .25, 96)]
    for t, m in ev: tr.add(ting(m), t, .16, pan=rng.uniform(-.3, .3))
    for w in ('onze', 'vingt'):
        t0 = wt(7, w) - .2
        for k in range(12): tr.add(tick(), t0 + .9 * (1 - (1 - k / 12) ** 2), .35)
    tA = wt(8, 'combien')
    for k in range(6): tr.add(relay(), tA + k * .42, .35)
    tr.add(stamp(), wt(18, 'sans surprise') - .25, .6)
    base = Fm.S('contact')[0]
    tr.add(pop(), base + .8, .3); tr.add(pop(), base + 2.7, .3)
    for i, val in enumerate(['+33 7 45 01 69 13', '+269 487 10 26', '+269 337 07 33', 'serviceclientsoifasolair@gmail.com', 'www.soifasolair.com']):
        st = base + 3.4 + i * .5 + .2
        for k in range(len(val)): tr.add(tick(), st + .8 * k / len(val) + rng.uniform(0, .01), .22, pan=rng.uniform(-.2, .2))
    ab = Fm.S('abo')[0]; A_ = Fm.ABO if Fm.ABO else None
    clk = wt(23, 'Abonnez') ; lk = wt(23, 'aimez'); sh = wt(23, 'partagez')
    tr.add(click(), clk, .5); tr.add(bell(), clk + .05, .22)
    tr.add(pop(), lk, .4)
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
