# -*- coding: utf-8 -*-
"""DEUX MAISONS, TROIS KITS — SoifaSolaïR. Style « Aurore de verre ». 100 % animé.
Usage : python3 film.py sortie.mp4 t0 t1   |   python3 film.py image.png t"""
import sys, math, subprocess, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import core as C
from core import (W, H, FPS, WHITE, MUTE, DIM, CORAL, ROSE, VIOLET, AMBER, MINT, RED, WA, KITC, INK,
                  F, M, cl, ease, eio, expo, back, win, lerp, mix, A, glass, text, glowtext, wipe_text, glow_dot, house, logo_plaque)
from texts import VO as VOTXT, screen
HERE = os.path.dirname(os.path.abspath(__file__))
# ================== PRIX (à renseigner) ==================
# Mettre ici les prix réels, ex. PRIX = [(1968000, 4000), (2115000, 4300), (...)] → (KMF, €)
# Tant que PRIX vaut None, l'écran affiche « € / €€ / €€€ » (mention « illustration »).
PRIX = [None, None, None]
# ================== TIMELINE (calée sur la durée réelle de chaque phrase) ==================
VD = [C.dur(f'{HERE}/vo/{k}.wav') for k, _ in VOTXT]
EXTRA = {2: .3, 3: 1.1, 7: 1.1, 13: 1.1, 16: 1.1, 19: .7, 21: .6, 22: 2.0, 0: .3, 23: .8}
ORDER = [1] + list(range(2, 23)) + [0, 23]   # la signature parlée (v00) clôt les coordonnées
VOT = [None] * len(VD); t = 1.1
for k, i in enumerate(ORDER):
    if k: t += 1.25 + EXTRA.get(i, 0)
    VOT[i] = (round(t, 3), VD[i]); t += VD[i]
TOTAL = round(t + 2.6, 2)
def wt(i, word, occ=0):
    """Instant (global) où le mot `word` est prononcé dans la phrase i (approximation au caractère)."""
    s = VOTXT[i][1]; p = -1
    for _ in range(occ + 1): p = s.find(word, p + 1)
    return VOT[i][0] + VOT[i][1] * max(p, 0) / len(s)
SCN = [('intro', 0), ('hook', 2), ('c1', 3), ('maisonA', 4), ('maisonB', 5), ('courbes', 6), ('c2', 7), ('kva', 8), ('kwh', 9),
       ('nuitA', 10), ('jourB', 11), ('ecart', 12), ('c3', 13), ('cache', 14), ('prix', 15), ('c4', 16), ('visite', 17), ('devis', 18),
       ('benefice', 19), ('marque', 20), ('contact', 21), ('abo', 23)]
SC = []
for k, (n, vi) in enumerate(SCN):
    a = 0 if k == 0 else VOT[vi][0] - .45; b = (VOT[SCN[k + 1][1]][0] - .45) if k + 1 < len(SCN) else TOTAL
    SC.append((a, b, n))
SWEEP = {'hook', 'c1', 'c2', 'c3', 'c4', 'benefice', 'contact', 'abo'}
MOOD = {'intro': 'or', 'hook': 'neutre', 'c1': 'neutre', 'maisonA': 'nuit', 'maisonB': 'jour', 'courbes': 'neutre', 'c2': 'neutre', 'kva': 'jour',
        'kwh': 'nuit', 'nuitA': 'nuit', 'jourB': 'jour', 'ecart': 'neutre', 'c3': 'or', 'cache': 'neutre', 'prix': 'or', 'c4': 'menthe',
        'visite': 'menthe', 'devis': 'menthe', 'benefice': 'menthe', 'marque': 'or', 'contact': 'neutre', 'abo': 'or'}
C.MOODS[:] = [(a, MOOD[n]) for a, b, n in SC]
C.CH[:] = C.make_captions(VOT, [screen(s) for _, s in VOTXT])
def S(name): return [s for s in SC if s[2] == name][0]
# ================== éléments ==================
def pop(tt, st, d=.5): return cl((tt - st) / d)
def chrome(img, num, title, a=1.0):
    d = ImageDraw.Draw(img, 'RGBA')
    text(d, (64, 92), f'CHAPITRE {num:02d}', M(22, 'Bold'), A(MUTE, a), 'lm', 4)
    text(d, (64, 132), title, F(34, 'SemiBold'), A(WHITE, a), 'lm', 1)
    for k in range(4):
        x = 64 + k * 70; d.rounded_rectangle((x, 166, x + 58, 172), 3, fill=A(WHITE if k < num else DIM, a * (1 if k < num else .5)))
    logo_plaque(img, W - 150, 118, 170, a)
def tag(img, xy, s, col=MUTE, a=1.0, anchor='mm'):
    d = ImageDraw.Draw(img, 'RGBA'); f = M(20, 'Bold'); w = C.tw(d, s, f, 3) + 34
    x = xy[0] - (w / 2 if anchor == 'mm' else 0 if anchor == 'lm' else w)
    d.rounded_rectangle((x, xy[1] - 20, x + w, xy[1] + 20), 20, outline=A(col, .8 * a), width=2, fill=(10, 6, 20, int(110 * a)))
    text(d, (x + w / 2, xy[1] + 1), s, f, A(col, a), 'mm', 3)
def chip(img, cx, cy, s, col, q, w=None, f=None, dot=True):
    if q <= 0: return
    f = f or F(31, 'SemiBold'); d = ImageDraw.Draw(img, 'RGBA'); w = w or C.tw(d, s, f, 2) + (110 if dot else 70)
    y = cy + 30 * (1 - ease(q)); a = ease(q)
    glass(img, (cx - w / 2, y - 42, cx + w / 2, y + 42), r=42, a=a, ta=.07, edge=col, ea=.55, shade=.3, sweep=cl(q * 1.3 - .3))
    if dot: glow_dot(img, (cx - w / 2 + 44, y), 9, col, a)
    d = ImageDraw.Draw(img, 'RGBA'); text(d, (cx + (22 if dot else 0), y), s, f, A(WHITE, a), 'mm', 2)
def check(d, cx, cy, s, col, a):
    d.line([(cx - s * .5, cy), (cx - s * .12, cy + s * .38), (cx + s * .55, cy - s * .42)], fill=A(col, a), width=max(3, int(s * .18)), joint='curve')
def chapter_card(img, tt, num, l1, l2):
    """Grande carte de chapitre : chiffre fin géant derrière une lame de verre, puis titre. Retourne l'opacité du contenu."""
    out = 1 - ease((tt - 1.85) / .45)
    if out <= 0: return 1.0
    q = ease(tt / .7); d = ImageDraw.Draw(img, 'RGBA')
    s = f'{num:02d}'; fy = 800 - 60 * (1 - q)
    gx = lerp(-700, 0, expo(tt / .9)); glass(img, (110 + gx, 600, 970 + gx, 1000), r=60, a=.9 * out, ta=.05, sweep=cl((tt - .5) / .9))
    glowtext(img, (W / 2, fy), s, F(460, 'Thin'), WHITE, a=q * out, rad=22, ga=.7)
    d = ImageDraw.Draw(img, 'RGBA')
    text(d, (W / 2, 1120), f'CHAPITRE {num:02d}', M(28, 'Bold'), A(MUTE, q * out), 'mm', 8)
    wipe_text(img, (W / 2, 1220), l1, F(74, 'Bold'), A(WHITE, out), ease((tt - .35) / .6), tr=2)
    wipe_text(img, (W / 2, 1310), l2, F(74, 'Light'), A(CORAL, out), ease((tt - .6) / .6), tr=2)
    return 1 - out
def kit(img, cx, top, w, col, a=1.0, t=0.0, plate=True, glowk=0.0):
    """Armoire de kit stylisée en verre : onduleur + 3 modules batterie + plaque 11 kVA / 20 kWh."""
    if a <= .01: return
    h = w * 2.15
    glass(img, (cx - w / 2, top, cx + w / 2, top + h), r=int(w * .11), a=a, tint=col, ta=.10, edge=col, ea=.65, glow=col if glowk > 0 else None)
    d = ImageDraw.Draw(img, 'RGBA'); u = w / 100
    d.rounded_rectangle((cx - 36 * u, top + 12 * u, cx + 36 * u, top + 62 * u), int(6 * u), fill=(16, 10, 30, int(170 * a)), outline=A(col, .9 * a), width=3)
    sx0, sx1, sy0, sy1 = cx - 24 * u, cx + 24 * u, top + 20 * u, top + 38 * u
    d.rounded_rectangle((sx0, sy0, sx1, sy1), int(3 * u), fill=(4, 3, 10, int(230 * a)), outline=A(col, .5 * a), width=2)
    pts = [(sx0 + 3 * u + k * (sx1 - sx0 - 6 * u) / 30, (sy0 + sy1) / 2 + 5 * u * math.sin(k * .55 + t * 5)) for k in range(31)]
    d.line(pts, fill=A(MINT, .95 * a), width=2)
    glow_dot(img, (cx + 28 * u, top + 52 * u), 5, MINT, a * (.6 + .4 * math.sin(t * 3)))
    d = ImageDraw.Draw(img, 'RGBA')
    for k in range(3):
        y = top + 74 * u + k * 30 * u
        d.rounded_rectangle((cx - 36 * u, y, cx + 36 * u, y + 24 * u), int(4 * u), fill=(16, 10, 30, int(150 * a)), outline=A(col, .75 * a), width=2)
        for j in range(4): d.rounded_rectangle((cx + 12 * u + j * 5.5 * u, y + 8 * u, cx + 16 * u + j * 5.5 * u, y + 16 * u), 2, fill=A(MINT if j < 3 else DIM, .9 * a))
        d.line([(cx - 30 * u, y + 12 * u), (cx + 4 * u, y + 12 * u)], fill=A(col, .35 * a), width=2)
    if plate:
        text(d, (cx, top + 178 * u), '11 kVA', F(17 * u, 'Light'), A(WHITE, a))
        text(d, (cx, top + 199 * u), '20 kWh', F(17 * u, 'Light'), A(WHITE, a))
def fmt(n): return f'{n:,}'.replace(',', ' ')
def price_tag(img, cx, y, w, i, q):
    if q <= 0: return
    a = ease(q); yy = y - 80 * (1 - back(q)); col = KITC[i]; h = w * .5
    d = ImageDraw.Draw(img, 'RGBA'); d.line([(cx, y - 40), (cx, yy)], fill=A(col, .6 * a), width=2)
    glass(img, (cx - w / 2, yy, cx + w / 2, yy + h), r=int(h * .3), a=a, tint=col, ta=.16, edge=col, ea=.8, sweep=cl(q * 1.2 - .2))
    d = ImageDraw.Draw(img, 'RGBA')
    text(d, (cx, yy + h * .22), f'KIT {"ABC"[i]}', M(w * .075, 'Bold'), A(col, a), 'mm', 3)
    if PRIX[i]:
        kmf, eur = PRIX[i]
        text(d, (cx, yy + h * .52), f'{fmt(kmf)} KMF', F(w * .105, 'Bold'), A(WHITE, a))
        text(d, (cx, yy + h * .76), f'≈ {fmt(eur)} €', F(w * .09, 'Light'), A(WHITE, a))
    else:
        text(d, (cx, yy + h * .6), '€' * (i + 1), F(w * .2, 'Bold'), A(WHITE, a))
def price_note(img, y, a):
    if a <= 0: return
    d = ImageDraw.Draw(img, 'RGBA')
    s = 'illustration · 3 prix différents' if not PRIX[0] else 'paiement en 3 fois ou plus · prix en KMF et en €'
    text(d, (W / 2, y), s, M(21, 'Medium'), A(MUTE, a), 'mm', 2)
def gauge(img, cx, cy, r, val, col, a, big='', small=''):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    bb = (cx - r, cy - r, cx + r, cy + r)
    d.arc(bb, 150, 390, fill=(255, 255, 255, int(40 * a)), width=26)
    if val > 0: d.arc(bb, 150, 150 + 240 * cl(val), fill=A(col, a), width=26)
    g = lay.filter(ImageFilter.GaussianBlur(16)); img.paste(g, (0, 0), g); img.paste(lay, (0, 0), lay)
    d = ImageDraw.Draw(img, 'RGBA')
    for k in range(25):
        an = math.radians(150 + 240 * k / 24); r1 = r - 46; r2 = r - (70 if k % 6 == 0 else 58)
        d.line([(cx + math.cos(an) * r1, cy + math.sin(an) * r1), (cx + math.cos(an) * r2, cy + math.sin(an) * r2)], fill=A(WHITE, .6 * a), width=3 if k % 6 == 0 else 2)
    an = math.radians(150 + 240 * cl(val)); nx, ny = cx + math.cos(an) * (r - 84), cy + math.sin(an) * (r - 84)
    d.line([(cx, cy), (nx, ny)], fill=A(WHITE, a), width=6); d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=A(col, a))
    glow_dot(img, (nx, ny), 10, col, a); d = ImageDraw.Draw(img, 'RGBA')
    if big: text(d, (cx, cy + r * .46), big, F(r * .26, 'Light'), A(WHITE, a))
    if small: text(d, (cx, cy + r * .66), small, M(r * .07, 'Bold'), A(MUTE, a), 'mm', 3)
def tank(img, box, lvl, col, a, t, label=''):
    x0, y0, x1, y1 = [int(v) for v in box]; w, h = x1 - x0, y1 - y0; r = w // 2 - 2
    glass(img, box, r=r, a=a, ta=.05, edge=col, ea=.6)
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    top = 14 + (h - 28) * (1 - cl(lvl))
    for y in range(int(top), h):
        u = (y - top) / max(1, h - top); d.line([(0, y), (w, y)], fill=A(mix(mix(col, WHITE, .35), col, u), .62))
    for k in range(7):
        by = h - ((t * 60 * (1 + k % 3) + k * 97) % max(1, h - top)); bx = (k * 53 + 17) % (w - 30) + 15
        if by > top + 8: d.ellipse((bx - 5, by - 5, bx + 5, by + 5), outline=(255, 255, 255, 120), width=2)
    d.line([(0, top), (w, top)], fill=(255, 255, 255, 220), width=3)
    m = C.rmask(w - 16, h - 16, r - 8); mm = Image.new('L', (w, h), 0); mm.paste(m, (8, 8))
    al = np.asarray(lay.split()[3]).astype(np.float32) * np.asarray(mm).astype(np.float32) / 255 * a
    lay.putalpha(Image.fromarray(al.astype(np.uint8))); img.paste(lay, (x0, y0), lay)
    if label: text(ImageDraw.Draw(img, 'RGBA'), ((x0 + x1) / 2, y1 + 44), label, M(22, 'Bold'), A(MUTE, a), 'mm', 3)
PA = np.array([.25, .22, .2, .2, .22, .35, .55, .4, .18, .15, .15, .15, .16, .16, .15, .16, .2, .45, .85, 1.0, .95, .8, .55, .35])
PB = np.array([.2, .18, .18, .18, .2, .3, .5, .75, .95, 1.0, 1.0, .98, .9, .95, 1.0, .98, .9, .7, .55, .5, .45, .35, .28, .22])
def smooth(p, n=241):
    x = np.linspace(0, 24, n); v = np.interp(x, np.arange(25), np.append(p, p[0]))
    k = np.exp(-np.linspace(-2, 2, 15) ** 2); k /= k.sum(); v = np.convolve(np.pad(v, 7, mode='wrap'), k, 'valid')
    return x, v
def curve(img, box, prof, col, u, a, fill=True):
    if u <= 0 or a <= 0: return
    x0, y0, x1, y1 = box; xs, v = smooth(prof); n = max(2, int(len(xs) * cl(u)))
    pts = [(x0 + (x1 - x0) * x / 24, y1 - (y1 - y0) * vv) for x, vv in zip(xs[:n], v[:n])]
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if fill: d.polygon(pts + [(pts[-1][0], y1), (pts[0][0], y1)], fill=A(col, .18 * a))
    ln = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ln).line(pts, fill=A(col, a), width=7, joint='curve')
    g = ln.filter(ImageFilter.GaussianBlur(12)); lay.alpha_composite(g); lay.alpha_composite(ln)
    img.paste(lay, (0, 0), lay)
    if u < 1: glow_dot(img, pts[-1], 14, col, a)
    return pts
def timeline(img, y, x0, x1, cur, a, zones):
    """Barre 0 h → 24 h en verre, zones colorées [(h0,h1,col,label)], curseur temporel."""
    glass(img, (x0 - 30, y - 70, x1 + 30, y + 90), r=40, a=a, ta=.05)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rounded_rectangle((x0, y - 8, x1, y + 8), 8, fill=(255, 255, 255, int(40 * a)))
    for h0, h1, col, lab in zones:
        xa, xb = x0 + (x1 - x0) * h0 / 24, x0 + (x1 - x0) * h1 / 24
        d.rounded_rectangle((xa, y - 10, xb, y + 10), 10, fill=A(col, .85 * a)); text(d, ((xa + xb) / 2, y - 40), lab, M(20, 'Bold'), A(col, a), 'mm', 2)
    for hh in (0, 6, 12, 18, 24):
        x = x0 + (x1 - x0) * hh / 24; text(d, (x, y + 46), f'{hh} h', M(20, 'Medium'), A(MUTE, a))
    if cur is not None:
        x = x0 + (x1 - x0) * cur / 24; glow_dot(img, (x, y), 16, WHITE, a)
def sun_moon(img, cx, cy, r, hour, a):
    """Petit astre : soleil le jour, lune la nuit."""
    day = 6 <= hour < 18; d = ImageDraw.Draw(img, 'RGBA')
    if day:
        glow_dot(img, (cx, cy), r * .9, AMBER, a); d = ImageDraw.Draw(img, 'RGBA'); d.ellipse((cx - r * .5, cy - r * .5, cx + r * .5, cy + r * .5), fill=A(AMBER, a))
    else:
        glow_dot(img, (cx, cy), r * .7, VIOLET, a * .6); d = ImageDraw.Draw(img, 'RGBA')
        d.ellipse((cx - r * .5, cy - r * .5, cx + r * .5, cy + r * .5), fill=A(WHITE, a)); d.ellipse((cx - r * .2, cy - r * .7, cx + r * .7, cy + r * .2), fill=(20, 14, 40, int(255 * a)))
# ================== SCÈNES ==================
def s_intro(img, tt, dur):
    q = expo(tt / 1.0); fl = 1 - ease((tt - 1.0) / .8)
    if fl > 0:
        lay = Image.new('RGBA', (W, 200), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); hw = 540 * q
        ld.ellipse((W / 2 - hw, 92, W / 2 + hw, 108), fill=(255, 220, 170, int(255 * fl)))
        lay = lay.filter(ImageFilter.GaussianBlur(6)); img.paste(lay, (0, 330), lay); glow_dot(img, (W / 2, 430), 60 * q + 4, AMBER, fl)
    ql = ease((tt - .4) / .7)
    if ql > 0: logo_plaque(img, W / 2, 430 + 40 * (1 - ql), 440, ql, sweep=cl((tt - 1.0) / 1.1))
    d = ImageDraw.Draw(img, 'RGBA'); q2 = ease((tt - .9) / .5)
    text(d, (W / 2, 735), 'GROUPE SOIFASOLAÏR', M(32, 'Bold'), A(WHITE, q2), 'mm', 12)
    d.line([(W / 2 - 240 * q2, 785), (W / 2 + 240 * q2, 785)], fill=A(AMBER, q2), width=3)
    for k, s_ in enumerate(['NOUS CONSTRUISONS', 'NOUS ÉQUIPONS', 'NOUS ALIMENTONS']):
        qq = ease((tt - 1.15 - k * .3) / .5)
        if qq > 0: glowtext(img, (W / 2, 850 + k * 62 + 16 * (1 - qq)), s_, F(42, 'Light'), WHITE if k < 2 else AMBER, a=qq, rad=8, ga=.35, tr=6)
    lines = [('DEUX MAISONS', 'deux maisons', 1170, 98), ('TROIS KITS', 'trois kits', 1290, 98), ('UNE SEULE BONNE RÉPONSE', 'une seule', 1420, 66)]
    for k, (s_, w_, y, fs) in enumerate(lines):
        u = ease((tt - (wt(1, w_) - .3)) / .55)
        if u <= 0: continue
        if k == 2: glowtext(img, (W / 2, y + 24 * (1 - u)), s_, F(fs, 'Bold'), CORAL, a=u, rad=16, ga=.6, tr=2)
        else: wipe_text(img, (W / 2, y), s_, F(fs, 'Bold'), WHITE, u, tr=2)
    qq = ease((tt - (wt(1, 'identiques') - .2)) / .4)
    if qq > 0: text(ImageDraw.Draw(img, 'RGBA'), (W / 2, 1530), 'identiques… et pourtant', M(28, 'Medium'), A(MUTE, qq), 'mm', 4)
def s_hook(img, tt, dur):
    t0 = VOT[2][0] - S('hook')[0]; d = ImageDraw.Draw(img, 'RGBA')
    q1 = ease((tt - (wt(2, 'Même puissance') - S('hook')[0]) + .1) / .4); q2 = ease((tt - (wt(2, 'Même batterie') - S('hook')[0]) + .1) / .4)
    q3 = (tt - (wt(2, 'Trois prix') - S('hook')[0]) + .1); q4 = ease((tt - (wt(2, 'lequel') - S('hook')[0])) / .5)
    for i in range(3):
        cx = 200 + i * 340; qa = ease((tt - i * .12) / .6)
        kit(img, cx, 330 + 60 * (1 - qa), 240, KITC[i], qa, tt + i)
    d = ImageDraw.Draw(img, 'RGBA')
    for k, (s, q) in enumerate([('MÊME PUISSANCE', q1), ('MÊME BATTERIE', q2)]):
        if q > 0:
            y = 910 + k * 62; text(d, (W / 2, y), s, F(44, 'SemiBold'), A(WHITE, q), 'mm', 6)
            check(d, W / 2 - 300, y, 26, MINT, q); check(d, W / 2 + 300, y, 26, MINT, q)
    for i in range(3): price_tag(img, 200 + i * 340, 1060, 280, i, cl(q3 / .45 - i * .35))
    price_note(img, 1300, ease((q3 - 1.0) / .5))
    if q4 > 0:
        glowtext(img, (W / 2, 1460), 'LEQUEL CHOISIR ?', F(92, 'Bold'), CORAL, a=q4, rad=18, ga=.7)
def houses_pair(img, tt, a=1.0, la=None, lb=None, y=820, sc=118):
    house(img, 290, y, sc, .62 + .08 * math.sin(tt * .5), VIOLET, a * (la if la is not None else 1), lit=.15)
    house(img, 790, y, sc, -.62 - .08 * math.sin(tt * .5), AMBER, a * (lb if lb is not None else 1), lit=.15)
def s_c1(img, tt, dur):
    q = chapter_card(img, tt, 1, 'DEUX MAISONS', 'IDENTIQUES')
    if q <= 0: return
    chrome(img, 1, 'Deux maisons identiques', q); base = S('c1')[0]
    houses_pair(img, tt, q)
    d = ImageDraw.Draw(img, 'RGBA')
    text(d, (290, 1060), 'MAISON A', M(26, 'Bold'), A(VIOLET, q), 'mm', 6); text(d, (790, 1060), 'MAISON B', M(26, 'Bold'), A(AMBER, q), 'mm', 6)
    glowtext(img, (W / 2, 830), '=', F(110, 'Thin'), WHITE, a=q, rad=12)
    for k, (s, w_) in enumerate([('MÊME SURFACE', 'surface'), ('MÊMES PIÈCES', 'pièces'), ('MÊME TOITURE', 'toiture')]):
        qq = pop(tt, wt(3, w_) - base - .35, .5); chip(img, W / 2, 1210 + k * 120, s, MINT, qq, w=560)
def s_maison(img, tt, dur, who):
    base = S('maisonA' if who == 'A' else 'maisonB')[0]; vi = 4 if who == 'A' else 5
    col = VIOLET if who == 'A' else AMBER; q = ease(tt / .5)
    chrome(img, 1, 'Deux maisons identiques', 1)
    hour = (5 + 21 * cl(tt / (dur - .3))) % 24 if who == 'A' else (5 + 15 * cl(tt / (dur - .3)))
    if who == 'A': lit = 1.0 if (hour >= 18 or hour < 6) else .08
    else: lit = .1
    sun = 0 if who == 'A' else cl(math.sin(math.pi * (hour - 6) / 12)) if 6 <= hour <= 18 else 0
    d = ImageDraw.Draw(img, 'RGBA')
    text(d, (W / 2, 290), f'MAISON {who}', M(30, 'Bold'), A(col, q), 'mm', 10)
    text(d, (W / 2, 350), 'la famille rentre le soir' if who == 'A' else 'on travaille à la maison, le jour', F(42, 'Light'), A(WHITE, q))
    house(img, W / 2, 760, 175, (.55 if who == 'A' else -.55) + .1 * math.sin(tt * .4), col, q, lit=lit, sun=sun)
    sun_moon(img, W / 2 + (300 if who == 'A' else -300), 520, 46, hour, q)
    zones = [(7, 18, DIM, 'ABSENTS'), (18, 23.5, VIOLET, 'À LA MAISON')] if who == 'A' else [(8, 18, AMBER, 'ACTIVITÉ')]
    timeline(img, 1080, 120, 960, hour, q, zones)
    items = [('ÉCLAIRAGE', 'soir'), ('TÉLÉVISION', 'consomme'), ('VENTILATEURS', 'coucher'), ('RÉFRIGÉRATEUR', 'soleil')] if who == 'A' else \
            [('CONGÉLATEUR · COMMERCE', 'congélateur'), ('CLIMATISATION', 'climatisation'), ('POMPE À EAU', 'pompe'), ('EN PLEINE JOURNÉE', 'pleine')]
    for k, (s, w_) in enumerate(items):
        qq = pop(tt, wt(vi, w_) - base - .3, .5)
        if who == 'A': chip(img, 290 + (k % 2) * 500, 1290 + (k // 2) * 120, s, VIOLET, qq, w=460)
        else: chip(img, W / 2, 1270 + k * 104, s, AMBER if k < 3 else CORAL, qq, w=640)
    tag(img, (W - 64, 1210 if who == 'A' else 1210), 'SIMULATION', MUTE, q * .9, 'rm')
def s_maisonA(img, tt, dur): s_maison(img, tt, dur, 'A')
def s_maisonB(img, tt, dur): s_maison(img, tt, dur, 'B')
def s_courbes(img, tt, dur):
    chrome(img, 1, 'Deux maisons identiques', 1); q = ease(tt / .5); base = S('courbes')[0]
    box = (130, 560, 950, 1250)
    glass(img, (70, 440, 1010, 1380), r=48, a=q, ta=.05)
    d = ImageDraw.Draw(img, 'RGBA')
    for k in range(5): y = box[1] + (box[3] - box[1]) * k / 4; d.line([(box[0], y), (box[2], y)], fill=(255, 255, 255, int(22 * q)), width=1)
    for hh in (0, 6, 12, 18, 24): x = box[0] + (box[2] - box[0]) * hh / 24; text(d, (x, box[3] + 40), f'{hh} h', M(22, 'Medium'), A(MUTE, q))
    text(d, (box[0], 500), 'CONSOMMATION SUR 24 H', M(24, 'Bold'), A(MUTE, q), 'lm', 4)
    tag(img, (box[2], 500), 'SIMULATION', MUTE, q, 'rm')
    ua = ease((tt - .3) / 2.2); ub = ease((tt - .9) / 2.2)
    pa = curve(img, box, PA, VIOLET, ua, q); pb = curve(img, box, PB, AMBER, ub, q)
    d = ImageDraw.Draw(img, 'RGBA')
    if ua >= 1: text(d, (box[0] + (box[2] - box[0]) * 19.5 / 24, box[1] - 4), 'A · LE SOIR', M(24, 'Bold'), A(VIOLET, q), 'mm', 3)
    if ub >= 1: text(d, (box[0] + (box[2] - box[0]) * 11.5 / 24, box[1] + 30), 'B · LA JOURNÉE', M(24, 'Bold'), A(AMBER, q), 'mm', 3)
    q2 = ease((tt - (wt(6, 'deux courbes') - base - .3)) / .5)
    text(d, (W / 2, 1470), 'MÊMES MURS', F(58, 'Light'), A(WHITE, q), 'mm', 6)
    if q2 > 0: glowtext(img, (W / 2, 1560), 'DEUX BESOINS DIFFÉRENTS', F(58, 'Bold'), CORAL, a=q2, rad=14, ga=.6, tr=2)
def s_c2(img, tt, dur):
    q = chapter_card(img, tt, 2, 'CE QUE DISENT', 'LES CHIFFRES')
    if q <= 0: return
    chrome(img, 2, 'Ce que disent les chiffres', q); base = S('c2')[0]
    glass(img, (90, 420, 990, 1480), r=60, a=q, ta=.06, sweep=cl((tt - 2.0) / 1.2))
    d = ImageDraw.Draw(img, 'RGBA'); text(d, (W / 2, 500), 'FICHE TECHNIQUE', M(28, 'Bold'), A(MUTE, q), 'mm', 10)
    for k, (num, unit, w_, col) in enumerate([(11, 'kVA', 'onze', AMBER), (20, 'kWh', 'vingt', VIOLET)]):
        u = ease((tt - (wt(7, w_) - base - .2)) / .9)
        if u <= 0: continue
        y = 760 + k * 430; n = int(round(num * u))
        glowtext(img, (W / 2 - 40, y), f'{n}', F(330, 'Thin'), WHITE, a=q, rad=18, ga=.55, anchor='rm')
        text(ImageDraw.Draw(img, 'RGBA'), (W / 2 + 10, y + 40), unit, F(120, 'Light'), A(col, q), 'lm')
        text(ImageDraw.Draw(img, 'RGBA'), (W / 2 + 14, y - 80), 'PUISSANCE' if k == 0 else 'ÉNERGIE', M(24, 'Bold'), A(col, q * u), 'lm', 6)
def s_kva(img, tt, dur):
    chrome(img, 2, 'Ce que disent les chiffres', 1); q = ease(tt / .5); base = S('kva')[0]
    d = ImageDraw.Draw(img, 'RGBA')
    glowtext(img, (W / 2, 300), 'kVA = PUISSANCE', F(80, 'Bold'), AMBER, a=q, rad=14, ga=.5, tr=2)
    text(d, (W / 2, 380), 'combien d’appareils tournent en même temps', F(38, 'Light'), A(WHITE, q))
    apps = ['ÉCLAIRAGE', 'FRIGO', 'CLIM', 'POMPE', 'TV', 'MACHINE']
    tA = wt(8, 'combien') - base
    on = [cl((tt - tA - k * .42) / .3) for k in range(6)]
    val = sum(on) / 6 * .86
    gauge(img, W / 2, 830, 330, val, AMBER, q, f'{val * 11 / .86:.1f} kVA' if val > 0 else '0 kVA', 'APPELÉS EN MÊME TEMPS')
    for k, s in enumerate(apps):
        x = 220 + (k % 3) * 320; y = 1300 + (k // 3) * 120
        a = q; lit = on[k]; d = ImageDraw.Draw(img, 'RGBA')
        glass(img, (x - 145, y - 44, x + 145, y + 44), r=44, a=a, ta=.05 + .1 * lit, tint=AMBER, edge=AMBER if lit > .5 else WHITE, ea=.3 + .5 * lit, shade=.2)
        if lit > 0: glow_dot(img, (x - 108, y), 9, AMBER, lit)
        text(ImageDraw.Draw(img, 'RGBA'), (x + 14, y), s, F(30, 'SemiBold'), A(WHITE, .45 + .55 * lit), 'mm', 2)
    tag(img, (W / 2, 1560), 'ILLUSTRATION', MUTE, q * .9)
def s_kwh(img, tt, dur):
    chrome(img, 2, 'Ce que disent les chiffres', 1); q = ease(tt / .5); base = S('kwh')[0]
    d = ImageDraw.Draw(img, 'RGBA')
    glowtext(img, (W / 2, 300), 'kWh = ÉNERGIE STOCKÉE', F(76, 'Bold'), VIOLET, a=q, rad=14, ga=.5, tr=1)
    text(d, (W / 2, 380), 'pendant combien de temps la batterie tient', F(38, 'Light'), A(WHITE, q))
    u = eio((tt - (wt(9, 'pendant') - base)) / 3.2); lvl = 1 - .82 * u
    tank(img, (380, 470, 700, 1320), lvl, VIOLET, q, tt, 'RÉSERVE')
    hrs = 18 + 12 * u; d = ImageDraw.Draw(img, 'RGBA')
    # horloge
    cx, cy, r = 870, 760, 110; glass(img, (cx - r - 20, cy - r - 20, cx + r + 20, cy + r + 20), r=r + 20, a=q, ta=.05)
    d = ImageDraw.Draw(img, 'RGBA')
    for k in range(12):
        an = k * math.pi / 6; d.line([(cx + math.cos(an) * (r - 10), cy + math.sin(an) * (r - 10)), (cx + math.cos(an) * (r - 24), cy + math.sin(an) * (r - 24))], fill=A(WHITE, .6 * q), width=3)
    an = (hrs % 12) / 12 * 2 * math.pi - math.pi / 2; d.line([(cx, cy), (cx + math.cos(an) * (r - 40), cy + math.sin(an) * (r - 40))], fill=A(WHITE, q), width=6)
    an2 = (hrs % 1) * 2 * math.pi - math.pi / 2; d.line([(cx, cy), (cx + math.cos(an2) * (r - 22), cy + math.sin(an2) * (r - 22))], fill=A(VIOLET, q), width=4)
    text(d, (cx, cy + r + 60), f'{int(hrs) % 24:02d} h', F(46, 'Light'), A(WHITE, q))
    text(d, (180, 760), f'{lvl * 100:3.0f} %', F(76, 'Thin'), A(WHITE, q)); text(d, (180, 830), 'RESTANT', M(22, 'Bold'), A(MUTE, q), 'mm', 4)
    tag(img, (W / 2, 1460), 'ILLUSTRATION', MUTE, q * .9)
def s_nuitA(img, tt, dur):
    chrome(img, 2, 'Ce que disent les chiffres', 1); q = ease(tt / .5); base = S('nuitA')[0]
    house(img, 290, 640, 120, .6, VIOLET, q, lit=1.0)
    d = ImageDraw.Draw(img, 'RGBA'); text(d, (290, 860), 'MAISON A', M(26, 'Bold'), A(VIOLET, q), 'mm', 6)
    sun_moon(img, 520, 380, 40, 22, q)
    u = eio(tt / (dur - .4)); tank(img, (690, 330, 930, 980), 1 - .75 * u, VIOLET, q, tt, 'BATTERIE')
    hour = (18 + 12 * u) % 24; timeline(img, 1110, 120, 960, hour, q, [(18, 24, VIOLET, 'NUIT'), (0, 6, VIOLET, '')])
    qq = ease((tt - (wt(10, 'batterie') - base - .2)) / .5)
    if qq > 0:
        text(ImageDraw.Draw(img, 'RGBA'), (W / 2, 1300), 'PRIORITÉ', M(28, 'Bold'), A(MUTE, qq), 'mm', 10)
        glowtext(img, (W / 2, 1390), 'LA BATTERIE', F(96, 'Bold'), VIOLET, a=qq, rad=16, ga=.6, tr=3)
    q2 = ease((tt - (wt(10, 'toute la nuit') - base - .2)) / .5)
    if q2 > 0: text(ImageDraw.Draw(img, 'RGBA'), (W / 2, 1500), 'tenir toute la nuit', F(46, 'Light'), A(WHITE, q2))
def s_jourB(img, tt, dur):
    chrome(img, 2, 'Ce que disent les chiffres', 1); q = ease(tt / .5); base = S('jourB')[0]
    sx, sy = 900, 330; glow_dot(img, (sx, sy), 80, AMBER, q); d = ImageDraw.Draw(img, 'RGBA'); d.ellipse((sx - 44, sy - 44, sx + 44, sy + 44), fill=A(AMBER, q))
    # rayons → toit : particules
    for k in range(26):
        u = ((tt * .55 + k / 26) % 1); x = lerp(sx - 40, 380 + (k % 5) * 40, u); y = lerp(sy + 30, 560 + (k % 3) * 20, u)
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=A(AMBER, q * (1 - u) * .9))
    house(img, 330, 700, 135, -.5, AMBER, q, lit=.1, sun=.6 + .4 * math.sin(tt * 2))
    d = ImageDraw.Draw(img, 'RGBA'); text(d, (330, 940), 'MAISON B', M(26, 'Bold'), A(AMBER, q), 'mm', 6)
    gauge(img, 790, 760, 190, .55 + .3 * ease(tt / 2.5) + .03 * math.sin(tt * 3), AMBER, q, '', 'PUISSANCE')
    qq = ease((tt - (wt(11, 'puissance') - base - .2)) / .5)
    if qq > 0:
        text(ImageDraw.Draw(img, 'RGBA'), (W / 2, 1130), 'PRIORITÉ', M(28, 'Bold'), A(MUTE, qq), 'mm', 10)
        glowtext(img, (W / 2, 1230), 'LA PUISSANCE', F(92, 'Bold'), AMBER, a=qq, rad=16, ga=.6, tr=3)
    q2 = ease((tt - (wt(11, 'panneaux') - base - .2)) / .5)
    if q2 > 0: glowtext(img, (W / 2, 1345), '+ LES PANNEAUX', F(72, 'Light'), WHITE, a=q2, rad=10, ga=.4, tr=2)
    q3 = ease((tt - (wt(11, 'tout tourne') - base - .2)) / .5)
    if q3 > 0: text(ImageDraw.Draw(img, 'RGBA'), (W / 2, 1460), 'tout tourne en même temps, en plein soleil', F(40, 'Light'), A(WHITE, q3))
def s_ecart(img, tt, dur):
    chrome(img, 2, 'Ce que disent les chiffres', 1); q = ease(tt / .5); base = S('ecart')[0]
    d = ImageDraw.Draw(img, 'RGBA'); text(d, (W / 2, 290), 'LE MÊME KIT…', F(70, 'Bold'), A(WHITE, q), 'mm', 4)
    x0, x1 = 150, 930; kx = x0 + (x1 - x0) * .62
    rows = [('A', VIOLET, .38, 'TROP GRAND', CORAL, 'grand', 520), ('B', AMBER, .86, 'TROP JUSTE', RED, 'juste', 960)]
    for who, col, need, lab, lc, w_, y in rows:
        glass(img, (90, y - 130, 990, y + 250), r=44, a=q, ta=.05)
        house(img, 210, y + 60, 62, .6 if who == 'A' else -.6, col, q, lit=1 if who == 'A' else .1, sun=0 if who == 'A' else .8)
        d = ImageDraw.Draw(img, 'RGBA'); text(d, (330, y - 70), f'BESOIN · MAISON {who}', M(24, 'Bold'), A(col, q), 'lm', 4)
        u = ease((tt - .4 - (0 if who == 'A' else .4)) / 1.0); bx1 = 330 + (x1 - 330) * need * u
        d.rounded_rectangle((330, y - 20, x1, y + 20), 20, fill=(255, 255, 255, int(28 * q)))
        d.rounded_rectangle((330, y - 20, max(350, bx1), y + 20), 20, fill=A(col, .9 * q))
        qq = ease((tt - (wt(12, w_) - base - .25)) / .45)
        if qq > 0:
            glowtext(img, (650, y + 130), lab, F(62, 'Bold'), lc, a=qq, rad=12, ga=.6, tr=3)
    # ligne du kit commune
    kx = 330 + (x1 - 330) * .62; qk = ease((tt - .2) / .6)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).line([(kx, 380), (kx, 1240)], fill=A(MINT, qk), width=5)
    g = lay.filter(ImageFilter.GaussianBlur(10)); img.paste(g, (0, 0), g); img.paste(lay, (0, 0), lay)
    glass(img, (kx - 170, 1270, kx + 170, 1360), r=45, a=qk, tint=MINT, ta=.12, edge=MINT, ea=.8)
    text(ImageDraw.Draw(img, 'RGBA'), (kx, 1316), 'KIT 11 kVA · 20 kWh', M(24, 'Bold'), A(WHITE, qk), 'mm', 1)
    tag(img, (W / 2, 1450), 'SIMULATION', MUTE, q * .9)
def s_c3(img, tt, dur):
    q = chapter_card(img, tt, 3, 'TROIS KITS', 'TROIS PRIX')
    if q <= 0: return
    chrome(img, 3, 'Trois kits, trois prix', q); base = S('c3')[0]
    for i in range(3):
        qa = ease((tt - 1.9 - i * .15) / .6) * q; kit(img, 200 + i * 340, 360 + 50 * (1 - qa), 260, KITC[i], qa, tt + i)
    d = ImageDraw.Draw(img, 'RGBA')
    for i in range(2): text(d, (370 + i * 340, 640), '=', F(90, 'Thin'), A(WHITE, q))
    qm = ease((tt - (wt(13, 'mêmes chiffres') - base - .3)) / .5)
    if qm > 0: text(d, (W / 2, 990), 'EXACTEMENT LES MÊMES CHIFFRES', F(40, 'SemiBold'), A(MINT, qm), 'mm', 4)
    qp = tt - (wt(13, 'Pourtant') - base - .2)
    for i in range(3): price_tag(img, 200 + i * 340, 1110, 290, i, cl(qp / .45 - i * .4))
    price_note(img, 1390, ease((qp - 1.4) / .5))
    q2 = ease((qp - 1.6) / .5)
    if q2 > 0: glowtext(img, (W / 2, 1500), 'POURQUOI ?', F(80, 'Bold'), CORAL, a=q2, rad=16, ga=.6, tr=4)
def s_cache(img, tt, dur):
    chrome(img, 3, 'Trois kits, trois prix', 1); q = ease(tt / .5); base = S('cache')[0]
    d = ImageDraw.Draw(img, 'RGBA'); text(d, (W / 2, 280), 'CE QUE LA FICHE', F(60, 'Light'), A(WHITE, q), 'mm', 4)
    glowtext(img, (W / 2, 355), 'NE MONTRE PAS', F(70, 'Bold'), CORAL, a=q, rad=14, ga=.5, tr=4)
    kit(img, 215, 520, 270, KITC[1], q, tt, plate=True)
    items = [('COMPOSANTS', 'qualité'), ('PROTECTIONS', 'protections'), ('CÂBLAGE', 'câblage'), ('INSTALLATION', 'installation'), ('SUIVI', 'suivi')]
    for k, (s, w_) in enumerate(items):
        qq = pop(tt, wt(14, w_) - base - .35, .55)
        if qq <= 0: continue
        y = 560 + k * 205; a = ease(qq); x = 420 + 60 * (1 - a)
        # fil lumineux depuis l'armoire
        ky = 560 + k * 110; d = ImageDraw.Draw(img, 'RGBA')
        d.line([(320, ky), (380, ky), (x, y)], fill=A(CORAL, .7 * a), width=3); glow_dot(img, (320, ky), 7, CORAL, a)
        glass(img, (x, y - 72, 1000, y + 72), r=36, a=a, ta=.06, edge=CORAL, ea=.45, sweep=cl(qq * 1.4 - .4))
        d = ImageDraw.Draw(img, 'RGBA'); text(d, (x + 40, y), f'0{k + 1}', M(30, 'Bold'), A(CORAL, a), 'lm')
        text(d, (x + 120, y), s, F(46, 'SemiBold'), A(WHITE, a), 'lm', 2)
        pulse = .55 + .45 * math.sin(tt * 4 + k)
        text(d, (960, y), '?', F(56, 'Light'), A(CORAL, a * pulse), 'rm')
def s_prix(img, tt, dur):
    chrome(img, 3, 'Trois kits, trois prix', 1); q = ease(tt / .5); base = S('prix')[0]
    for k, (l1, l2, w_, y) in enumerate([('LE MOINS CHER', 'une économie', 'moins', 450), ('LE PLUS CHER', 'le bon choix pour vous', 'plus cher', 1000)]):
        qq = pop(tt, wt(15, w_) - base - .3, .6)
        if qq <= 0: continue
        a = ease(qq); glass(img, (80, y, 1000, y + 440), r=56, a=a, ta=.06, sweep=cl(qq * 1.2 - .2))
        d = ImageDraw.Draw(img, 'RGBA'); text(d, (W / 2, y + 90), l1, F(62, 'Bold'), A(WHITE, a), 'mm', 4)
        text(d, (W / 2, y + 170), "n'est pas toujours", F(44, 'Light'), A(MUTE, a))
        glowtext(img, (W / 2, y + 290), l2.upper() if k == 0 else 'LE BON CHOIX', F(76, 'Bold'), CORAL if k == 0 else AMBER, a=a, rad=14, ga=.55, tr=2)
        if k == 1: text(ImageDraw.Draw(img, 'RGBA'), (W / 2, y + 380), 'pour vous', F(44, 'Light'), A(WHITE, a))
        i = 0 if k == 0 else 2; price_tag(img, 150 if k == 0 else 930, y - 30, 160, i, qq)
def s_c4(img, tt, dur):
    q = chapter_card(img, tt, 4, "L'ÉTUDE DE VOTRE", 'BESOIN RÉEL')
    if q <= 0: return
    chrome(img, 4, 'La bonne méthode', q)
    house(img, W / 2, 900, 200, .55 + .1 * math.sin(tt * .5), MINT, q, lit=.5, sun=.4)
    # loupe de verre qui balaie la maison
    u = (tt - 2.0) * .55; lx = W / 2 + 260 * math.sin(u * 2.1); ly = 820 + 140 * math.sin(u * 1.3 + 1); r = 170
    glass(img, (lx - r, ly - r, lx + r, ly + r), r=r, a=q, tint=MINT, ta=.10, edge=MINT, ea=.9, shade=.5)
    d = ImageDraw.Draw(img, 'RGBA')
    for k in range(6):
        an = tt * 1.5 + k; rr = r * .55; d.arc((lx - rr, ly - rr, lx + rr, ly + rr), math.degrees(an), math.degrees(an) + 40, fill=A(MINT, .7 * q), width=3)
    text(d, (lx, ly), 'BESOIN', M(28, 'Bold'), A(WHITE, q), 'mm', 4)
    d.line([(lx + r * .7, ly + r * .7), (lx + r * 1.25, ly + r * 1.25)], fill=A(MINT, q), width=18)
    glowtext(img, (W / 2, 1420), 'BESOIN RÉEL', F(96, 'Bold'), MINT, a=q, rad=18, ga=.6, tr=4)
def s_visite(img, tt, dur):
    chrome(img, 4, 'La bonne méthode', 1); q = ease(tt / .5); base = S('visite')[0]
    d = ImageDraw.Draw(img, 'RGBA'); text(d, (W / 2, 280), 'NOS INGÉNIEURS', M(28, 'Bold'), A(MINT, q), 'mm', 10)
    steps = [('VISITE DE CHANTIER', 'sur place, chez vous', 'visitent'), ('APPAREILS & HORAIRES', 'ce qui tourne, et quand', 'listent'), ('PLAN ÉLECTRIQUE', 'dessiné pour votre maison', 'dessinent')]
    lx = 150
    for k, (s, sub, w_) in enumerate(steps):
        y = 470 + k * 360; qq = pop(tt, wt(17, w_) - base - .35, .6)
        d = ImageDraw.Draw(img, 'RGBA')
        if k:
            u = cl(qq * 1.5); d.line([(lx, y - 360 + 70), (lx, y - 360 + 70 + 220 * u)], fill=A(MINT, .8 * q), width=4)
        if qq <= 0:
            d.ellipse((lx - 16, y - 16, lx + 16, y + 16), outline=A(DIM, q), width=3); continue
        a = ease(qq); glow_dot(img, (lx, y), 18, MINT, a); d = ImageDraw.Draw(img, 'RGBA')
        glass(img, (220, y - 130, 1000, y + 130), r=44, a=a, ta=.06, edge=MINT, ea=.5, sweep=cl(qq * 1.3 - .3))
        d = ImageDraw.Draw(img, 'RGBA'); text(d, (270, y - 60), f'0{k + 1}', M(28, 'Bold'), A(MINT, a), 'lm', 2)
        text(d, (270, y - 5), s, F(44, 'Bold'), A(WHITE, a), 'lm', 1); text(d, (270, y + 55), sub, F(36, 'Light'), A(MUTE, a), 'lm')
        # vignette animée à droite
        cx, cy = 925, y; lt = tt - (wt(17, w_) - base)
        if k == 0:
            for j in range(3):
                rr = 20 + ((lt * 40 + j * 30) % 90); d.ellipse((cx - rr, cy - rr * .45, cx + rr, cy + rr * .45), outline=A(MINT, a * (1 - rr / 110)), width=3)
            d.polygon([(cx, cy), (cx - 24, cy - 46), (cx + 24, cy - 46)], fill=A(MINT, a)); d.ellipse((cx - 28, cy - 84, cx + 28, cy - 28), fill=A(MINT, a)); d.ellipse((cx - 11, cy - 67, cx + 11, cy - 45), fill=(10, 6, 20, int(255 * a)))
        elif k == 1:
            for j in range(4):
                u = cl((lt - j * .35) / .3); yy = cy - 66 + j * 44
                d.rounded_rectangle((cx - 40, yy - 6, cx - 40 + 85 * u, yy + 6), 6, fill=A(WHITE, .7 * a));
                if u >= 1: check(d, cx - 58, yy, 16, MINT, a)
        else:
            u = cl(lt / 2.0); segs = [((-70, -70), (70, -70)), ((70, -70), (70, 70)), ((70, 70), (-70, 70)), ((-70, 70), (-70, -70)), ((0, -70), (0, 20)), ((-70, 20), (30, 20))]
            n = u * len(segs)
            for j, (p, q_) in enumerate(segs):
                v = cl(n - j)
                if v > 0: d.line([(cx + p[0], cy + p[1]), (cx + lerp(p[0], q_[0], v), cy + lerp(p[1], q_[1], v))], fill=A(WHITE, .85 * a), width=4)
            if u > .7:
                for p in [(-35, -35), (35, -35), (35, 45)]: glow_dot(img, (cx + p[0], cy + p[1]), 7, CORAL, a)
def s_devis(img, tt, dur):
    chrome(img, 4, 'La bonne méthode', 1); q = ease(tt / .5); base = S('devis')[0]
    # document
    qd = ease(tt / .7); y0 = 260 + 40 * (1 - qd)
    glass(img, (170, y0, 910, y0 + 700), r=40, a=qd, ta=.10, sweep=cl((tt - .4) / 1.2))
    d = ImageDraw.Draw(img, 'RGBA'); text(d, (230, y0 + 80), 'DEVIS UNIQUE', F(56, 'Bold'), A(WHITE, qd), 'lm', 3)
    text(d, (850, y0 + 80), 'SoifaSolaïR', F(30, 'SemiBold'), A(MUTE, qd), 'rm')
    rows = ['Étude & plan électrique', 'Fourniture du matériel', 'Installation', 'Entretien & suivi']
    for k, s in enumerate(rows):
        u = cl((tt - .6 - k * .35) / .4); yy = y0 + 190 + k * 92
        d.line([(230, yy + 36), (850, yy + 36)], fill=(255, 255, 255, int(40 * qd)), width=1)
        text(d, (230, yy), s[:int(len(s) * u)], F(36, 'Light'), A(WHITE, qd), 'lm')
        if u >= 1: check(d, 830, yy, 24, MINT, qd)
    qs = pop(tt, wt(18, 'sans surprise') - base - .25, .35)
    if qs > 0:
        s_ = 1 + .5 * (1 - ease(qs)); lay = Image.new('RGBA', (560, 160), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle((6, 6, 554, 154), 22, outline=A(MINT, 1), width=7); text(ld, (280, 80), 'SANS SURPRISE', F(62, 'Bold'), A(MINT, 1), 'mm', 3)
        lay = lay.resize((int(560 * s_), int(160 * s_))).rotate(-7, expand=True, resample=Image.BICUBIC)
        lay.putalpha(lay.split()[3].point(lambda v: int(v * ease(qs))))
        img.paste(lay, (int(560 - lay.width / 2), int(y0 + 612 - lay.height / 2)), lay)
    # hub interlocuteur unique
    qh = ease((tt - (wt(18, 'seul interlocuteur') - base - .3)) / .6)
    if qh > 0:
        d = ImageDraw.Draw(img, 'RGBA'); cx, cy = W / 2, 1330
        text(d, (W / 2, 1000), 'UN SEUL INTERLOCUTEUR', M(30, 'Bold'), A(MINT, qh), 'mm', 6)
        nodes = [('FOURNITURE', 'fourniture', -330, -130), ('INSTALLATION', "l'installation", 330, -130), ('ENTRETIEN', 'entretien', -330, 150), ('SUIVI', 'suivi', 330, 150)]
        for s, w_, dx, dy in nodes:
            qn = pop(tt, wt(18, w_) - base - .25, .45)
            if qn <= 0: continue
            d = ImageDraw.Draw(img, 'RGBA'); d.line([(cx, cy), (cx + dx * ease(qn), cy + dy * ease(qn))], fill=A(MINT, .7 * qn), width=3)
            chip(img, cx + dx, cy + dy, s, MINT, qn, w=330, f=F(30, 'SemiBold'), dot=False)
        logo_plaque(img, cx, cy, 190, qh)
def s_benefice(img, tt, dur):
    q = ease(tt / .5); base = S('benefice')[0]; d = ImageDraw.Draw(img, 'RGBA')
    logo_plaque(img, W - 150, 118, 170, q)
    text(d, (W / 2, 330), 'RÉSULTAT', M(32, 'Bold'), A(MINT, q), 'mm', 12)
    x0, x1 = 140, 940; need = .64
    d.rounded_rectangle((x0, 560, x1, 620), 30, fill=(255, 255, 255, int(26 * q)))
    d.rounded_rectangle((x0, 560, x0 + (x1 - x0) * need * ease(tt / .8), 620), 30, fill=A(VIOLET, .95 * q))
    text(d, (x0, 520), 'VOTRE BESOIN RÉEL', M(26, 'Bold'), A(VIOLET, q), 'lm', 4)
    u = cl((tt - .6) / 2.6); k = need + .3 * math.cos(u * 9) * (1 - eio(u)) ** 1.4 if u < 1 else need
    d.rounded_rectangle((x0, 760, x1, 820), 30, fill=(255, 255, 255, int(26 * q)))
    d.rounded_rectangle((x0, 760, x0 + (x1 - x0) * k * ease(tt / .8), 820), 30, fill=A(MINT, .95 * q))
    text(d, (x0, 720), 'VOTRE KIT', M(26, 'Bold'), A(MINT, q), 'lm', 4)
    if u >= 1:
        xe = x0 + (x1 - x0) * need; ql = ease((tt - 3.2) / .4)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).line([(xe, 500), (xe, 880)], fill=A(WHITE, ql), width=4)
        g = lay.filter(ImageFilter.GaussianBlur(8)); img.paste(g, (0, 0), g); img.paste(lay, (0, 0), lay); glow_dot(img, (xe, 690), 16, WHITE, ql)
    qa = ease((tt - (wt(19, 'Ni plus') - base - .25)) / .5); qb = ease((tt - (wt(19, 'ni moins') - base - .25)) / .5)
    q0 = ease((tt - (wt(19, 'vous payez') - base - .3)) / .5)
    if q0 > 0: wipe_text(img, (W / 2, 1040), 'VOUS PAYEZ CE DONT', F(66, 'Light'), WHITE, q0)
    if q0 > 0: wipe_text(img, (W / 2, 1120), 'VOUS AVEZ BESOIN', F(66, 'Bold'), WHITE, ease((tt - (wt(19, 'besoin') - base - .3)) / .5))
    if qa > 0: glowtext(img, (W / 2, 1320), 'NI PLUS', F(120, 'Bold'), MINT, a=qa, rad=18, ga=.6, tr=4)
    if qb > 0: glowtext(img, (W / 2, 1460), 'NI MOINS', F(120, 'Bold'), MINT, a=qb, rad=18, ga=.6, tr=4)
def s_marque(img, tt, dur):
    q = ease(tt / .5); base = S('marque')[0]
    logo_plaque(img, W / 2, 360, 420, q, sweep=cl(tt / 1.3))
    tiles = [('NOS PARTENAIRES', 'SOLIS · DEYE', 'partenaires', AMBER), ('NOTRE PROPRE STOCK', 'matériel électrique et solaire', 'stock', MINT),
             ('RÉPONSE EN MOINS DE 24 H', 'devis · renseignement · étude', 'réponse', CORAL)]
    for k, (l1, l2, w_, col) in enumerate(tiles):
        qq = pop(tt, wt(20, w_) - base - .35, .55)
        if qq <= 0: continue
        a = ease(qq); y = 730 + k * 250 + 30 * (1 - a)
        glass(img, (90, y - 100, 990, y + 100), r=44, a=a, ta=.07, edge=col, ea=.55, sweep=cl(qq * 1.3 - .3))
        d = ImageDraw.Draw(img, 'RGBA'); text(d, (W / 2, y - 34), l1, M(28, 'Bold'), A(col, a), 'mm', 5)
        text(d, (W / 2, y + 30), l2, F(52 if k == 0 else 44, 'SemiBold' if k == 0 else 'Light'), A(WHITE, a), 'mm', 4 if k == 0 else 0)
    q4 = ease((tt - (dur - 1.6)) / .5)
    if q4 > 0: text(ImageDraw.Draw(img, 'RGBA'), (W / 2, 1520), 'SERVICE 24H/24 · 7J/7', M(30, 'Bold'), A(WHITE, q4), 'mm', 6)
# ---------- contact ----------
def ic_handset(d, cx, cy, s, col):
    d.arc((cx - s, cy - s, cx + s, cy + s), 200, 340, fill=col, width=int(s * .38))
    for ang in (200, 340):
        a = math.radians(ang); px, py = cx + math.cos(a) * s, cy + math.sin(a) * s; d.ellipse((px - s * .32, py - s * .32, px + s * .32, py + s * .32), fill=col)
def ic_wa(d, cx, cy, r, a):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WA + (int(255 * a),)); w_ = (255, 255, 255, int(255 * a))
    d.ellipse((cx - r * .62, cy - r * .62, cx + r * .62, cy + r * .62), outline=w_, width=max(3, int(r * .12)))
    d.polygon([(cx - r * .55, cy + r * .35), (cx - r * .7, cy + r * .72), (cx - r * .25, cy + r * .58)], fill=w_); ic_handset(d, cx, cy + r * .05, r * .3, w_)
def ic_phone(d, cx, cy, r, a):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(110, 90, 230, int(255 * a))); ic_handset(d, cx, cy + r * .1, r * .45, (255, 255, 255, int(255 * a)))
def ic_mail(d, cx, cy, r, a):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(240, 90, 110, int(255 * a))); w, h = r * .62, r * .42; c = (255, 255, 255, int(255 * a))
    d.rectangle((cx - w, cy - h, cx + w, cy + h), outline=c, width=max(3, int(r * .1))); d.line([(cx - w, cy - h), (cx, cy + h * .25), (cx + w, cy - h)], fill=c, width=max(3, int(r * .1)))
def ic_web(d, cx, cy, r, a):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(240, 160, 60, int(255 * a))); rr = r * .6; c = (255, 255, 255, int(255 * a))
    d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=c, width=4); d.ellipse((cx - rr * .45, cy - rr, cx + rr * .45, cy + rr), outline=c, width=3); d.line([(cx - rr, cy), (cx + rr, cy)], fill=c, width=3)
def card(img, box, icon, label, value, st, tt, col, vf):
    qi = cl((tt - st) / .55)
    if qi <= 0: return
    x0, y0, x1, y1 = box; a = ease(qi); off = int(90 * (1 - a))
    glass(img, (x0 + off, y0, x1 + off, y1), r=30, a=a, ta=.07, edge=col, ea=.6, sweep=cl((tt - st - .3) / .9))
    d = ImageDraw.Draw(img, 'RGBA'); h = y1 - y0; cy = (y0 + y1) / 2; ix = x0 + off + h * .5
    icon(d, ix, cy, h * .3, a)
    text(d, (x0 + off + h * .95, cy - h * .2), label, M(20, 'Bold'), A(col, a), 'lm', 3)
    n = int(len(value) * cl((tt - st - .2) / .8)); shown = value[:n]
    text(d, (x0 + off + h * .95, cy + h * .14), shown, vf, A(WHITE, a), 'lm')
    if n < len(value) and int(tt * 6) % 2 == 0: text(d, (x0 + off + h * .95 + d.textlength(shown, font=vf) + 6, cy + h * .14), '|', vf, A(MINT, a), 'lm')
def phone(img, tt, a):
    x0, y0, x1, y1 = 300, 360 + int(50 * (1 - a)), 780, 1000 + int(50 * (1 - a))
    glass(img, (x0 - 14, y0 - 14, x1 + 14, y1 + 14), r=64, a=a, ta=.10, ea=.7, shade=.5)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle((x0, y0, x1, y1), 52, fill=(236, 229, 221, int(255 * a)))
    ld.rounded_rectangle((x0, y0, x1, y0 + 120), 52, fill=(7, 94, 84, int(255 * a))); ld.rectangle((x0, y0 + 70, x1, y0 + 120), fill=(7, 94, 84, int(255 * a)))
    img.paste(lay, (0, 0), lay)
    lg = C.logo(96); pl = Image.new('RGBA', (lg.width + 16, lg.height + 16), (255, 255, 255, int(255 * a)))
    img.paste(pl, (x0 + 24, y0 + 60 - pl.height // 2), C.rmask(pl.width, pl.height, 12).point(lambda v: int(v * a)))
    if a > .99: img.paste(lg, (x0 + 32, y0 + 68 - pl.height // 2), lg)
    d = ImageDraw.Draw(img, 'RGBA'); tx = x0 + 44 + pl.width
    text(d, (tx, y0 + 46), 'SoifaSolaïR', F(30, 'Bold'), (255, 255, 255, int(255 * a)), 'lm'); text(d, (tx, y0 + 84), 'en ligne', F(22, 'Medium'), (200, 240, 230, int(255 * a)), 'lm')
    def bubble(y, w, txt, me, al, tick=False):
        f = F(26, 'Medium'); lines = txt.split('\n'); hh = 38 * len(lines) + 30
        if me: d.rounded_rectangle((x1 - 26 - w, y, x1 - 26, y + hh), 18, fill=(217, 253, 211, al)); bx = x1 - 26 - w + 18
        else: d.rounded_rectangle((x0 + 26, y, x0 + 26 + w, y + hh), 18, fill=(255, 255, 255, al)); bx = x0 + 44
        for k, l in enumerate(lines): d.text((bx, y + 34 + k * 38), l, font=f, fill=(30, 30, 30, al), anchor='lm')
        if tick:
            for o in (0, 9): tx_ = x1 - 66 + o; ty = y + hh - 18; d.line([(tx_, ty), (tx_ + 5, ty + 6), (tx_ + 14, ty - 6)], fill=(52, 183, 241, al), width=3)
    a1 = int(255 * a * ease((tt - .8) / .3))
    if a1 > 0: bubble(y0 + 160, 370, 'Bonjour, je voudrais\nune étude pour\nmon kit solaire', True, a1, True)
    if 1.5 < tt < 2.7:
        for k in range(3):
            yy = y0 + 380 + 6 * math.sin(tt * 10 + k); d.ellipse((x0 + 56 + k * 26 - 7, yy - 7, x0 + 56 + k * 26 + 7, yy + 7), fill=(150, 150, 150, int(255 * a)))
    a2 = int(255 * a * ease((tt - 2.7) / .3))
    if a2 > 0: bubble(y0 + 345, 390, "Bonjour ! Réponse en\nmoins de 24 h. Nos\ningénieurs étudient\nvotre besoin.", False, a2)
    text(d, ((x0 + x1) / 2, y1 + 40), 'illustration', M(20, 'Medium'), A(MUTE, .8 * a), 'mm', 3)
def s_contact(img, tt, dur):
    q = ease(tt / .5); base = S('contact')[0]; d = ImageDraw.Draw(img, 'RGBA')
    glowtext(img, (W / 2, 190), 'DEMANDEZ VOTRE ÉTUDE', F(66, 'Bold'), WHITE, a=q, rad=10, ga=.35, tr=2)
    text(d, (W / 2, 270), 'OU VOTRE DEVIS', F(56, 'Light'), A(CORAL, q), 'mm', 6)
    phone(img, tt, q)
    rows = [((60, 1080, 1020, 1200), ic_wa, 'WHATSAPP · RÉPONSE EN MOINS DE 24 H', '+33 7 45 01 69 13', WA, F(52, 'Bold')),
            ((60, 1218, 532, 1328), ic_phone, 'COMORES', '+269 487 10 26', VIOLET, F(38, 'Bold')),
            ((548, 1218, 1020, 1328), ic_phone, 'COMORES', '+269 337 07 33', VIOLET, F(38, 'Bold')),
            ((60, 1346, 1020, 1446), ic_mail, 'E-MAIL', 'serviceclientsoifasolair@gmail.com', ROSE, F(34, 'SemiBold')),
            ((60, 1464, 1020, 1564), ic_web, 'SITE OFFICIEL', 'www.soifasolair.com', AMBER, F(38, 'SemiBold'))]
    for i, (box, ic, lab, val, col, f) in enumerate(rows): card(img, box, ic, lab, val, 3.4 + i * .5, tt, col, f)
    t22 = VOT[22][0] - base; d = ImageDraw.Draw(img, 'RGBA')
    if tt > t22 - .3:
        e = VOT[0][0] - base - .25; first = tt < e
        s = 'NOTRE PRÉSENCE REMPLACE VOTRE ABSENCE · 100 % CONFIANCE' if first else 'NOUS CONSTRUISONS · NOUS ÉQUIPONS · NOUS ALIMENTONS'
        qq = ease((tt - (t22 - .3 if first else e)) / .4); f = F(27, 'Bold')
        glass(img, (40, 1600, W - 40, 1668), r=34, a=qq, tint=CORAL, ta=.55, edge=CORAL, ea=.9, shade=.3, sweep=cl((tt - (t22 if first else e)) / 1.0))
        text(ImageDraw.Draw(img, 'RGBA'), (W / 2, 1634), s, f, A(WHITE, qq), 'mm', 1)
def heart(d, cx, cy, s, col):
    d.ellipse((cx - s, cy - s * .7, cx, cy + s * .3), fill=col); d.ellipse((cx, cy - s * .7, cx + s, cy + s * .3), fill=col); d.polygon([(cx - s * .97, cy - s * .1), (cx + s * .97, cy - s * .1), (cx, cy + s * 1.05)], fill=col)
def cursor(d, x, y, press=False):
    s = .85 if press else 1.0; pts = [(0, 0), (0, 60), (16, 46), (28, 72), (40, 66), (28, 41), (48, 41)]
    d.polygon([(x + px * s, y + py * s) for px, py in pts], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255))
ABO = {}
def s_abo(img, tt, dur):
    base = S('abo')[0]; v = VOT[23][0] - base
    clk = wt(23, 'Abonnez') - base; lk = wt(23, 'aimez') - base; sh = wt(23, 'partagez') - base; ABO.update(clk=clk, lk=lk, sh=sh)
    logo_plaque(img, W / 2, 300, 340, ease(tt / .5))
    d = ImageDraw.Draw(img, 'RGBA'); q = ease((tt - .2) / .5)
    text(d, (W / 2, 560), "VOUS N'ÊTES PAS ENCORE ABONNÉ ?", F(52, 'Bold'), A(WHITE, q), 'mm', 2)
    # S'ABONNER
    y1 = 740; done = tt > clk; qb = ease((tt - .3) / .5)
    if qb > 0:
        sc = .94 if clk < tt < clk + .12 else 1.0; col = (90, 84, 110) if done else (232, 32, 52)
        glass(img, (W / 2 - 310 * sc, y1 - 74 * sc, W / 2 + 310 * sc, y1 + 74 * sc), r=int(74 * sc), a=qb, tint=col, ta=.85, edge=WHITE, ea=.5, sweep=cl((tt - .4) / 1.0))
        d = ImageDraw.Draw(img, 'RGBA'); text(d, (W / 2 + (20 if done else 0), y1), 'ABONNÉ' if done else "S'ABONNER", F(62, 'Bold'), A(WHITE, qb), 'mm', 3)
        if done:
            check(d, W / 2 + 205, y1, 34, WHITE, 1)
            sw = math.sin((tt - clk) * 14) * math.exp(-(tt - clk) * 2.5) * 25; bx, by = W / 2 - 200, y1
            lay = Image.new('RGBA', (120, 120), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            ld.pieslice((24, 22, 96, 94), 180, 360, fill=(255, 255, 255, 255)); ld.rectangle((24, 58, 96, 84), fill=(255, 255, 255, 255)); ld.polygon([(16, 86), (104, 86), (96, 76), (24, 76)], fill=(255, 255, 255, 255)); ld.ellipse((50, 86, 70, 104), fill=(255, 255, 255, 255))
            lay = lay.rotate(sw, resample=Image.BICUBIC, center=(60, 26)); img.paste(lay, (int(bx - 60), int(by - 60)), lay); d = ImageDraw.Draw(img, 'RGBA')
            if tt - clk < .5:
                r = 40 + 300 * (tt - clk); d.ellipse((W / 2 - r, y1 - r * .4, W / 2 + r, y1 + r * .4), outline=(255, 255, 255, int(200 * (1 - (tt - clk) / .5))), width=4)
    if clk - .9 < tt < clk + .5:
        u = eio((tt - (clk - .9)) / .85); cursor(d, lerp(W - 120, W / 2 + 120, u), lerp(1600, y1 + 10, u), clk < tt < clk + .15)
    # J'AIME
    y2 = 1010; ql = ease((tt - (lk - .6)) / .4)
    if ql > 0:
        liked = tt > lk; s = 64 * (1 + .3 * math.sin(cl((tt - lk) / .4) * math.pi)) if liked else 64
        glass(img, (W / 2 - 310, y2 - 74, W / 2 + 310, y2 + 74), r=74, a=ql, tint=(240, 70, 120) if liked else (60, 50, 90), ta=.85 if liked else .4, edge=WHITE, ea=.5)
        d = ImageDraw.Draw(img, 'RGBA'); heart(d, W / 2 - 190, y2 - 5, s * .55, (255, 255, 255, int(255 * ql))); text(d, (W / 2 + 40, y2), "J'AIME", F(62, 'Bold'), A(WHITE, ql), 'mm', 3)
        if lk < tt < lk + 1.0:
            u = tt - lk
            for k in range(16):
                an = k * 2 * math.pi / 16; r = 80 + 280 * ease(u); x, y = W / 2 - 190 + math.cos(an) * r, y2 + math.sin(an) * r * .7; rr = 11 * (1 - u)
                (heart(d, x, y, rr * 1.6, (255, 100, 150, int(255 * (1 - u)))) if k % 2 else d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=A(AMBER, 1 - u)))
    # PARTAGER
    y3 = 1280; qs = ease((tt - (sh - .6)) / .4)
    if qs > 0:
        glass(img, (W / 2 - 310, y3 - 74, W / 2 + 310, y3 + 74), r=74, a=qs, tint=MINT, ta=.75, edge=WHITE, ea=.5)
        d = ImageDraw.Draw(img, 'RGBA'); text(d, (W / 2 + 40, y3), 'PARTAGER', F(62, 'Bold'), A((10, 30, 30), qs), 'mm', 3)
        u = cl((tt - sh) / 1.4); px = W / 2 - 190 + 760 * ease(u); py = y3 - 420 * ease(u) ** 1.5
        if u > 0:
            for k in range(16):
                vv = u * k / 16; tx = W / 2 - 190 + 760 * ease(vv); ty = y3 - 420 * ease(vv) ** 1.5; d.ellipse((tx - 3, ty - 3, tx + 3, ty + 3), fill=(255, 255, 255, 170))
        d.polygon([(px - 40, py + 20), (px + 40, py - 10), (px - 20, py - 30)], fill=(255, 255, 255, int(255 * qs))); d.polygon([(px - 40, py + 20), (px + 40, py - 10), (px - 10, py + 5)], fill=(190, 230, 225, int(255 * qs)))
    q2 = ease((tt - (wt(23, 'Ici') - base - .2)) / .6)
    if q2 > 0:
        text(d, (W / 2, 1470), 'Ici, on vous apprend le solaire…', F(44, 'Light'), A(WHITE, q2))
        glowtext(img, (W / 2, 1545), 'pour ne plus vous faire avoir.', F(46, 'Bold'), AMBER, a=ease((tt - (wt(23, 'pour ne plus') - base - .2)) / .6), rad=10, ga=.5)
FN = {n: globals()['s_' + n] for _, _, n in SC}
# ================== composition ==================
def scene_img(i, t, bg):
    a, b, n = SC[i]; img = bg.copy(); FN[n](img, t - a, b - a); return img
def frame(t):
    bg, C.BLUR = C.bg_frames(t, .88 + .25 * ease((t - (TOTAL - 8)) / 3))
    i = max(j for j, s in enumerate(SC) if t >= s[0]); tt = t - SC[i][0]; img = scene_img(i, t, bg)
    n = SC[i][2]
    if i > 0:
        if n in SWEEP and tt < .6:
            prev = scene_img(i - 1, t, bg); u = eio(tt / .6); ex = max(0, int(-160 + (W + 320) * u))
            out = prev.copy(); m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rectangle((0, 0, ex, H), fill=255); out.paste(img, (0, 0), m)
            # lame de verre réfractante
            x0, x1 = max(0, ex - 150), min(W, ex + 30)
            if x1 - x0 > 4:
                strip = img.crop((max(0, x0 - 40), 0, max(0, x0 - 40) + (x1 - x0), H)).filter(ImageFilter.GaussianBlur(6))
                strip = Image.blend(strip, Image.new('RGB', strip.size, (255, 255, 255)), .14); out.paste(strip, (x0, 0))
                dd = ImageDraw.Draw(out, 'RGBA'); dd.line([(x1, 0), (x1, H)], fill=(255, 255, 255, 210), width=3); dd.line([(x0, 0), (x0, H)], fill=(255, 255, 255, 90), width=2)
            img = out
        elif n not in SWEEP and tt < .4:
            prev = scene_img(i - 1, t, bg); img = Image.blend(prev, img, eio(tt / .4))
    C.captions(img, t)
    return img
if __name__ == '__main__':
    out = sys.argv[1]
    if out.endswith('.png'): frame(float(sys.argv[2])).save(out); sys.exit()
    a0 = float(sys.argv[2]); a1 = min(float(sys.argv[3]), TOTAL)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for k in range(int(round(a0 * FPS)), int(round(a1 * FPS))): ff.stdin.write(frame(k / FPS).tobytes())
    ff.stdin.close(); ff.wait()
