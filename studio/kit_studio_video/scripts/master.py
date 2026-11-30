import sys, math, subprocess
sys.path.insert(0, '/home/claude/scripts')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from promo_render import F as _F, logo, with_alpha, ease, clamp01, easeio
import kw as K
from kw import W, H, WH, MUTE, pop, chip
import batt2 as B2
import lumiere as LU
def F(size, w='Bold'): return _F(max(8, int(size)), w)
def S(size): return ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf', max(8, int(size)))
GOLD = (214, 178, 106); GOLD2 = (240, 210, 140); NAV = (9, 13, 22); TEAL = (70, 190, 200); RED = (225, 80, 70); GRN = (60, 190, 120); SOFT = (200, 208, 222)
K.CT = ['Vous avez un projet', 'aux Comores ?', 'parlons-en sur WhatsApp']
TXT = {}
for i, l in enumerate(open('/home/claude/master/lines.txt').read().strip().split('\n'), 1): TXT[i] = l
DUR = [float(x) for x in open('/home/claude/master/dur.txt').read().split()]
TL = [('intro_a', [1, 2]), ('intro_b', [3, 4]), ('intro_c', [5]), ('r1_t', [6]), ('r1_path', [7]), ('r1_prices', [8]), ('r1_add', [9]), ('r1_stock', [10]), ('r1_sim', [11, 12]),
      ('r2_t', [13]), ('r2_visit', [14, 15]), ('r2_plan', [16, 17]), ('r2_end', [18]), ('r3_t', [19]), ('r3_q', [20]), ('r3_tech', [21]), ('r3_choice', [22]),
      ('r4_t', [23]), ('r4_split', [24]), ('r4_chain', [25]), ('r4_pts', [26]), ('r5_t', [27]), ('r5_doc', [28, 29]), ('r5_call', [30, 31]), ('r5_end', [32]),
      ('concl', [33, 34, 35]), ('contact', [36]), ('brand', [37]), ('sub', ['outro'])]
EXTRA = {4: 2.0, 12: 2.0, 18: 2.0, 22: 2.0, 26: 2.0, 28: 1.8, 29: 1.5, 32: 2.4, 35: 1.4, 5: 1.6, 37: 1.0}
VO = []; SC = []; t = 0.8; START = {}
for k, lines in TL:
    for n in lines:
        if n == 'outro': d = 13.92; txt = "Vous n'êtes pas encore abonné ? Abonnez-vous, aimez la vidéo, et partagez-la pour aider les autres. Ici, on vous partage des astuces jusqu'à ce que vous compreniez le solaire et l'électricité… et surtout, pour ne plus vous faire avoir !"
        else: d = DUR[n - 1]; txt = TXT[n]
        if n == lines[0]: SC.append([max(0, t - .5), None, k])
        START[n] = t; VO.append((t, d, txt)); t += d + EXTRA.get(n, 1.2)
TOTAL = round(VO[-1][0] + VO[-1][1] + .8, 2)
for i in range(len(SC)): SC[i][1] = SC[i + 1][0] if i + 1 < len(SC) else TOTAL
SC[0][0] = 0
B2.VO = VO; K.SUBS = B2.chunks()
# ---------- fond
_y = np.linspace(0, 1, H)[:, None, None]
BASE = Image.fromarray((np.array([12, 16, 26]) * (1 - _y) + np.array([6, 8, 13]) * _y).repeat(W, 1).astype(np.uint8))
_d = ImageDraw.Draw(BASE, 'RGBA')
for x in (70, W - 70): _d.line([(x, 120), (x, H - 120)], fill=GOLD + (28,), width=1)
rng = np.random.default_rng(1); _n = (rng.standard_normal((H, W)) * 5).astype(np.int16)
BASE = Image.fromarray(np.clip(np.array(BASE).astype(np.int16) + _n[..., None], 0, 255).astype(np.uint8))
GL = {}
def bg(col=GOLD, y=760, k=1.0):
    key = (col, y, k)
    if key not in GL:
        g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse((W / 2 - 520, y - 520, W / 2 + 520, y + 520), fill=int(46 * k)); g = g.filter(ImageFilter.GaussianBlur(170))
        im = BASE.copy(); im.paste(Image.new('RGB', (W, H), col), mask=g); GL[key] = im
    return GL[key].copy()
NC = {}
def neon(im, xy, s, size, col, a=1.0, font='S'):
    if a <= 0: return
    key = (s, size, col, font)
    if key not in NC:
        f = S(size) if font == 'S' else F(size)
        tmp = ImageDraw.Draw(Image.new('L', (1, 1))); bb = tmp.textbbox((0, 0), s, font=f, anchor='lt'); w, h = bb[2] + 80, bb[3] + 80
        lay = Image.new('RGBA', (w, h), (0, 0, 0, 0)); g = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(g).text((40, 40), s, font=f, fill=col + (150,), anchor='lt'); g = g.filter(ImageFilter.GaussianBlur(16))
        lay.alpha_composite(g); ImageDraw.Draw(lay).text((40, 40), s, font=f, fill=col + (255,), anchor='lt'); NC[key] = lay
    lay = NC[key]; L2 = with_alpha(lay, min(1, a)) if a < 1 else lay
    im.paste(L2, (int(xy[0] - lay.width / 2), int(xy[1] - lay.height / 2)), L2)
def tcx(d, y, s, f, col, a=255, x=W / 2): d.text((x, y), s, font=f, fill=col + (int(max(0, min(255, a))),), anchor='mm')
def wrap(d, s, f, mw):
    out, cur = [], ''
    for w_ in s.split():
        tst = (cur + ' ' + w_).strip()
        if d.textlength(tst, font=f) <= mw: cur = tst
        else: out.append(cur); cur = w_
    out.append(cur); return out
def para(d, y, s, f, col, a, mw=W - 200, lh=None):
    ls = wrap(d, s, f, mw); lh = lh or int(f.size * 1.3)
    for i, l in enumerate(ls): tcx(d, y + i * lh, l, f, col, a)
    return y + len(ls) * lh
def hair(d, y, a, w=300): d.line([(W / 2 - w / 2, y), (W / 2 + w / 2, y)], fill=GOLD + (int(a),), width=2)
def checkd(d, cx, cy, r, a, col=GRN):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (int(a),)); d.line([(cx - r * .45, cy), (cx - r * .1, cy + r * .35), (cx + r * .5, cy - r * .4)], fill=WH + (int(a),), width=max(3, int(r * .22)))
def crossd(d, cx, cy, r, a):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=RED + (int(a),)); k = r * .4
    d.line([(cx - k, cy - k), (cx + k, cy + k)], fill=WH + (int(a),), width=max(3, int(r * .2))); d.line([(cx + k, cy - k), (cx - k, cy + k)], fill=WH + (int(a),), width=max(3, int(r * .2)))
def card(im, box, a, col=GOLD):
    B2.glass(im, box, a); d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle(box, 26, outline=col + (int(120 * a),), width=2); return d
def lt(n): return START[n] - SC_START  # temps relatif au début de scène
# ---------- scènes
def s_intro_a(tt, dur):
    im = bg(GOLD, 900, .7); d = ImageDraw.Draw(im, 'RGBA')
    # maison en construction : ossature
    q = clamp01(tt / 2.2); cx, by = W / 2, 1180
    pts = [((cx - 330, by), (cx - 330, by - 360)), ((cx + 330, by), (cx + 330, by - 360)), ((cx - 330, by - 360), (cx + 330, by - 360)), ((cx - 370, by - 360), (cx, by - 560)), ((cx, by - 560), (cx + 370, by - 360)),
           ((cx - 110, by), (cx - 110, by - 360)), ((cx + 110, by), (cx + 110, by - 360)), ((cx - 330, by - 180), (cx + 330, by - 180))]
    for i, (p, r) in enumerate(pts):
        u = clamp01(q * len(pts) - i)
        if u > 0: d.line([p, (p[0] + (r[0] - p[0]) * u, p[1] + (r[1] - p[1]) * u)], fill=(170, 160, 150, 255), width=10)
    for k in range(5): d.line([(cx - 420 + k * 6, by - k * 90), (cx - 420 + k * 6, by - k * 90 - 80)], fill=(120, 110, 100, int(255 * q)), width=4)
    d.line([(120, by + 6), (W - 120, by + 6)], fill=(90, 85, 80, 255), width=4)
    # devis qui s'empilent
    for i in range(4):
        qq = pop(tt, 2.6 + i * .55)
        if qq <= 0: continue
        x = 220 + i * 60; y = 1380 + i * 18; ang = (-8, 5, -3, 7)[i]
        lay = Image.new('RGBA', (300, 360), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); ld.rectangle((0, 0, 299, 359), fill=(244, 242, 236, 255))
        ld.text((150, 46), 'DEVIS', font=F(34), fill=(30, 30, 40, 255), anchor='mm')
        for j in range(6): ld.line([(30, 100 + j * 36), (270 - (j % 3) * 50, 100 + j * 36)], fill=(180, 180, 180, 255), width=6)
        ld.text((270, 330), '? €', font=F(34), fill=(200, 60, 50, 255), anchor='rm')
        lay = with_alpha(lay.rotate(ang, expand=True, resample=Image.BICUBIC), min(1, qq)); im.paste(lay, (x + 200, y - 120), lay)
    d = ImageDraw.Draw(im, 'RGBA'); q2 = ease((tt - .4) / .6)
    tcx(d, 300, "L'investissement", S(70), WH, 255 * q2); tcx(d, 385, "d'une vie", S(70), GOLD2, 255 * q2)
    return im
def s_intro_b(tt, dur):
    im = bg((60, 80, 140), 760, .6); d = ImageDraw.Draw(im, 'RGBA')
    LU.house(im, W / 2, 1150, 1.0, 0, 0); d = ImageDraw.Draw(im, 'RGBA')
    qs = ['Qui fournit le matériel ?', 'Qui garantit l’installation ?', 'Qui sera encore là ?']
    st = [0.3, 2.1, 4.8]
    for i, s in enumerate(qs):
        q = ease((tt - st[i]) / .5)
        if q > 0:
            y = 260 + i * 110; tcx(d, y, s, S(56) if i < 2 else S(64), GOLD2 if i == 2 else WH, 255 * q * (0.55 if i < 2 and tt > st[2] else 1))
    if tt > 6.0: d.rectangle((0, 0, W, H), fill=(0, 0, 0, int(160 * clamp01((tt - 6.0) / 1.0))))
    return im
def s_intro_c(tt, dur):
    w = ease(tt / 1.6); im = bg(GOLD, 900, .4 + .8 * w); LU.house(im, W / 2, 1250, 1.05, w, w * .6); d = ImageDraw.Draw(im, 'RGBA')
    q = ease((tt - .6) / .6); Lg = logo(700); Lg = with_alpha(Lg.resize((int(Lg.width * 170 / Lg.height), 170)), q); im.paste(Lg, (W // 2 - Lg.width // 2, 120), Lg); d = ImageDraw.Draw(im, 'RGBA')
    q2 = ease((tt - 1.2) / .7); tcx(d, 380, 'Votre maison mérite', S(62), WH, 255 * q2); tcx(d, 460, 'bien plus qu’un', S(62), WH, 255 * q2); tcx(d, 545, 'simple électricien.', S(70), GOLD2, 255 * q2)
    q3 = ease((tt - 4.6) / .6); hair(d, 630, 255 * q3); tcx(d, 690, '5 RAISONS', F(44), GOLD, 255 * q3)
    return im
def chapter(n, title, col=GOLD):
    def f(tt, dur):
        im = bg(col, 820, .9); d = ImageDraw.Draw(im, 'RGBA'); q = ease(tt / .6)
        tcx(d, 560, 'R A I S O N', F(36, 'Medium'), GOLD, 255 * q)
        neon(im, (W / 2, 760), f'{n:02d}', 300, GOLD2, q); d = ImageDraw.Draw(im, 'RGBA')
        hair(d, 960, 255 * ease((tt - .4) / .5), 260 * ease((tt - .4) / .5) + 1)
        q2 = ease((tt - .6) / .6); para(d, 1060, title, S(60), WH, 255 * q2, W - 220, 80)
        return im
    return f
def icon_box(d, cx, cy, s, kind, a, col=GOLD):
    r = 70 * s; d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col + (int(a),), width=4)
    A = int(a)
    if kind == 'shop':
        d.rectangle((cx - 35, cy - 10, cx + 35, cy + 35), outline=WH + (A,), width=4); d.polygon([(cx - 45, cy - 10), (cx + 45, cy - 10), (cx + 35, cy - 35), (cx - 35, cy - 35)], outline=WH + (A,))
    elif kind == 'search':
        d.ellipse((cx - 32, cy - 32, cx + 14, cy + 14), outline=WH + (A,), width=5); d.line([(cx + 10, cy + 10), (cx + 34, cy + 34)], fill=WH + (A,), width=7)
    elif kind == 'pay':
        d.rounded_rectangle((cx - 40, cy - 25, cx + 40, cy + 25), 8, outline=WH + (A,), width=4); d.line([(cx - 40, cy - 8), (cx + 40, cy - 8)], fill=WH + (A,), width=6)
    elif kind == 'back':
        d.arc((cx - 35, cy - 35, cx + 35, cy + 35), 40, 320, fill=WH + (A,), width=5); d.polygon([(cx + 22, cy - 40), (cx + 40, cy - 22), (cx + 18, cy - 18)], fill=WH + (A,))
def s_r1_path(tt, dur):
    im = bg(RED, 900, .5); d = ImageDraw.Draw(im, 'RGBA')
    tcx(d, 230, 'Le parcours habituel', S(60), WH, 255 * ease(tt / .5))
    steps = [('shop', 'Plusieurs magasins', 1.6), ('search', 'Chercher un électricien', 3.6), ('pay', 'Payer la main-d’œuvre', 5.4), ('back', 'Racheter ce qui manque', 7.2)]
    for i, (k, s, st) in enumerate(steps):
        q = ease((tt - st) / .5)
        if q <= 0: continue
        y = 460 + i * 230; icon_box(d, 230, y, 1, k, 255 * q); d.text((340, y), s, font=F(46), fill=WH + (int(255 * q),), anchor='lm')
        if i < 3: d.line([(230, y + 75), (230, y + 155)], fill=GOLD + (int(150 * q),), width=3)
    # compteur de dépenses (sans chiffre)
    pr = clamp01((tt - 1.6) / 8.0); d.rounded_rectangle((180, 1440, W - 180, 1490), 25, outline=SOFT + (120,), width=2)
    d.rounded_rectangle((184, 1444, 184 + (W - 368) * pr, 1486), 21, fill=(int(120 + 120 * pr), int(160 - 90 * pr), 70, 255))
    tcx(d, 1540, 'Les dépenses s’accumulent', F(36, 'Medium'), SOFT, 255 * ease((tt - 2) / .5))
    return im
PR = [('Rouleau de câble électrique', "jusqu'à 150 €", '75 000 KMF', 0.4), ('Câble de forte section', '30 à 50 €/m', '15 000 à 25 000 KMF/m', 7.4), ('Goulotte électrique', '10 à 20 €/m', '5 000 à 10 000 KMF/m', 11.3), ('Coffret électrique vide', "jusqu'à 50 €", '25 000 KMF', 14.8)]
def s_r1_prices(tt, dur):
    im = bg(RED, 800, .55); d = ImageDraw.Draw(im, 'RGBA')
    tcx(d, 230, 'Prix pouvant être constatés', S(56), WH, 255 * ease(tt / .5)); tcx(d, 305, 'aux Comores', S(56), GOLD2, 255 * ease(tt / .5))
    d = card(im, (90, 400, W - 90, 1420), ease(tt / .6), RED)
    for i, (k, v, kmf, st) in enumerate(PR):
        q = pop(tt, st + 1.2)
        if q <= 0: continue
        y = 520 + i * 230; a = int(255 * min(1, q))
        d.text((140, y - 45), k, font=F(40), fill=WH + (a,), anchor='lm')
        d.text((140, y + 25), kmf, font=F(32, 'Medium'), fill=SOFT + (a,), anchor='lm')
        d.text((W - 140, y + 25), v, font=F(50 * min(q, 1.08)), fill=(255, 120, 105, a), anchor='rm')
        d.line([(140, y + 100), (W - 140, y + 100)], fill=(255, 255, 255, 25), width=2)
    tcx(d, 1480, 'Exemples indicatifs · 1 € = 500 KMF', F(30, 'Medium'), MUTE, 255 * ease((tt - 3) / .5))
    return im
def s_r1_add(tt, dur):
    im = bg(RED, 900, .6); d = ImageDraw.Draw(im, 'RGBA')
    items = ['Câble', 'Goulotte', 'Coffret', 'Disjoncteurs', 'Prises', 'Accessoires']
    sts = [0.2, 1.0, 1.9, 2.5, 3.4, 4.0]
    for i, s in enumerate(items):
        q = ease((tt - sts[i]) / .45)
        if q <= 0: continue
        y = 330 + i * 120; x = 160 + int(-200 * (1 - q))
        d.rounded_rectangle((x, y - 45, x + 420, y + 45), 22, fill=(255, 255, 255, int(18 * q)), outline=GOLD + (int(140 * q),), width=2); d.text((x + 30, y), '+ ' + s, font=F(40), fill=WH + (int(255 * q),), anchor='lm')
    # ticket qui s'allonge
    n = sum(1 for s in sts if tt > s); h = 120 + 95 * n
    rx0 = 640; d.rectangle((rx0, 290, rx0 + 300, 290 + h), fill=(244, 242, 236, 255))
    for j in range(n): d.line([(rx0 + 30, 330 + j * 95), (rx0 + 200, 330 + j * 95)], fill=(170, 170, 170, 255), width=6); d.text((rx0 + 270, 330 + j * 95), '€', font=F(34), fill=(200, 70, 60, 255), anchor='rm')
    q = ease((tt - 7.5) / .6)
    if q > 0:
        d.line([(rx0 + 20, 300 + h - 70), (rx0 + 280, 300 + h - 70)], fill=(30, 30, 40, 255), width=3); d.text((rx0 + 150, 300 + h - 30), 'TOTAL ?', font=F(40), fill=(200, 50, 45, int(255 * q)), anchor='mm')
    q2 = ease((tt - 8.5) / .6); para(d, 1260, 'Séparément, cela paraît ordinaire.', S(50), SOFT, 255 * q2, W - 200, 66); para(d, 1350, 'Additionné, cela fait grimper la facture.', S(54), GOLD2, 255 * ease((tt - 10.5) / .6), W - 200, 70)
    return im
def s_r1_stock(tt, dur):
    im = bg(GRN, 850, .7); d = ImageDraw.Draw(im, 'RGBA')
    tcx(d, 220, 'Approvisionnement direct', S(58), WH, 255 * ease(tt / .5))
    # chaîne longue vs courte
    q = ease((tt - 1.0) / .6); a = int(255 * q)
    tcx(d, 360, 'Circuit classique', F(34, 'Medium'), SOFT, a)
    long_ = ['Fabricant', 'Grossiste', 'Revendeur', 'Magasin', 'Vous']
    for i, s in enumerate(long_):
        x = 130 + i * 205; d.rounded_rectangle((x - 85, 410, x + 85, 470), 30, outline=SOFT + (a,), width=2); d.text((x, 440), s, font=F(24), fill=SOFT + (a,), anchor='mm')
    q2 = ease((tt - 5.0) / .6); a2 = int(255 * q2)
    tcx(d, 560, 'Avec SoifaSolaïR', F(34, 'Medium'), GOLD2, a2)
    short = ['Fabricant', 'Stock SoifaSolaïR', 'Vous']
    for i, s in enumerate(short):
        x = 200 + i * 340; d.rounded_rectangle((x - 140, 610, x + 140, 680), 35, fill=(GRN if i == 1 else (40, 60, 50)) + (a2,)); d.text((x, 645), s, font=F(28), fill=WH + (a2,), anchor='mm')
    # rayonnages
    q3 = ease((tt - 7.0) / .8); a3 = int(255 * q3)
    for r in range(3):
        y = 820 + r * 170; d.rectangle((140, y + 130, W - 140, y + 142), fill=(150, 155, 170, a3))
        for c in range(6):
            x = 165 + c * 135; hh = 80 + (c * 31 + r * 17) % 50; col = [(200, 160, 100), (60, 130, 200), (230, 230, 235)][(c + r) % 3]
            d.rectangle((x, y + 130 - hh, x + 110, y + 130), fill=col + (a3,))
    tcx(d, 1360, 'Stock de matériel électrique et solaire', F(36), WH, a3)
    q4 = pop(tt, 11.5)
    if q4 > 0:
        s = min(q4, 1.1); d.rounded_rectangle((W / 2 - 330 * s, 1440, W / 2 + 330 * s, 1440 + 170 * s), 30, outline=GRN + (255,), width=6)
        tcx(d, 1440 + 70 * s, "jusqu'à -50 %", F(72 * s), GRN, 255); tcx(d, 1440 + 135 * s, 'sur certaines références', F(32 * s, 'Medium'), WH, 255)
    return im
def s_r1_sim(tt, dur):
    im = bg(GRN, 850, .6); d = ImageDraw.Draw(im, 'RGBA')
    tcx(d, 220, 'Exemple concret', S(60), WH, 255 * ease(tt / .5)); tcx(d, 290, 'Simulation illustrative', F(28, 'Medium'), MUTE, 255 * ease(tt / .5))
    bx0, bx1 = 150, W - 150; q = ease((tt - 1.0) / 1.0)
    d.text((bx0, 420), 'Budget matériel', font=F(36, 'Medium'), fill=SOFT + (int(255 * q),), anchor='lm')
    d.rounded_rectangle((bx0, 460, bx0 + (bx1 - bx0) * q, 560), 20, fill=(150, 90, 80, 255))
    if q > .9: d.text((bx0 + 30, 510), '2 000 €  ·  1 000 000 KMF', font=F(40), fill=WH + (255,), anchor='lm')
    q2 = ease((tt - 4.5) / 1.2)
    if q2 > 0:
        d.text((bx0, 660), 'Avec 50 % d’économie', font=F(36, 'Medium'), fill=SOFT + (255,), anchor='lm')
        w = (bx1 - bx0) * (1 - .5 * q2); d.rounded_rectangle((bx0, 700, bx0 + w, 800), 20, fill=(60, 140, 200, 255))
        d.rounded_rectangle((bx0 + w, 700, bx1, 800), 20, outline=GRN + (255,), width=4)
        if q2 > .95: d.text((bx0 + 30, 750), '1 000 €', font=F(40), fill=WH + (255,), anchor='lm')
    q3 = pop(tt, 8.2)
    if q3 > 0:
        a = int(255 * min(1, q3)); d = card(im, (130, 900, W - 130, 1250), min(1, q3), GRN)
        tcx(d, 970, 'Économie potentielle', F(38, 'Medium'), SOFT, a); tcx(d, 1070, '1 000 €', F(96 * min(q3, 1.08)), GRN, a); tcx(d, 1170, '= 500 000 KMF', F(56), WH, a)
    q4 = ease((tt - (lt(12) - SC0['r1_sim'])) / .6) if False else ease((tt - 15.3) / .6)
    para(d, 1380, 'Pourquoi dépenser davantage, quand cet argent peut améliorer votre maison ?', S(48), GOLD2, 255 * q4, W - 200, 64)
    return im
def s_r2_visit(tt, dur):
    im = bg(TEAL, 800, .6); d = ImageDraw.Draw(im, 'RGBA')
    q = ease(tt / .6); para(d, 240, 'Une bonne installation commence', S(54), WH, 255 * q, W - 160, 70); tcx(d, 380, 'par une vraie réflexion.', S(60), GOLD2, 255 * ease((tt - 3.2) / .6))
    q2 = ease((tt - 7.5) / .6); a = int(255 * q2)
    if q2 > 0:
        d = card(im, (130, 520, W - 130, 960), q2, TEAL); d.text((180, 580), 'FICHE DE VISITE', font=F(34), fill=TEAL + (a,), anchor='lm')
        d.text((W - 180, 580), 'SoifaSolaïR', font=F(28, 'Medium'), fill=SOFT + (a,), anchor='rm')
        mw = (W - 400) * clamp01((tt - 8.0) / 1.5); d.rectangle((180, 680, 180 + mw, 712), fill=(250, 210, 60, a))
        k = 0
        while 180 + k * 30 < 180 + mw: d.line([(180 + k * 30, 680), (180 + k * 30, 694 if k % 5 else 706)], fill=(30, 30, 30, a), width=3); k += 1
        d.text((180, 770), 'Relevé des pièces, des murs et du tableau', font=F(32, 'Medium'), fill=WH + (a,), anchor='lm')
        d.text((180, 840), 'Échange avec le propriétaire', font=F(32, 'Medium'), fill=WH + (a,), anchor='lm')
    items = ['Votre maison', 'Vos habitudes', 'Vos équipements', 'Vos projets futurs']
    for i, s in enumerate(items):
        qq = ease((tt - 9.0 - i * .9) / .4)
        if qq > 0:
            y = 1080 + i * 120; checkd(d, 230, y, 30, 255 * qq, TEAL); d.text((290, y), s, font=F(44), fill=WH + (int(255 * qq),), anchor='lm')
    return im
def s_r2_plan(tt, dur):
    im = bg(TEAL, 800, .6); d = ImageDraw.Draw(im, 'RGBA')
    q = clamp01(tt / 2.0); x0, y0, x1, y1 = 110, 260, W - 110, 1060
    segs = [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)), ((x0, 640), (600, 640)), ((600, y0), (600, 560)), ((600, 720), (600, y1)), ((600, 800), (x1, 800))]
    for i, (p, r) in enumerate(segs):
        u = clamp01(q * len(segs) - i)
        if u > 0: d.line([p, (p[0] + (r[0] - p[0]) * u, p[1] + (r[1] - p[1]) * u)], fill=(210, 230, 245, 255), width=7)
    e = clamp01((tt - 2.5) / 1.0)
    if e > 0:
        A = int(255 * e)
        for (x, y) in [(350, 450), (350, 850), (780, 520), (780, 930)]:
            d.ellipse((x - 24, y - 24, x + 24, y + 24), outline=GOLD2 + (A,), width=4); d.line([(x - 17, y - 17), (x + 17, y + 17)], fill=GOLD2 + (A,), width=3); d.line([(x + 17, y - 17), (x - 17, y + 17)], fill=GOLD2 + (A,), width=3)
        for (x, y) in [(140, 520), (140, 980), (570, 900), (x1 - 30, 380), (x1 - 30, 1000), (470, 620)]:
            d.arc((x - 18, y - 18, x + 18, y + 18), 0, 180, fill=TEAL + (A,), width=4); d.line([(x - 18, y), (x + 18, y)], fill=TEAL + (A,), width=4)
        for (x, y) in [(560, 300), (640, 760), (230, 680)]: d.line([(x, y), (x + 20, y - 20)], fill=WH + (A,), width=4); d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=WH + (A,))
        d.rounded_rectangle((x0 + 20, y1 - 120, x0 + 120, y1 - 20), 8, fill=(80, 90, 110, A), outline=GOLD + (A,), width=3); d.text((x0 + 70, y1 - 70), 'TGBT', font=F(22), fill=WH + (A,), anchor='mm')
    leg = [('Prises', TEAL), ('Interrupteurs', WH), ('Éclairages', GOLD2), ('Circuits spécialisés', (230, 140, 90)), ('Tableau', GOLD), ('Protections', GRN)]
    for i, (s, c) in enumerate(leg):
        qq = ease((tt - 3.0 - i * .6) / .4)
        if qq > 0:
            x = 160 + (i % 2) * 420; y = 1150 + (i // 2) * 80; d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=c + (int(255 * qq),)); d.text((x + 30, y), s, font=F(34, 'Medium'), fill=WH + (int(255 * qq),), anchor='lm')
    q2 = ease((tt - 12.6) / .5)
    if q2 > 0:
        d = card(im, (150, 1420, W - 150, 1620), q2, GRN); checkd(d, 230, 1520, 34, 255 * q2); d.text((290, 1490), 'Tout est prévu', font=F(42), fill=WH + (int(255 * q2),), anchor='lm'); d.text((290, 1550), 'et compris dans votre devis', font=F(34, 'Medium'), fill=SOFT + (int(255 * q2),), anchor='lm')
    return im
def s_r2_end(tt, dur):
    im = bg(TEAL, 820, .9); d = ImageDraw.Draw(im, 'RGBA')
    q = ease(tt / .6); para(d, 520, 'Une bonne décision, au bon moment, vous évite des dépenses demain.', S(52), SOFT, 255 * q, W - 220, 70)
    for i, s in enumerate(['ANTICIPER.', 'CONCEVOIR.', 'MAÎTRISER.']): neon(im, (W / 2, 900 + i * 150), s, 86, GOLD2 if i == 2 else WH, ease((tt - 1.8 - i * .9) / .5), font='F')
    return im
def s_r3_q(tt, dur):
    im = bg((120, 100, 230), 800, .6); d = ImageDraw.Draw(im, 'RGBA')
    q = ease(tt / .5); tcx(d, 260, 'Votre maison évoluera.', S(60), WH, 255 * q); tcx(d, 350, 'Vos besoins aussi.', S(60), GOLD2, 255 * ease((tt - 1.6) / .5))
    g = ease((tt - 2.5) / 2.0); LU.house(im, W / 2 - 120 * g, 1250, .85, .6, 0); d = ImageDraw.Draw(im, 'RGBA')
    if g > 0:
        A = int(255 * g); x = W / 2 - 120 * g + 210; d.rectangle((x, 1250 - 200, x + 260 * g, 1250), fill=(70, 75, 95, A), outline=(255, 255, 255, int(A * .5)), width=2)
        d.text((x + 130 * g, 1250 - 100), '+', font=F(70), fill=GOLD2 + (A,), anchor='mm')
    para(d, 1420, 'Pourquoi une installation qui vous limiterait demain ?', S(46), SOFT, 255 * ease((tt - 4.0) / .6), W - 200, 62)
    return im
TECH = [('phone', 'Éclairage depuis votre téléphone'), ('switch', 'Interrupteurs modernes'), ('graph', 'Suivi de consommation'), ('pv', 'Panneaux solaires'), ('batt', 'Batteries de stockage'), ('auto', 'Gestion auto des sources')]
def tech_icon(d, cx, cy, k, a, t):
    A = int(a); c = (160, 140, 255)
    if k == 'phone':
        d.rounded_rectangle((cx - 30, cy - 50, cx + 30, cy + 50), 10, outline=WH + (A,), width=4); d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=GOLD2 + (A,))
    elif k == 'switch':
        d.rounded_rectangle((cx - 40, cy - 40, cx + 40, cy + 40), 10, outline=WH + (A,), width=4); d.rounded_rectangle((cx - 12, cy - 25, cx + 12, cy + 25), 6, fill=c + (A,))
    elif k == 'graph':
        pts = [(cx - 50 + i * 20, cy + 20 - 30 * math.sin(i * .9 + t * 2)) for i in range(6)]; d.line(pts, fill=TEAL + (A,), width=5); d.line([(cx - 55, cy + 45), (cx + 55, cy + 45)], fill=WH + (A,), width=3)
    elif k == 'pv':
        d.polygon([(cx - 55, cy + 30), (cx + 55, cy + 30), (cx + 35, cy - 30), (cx - 35, cy - 30)], fill=(30, 70, 150, A), outline=(170, 200, 255, A))
        d.line([(cx, cy - 30), (cx, cy + 30)], fill=(170, 200, 255, A), width=2)
    elif k == 'batt':
        d.rounded_rectangle((cx - 35, cy - 50, cx + 35, cy + 50), 8, outline=WH + (A,), width=4); lv = .5 + .4 * math.sin(t * 1.5); d.rectangle((cx - 25, cy + 40 - 80 * lv, cx + 25, cy + 40), fill=GRN + (A,))
    else:
        for j, ang in enumerate((0, 2.09, 4.19)):
            x, y = cx + 40 * math.cos(ang + t), cy + 40 * math.sin(ang + t); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(GOLD2, TEAL, GRN)[j] + (A,))
        d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), outline=WH + (A,), width=3)
def s_r3_tech(tt, dur):
    im = bg((120, 100, 230), 800, .7); d = ImageDraw.Draw(im, 'RGBA')
    tcx(d, 230, 'Les technologies disponibles', S(56), WH, 255 * ease(tt / .5))
    sts = [0.4, 2.2, 3.6, 5.0, 6.2, 7.4]
    for i, (k, s) in enumerate(TECH):
        q = ease((tt - sts[i]) / .5)
        if q <= 0: continue
        col, row = i % 2, i // 2; x0 = 100 + col * 450; y0 = 340 + row * 380
        d = card(im, (x0, y0, x0 + 430, y0 + 350), q, (150, 130, 255)); tech_icon(d, x0 + 215, y0 + 130, k, 255 * q, tt)
        ls = wrap(d, s, F(32), 380)
        for j, l in enumerate(ls): d.text((x0 + 215, y0 + 250 + j * 40), l, font=F(32), fill=WH + (int(255 * q),), anchor='mm')
    tcx(d, 1540, 'Nous vous les présentons. Vous choisissez.', F(38), GOLD2, 255 * ease((tt - 10.5) / .5))
    return im
def s_r3_choice(tt, dur):
    im = bg((120, 100, 230), 820, .8); d = ImageDraw.Draw(im, 'RGBA')
    tcx(d, 260, 'Selon votre budget', S(58), WH, 255 * ease(tt / .5)); tcx(d, 340, 'et votre mode de vie', S(58), GOLD2, 255 * ease((tt - .5) / .5))
    lv = ['Installation classique', 'Énergie solaire', 'Maison intelligente']
    for i, s in enumerate(lv):
        q = ease((tt - 1.2 - i * .8) / .5)
        if q <= 0: continue
        y = 520 + i * 170; w = 520 + i * 120; d.rounded_rectangle((W / 2 - w / 2, y, W / 2 + w / 2, y + 120), 30, fill=(150, 130, 255, int(40 + 50 * i)), outline=(190, 175, 255, int(255 * q)), width=3)
        d.text((W / 2, y + 60), s, font=F(40), fill=WH + (int(255 * q),), anchor='mm')
    q2 = ease((tt - 4.8) / .5); tcx(d, 1080, 'Installation évolutive : ajoutez plus tard', F(36, 'Medium'), SOFT, 255 * q2)
    for i, s in enumerate(['Votre maison.', 'Votre confort.', 'Votre avenir.']): neon(im, (W / 2, 1250 + i * 110), s, 64, GOLD2 if i == 2 else WH, ease((tt - 6.5 - i * .6) / .5))
    return im
def s_r4_split(tt, dur):
    im = bg((90, 140, 220), 800, .6); d = ImageDraw.Draw(im, 'RGBA')
    q = ease(tt / .6); para(d, 230, 'Un problème apparaît. Vers qui vous tournez-vous ?', S(52), WH, 255 * q, W - 200, 68)
    nodes = [(270, 620, 'Fournisseur'), (810, 620, 'Installateur'), (270, 1020, 'Magasin'), (810, 1020, 'Technicien')]
    cx, cy = W / 2, 820
    for i, (x, y, s) in enumerate(nodes):
        qq = ease((tt - 1.5 - i * .7) / .5)
        if qq <= 0: continue
        d.line([(cx, cy), (x, y)], fill=SOFT + (int(100 * qq),), width=3); d.rounded_rectangle((x - 150, y - 50, x + 150, y + 50), 25, fill=(40, 46, 60, int(255 * qq)), outline=SOFT + (int(160 * qq),), width=2)
        d.text((x, y), s, font=F(36), fill=WH + (int(255 * qq),), anchor='mm')
    q3 = pop(tt, 5.0)
    if q3 > 0: r = 70 * min(q3, 1.1); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=RED + (255,)); tcx(d, cy, '?', F(80 * min(q3, 1.1)), WH, 255)
    tcx(d, 1260, 'Plusieurs intervenants, des responsabilités floues', F(34, 'Medium'), SOFT, 255 * ease((tt - 6) / .5))
    return im
CHAIN = ['Étude', 'Fourniture', 'Installation', 'Mise en service', 'Garantie', 'Suivi']
def s_r4_chain(tt, dur):
    im = bg(GOLD, 800, .7); d = ImageDraw.Draw(im, 'RGBA')
    q = ease(tt / .6); tcx(d, 220, 'Chez SoifaSolaïR', S(64), GOLD2, 255 * q); tcx(d, 300, 'une seule entreprise coordonne tout', F(34, 'Medium'), SOFT, 255 * q)
    sts = [2.2, 3.6, 5.0, 6.4, 7.6, 8.8]
    for i, s in enumerate(CHAIN):
        qq = ease((tt - sts[i]) / .4)
        if qq <= 0: continue
        y = 430 + i * 175
        if i: d.line([(W / 2, y - 120), (W / 2, y - 55)], fill=GOLD + (int(255 * qq),), width=4)
        d.rounded_rectangle((W / 2 - 280, y - 55, W / 2 + 280, y + 55), 30, fill=(GOLD if i == 5 else (35, 40, 52)) + (int(255 * qq),), outline=GOLD + (int(255 * qq),), width=2)
        d.text((W / 2, y), s, font=F(42), fill=((20, 18, 12) if i == 5 else WH) + (int(255 * qq),), anchor='mm')
        d.text((W / 2 - 330, y), f'{i + 1}', font=S(44), fill=GOLD + (int(255 * qq),), anchor='mm')
    return im
def s_r4_pts(tt, dur):
    im = bg(GOLD, 800, .7); d = ImageDraw.Draw(im, 'RGBA')
    pts = [('Un devis global', 0.2), ('Une main-d’œuvre compétitive', 1.6), ('Du matériel avec garanties adaptées', 3.5), ('Une seule entreprise responsable', 6.4)]
    for i, (s, st) in enumerate(pts):
        q = ease((tt - st) / .5)
        if q <= 0: continue
        y = 330 + i * 170; d = card(im, (90, y - 65, W - 90, y + 65), q); checkd(d, 160, y, 30, 255 * q, GOLD); d.text((215, y), s, font=F(38), fill=WH + (int(255 * q),), anchor='lm')
    q2 = ease((tt - 9.6) / .6); tcx(d, 1100, 'Plus besoin de coordonner', F(38, 'Medium'), SOFT, 255 * q2); tcx(d, 1155, 'plusieurs intervenants', F(38, 'Medium'), SOFT, 255 * q2)
    neon(im, (W / 2, 1330), 'Moins de complications.', 62, WH, ease((tt - 12.0) / .5)); neon(im, (W / 2, 1430), 'Plus de tranquillité.', 62, GOLD2, ease((tt - 12.8) / .5))
    return im
def ecg(d, y, x0, x1, t, a, col):
    pts = []
    for x in range(int(x0), int(x1), 6):
        u = ((x - x0) / 260 - t * .8) % 1; v = 0
        if .40 < u < .44: v = -60
        elif .44 < u < .48: v = 90
        elif .48 < u < .52: v = -30
        pts.append((x, y + v))
    d.line(pts, fill=col + (int(a),), width=5)
def s_r5_doc(tt, dur):
    im = bg((230, 150, 110), 820, .7); d = ImageDraw.Draw(im, 'RGBA')
    q = ease(tt / .6); a = int(255 * q)
    d = card(im, (130, 300, W - 130, 900), q, (230, 150, 110)); d.text((180, 360), 'DOSSIER PATIENT', font=F(34), fill=(240, 190, 160, a), anchor='lm')
    for i, s in enumerate(['Historique', 'Consultations', 'Suivi']):
        qq = ease((tt - 1.5 - i * .9) / .4); d.text((180, 470 + i * 110), s, font=F(42), fill=WH + (int(255 * qq),), anchor='lm'); d.line([(180, 510 + i * 110), (W - 180, 510 + i * 110)], fill=(255, 255, 255, int(30 * qq)), width=2)
    ecg(d, 1060, 120, W - 120, tt, 200 * q, (240, 120, 100))
    q2 = ease((tt - (DUR[27] + 1.8 + .5)) / .6)
    if q2 > 0:
        LU.house(im, W / 2, 1520, .55, q2, 0, int(255 * q2)); d = ImageDraw.Draw(im, 'RGBA')
        tcx(d, 1180, 'Et si votre maison', S(56), GOLD2, 255 * q2); tcx(d, 1250, 'bénéficiait du même principe ?', S(50), WH, 255 * q2)
    return im
def s_r5_call(tt, dur):
    im = bg((230, 150, 110), 820, .7); d = ImageDraw.Draw(im, 'RGBA')
    q = ease(tt / .6); a = int(255 * q)
    d = card(im, (110, 220, W - 110, 900), q, GOLD); d.text((160, 280), 'DOSSIER DE VOTRE INSTALLATION', font=F(32), fill=GOLD2 + (a,), anchor='lm')
    hist = ['Étude et plan électrique', 'Installation', 'Mise en service', 'Suivi']
    for i, s in enumerate(hist):
        qq = ease((tt - 1.0 - i * .7) / .4); y = 390 + i * 120
        d.ellipse((170, y - 14, 198, y + 14), fill=GOLD + (int(255 * qq),)); d.text((230, y), s, font=F(40), fill=WH + (int(255 * qq),), anchor='lm')
        if i < 3: d.line([(184, y + 16), (184, y + 104)], fill=GOLD + (int(120 * qq),), width=3)
    qs = [('Une panne ?', 5.0), ('Une question ?', 6.2), ('Un équipement à remplacer ?', 7.4)]
    for i, (s, st) in enumerate(qs):
        qq = pop(tt, st)
        if qq > 0: chip(d, 1020 + i * 100, s, (60, 66, 84), 255 * min(1, qq), 34)
    q2 = ease((tt - 9.4) / .5)
    if q2 > 0:
        cx, cy = W / 2, 1400
        for k in range(3):
            r = 60 + ((tt * 55 + k * 40) % 120); d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GRN + (int(200 * q2 * (1 - (r - 60) / 120)),), width=4)
        K.phone_icon(d, cx, cy, 56, int(255 * q2), GRN); tcx(d, 1530, 'Vous savez déjà qui appeler', F(42), WH, 255 * q2)
    svc = ['Conseil', 'Dépannage', 'Suivi', 'Évolution']
    for i, s in enumerate(svc):
        qq = ease((tt - DUR[29] - 1.4 - i * 1.2) / .4)
        if qq > 0: chip(d, 1640, s, GOLD, 255 * qq, 30, x=190 + i * 233, tc_=(25, 20, 10))
    return im
def s_r5_end(tt, dur):
    im = bg(GOLD, 860, 1.0); d = ImageDraw.Draw(im, 'RGBA')
    q = ease(tt / .8); tcx(d, 700, 'Votre installation', S(76), WH, 255 * q); tcx(d, 800, 'est terminée.', S(76), WH, 255 * q)
    hair(d, 900, 255 * ease((tt - 1.0) / .6), 200)
    neon(im, (W / 2, 1010), 'Notre relation,', 80, GOLD2, ease((tt - 2.0) / .7)); neon(im, (W / 2, 1120), 'elle, continue.', 80, GOLD2, ease((tt - 2.6) / .7))
    return im
def s_concl(tt, dur):
    w = clamp01(tt / 6.0); im = bg((255, 150, 70), 900, .5 + .7 * w); d = ImageDraw.Draw(im, 'RGBA')
    sun = (W / 2, 1150 - 150 * (1 - w)); LU.glow(im, sun[0], sun[1], 260, (255, 160, 80), .5)
    LU.house(im, W / 2, 1250, 1.0, clamp01((tt - 3) / 3), 0); d = ImageDraw.Draw(im, 'RGBA')
    q = ease(tt / .6); para(d, 230, 'Bien plus que des murs et un toit.', S(56), WH, 255 * q, W - 200, 72)
    for i, s in enumerate(['Investissement', 'Confort', 'Famille', 'Avenir']):
        qq = ease((tt - 3.2 - i * .5) / .4)
        if qq > 0: chip(d, 420, s, GOLD, 255 * qq, 28, x=170 + i * 247, tc_=(25, 20, 10))
    st = DUR[32] + 1.2 + DUR[33] + 1.2
    rec = ['Économies sur le matériel', 'Installation étudiée', 'Technologies modernes', 'Interlocuteur unique', 'Partenaire à vos côtés']
    for i, s in enumerate(rec):
        qq = ease((tt - st - i * 1.6) / .4)
        if qq > 0:
            y = 1360 + i * 82; checkd(d, 220, y, 24, 255 * qq, GOLD); d.text((270, y), s, font=F(38), fill=WH + (int(255 * qq),), anchor='lm')
    if tt > DUR[32] + .8 and tt < st:
        para(d, 1420, 'Avant d’acheter votre matériel, avant de choisir votre installateur…', S(46), GOLD2, 255 * ease((tt - DUR[32] - .8) / .6), W - 200, 62)
    return im
def s_brand(tt, dur):
    im = bg(GOLD, 820, .9); q = ease(tt / .6); d = ImageDraw.Draw(im, 'RGBA')
    Lg = logo(800); Lg = with_alpha(Lg.resize((int(Lg.width * 240 / Lg.height), 240)), q); im.paste(Lg, (W // 2 - Lg.width // 2, 260), Lg); d = ImageDraw.Draw(im, 'RGBA')
    q2 = ease((tt - 1.0) / .6); tcx(d, 650, 'Votre maison mérite bien plus', S(54), WH, 255 * q2); tcx(d, 725, 'qu’un simple électricien.', S(54), GOLD2, 255 * q2)
    for i, s in enumerate(['Nous construisons.', 'Nous équipons.', 'Nous alimentons.']): neon(im, (W / 2, 900 + i * 120), s, 66, GOLD2 if i == 2 else WH, ease((tt - 4.0 - i * .8) / .5))
    q3 = ease((tt - 6.5) / .5); chip(d, 1350, 'WhatsApp +33 7 45 01 69 13', (37, 211, 102), 255 * q3, 40)
    return im
CHAP = {'r1_t': chapter(1, 'Ne payez plus votre matériel électrique inutilement cher.', RED), 'r2_t': chapter(2, 'Votre installation est pensée avant même d’être réalisée.', TEAL),
        'r3_t': chapter(3, 'Une maison moderne, intelligente et prête pour demain.', (120, 100, 230)), 'r4_t': chapter(4, 'Une seule entreprise. Un seul devis. Un seul interlocuteur.', (90, 140, 220)),
        'r5_t': chapter(5, 'Votre maison aussi mérite son propre médecin.', (230, 150, 110))}
FN = dict(intro_a=s_intro_a, intro_b=s_intro_b, intro_c=s_intro_c, r1_path=s_r1_path, r1_prices=s_r1_prices, r1_add=s_r1_add, r1_stock=s_r1_stock, r1_sim=s_r1_sim,
          r2_visit=s_r2_visit, r2_plan=s_r2_plan, r2_end=s_r2_end, r3_q=s_r3_q, r3_tech=s_r3_tech, r3_choice=s_r3_choice, r4_split=s_r4_split, r4_chain=s_r4_chain, r4_pts=s_r4_pts,
          r5_doc=s_r5_doc, r5_call=s_r5_call, r5_end=s_r5_end, concl=s_concl, brand=s_brand, contact=K.s_contact, sub=K.s_sub, **CHAP)
SC0 = {k: a for a, b, k in SC}; SC_START = 0
def raw(i, t):
    a, b, k = SC[i]; img = FN[k](t - a, b - a)
    if k not in ('contact', 'sub', 'brand', 'intro_c'): img.paste(K.LG, (W - K.LG.width - 36, 36), K.LG)
    return img
def frame(t):
    i = max(j for j, s in enumerate(SC) if t >= s[0]); tt = t - SC[i][0]; img = raw(i, t)
    if i > 0 and tt < .5: img = Image.blend(raw(i - 1, t), img, easeio(tt / .5))
    if SC[i][2] != 'contact': K.subtitle(img, t)
    return img
if __name__ == '__main__':
    out = sys.argv[1]; a0 = float(sys.argv[2]); a1 = min(float(sys.argv[3]), TOTAL)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for n in range(int(round(a0 * 30)), int(round(a1 * 30))): ff.stdin.write(frame(n / 30).convert('RGB').tobytes())
    ff.stdin.close(); ff.wait()
