# -*- coding: utf-8 -*-
"""« Karim & Amina » — test 1 minute, style « Ardoise & corail » (cartes blanches, gros chiffres, exemples)."""
import sys, os, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../deux_maisons'); sys.path.insert(0, HERE)
import core as C
from core import W, H, FPS, F, M, cl, ease, eio, expo, back, lerp, mix, A, text, glow_dot, house, rmask, shadow
from texts import VO as VOTXT, screen
INK = (20, 32, 56); WHITE = (255, 255, 255); MUTE = (120, 132, 156); CORAL = (255, 107, 87); TURQ = (22, 190, 172); SUN = (255, 196, 64)
WA = (37, 211, 102); BG1 = np.array((44, 62, 102), np.float32); BG2 = np.array((22, 33, 60), np.float32)
PRIX = [None, None, None]  # [(KMF, €), ...] quand les prix seront validés
VD = [C.dur(f'{HERE}/vo/{k}.wav') for k, _ in VOTXT]
EXTRA = {6: .3, 7: 2.6}
VOT = []; t = 1.0
for i, d in enumerate(VD):
    if i: t += 1.1 + EXTRA.get(i, 0)
    VOT.append((round(t, 3), d)); t += d
TOTAL = round(t + 2.2, 2)
def wt(i, word):
    s = VOTXT[i][1]; p = s.find(word); return VOT[i][0] + VOT[i][1] * max(p, 0) / len(s)
SCN = [('intro', 0), ('karim', 1), ('amina', 2), ('besoins', 3), ('prix', 4), ('methode', 5), ('contact', 6), ('abo', 7)]
SC = []
for k, (n, vi) in enumerate(SCN):
    a = 0 if k == 0 else VOT[vi][0] - .4; b = (VOT[SCN[k + 1][1]][0] - .4) if k + 1 < len(SCN) else TOTAL
    SC.append((a, b, n))
def S(n): return [s for s in SC if s[2] == n][0][0]
C.CH[:] = C.make_captions(VOT, [screen(s) for _, s in VOTXT])
# ---------------- fond : dégradé ardoise + halos de lumière qui dérivent ----------------
YG = np.linspace(0, 1, H // 4, dtype=np.float32)[:, None, None]
GRAD = Image.fromarray((BG1 * (1 - YG) + BG2 * YG).repeat(W // 4, 1).astype(np.uint8)).resize((W, H), Image.BICUBIC)
def background(t):
    img = GRAD.copy(); lay = Image.new('RGBA', (W // 4, H // 4), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for (x, y, r, col, sp, ph) in [(.2, .25, 90, CORAL, .13, 0), (.85, .55, 110, TURQ, .1, 2), (.5, .9, 120, SUN, .08, 4)]:
        cx = (x + .08 * math.sin(t * sp + ph)) * W / 4; cy = (y + .05 * math.cos(t * sp * 1.3 + ph)) * H / 4
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=A(col, .32))
    lay = lay.filter(ImageFilter.GaussianBlur(40)).resize((W, H), Image.BICUBIC); img.paste(lay, (0, 0), lay)
    return img
# ---------------- éléments ----------------
def card(img, box, a=1.0, fill=WHITE, r=40, sh=.35):
    x0, y0, x1, y1 = [int(v) for v in box]; w, h = x1 - x0, y1 - y0
    if a <= .01 or w < 4 or h < 4: return
    sm, pad = shadow(w, h, r); img.paste((5, 10, 25), (x0 - pad, y0 - pad + 14), sm.point(lambda v: int(v * sh * a)))
    img.paste(fill, (x0, y0), rmask(w, h, r).point(lambda v: int(v * a)))
def pill(img, cx, cy, s, col, a, f=None, fg=WHITE, padx=36, h=70):
    if a <= 0: return
    f = f or F(32, 'Bold'); d = ImageDraw.Draw(img, 'RGBA'); w = C.tw(d, s, f, 2) + 2 * padx
    card(img, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), a, col, h // 2, .25); text(ImageDraw.Draw(img, 'RGBA'), (cx, cy), s, f, A(fg, a), 'mm', 2)
def big(img, xy, s, size, col, a, w='Black', dy=40, tr=0):
    if a <= 0: return
    text(ImageDraw.Draw(img, 'RGBA'), (xy[0], xy[1] + dy * (1 - ease(a))), s, F(size, w), A(col, ease(a)), 'mm', tr)
def logo_card(img, cx, cy, wpx, a=1.0):
    lg = C.logo(wpx); pw, ph = int(lg.width * 1.2), int(lg.height * 1.24)
    card(img, (cx - pw / 2, cy - ph / 2, cx + pw / 2, cy + ph / 2), a, WHITE, int(ph * .16))
    if a < 1: lg = lg.copy(); lg.putalpha(lg.split()[3].point(lambda v: int(v * a)))
    img.paste(lg, (int(cx - lg.width / 2), int(cy - lg.height / 2)), lg)
def rays(img, cx, cy, a, t, col=SUN):
    lay = Image.new('RGBA', (W // 2, H // 2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); c = (cx / 2, cy / 2)
    for k in range(16):
        an = k * 2 * math.pi / 16 + t * .12
        d.polygon([c, (c[0] + math.cos(an - .06) * 1200, c[1] + math.sin(an - .06) * 1200), (c[0] + math.cos(an + .06) * 1200, c[1] + math.sin(an + .06) * 1200)], fill=A(col, .13 * a))
    lay = lay.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BICUBIC); img.paste(lay, (0, 0), lay)
def p(tt, st, d=.45): return cl((tt - st) / d)
PA = [.25, .22, .2, .2, .22, .35, .55, .4, .18, .15, .15, .15, .16, .16, .15, .16, .2, .45, .85, 1.0, .95, .8, .55, .35]
PB = [.2, .18, .18, .18, .2, .3, .5, .75, .95, 1.0, 1.0, .98, .9, .95, 1.0, .98, .9, .7, .55, .5, .45, .35, .28, .22]
def bars(img, box, prof, col, hi, u, a):
    """Carte blanche : consommation heure par heure (barres), heures « hi » en couleur."""
    x0, y0, x1, y1 = box; card(img, box, a); d = ImageDraw.Draw(img, 'RGBA')
    text(d, (x0 + 40, y0 + 46), 'CONSOMMATION SUR 24 H', M(22, 'Bold'), A(MUTE, a), 'lm', 3)
    text(d, (x1 - 40, y0 + 46), 'exemple illustratif', M(20, 'Medium'), A(MUTE, a), 'rm')
    bx0, bx1, by1, bh = x0 + 40, x1 - 40, y1 - 70, (y1 - y0) - 160; bw = (bx1 - bx0) / 24
    for h_ in range(24):
        v = prof[h_] * ease(cl(u * 1.6 - h_ / 24)); on = hi(h_)
        d.rounded_rectangle((bx0 + h_ * bw + 4, by1 - bh * v, bx0 + (h_ + 1) * bw - 4, by1), 6, fill=A(col if on else (210, 216, 228), a))
    for hh in (0, 6, 12, 18, 24): text(d, (bx0 + bw * hh, by1 + 34), f'{hh} h', M(20, 'Medium'), A(MUTE, a))
def battery(d, cx, cy, s, lvl, col, a):
    d.rounded_rectangle((cx - s * .45, cy - s * .8, cx + s * .45, cy + s * .8), int(s * .12), outline=A(INK, a), width=max(4, int(s * .07)))
    d.rounded_rectangle((cx - s * .17, cy - s * .93, cx + s * .17, cy - s * .8), 6, fill=A(INK, a))
    hh = (s * 1.6 - s * .24) * lvl; d.rounded_rectangle((cx - s * .45 + s * .12, cy + s * .8 - s * .12 - hh, cx + s * .45 - s * .12, cy + s * .8 - s * .12), 8, fill=A(col, a))
def gauge(d, cx, cy, r, v, col, a):
    bb = (cx - r, cy - r, cx + r, cy + r); d.arc(bb, 150, 390, fill=A((225, 230, 240), a), width=int(r * .2)); d.arc(bb, 150, 150 + 240 * v, fill=A(col, a), width=int(r * .2))
    an = math.radians(150 + 240 * v); d.line([(cx, cy), (cx + math.cos(an) * r * .7, cy + math.sin(an) * r * .7)], fill=A(INK, a), width=8); d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=A(INK, a))
def check(d, cx, cy, s, col, a): d.line([(cx - s * .5, cy), (cx - s * .12, cy + s * .38), (cx + s * .55, cy - s * .42)], fill=A(col, a), width=max(3, int(s * .2)), joint='curve')
# ---------------- scènes ----------------
def s_intro(img, tt, dur):
    rays(img, W / 2, 560, ease(tt / .8), tt)
    logo_card(img, W / 2, 560 + 40 * (1 - ease(tt / .6)), 420, ease(tt / .6))
    d = ImageDraw.Draw(img, 'RGBA'); q = ease((tt - .5) / .5)
    text(d, (W / 2, 830), 'GROUPE SOIFASOLAÏR', M(30, 'Bold'), A(WHITE, q), 'mm', 12)
    text(d, (W / 2, 885), 'Nous construisons · Nous équipons · Nous alimentons', F(32, 'Medium'), A((255, 220, 200), q))
    big(img, (W / 2, 1110), 'DEUX MAISONS', 104, WHITE, p(tt, wt(0, 'Deux') - .25))
    big(img, (W / 2, 1225), 'IDENTIQUES', 104, WHITE, p(tt, wt(0, 'identiques') - .25))
    big(img, (W / 2, 1400), 'LE MÊME KIT ?', 92, CORAL, p(tt, wt(0, 'Le même') - .25))
def s_person(img, tt, dur, who):
    base = S('karim' if who == 'K' else 'amina'); vi = 1 if who == 'K' else 2; col = CORAL if who == 'K' else TURQ
    d = ImageDraw.Draw(img, 'RGBA'); q = ease(tt / .45)
    pill(img, W / 2, 230, 'EXEMPLE', col, q, F(28, 'Bold'), padx=30, h=58)
    big(img, (W / 2, 360), 'Chez Karim' if who == 'K' else 'Chez Amina', 112, WHITE, q)
    text(d, (W / 2, 462), 'la famille rentre le soir' if who == 'K' else 'une épicerie, ouverte toute la journée', F(42, 'Medium'), A((215, 225, 245), q))
    night = who == 'K'
    if night:
        mx, my = 830, 640; d.ellipse((mx - 50, my - 50, mx + 50, my + 50), fill=A((245, 240, 220), q)); d.ellipse((mx - 20, my - 72, mx + 72, my + 20), fill=(40, 56, 94, int(255 * q)))
    else:
        glow_dot(img, (250, 630), 60, SUN, q); d = ImageDraw.Draw(img, 'RGBA'); d.ellipse((210, 590, 290, 670), fill=A(SUN, q))
    house(img, W / 2, 830, 150, (.55 if night else -.55) + .08 * math.sin(tt * .6), WHITE, q, lit=1 if night else .1, sun=0 if night else .9)
    hi = (lambda h_: h_ >= 18 or h_ < 6) if night else (lambda h_: 7 <= h_ < 18)
    bars(img, (70, 1080, 1010, 1440), PA if night else PB, col, hi, ease((tt - .5) / 1.6), ease((tt - .3) / .5))
    ql = p(tt, wt(vi, 'la nuit' if night else 'congélateur') - base - .25, .4)
    if night: pill(img, W / 2, 1560, 'TOUT SE CONSOMME LA NUIT', col, ql, F(38, 'Black'), h=88)
    else:
        pill(img, 330, 1560, 'CONGÉLATEUR', col, ql, F(34, 'Black'), h=84)
        pill(img, 750, 1560, 'CLIMATISATION', col, p(tt, wt(2, 'climatisation') - base - .25, .4), F(34, 'Black'), h=84)
def s_karim(img, tt, dur): s_person(img, tt, dur, 'K')
def s_amina(img, tt, dur): s_person(img, tt, dur, 'A')
def s_besoins(img, tt, dur):
    base = S('besoins'); d = ImageDraw.Draw(img, 'RGBA'); q = ease(tt / .45)
    big(img, (W / 2, 260), 'DEUX BESOINS', 96, WHITE, q); big(img, (W / 2, 365), 'DIFFÉRENTS', 96, SUN, p(tt, .2))
    for k, (name, col, lab1, lab2, w_) in enumerate([('KARIM', CORAL, 'UNE BATTERIE', 'qui tient la nuit', 'batterie'), ('AMINA', TURQ, 'DE LA PUISSANCE', '+ des panneaux', 'puissance')]):
        qq = p(tt, wt(3, w_) - base - .5, .5); y0 = 500 + k * 560
        if qq <= 0: continue
        a = ease(qq); card(img, (70, y0 + 40 * (1 - a), 1010, y0 + 500 + 40 * (1 - a)), a); d = ImageDraw.Draw(img, 'RGBA'); yo = 40 * (1 - a)
        pill(img, 220, y0 + 80 + yo, name, col, a, F(30, 'Black'), padx=28, h=60)
        if k == 0: battery(d, 260, y0 + 300 + yo, 150, .25 + .75 * eio((tt - (wt(3, w_) - base)) / 1.5), col, a)
        else: gauge(d, 260, y0 + 300 + yo, 130, .2 + .7 * eio((tt - (wt(3, w_) - base)) / 1.5), col, a)
        d = ImageDraw.Draw(img, 'RGBA')
        text(d, (430, y0 + 260 + yo), lab1, F(60, 'Black'), A(INK, a), 'lm'); text(d, (430, y0 + 340 + yo), lab2, F(44, 'Medium'), A(MUTE, a), 'lm')
def s_prix(img, tt, dur):
    base = S('prix'); q = ease(tt / .45)
    big(img, (W / 2, 250), 'MÊMES CHIFFRES', 92, WHITE, q)
    big(img, (W / 2, 350), '3 PRIX DIFFÉRENTS', 92, SUN, p(tt, wt(4, 'trois prix') - base - .3))
    for i in range(3):
        a = ease(p(tt, .15 + i * .15, .5)); cx = 200 + i * 340; y0 = 480 + 40 * (1 - a)
        card(img, (cx - 150, y0, cx + 150, y0 + 520), a); d = ImageDraw.Draw(img, 'RGBA')
        text(d, (cx, y0 + 70), f'KIT {"ABC"[i]}', M(30, 'Bold'), A(MUTE, a), 'mm', 4)
        battery(d, cx, y0 + 215, 95, .9, TURQ, a)
        text(d, (cx, y0 + 380), '11 kVA', F(52, 'Black'), A(INK, a)); text(d, (cx, y0 + 445), '20 kWh', F(52, 'Black'), A(INK, a))
        qp = p(tt, wt(4, 'trois prix') - base - .1 + i * .2, .45)
        if qp > 0:
            a2 = ease(qp); y = 1050 + 50 * (1 - back(qp))
            card(img, (cx - 150, y, cx + 150, y + 150), a2, CORAL); d = ImageDraw.Draw(img, 'RGBA')
            if PRIX[i]:
                text(d, (cx, y + 58), f'{PRIX[i][0]:,} KMF'.replace(',', ' '), F(40, 'Black'), A(WHITE, a2)); text(d, (cx, y + 110), f'≈ {PRIX[i][1]:,} €'.replace(',', ' '), F(32, 'Medium'), A(WHITE, a2))
            else: text(d, (cx, y + 75), '€' * (i + 1), F(76, 'Black'), A(WHITE, a2))
    d = ImageDraw.Draw(img, 'RGBA'); text(d, (W / 2, 1240), 'illustration', M(22, 'Medium'), A((200, 210, 230), ease(p(tt, 1.5))), 'mm', 3)
    qq = p(tt, wt(4, 'Le prix seul') - base - .3, .45)
    if qq > 0:
        card(img, (70, 1330, 1010, 1600), ease(qq), WHITE); d = ImageDraw.Draw(img, 'RGBA')
        text(d, (W / 2, 1420), 'LE PRIX SEUL', F(72, 'Black'), A(INK, ease(qq))); text(d, (W / 2, 1515), 'NE SUFFIT PAS', F(72, 'Black'), A(CORAL, ease(qq)))
def s_methode(img, tt, dur):
    base = S('methode'); q = ease(tt / .45)
    logo_card(img, W / 2, 300, 300, q)
    big(img, (W / 2, 560), 'Comment ça marche ?', 80, WHITE, q, 'ExtraBold')
    steps = [('Nos ingénieurs étudient', 'votre besoin réel', 'un,'), ('Un devis unique', 'sans surprise', 'Deux'), ('Installation et suivi', 'un seul interlocuteur', 'Trois')]
    for k, (l1, l2, w_) in enumerate(steps):
        qq = p(tt, wt(5, w_) - base - .3, .45)
        if qq <= 0: continue
        a = ease(qq); y = 760 + k * 270; x = 70 + 80 * (1 - a)
        card(img, (x, y, 1010, y + 220), a, (255, 255, 255)); d = ImageDraw.Draw(img, 'RGBA')
        d.ellipse((x + 40, y + 60, x + 140, y + 160), fill=A(SUN, a)); text(d, (x + 90, y + 112), str(k + 1), F(60, 'Black'), A(INK, a))
        text(d, (x + 180, y + 80), l1, F(50, 'ExtraBold'), A(INK, a), 'lm'); text(d, (x + 180, y + 148), l2, F(40, 'Medium'), A(MUTE, a), 'lm')
        if tt - (wt(5, w_) - base) > .8: check(d, 950, y + 110, 40, TURQ, a)
def s_contact(img, tt, dur):
    base = S('contact'); q = ease(tt / .45)
    logo_card(img, W / 2, 260, 300, q)
    big(img, (W / 2, 470), 'Parlons de votre projet', 66, WHITE, q, 'ExtraBold')
    # grande carte WhatsApp
    qa = ease(p(tt, .3, .5)); y0 = 560 + 40 * (1 - qa)
    card(img, (70, y0, 1010, y0 + 330), qa, WA); d = ImageDraw.Draw(img, 'RGBA')
    cx, cy, r = 170, y0 + 120, 54; d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=A(WHITE, qa), width=9); d.polygon([(cx - 40, cy + 30), (cx - 58, cy + 66), (cx - 14, cy + 48)], fill=A(WHITE, qa))
    text(d, (260, y0 + 95), 'WhatsApp', F(56, 'ExtraBold'), A(WHITE, qa), 'lm'); text(d, (260, y0 + 152), 'réponse en moins de 24 h', F(36, 'Medium'), A((225, 255, 235), qa), 'lm')
    num = '+33 7 45 01 69 13'; n = int(len(num) * cl((tt - .9) / 1.1))
    text(d, (W / 2, y0 + 255), num[:n], F(78, 'Black'), A(WHITE, qa))
    rows = [('COMORES', '+269 487 10 26  ·  +269 337 07 33'), ('E-MAIL', 'serviceclientsoifasolair@gmail.com'), ('SITE', 'www.soifasolair.com')]
    for k, (lab, val) in enumerate(rows):
        qq = ease(p(tt, 1.6 + k * .45, .45))
        if qq <= 0: continue
        y = 940 + k * 175 + 30 * (1 - qq); card(img, (70, y, 1010, y + 150), qq); d = ImageDraw.Draw(img, 'RGBA')
        text(d, (120, y + 48), lab, M(24, 'Bold'), A(CORAL, qq), 'lm', 4)
        m = int(len(val) * cl((tt - 1.8 - k * .45) / .8)); text(d, (120, y + 100), val[:m], F(40 if k else 44, 'ExtraBold'), A(INK, qq), 'lm')
    e = VOT[6][0] + VOT[6][1] + .3 - base
    if tt > e:
        u = tt - e; first = u < 2.3; qq = ease((u if first else u - 2.3) / .4)
        s = 'Notre présence remplace votre absence · 100 % confiance' if first else 'Nous construisons · Nous équipons · Nous alimentons'
        pill(img, W / 2, 1530, s, CORAL, qq, F(30, 'Bold'), padx=34, h=80)
def heart(d, cx, cy, s, col):
    d.ellipse((cx - s, cy - s * .7, cx, cy + s * .3), fill=col); d.ellipse((cx, cy - s * .7, cx + s, cy + s * .3), fill=col); d.polygon([(cx - s * .97, cy - s * .1), (cx + s * .97, cy - s * .1), (cx, cy + s * 1.05)], fill=col)
def cursor(d, x, y, press=False):
    s = .85 if press else 1.0; pts = [(0, 0), (0, 60), (16, 46), (28, 72), (40, 66), (28, 41), (48, 41)]
    d.polygon([(x + px * s, y + py * s) for px, py in pts], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255))
def s_abo(img, tt, dur):
    base = S('abo'); clk = wt(7, 'Abonnez') - base; lk = wt(7, 'aimez') - base; sh = wt(7, 'partagez') - base
    rays(img, W / 2, 300, ease(tt / .6), tt); logo_card(img, W / 2, 300, 340, ease(tt / .5))
    big(img, (W / 2, 560), "Vous n'êtes pas encore abonné ?", 54, WHITE, p(tt, .2), 'ExtraBold')
    y1 = 760; done = tt > clk; qb = ease(p(tt, .3, .5))
    if qb > 0:
        sc = .94 if clk < tt < clk + .12 else 1
        card(img, (W / 2 - 300 * sc, y1 - 75 * sc, W / 2 + 300 * sc, y1 + 75 * sc), qb, (150, 156, 170) if done else (232, 32, 52), int(75 * sc))
        d = ImageDraw.Draw(img, 'RGBA'); text(d, (W / 2 + (20 if done else 0), y1), 'ABONNÉ' if done else "S'ABONNER", F(62, 'Black'), A(WHITE, qb), 'mm', 2)
        if done:
            check(d, W / 2 + 200, y1, 34, WHITE, 1)
            sw = math.sin((tt - clk) * 14) * math.exp(-(tt - clk) * 2.5) * 25
            lay = Image.new('RGBA', (120, 120), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            ld.pieslice((24, 22, 96, 94), 180, 360, fill=(255, 255, 255, 255)); ld.rectangle((24, 58, 96, 84), fill=(255, 255, 255, 255)); ld.polygon([(16, 86), (104, 86), (96, 76), (24, 76)], fill=(255, 255, 255, 255)); ld.ellipse((50, 86, 70, 104), fill=(255, 255, 255, 255))
            lay = lay.rotate(sw, resample=Image.BICUBIC, center=(60, 26)); img.paste(lay, (int(W / 2 - 260), int(y1 - 60)), lay); d = ImageDraw.Draw(img, 'RGBA')
            if tt - clk < .5: r = 40 + 300 * (tt - clk); d.ellipse((W / 2 - r, y1 - r * .4, W / 2 + r, y1 + r * .4), outline=(255, 255, 255, int(200 * (1 - (tt - clk) / .5))), width=4)
    d = ImageDraw.Draw(img, 'RGBA')
    if clk - .9 < tt < clk + .5:
        u = eio((tt - (clk - .9)) / .85); cursor(d, lerp(W - 120, W / 2 + 120, u), lerp(1600, y1 + 10, u), clk < tt < clk + .15)
    y2 = 1010; ql = ease(p(tt, lk - .6, .4))
    if ql > 0:
        liked = tt > lk; s = 64 * (1 + .3 * math.sin(cl((tt - lk) / .4) * math.pi)) if liked else 64
        card(img, (W / 2 - 300, y2 - 75, W / 2 + 300, y2 + 75), ql, (255, 70, 120) if liked else (70, 84, 120), 75); d = ImageDraw.Draw(img, 'RGBA')
        heart(d, W / 2 - 190, y2 - 5, s * .55, (255, 255, 255, int(255 * ql))); text(d, (W / 2 + 40, y2), "J'AIME", F(62, 'Black'), A(WHITE, ql), 'mm', 2)
        if lk < tt < lk + 1.0:
            u = tt - lk
            for k in range(16):
                an = k * 2 * math.pi / 16; r = 80 + 280 * ease(u); x, y = W / 2 - 190 + math.cos(an) * r, y2 + math.sin(an) * r * .7; rr = 11 * (1 - u)
                (heart(d, x, y, rr * 1.6, (255, 110, 150, int(255 * (1 - u)))) if k % 2 else d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=A(SUN, 1 - u)))
    y3 = 1260; qs = ease(p(tt, sh - .6, .4))
    if qs > 0:
        card(img, (W / 2 - 300, y3 - 75, W / 2 + 300, y3 + 75), qs, TURQ, 75); d = ImageDraw.Draw(img, 'RGBA'); text(d, (W / 2 + 40, y3), 'PARTAGER', F(62, 'Black'), A(WHITE, qs), 'mm', 2)
        u = cl((tt - sh) / 1.4); px = W / 2 - 190 + 760 * ease(u); py = y3 - 420 * ease(u) ** 1.5
        for k in range(16):
            if u <= 0: break
            vv = u * k / 16; d.ellipse((W / 2 - 190 + 760 * ease(vv) - 3, y3 - 420 * ease(vv) ** 1.5 - 3, W / 2 - 190 + 760 * ease(vv) + 3, y3 - 420 * ease(vv) ** 1.5 + 3), fill=(255, 255, 255, 170))
        d.polygon([(px - 40, py + 20), (px + 40, py - 10), (px - 20, py - 30)], fill=(255, 255, 255, int(255 * qs))); d.polygon([(px - 40, py + 20), (px + 40, py - 10), (px - 10, py + 5)], fill=(200, 235, 230, int(255 * qs)))
    q2 = ease(p(tt, wt(7, 'Ici') - base - .2, .5))
    if q2 > 0:
        text(d, (W / 2, 1450), 'Ici, on vous apprend le solaire…', F(46, 'Medium'), A(WHITE, q2))
        text(d, (W / 2, 1525), 'pour ne plus vous faire avoir.', F(50, 'Black'), A(SUN, ease(p(tt, wt(7, 'pour ne plus') - base - .2, .5))))
FN = {n: globals()['s_' + n] for _, _, n in SC}
def scene(i, t, bg): a, b, n = SC[i]; img = bg.copy(); FN[n](img, t - a, b - a); return img
def caption(img, t):
    for a_, b_, s in C.CH:
        if a_ <= t < b_:
            q = ease((t - a_) / .12); pill(img, W / 2, 1745, s, (12, 20, 40), q * .92, F(44, 'Bold'), padx=34, h=92); return
def frame(t):
    bg = background(t); i = max(j for j, s in enumerate(SC) if t >= s[0]); tt = t - SC[i][0]; img = scene(i, t, bg)
    if i > 0 and tt < .45:   # fondu + léger zoom avant
        u = eio(tt / .45); prev = scene(i - 1, t, bg); s = 1.06 - .06 * u
        z = img.resize((int(W * s), int(H * s)), Image.BILINEAR); ox, oy = (z.width - W) // 2, (z.height - H) // 2
        img = Image.blend(prev, z.crop((ox, oy, ox + W, oy + H)), u)
    caption(img, t); return img
if __name__ == '__main__':
    out = sys.argv[1]
    if out.endswith('.png'): frame(float(sys.argv[2])).save(out); sys.exit()
    a0 = float(sys.argv[2]); a1 = min(float(sys.argv[3]), TOTAL)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for k in range(int(round(a0 * FPS)), int(round(a1 * FPS))): ff.stdin.write(frame(k / FPS).tobytes())
    ff.stdin.close(); ff.wait()
