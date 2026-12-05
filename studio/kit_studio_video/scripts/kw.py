import sys, math, subprocess, glob
sys.path.insert(0, '/home/claude/scripts')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from promo_render import F, logo, with_alpha, ease, clamp01, easeio
import batt2 as B2
from batt2 import flag_fr, KM_HD, _paste_round, chat_icon, mail_icon, sweep
W, H = 1080, 1920
OR = (255, 140, 30); BL = (40, 150, 255); GR = (60, 210, 110); WH = (255, 255, 255); GOLD = (255, 205, 90); NAVY = (10, 31, 61); MUTE = (170, 185, 210)
SC = [(0, 8.0, 'hook'), (8.0, 16.6, 'kw'), (16.6, 24.0, 'kva'), (24.0, 33.2, 'kwh'), (33.2, 41.0, 'kit'), (41.0, 49.4, 'recap'), (49.4, 57.0, 'contact'), (57.0, 72.4, 'sub')]
TOTAL = 72.4
VO = [(0.4, 7.4, "kW, kVA, kWh… Si vous confondez les trois, vous risquez de mal choisir votre installation solaire."),
      (8.3, 8.2, "Le kW, c'est la puissance : ce qu'un appareil demande à un instant donné. Un ventilateur demande peu, un climatiseur beaucoup plus."),
      (16.9, 6.9, "Le kVA, c'est l'unité qu'on utilise pour la taille d'un onduleur. Par exemple, un onduleur de 6 kVA."),
      (24.3, 8.7, "Le kWh, c'est l'énergie : la puissance multipliée par le temps. Une ampoule de 100 W allumée 10 heures consomme 1 kWh."),
      (33.5, 7.4, "Exemple concret : notre kit hybride, avec un onduleur de 6 kVA, et 20,48 kWh de batteries."),
      (41.3, 8.0, "En résumé : les kVA disent ce que l'onduleur peut alimenter en même temps. Les kWh disent combien d'énergie vos batteries gardent pour la nuit."),
      (49.8, 6.4, "Vous voulez savoir ce qu'il vous faut ? Envoyez la liste de vos appareils sur WhatsApp. SoifaSolaïR fait le calcul pour vous."),
      (57.3, 13.9, "Vous n'êtes pas encore abonné ? Abonnez-vous, aimez la vidéo, et partagez-la pour aider les autres. Ici, on vous partage des astuces jusqu'à ce que vous compreniez le solaire et l'électricité… et surtout, pour ne plus vous faire avoir !")]
B2.VO = VO; SUBS = B2.chunks()
rng = np.random.default_rng(9); SPARK = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1.5, 4), rng.uniform(10, 40)) for _ in range(60)]
def tc(d, y, s, f, col, a=255, x=W / 2): d.text((x, y), s, font=f, fill=col + (int(a),), anchor='mm')
def bg(t, col=(40, 150, 255)):
    im = Image.new('RGB', (W, H), (7, 10, 20)); d = ImageDraw.Draw(im, 'RGBA')
    for x in range(0, W, 60): d.line([(x, 0), (x, H)], fill=(40, 70, 120, 22))
    off = (t * 40) % 60
    for y in range(0, H + 60, 60): d.line([(0, y - off), (W, y - off)], fill=(40, 70, 120, 22))
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse((W / 2 - 520, 250, W / 2 + 520, 1250), fill=70); g = g.filter(ImageFilter.GaussianBlur(120))
    im.paste(Image.new('RGB', (W, H), col), mask=g); d = ImageDraw.Draw(im, 'RGBA')
    for x, y, r, v in SPARK:
        yy = (y - v * t) % H; d.ellipse((x - r, yy - r, x + r, yy + r), fill=col + (70,))
    return im
def neon(im, xy, s, size, col, a=1.0, anchor='mm'):
    if a <= 0 or size < 4: return
    f = F(size, 'Bold'); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for k in range(10, 0, -2): ld.text((xy[0] + k * .9, xy[1] + k * .9), s, font=f, fill=tuple(int(c * .35) for c in col) + (int(255 * a),), anchor=anchor)
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).text(xy, s, font=f, fill=col + (int(200 * a),), anchor=anchor); glow = glow.filter(ImageFilter.GaussianBlur(22))
    im.paste(glow, (0, 0), glow); im.paste(lay, (0, 0), lay)
    d = ImageDraw.Draw(im, 'RGBA'); d.text(xy, s, font=f, fill=col + (int(255 * a),), anchor=anchor); d.text(xy, s, font=f, fill=(255, 255, 255, int(70 * a)), anchor=anchor)
def pop(tt, st, dur=.45):
    u = clamp01((tt - st) / dur); return 0 if u <= 0 else (1 + .18 * math.sin(math.pi * u) * (1 - u)) * ease(u)
def chip(d, y, s, col, a, size=40, x=W / 2, tc_=WH):
    f = F(size, 'Bold'); tw = d.textlength(s, font=f)
    d.rounded_rectangle((x - tw / 2 - 40, y - size, x + tw / 2 + 40, y + size), size, fill=col + (int(a),)); d.text((x, y), s, font=f, fill=tc_ + (int(a),), anchor='mm')
def card(im, box, col, a, r=36):
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle(box, r, fill=(255, 255, 255, int(20 * a)), outline=col + (int(200 * a),), width=4); return d
def s_hook(tt, dur):
    im = bg(tt, (120, 80, 200))
    for i, (s, col) in enumerate([('kW', OR), ('kVA', BL), ('kWh', GR)]):
        p = pop(tt, .3 + i * .55)
        if p > 0:
            sh = math.sin(tt * 30) * 6 * clamp01((tt - 2.4) / .2) * (1 - clamp01((tt - 3.0) / .3))
            neon(im, (W / 2 + sh, 420 + i * 300), s, int(230 * p), col, min(1, p))
    d = ImageDraw.Draw(im, 'RGBA'); q = ease((tt - 2.4) / .5)
    tc(d, 1360, 'Vous confondez', F(78, 'Bold'), WH, 255 * q); tc(d, 1455, 'les trois ?', F(78, 'Bold'), GOLD, 255 * q)
    q = ease((tt - 4.2) / .5); tc(d, 1580, 'Attention à votre installation solaire', F(40, 'Medium'), MUTE, 255 * q)
    return im
def unit_head(im, tt, s, col, label):
    p = pop(tt, .1); neon(im, (W / 2, 330), s, int(250 * p) if p > 0 else 1, col, min(1, p))
    d = ImageDraw.Draw(im, 'RGBA'); q = ease((tt - .5) / .5); chip(d, 540, label, col, 255 * q, 44)
def fan(d, cx, cy, r, ang, a, col):
    for k in range(3):
        an = ang + k * 2 * math.pi / 3
        d.ellipse((cx + r * .55 * math.cos(an) - r * .32, cy + r * .55 * math.sin(an) - r * .32, cx + r * .55 * math.cos(an) + r * .32, cy + r * .55 * math.sin(an) + r * .32), fill=col + (a,))
    d.ellipse((cx - r * .15, cy - r * .15, cx + r * .15, cy + r * .15), fill=WH + (a,)); d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=WH + (a,), width=5)
    d.line([(cx, cy + r), (cx, cy + r + 80)], fill=WH + (a,), width=8); d.line([(cx - 60, cy + r + 80), (cx + 60, cy + r + 80)], fill=WH + (a,), width=8)
def clim(d, cx, cy, a, col):
    d.rounded_rectangle((cx - 150, cy - 60, cx + 150, cy + 60), 22, fill=(235, 240, 248, a))
    for k in range(4): d.line([(cx - 120, cy + 10 + k * 11), (cx + 120, cy + 10 + k * 11)], fill=(150, 165, 190, a), width=3)
    d.ellipse((cx + 100, cy - 40, cx + 120, cy - 20), fill=col + (a,))
def gauge(d, cx, cy, r, v, col, a):
    d.arc((cx - r, cy - r, cx + r, cy + r), 180, 360, fill=(60, 75, 100, a), width=34)
    d.arc((cx - r, cy - r, cx + r, cy + r), 180, 180 + 180 * v, fill=col + (a,), width=34)
    an = math.pi + math.pi * v; d.line([(cx, cy), (cx + (r - 50) * math.cos(an), cy + (r - 50) * math.sin(an))], fill=WH + (a,), width=10); d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=WH + (a,))
def s_kw(tt, dur):
    im = bg(tt, OR); unit_head(im, tt, 'kW', OR, 'LA PUISSANCE'); d = ImageDraw.Draw(im, 'RGBA')
    q = ease((tt - 1.0) / .5); tc(d, 660, 'ce qu’un appareil demande', F(46, 'Medium'), WH, 255 * q); tc(d, 720, 'à un instant donné', F(46, 'Medium'), WH, 255 * q)
    stage = clamp01((tt - 4.6) / .8); v = .18 + .62 * easeio(stage)
    qa = ease((tt - 2.0) / .5); a = int(255 * qa)
    if qa > 0:
        gauge(d, W / 2, 1180, 260, v * qa, OR, a)
        fan(d, 230, 1420, 90, tt * 8, int(a * (1 - .6 * stage)), (120, 190, 255)); tc(d, 1620, 'Ventilateur', F(36, 'Bold'), WH, a * (1 - .5 * stage), x=230); tc(d, 1665, 'demande peu', F(32, 'Medium'), MUTE, a * (1 - .5 * stage), x=230)
        qc = ease((tt - 4.6) / .5)
        if qc > 0:
            clim(d, 840, 1440, int(255 * qc), OR); tc(d, 1620, 'Climatiseur', F(36, 'Bold'), WH, 255 * qc, x=840); tc(d, 1665, 'beaucoup plus', F(32, 'Medium'), OR, 255 * qc, x=840)
    return im
def inverter(d, cx, cy, s, a, col):
    d.rounded_rectangle((cx - 150 * s, cy - 200 * s, cx + 150 * s, cy + 200 * s), int(26 * s), fill=(240, 244, 250, a), outline=col + (a,), width=5)
    d.rounded_rectangle((cx - 90 * s, cy - 130 * s, cx + 90 * s, cy - 40 * s), 10, fill=(20, 40, 70, a))
    d.text((cx, cy - 85 * s), '6 kVA', font=F(int(52 * s), 'Bold'), fill=(120, 220, 255, a), anchor='mm')
    for k in range(3): d.ellipse((cx - 70 * s + k * 55 * s, cy + 40 * s, cx - 40 * s + k * 55 * s, cy + 70 * s), fill=(col if k == 0 else (150, 165, 190)) + (a,))
    d.text((cx, cy + 140 * s), 'ONDULEUR', font=F(int(30 * s), 'Bold'), fill=NAVY + (a,), anchor='mm')
def s_kva(tt, dur):
    im = bg(tt, BL); unit_head(im, tt, 'kVA', BL, 'LA TAILLE DE L’ONDULEUR'); d = ImageDraw.Draw(im, 'RGBA')
    q = ease((tt - 1.0) / .5); inverter(d, W / 2, 1000, 1.0 * (.8 + .2 * q), int(255 * q), BL)
    items = ['Lampes', 'Ventilateur', 'TV', 'Frigo']
    for i, s in enumerate(items):
        qq = ease((tt - 2.4 - i * .35) / .4)
        if qq <= 0: continue
        x = 150 + i * 260; y = 1500; a = int(255 * qq)
        ph = (tt * 2 + i * .3) % 1
        pts = [(W / 2 + (x - W / 2) * u + (14 * math.sin(u * 20 + tt * 15) if 0 < u < 1 else 0), 1200 + (y - 70 - 1200) * u) for u in np.linspace(0, 1, 14)]
        d.line(pts, fill=(120, 200, 255, a), width=5)
        d.ellipse((x - 70, y - 70, x + 70, y + 70), fill=(255, 255, 255, int(30 * qq)), outline=BL + (a,), width=5)
        d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=GOLD + (a,)); tc(d, y + 115, s, F(34, 'Bold'), WH, a, x=x)
    q = ease((tt - 4.2) / .5); tc(d, 1730, 'ce qu’il peut alimenter EN MÊME TEMPS', F(40, 'Bold'), GOLD, 255 * q)
    return im
def s_kwh(tt, dur):
    im = bg(tt, GR); unit_head(im, tt, 'kWh', GR, 'L’ÉNERGIE'); d = ImageDraw.Draw(im, 'RGBA')
    q = ease((tt - 1.0) / .5); tc(d, 660, 'puissance × temps', F(52, 'Bold'), WH, 255 * q)
    qb = ease((tt - 3.0) / .5); a = int(255 * qb)
    if qb > 0:
        cx, cy = 300, 1050; lit = .5 + .5 * math.sin(tt * 3)
        g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse((cx - 200, cy - 220, cx + 200, cy + 180), fill=int(120 * qb)); g = g.filter(ImageFilter.GaussianBlur(50))
        im.paste(Image.new('RGB', (W, H), (255, 220, 110)), mask=g); d = ImageDraw.Draw(im, 'RGBA')
        d.ellipse((cx - 95, cy - 140, cx + 95, cy + 50), fill=(255, 225, 120, a), outline=(255, 180, 40, a), width=5); d.rectangle((cx - 45, cy + 45, cx + 45, cy + 110), fill=(170, 180, 200, a))
        tc(d, cy + 175, '100 W', F(56, 'Bold'), GOLD, a, x=cx)
        kx, ky, r = 780, 1030, 150; d.ellipse((kx - r, ky - r, kx + r, ky + r), outline=WH + (a,), width=8)
        hrs = min(10, 10 * clamp01((tt - 3.4) / 2.4))
        d.pieslice((kx - r + 12, ky - r + 12, kx + r - 12, ky + r - 12), -90, -90 + 36 * hrs, fill=GR + (int(150 * qb),))
        an = -math.pi / 2 + 2 * math.pi * hrs / 10; d.line([(kx, ky), (kx + (r - 30) * math.cos(an), ky + (r - 30) * math.sin(an))], fill=WH + (a,), width=8)
        tc(d, ky + 225, f'{int(round(hrs))} h', F(56, 'Bold'), GR, a, x=kx)
    q = ease((tt - 5.8) / .5)
    if q > 0:
        d = card(im, (70, 1400, W - 70, 1700), GR, q)
        tc(d, 1480, '100 W × 10 h', F(60, 'Bold'), WH, 255 * q); tc(d, 1550, '= 1 000 Wh', F(52, 'Medium'), MUTE, 255 * q)
        neon(im, (W / 2, 1630), '= 1 kWh', 76, GR, q)
    return im
KIT = Image.open(glob.glob('/home/claude/kit/hi/p105-*.png')[0]).convert('RGB')
KIT = KIT.crop((0, int(KIT.height * .1), KIT.width, int(KIT.height * .79)))
def s_kit(tt, dur):
    im = bg(tt, (255, 190, 80)); d = ImageDraw.Draw(im, 'RGBA'); q = ease(tt / .5)
    tc(d, 190, 'EXEMPLE CONCRET', F(44, 'Bold'), GOLD, 255 * q); tc(d, 260, 'Kit hybride 6 kVA – 20 kWh LiFePO4', F(46, 'Bold'), WH, 255 * q)
    w = 900; h = int(KIT.height * w / KIT.width); z = 1 + .05 * tt / dur
    k = KIT.resize((int(w * z), int(h * z)), Image.LANCZOS).crop((int(w * (z - 1) / 2), int(h * (z - 1) / 2), int(w * (z - 1) / 2) + w, int(h * (z - 1) / 2) + h))
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 30, fill=int(255 * q)); im.paste(k, ((W - w) // 2, 330), m)
    d = ImageDraw.Draw(im, 'RGBA'); yb = 330 + h + 40
    for i, (lab, val, col, st) in enumerate([('Onduleur hybride', '6 kVA', BL, 1.6), ('Batteries LiFePO4', '20,48 kWh', GR, 3.4)]):
        qq = ease((tt - st) / .5)
        if qq <= 0: continue
        y = yb + i * 170; d = card(im, (70, y, W - 70, y + 140), col, qq)
        d.text((110, y + 70), lab, font=F(42, 'Bold'), fill=WH + (int(255 * qq),), anchor='lm'); d.text((W - 110, y + 70), val, font=F(64, 'Bold'), fill=col + (int(255 * qq),), anchor='rm')
    q = ease((tt - 4.6) / .5); tc(d, yb + 380, 'Réf. SFS-05B-01 • Devis personnalisé sur demande', F(32, 'Medium'), MUTE, 255 * q)
    return im
def s_recap(tt, dur):
    im = bg(tt, (90, 120, 255)); d = ImageDraw.Draw(im, 'RGBA'); q = ease(tt / .5)
    tc(d, 230, 'EN RÉSUMÉ', F(70, 'Bold'), WH, 255 * q)
    for i, (u, col, l1, l2, st) in enumerate([('kVA', BL, 'Ce que l’onduleur alimente', 'EN MÊME TEMPS', .5), ('kWh', GR, 'L’énergie que vos batteries', 'GARDENT POUR LA NUIT', 4.0)]):
        qq = ease((tt - st) / .5)
        if qq <= 0: continue
        y = 380 + i * 620; d = card(im, (70, y, W - 70, y + 540), col, qq)
        neon(im, (W / 2, y + 160), u, 170, col, qq); d = ImageDraw.Draw(im, 'RGBA')
        tc(d, y + 330, l1, F(46, 'Medium'), WH, 255 * qq); tc(d, y + 400, l2, F(52, 'Bold'), col, 255 * qq)
        if i == 1:
            mx, my = W - 170, y + 110; d.ellipse((mx - 50, my - 50, mx + 50, my + 50), fill=(245, 230, 170, int(255 * qq))); d.ellipse((mx - 25, my - 65, mx + 65, my + 25), fill=(20, 40, 50, int(255 * qq)))
    return im
def phone_icon(d, cx, cy, r, a, col=(40, 150, 255)):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (a,)); w = r * .5
    d.rounded_rectangle((cx - w * .6, cy - w, cx + w * .6, cy + w), 6, outline=WH + (a,), width=max(3, int(r * .12))); d.line([(cx - w * .2, cy + w * .7), (cx + w * .2, cy + w * .7)], fill=WH + (a,), width=3)
def s_contact(tt, dur):
    im = bg(tt, (37, 190, 95)); d = ImageDraw.Draw(im, 'RGBA')
    q = ease(tt / .7); L = logo(800); L = with_alpha(L.resize((int(L.width * 250 / L.height), 250)), q); lx, ly = W // 2 - L.width // 2, 90
    im.paste(L, (lx, ly), L); sweep(im, (lx, ly, lx + L.width, ly + L.height), tt, 3.0, q, L.split()[3]); d = ImageDraw.Draw(im, 'RGBA')
    q = ease((tt - .3) / .5); tc(d, 430, CT[0], F(60, 'Bold'), WH, 255 * q); tc(d, 505, CT[1], F(60, 'Bold'), WH, 255 * q)
    tc(d, 585, CT[2], F(48, 'Medium'), GOLD, 255 * q)
    qb = ease((tt - .8) / .5); pulse = 1 + .03 * math.sin(tt * 5) * (tt > 1.4); bw, bh = 930 * pulse, 150 * pulse; by = 740
    if qb > 0:
        sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle((W / 2 - bw / 2, by - bh / 2 + 16, W / 2 + bw / 2, by + bh / 2 + 26), 75, fill=int(170 * qb)); sh = sh.filter(ImageFilter.GaussianBlur(22))
        im.paste(Image.new('RGB', (W, H), (5, 60, 30)), mask=sh); d = ImageDraw.Draw(im, 'RGBA')
        d.rounded_rectangle((W / 2 - bw / 2, by - bh / 2, W / 2 + bw / 2, by + bh / 2), 75, fill=(37, 190, 95, int(255 * qb)))
        chat_icon(d, W / 2 - bw / 2 + 90, by, 54, int(255 * qb))
        d.text((W / 2 + 70, by), 'ÉCRIVEZ-NOUS SUR WHATSAPP', font=F(42, 'Bold'), fill=(255, 255, 255, int(255 * qb)), anchor='mm')
        bm = Image.new('L', (int(bw), int(bh)), 0); ImageDraw.Draw(bm).rounded_rectangle((0, 0, int(bw) - 1, int(bh) - 1), 75, fill=255)
        sweep(im, (int(W / 2 - bw / 2), int(by - bh / 2), int(W / 2 - bw / 2) + int(bw), int(by - bh / 2) + int(bh)), tt, 2.2, qb, bm); d = ImageDraw.Draw(im, 'RGBA')
        rt = (tt - 1.6) % 2.2
        if tt > 1.6 and rt < .9:
            rr = 30 + 100 * rt; d.ellipse((W / 2 + 300 - rr, by - rr, W / 2 + 300 + rr, by + rr), outline=(255, 255, 255, int(220 * (1 - rt / .9))), width=6)
    rows = [('fr', 'WhatsApp France', '+33 7 45 01 69 13'), ('km', 'Comores', '+269 487 10 26'), ('km', 'Comores', '+269 337 07 33'), ('mail', 'E-mail', 'serviceclientsoifasolair@gmail.com')]
    for i, (k, lab, val) in enumerate(rows):
        qq = ease((tt - 1.3 - i * .25) / .5)
        if qq <= 0: continue
        y = 900 + i * 170; x = 70 + int(110 * (1 - qq)); a = int(255 * qq)
        d.rounded_rectangle((x, y, x + W - 140, y + 145), 34, fill=(255, 255, 255, int(26 * qq)), outline=(255, 255, 255, int(90 * qq)), width=3)
        d.rounded_rectangle((x, y, x + 12, y + 145), 6, fill=GOLD + (a,))
        if k == 'fr': flag_fr(im, x + 38, y + 40, 99, 66)
        elif k == 'km': _paste_round(im, KM_HD.resize((110, 66), Image.LANCZOS).convert('RGBA'), x + 32, y + 40)
        else: mail_icon(d, x + 88, y + 72, 45, a)
        d = ImageDraw.Draw(im, 'RGBA')
        d.text((x + 172, y + 46), lab, font=F(30, 'Medium'), fill=(190, 205, 230, a), anchor='lm')
        d.text((x + 172, y + 98), val, font=F(52 if k != 'mail' else 36, 'Bold'), fill=WH + (a,), anchor='lm')
        if k == 'fr': chat_icon(d, x + W - 230, y + 72, 40, a)
        elif k == 'km': phone_icon(d, x + W - 230, y + 72, 40, a)
    q = ease((tt - 2.6) / .5); a = int(255 * q)
    if q > 0:
        chip(d, 1620, 'Enregistrez notre numéro dès maintenant', (247, 150, 0), a, 36)
        tc(d, 1730, 'Nous construisons. Nous équipons. Nous alimentons.', F(38, 'Bold'), GOLD, a)
        tc(d, 1795, 'Étude • Dimensionnement • Installation • Aux Comores', F(30, 'Medium'), MUTE, a)
    return im
RED = (235, 50, 60)
CT = ['Envoyez la liste', 'de vos appareils', 'on fait le calcul pour vous']
def heart(d, cx, cy, r, col, a):
    d.ellipse((cx - r, cy - r * .8, cx, cy + r * .2), fill=col + (a,)); d.ellipse((cx, cy - r * .8, cx + r, cy + r * .2), fill=col + (a,))
    d.polygon([(cx - r * .97, cy - r * .2), (cx + r * .97, cy - r * .2), (cx, cy + r * 1.05)], fill=col + (a,))
def share_icon(d, cx, cy, r, a):
    pts = [(cx + r * .55, cy - r * .55), (cx - r * .55, cy), (cx + r * .55, cy + r * .55)]
    d.line([pts[0], pts[1], pts[2]], fill=WH + (a,), width=max(4, int(r * .14)))
    for x, y in pts: d.ellipse((x - r * .24, y - r * .24, x + r * .24, y + r * .24), fill=WH + (a,))
def s_sub(tt, dur):
    im = bg(tt, (235, 60, 80)); d = ImageDraw.Draw(im, 'RGBA')
    q = ease(tt / .6); L = logo(700); L = with_alpha(L.resize((int(L.width * 200 / L.height), 200)), q); im.paste(L, (W // 2 - L.width // 2, 110), L); d = ImageDraw.Draw(im, 'RGBA')
    q = ease((tt - .2) / .5); tc(d, 400, 'Pas encore abonné ?', F(70, 'Bold'), WH, 255 * q)
    # subscribe button with tap
    qb = pop(tt, .6); tap = clamp01((tt - 2.4) / .25); done = tt > 2.55
    if qb > 0:
        bw, bh = 760 * min(qb, 1.1), 170 * min(qb, 1.1); by = 600; sc = 1 - .06 * math.sin(math.pi * tap)
        bw *= sc; bh *= sc; col = (90, 100, 120) if done else RED
        sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle((W / 2 - bw / 2, by - bh / 2 + 18, W / 2 + bw / 2, by + bh / 2 + 28), 85, fill=150); sh = sh.filter(ImageFilter.GaussianBlur(22))
        im.paste(Image.new('RGB', (W, H), (0, 0, 0)), mask=sh); d = ImageDraw.Draw(im, 'RGBA')
        d.rounded_rectangle((W / 2 - bw / 2, by - bh / 2, W / 2 + bw / 2, by + bh / 2), 85, fill=col + (255,))
        if done:
            tc(d, by, 'ABONNÉ', F(70, 'Bold'), WH, 255, x=W / 2 - 40); cx0 = W / 2 + 170
            d.line([(cx0 - 26, by), (cx0 - 6, by + 22), (cx0 + 30, by - 24)], fill=WH + (255,), width=12)
        else: tc(d, by, 'S’ABONNER', F(70, 'Bold'), WH, 255)
        if 1.8 < tt < 3.2:  # finger tap
            fx, fy = W / 2 + 230, by + 40 + 60 * (1 - ease((tt - 1.8) / .5))
            d.ellipse((fx - 34, fy - 34, fx + 34, fy + 34), fill=(255, 255, 255, 230), outline=(0, 0, 0, 120), width=3)
            if tt > 2.4: rr = 40 + 120 * clamp01((tt - 2.4) / .5); d.ellipse((fx - rr, fy - rr, fx + rr, fy + rr), outline=(255, 255, 255, int(200 * (1 - clamp01((tt - 2.4) / .5)))), width=6)
    # like + share
    for i, (lab, st) in enumerate([('J’AIME', 3.4), ('PARTAGEZ', 4.4)]):
        qq = pop(tt, st)
        if qq <= 0: continue
        cx = W / 2 + (i * 2 - 1) * 230; cy = 900; r = 105 * min(qq, 1.15); a = 255
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(RED if i == 0 else (40, 150, 255)) + (a,))
        if i == 0: heart(d, cx, cy - 8, r * .45, WH, a)
        else: share_icon(d, cx, cy, r * .7, a)
        tc(d, cy + 160, lab, F(44, 'Bold'), WH, a, x=cx)
    q = ease((tt - 6.0) / .6)
    if q > 0:
        d.rounded_rectangle((70, 1180, W - 70, 1560), 40, fill=(255, 255, 255, int(24 * q)), outline=GOLD + (int(200 * q),), width=4)
        tc(d, 1260, 'Ici, des astuces chaque semaine', F(50, 'Bold'), WH, 255 * q)
        tc(d, 1335, 'pour comprendre le solaire', F(46, 'Medium'), WH, 255 * q); tc(d, 1395, 'et l’électricité', F(46, 'Medium'), WH, 255 * q)
    q2 = ease((tt - 10.2) / .5)
    if q2 > 0: neon(im, (W / 2, 1480), 'et ne plus vous faire avoir !', 58, GOLD, q2); d = ImageDraw.Draw(im, 'RGBA')
    q = ease((tt - 11.5) / .5)
    if q > 0:
        tc(d, 1640, 'TikTok @soifasolair  •  Facebook SoifaSolaïR Officiel', F(32, 'Medium'), MUTE, 255 * q)
        tc(d, 1690, 'YouTube @SoifaSolairBusiness', F(32, 'Medium'), MUTE, 255 * q)
    fo = clamp01((tt - (dur - .8)) / .8)
    if fo > 0: blk = Image.new('RGBA', (W, H), (0, 0, 0, int(255 * fo))); im.paste(blk, mask=blk)
    return im
FN = {'hook': s_hook, 'kw': s_kw, 'kva': s_kva, 'kwh': s_kwh, 'kit': s_kit, 'recap': s_recap, 'contact': s_contact, 'sub': s_sub}
LG = logo(500); LG = LG.resize((int(LG.width * 96 / LG.height), 96))
def subtitle(img, t):
    for a, b, g in SUBS:
        if a <= t < b:
            d = ImageDraw.Draw(img, 'RGBA'); u = ease((t - a) / .12); f = F(int(54 * (.9 + .1 * u)), 'Bold'); tw = d.textlength(g, font=f)
            d.rounded_rectangle((W / 2 - tw / 2 - 32, 1800, W / 2 + tw / 2 + 32, 1880), 20, fill=(0, 0, 0, int(150 * u)))
            d.text((W / 2, 1840), g, font=f, fill=(255, 255, 255, int(255 * u)), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0, int(200 * u))); return
def raw(i, t):
    a, b, k = SC[i]; tt = t - a; img = FN[k](tt, b - a)
    if k not in ('contact', 'sub'): img.paste(LG, (W - LG.width - 36, 36), LG)
    return img
def frame(t):
    i = max(j for j, s in enumerate(SC) if t >= s[0]); a = SC[i][0]; img = raw(i, t); tt = t - a
    if i > 0 and tt < .4:  # electric glitch slice transition
        prev = raw(i - 1, t); u = easeio(tt / .4); out = img.copy()
        for k in range(12):
            y0 = k * H // 12; y1 = (k + 1) * H // 12; sh = int((1 - u) * (W if k % 2 else -W) * (0.6 + 0.4 * ((k * 37) % 7) / 7))
            sl = prev.crop((0, y0, W, y1)) if abs(sh) > W * .3 else img.crop((0, y0, W, y1))
            out.paste(sl, (sh if abs(sh) > W * .3 else 0, y0))
        d = ImageDraw.Draw(out, 'RGBA'); d.rectangle((0, 0, W, H), fill=(255, 255, 255, int(90 * (1 - u))))
        img = out
    if SC[i][2] != 'contact': subtitle(img, t)
    return img
if __name__ == '__main__':
    out = sys.argv[1]; a0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0; a1 = float(sys.argv[3]) if len(sys.argv) > 3 else TOTAL
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for n in range(int(round(a0 * 30)), int(round(a1 * 30))): ff.stdin.write(frame(n / 30).convert('RGB').tobytes())
    ff.stdin.close(); ff.wait()
