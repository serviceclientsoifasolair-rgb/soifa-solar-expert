import sys, math, subprocess
sys.path.insert(0, '/home/claude/scripts')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import batt as B
from batt import *
_bat = B.battery
def battery(d, cx, cy, w, h, level, col, a=255, label=True, lw=7):
    _bat(d, cx, cy, w, h, level, col, a, label, lw)
    x0 = cx - w / 2 + lw + 12; d.rounded_rectangle((x0, cy - h / 2 + lw + 12, x0 + w * .12, cy + h / 2 - lw - 14), 8, fill=(255, 255, 255, int(a * .16)))
B.battery = battery
SC = [(0.0, 5.6, 'hook'), (5.6, 13.0, 'e1'), (13.0, 19.2, 'e2'), (19.2, 26.0, 'e3'), (26.0, 35.2, 'signs'), (35.2, 41.8, 'sol'), (41.8, 55.4, 'why'), (55.4, 66.0, 'contact')]
TOTAL = 66.0
VO = [(0.4, 4.8, "Votre batterie solaire s'use trop vite ? SoifaSolaïR vous dévoile trois erreurs à éviter."),
      (6.0, 6.8, "Erreur numéro un : la vider complètement chaque nuit. Une décharge trop profonde réduit sa durée de vie."),
      (13.4, 5.6, "Erreur numéro deux : l'installer dans un endroit chaud, sans aération. La chaleur l'abîme."),
      (19.6, 6.1, "Erreur numéro trois : mélanger une batterie neuve avec une batterie usée. La plus faible fatigue les autres."),
      (26.4, 8.4, "Les signes qui doivent vous alerter : moins d'autonomie, une batterie qui chauffe, ou qui gonfle. Dans ce cas, faites appel à un professionnel."),
      (35.6, 6.0, "La solution : un système bien dimensionné, installé par des professionnels. C'est notre métier."),
      (42.1, 6.6, "SoifaSolaïR étudie, dimensionne et installe votre système solaire, clé en main, aux Comores."),
      (49.1, 5.4, "Vous êtes en France ? Nous gérons votre projet à distance, de l'étude jusqu'à l'installation.")]
def chunks():
    out = []
    for s, dur, txt in VO:
        words = txt.split(); groups = []; cur = []
        for w_ in words:
            cur.append(w_)
            if len(' '.join(cur)) > 22 or w_.endswith(('.', '?', ':', ',')): groups.append(' '.join(cur)); cur = []
        if cur: groups.append(' '.join(cur))
        tot = sum(len(g) for g in groups); t = s
        for g in groups:
            dd = dur * len(g) / tot; out.append((t, t + dd, g)); t += dd
    return out
SUBS = chunks()
def subtitle(img, t):
    for a, b, g in SUBS:
        if a <= t < b:
            d = ImageDraw.Draw(img, 'RGBA'); u = ease((t - a) / .12)
            f = F(int(36 * (.9 + .1 * u)), 'Bold'); tw = d.textlength(g, font=f)
            d.rounded_rectangle((W / 2 - tw / 2 - 22, 1196, W / 2 + tw / 2 + 22, 1252), 14, fill=(0, 0, 0, int(140 * u)))
            d.text((W / 2, 1224), g, font=f, fill=(255, 255, 255, int(255 * u)), anchor='mm', stroke_width=2, stroke_fill=(0, 0, 0, int(200 * u)))
            return
def flag_fr(img, x, y, w=64, h=44):
    f = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(f)
    for i, c in enumerate([(0, 85, 164), (255, 255, 255), (239, 65, 53)]): d.rectangle((i * w / 3, 0, (i + 1) * w / 3, h), fill=c)
    _paste_round(img, f, x, y)
def _km_hd():
    S = 4; L, Hh = 1000 * S, 600 * S; f = Image.new('RGB', (L, Hh)); d = ImageDraw.Draw(f)
    for i, c in enumerate([(255, 198, 30), (255, 255, 255), (206, 17, 38), (58, 117, 196)]): d.rectangle((0, i * Hh / 4, L, (i + 1) * Hh / 4), fill=c)
    G = (61, 142, 51); d.polygon([(0, 0), (L / 2, Hh / 2), (0, Hh)], fill=G)
    cx, r1, cx2, r2, cy = 150 * S, 125 * S, 190 * S, 112 * S, 300 * S
    d.ellipse((cx - r1, cy - r1, cx + r1, cy + r1), fill=(255, 255, 255)); d.ellipse((cx2 - r2, cy - r2, cx2 + r2, cy + r2), fill=G)
    tipx = (r1 ** 2 - r2 ** 2 + cx2 ** 2 - cx ** 2) / (2 * (cx2 - cx))
    for k in (-1.5, -.5, .5, 1.5):
        sx, sy, R = tipx, cy + k * 62 * S, 25 * S
        pts = [(sx + (R if j % 2 == 0 else R * .382) * math.sin(math.pi * j / 5), sy - (R if j % 2 == 0 else R * .382) * math.cos(math.pi * j / 5)) for j in range(10)]
        d.polygon(pts, fill=(255, 255, 255))
    return f
KM_HD = _km_hd()
def flag_km(img, x, y, w=74, h=44):
    _paste_round(img, KM_HD.resize((w, h), Image.LANCZOS).convert('RGBA'), x, y)
def _paste_round(img, f, x, y):
    m = Image.new('L', f.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, f.width - 1, f.height - 1), 8, fill=255)
    sh = Image.new('RGBA', (f.width + 8, f.height + 8), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((4, 6, f.width + 4, f.height + 6), 8, fill=(0, 0, 0, 70))
    img.paste(sh, (int(x) - 4, int(y) - 4), sh.filter(ImageFilter.GaussianBlur(3))); img.paste(f, (int(x), int(y)), m)
def chat_icon(d, cx, cy, r, a=255):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(37, 211, 102, a))
    br = r * .62; d.ellipse((cx - br, cy - br, cx + br, cy + br), outline=(255, 255, 255, a), width=max(3, int(r * .1)))
    d.polygon([(cx - br * .75, cy + br * .55), (cx - br * 1.05, cy + br * 1.1), (cx - br * .2, cy + br * .92)], fill=(255, 255, 255, a))
    # handset
    d.rounded_rectangle((cx - br * .45, cy - br * .45, cx - br * .15, cy - br * .05), 4, fill=(255, 255, 255, a))
    d.rounded_rectangle((cx + br * .1, cy + br * .1, cx + br * .45, cy + br * .4), 4, fill=(255, 255, 255, a))
    d.line([(cx - br * .3, cy - br * .1), (cx + br * .15, cy + br * .3)], fill=(255, 255, 255, a), width=max(3, int(r * .12)))
def mail_icon(d, cx, cy, r, a=255):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(234, 88, 60, a))
    d.rounded_rectangle((cx - r * .55, cy - r * .38, cx + r * .55, cy + r * .38), 5, outline=(255, 255, 255, a), width=4)
    d.line([(cx - r * .55, cy - r * .35), (cx, cy + r * .08), (cx + r * .55, cy - r * .35)], fill=(255, 255, 255, a), width=4)
def glass(img, box, a=1.0, r=28):
    x0, y0, x1, y1 = map(int, box)
    reg = img.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(14))
    m = Image.new('L', reg.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, reg.width - 1, reg.height - 1), r, fill=int(255 * a)); img.paste(reg, (x0, y0), m)
    d = ImageDraw.Draw(img, 'RGBA'); d.rounded_rectangle(box, r, fill=(255, 255, 255, int(34 * a)), outline=(255, 255, 255, int(90 * a)), width=2)
def sweep(img, box, t, period=2.6, a=1.0, mask=None):
    x0, y0, x1, y1 = map(int, box); u = (t % period) / period * 1.8 - .4
    band = Image.new('L', (x1 - x0, y1 - y0), 0); dd = ImageDraw.Draw(band); cx = (x1 - x0) * u
    dd.polygon([(cx - 60, 0), (cx, 0), (cx - 120, y1 - y0), (cx - 180, y1 - y0)], fill=int(90 * a)); band = band.filter(ImageFilter.GaussianBlur(10))
    if mask is not None: band = ImageChops.multiply(band, mask.resize(band.size))
    wh = Image.new('RGB', band.size, (255, 255, 255)); img.paste(wh, (x0, y0), band)
def icon(d, kind, cx, cy, a):
    c = (255, 255, 255, a)
    if kind == 'plan':
        d.rounded_rectangle((cx - 30, cy - 38, cx + 30, cy + 38), 6, outline=c, width=4); d.rectangle((cx - 14, cy - 44, cx + 14, cy - 32), fill=c)
        for k in range(3): d.line([(cx - 18, cy - 14 + k * 16), (cx + 18, cy - 14 + k * 16)], fill=c, width=3)
    elif kind == 'key':
        d.ellipse((cx - 34, cy - 22, cx + 2, cy + 14), outline=c, width=6); d.line([(cx, cy - 4), (cx + 36, cy - 4)], fill=c, width=7)
        d.line([(cx + 22, cy - 4), (cx + 22, cy + 12)], fill=c, width=6); d.line([(cx + 34, cy - 4), (cx + 34, cy + 10)], fill=c, width=6)
    elif kind == 'panel':
        d.polygon([(cx - 40, cy + 24), (cx - 24, cy - 26), (cx + 40, cy - 26), (cx + 24, cy + 24)], outline=c, width=4)
        d.line([(cx - 32, cy), (cx + 32, cy)], fill=c, width=3); d.line([(cx, cy - 26), (cx, cy + 24)], fill=c, width=3); d.line([(cx, cy + 24), (cx, cy + 40)], fill=c, width=4)
    elif kind == 'link':
        d.ellipse((cx - 40, cy - 22, cx - 4, cy + 14), outline=c, width=5); d.ellipse((cx + 4, cy - 14, cx + 40, cy + 22), outline=c, width=5)
        d.line([(cx - 22, cy - 4), (cx + 22, cy + 4)], fill=c, width=5)
def s_why(tt, dur):
    if tt > 6.9:
        u = clamp01((tt - 6.9) / .4); A = s_why(6.89, dur); Bm = s_diaspora(tt - 6.9)
        return Image.blend(A, Bm, easeio(u)) if u < 1 else Bm
    im = bg(tt); d = ImageDraw.Draw(im, 'RGBA')
    q = ease(tt / .5); text_c(d, 200, 'POURQUOI', F(34, 'Medium'), GOLD, int(255 * q)); text_c(d, 255, 'SOIFASOLAÏR ?', F(60, 'Bold'), WHITE, int(255 * q))
    tiles = [('plan', 'Étude &', 'dimensionnement', (35, 110, 220)), ('key', 'Installation', 'clé en main', (230, 120, 20)),
             ('panel', 'Équipements', 'professionnels', (40, 160, 90)), ('link', 'Suivi France', '↔ Comores', (150, 70, 200))]
    for i, (k, l1, l2, col) in enumerate(tiles):
        qq = ease((tt - .5 - i * .35) / .5)
        if qq <= 0: continue
        x = 60 + (i % 2) * 310; y = 350 + (i // 2) * 330 + int(60 * (1 - qq)); box = (x, y, x + 290, y + 300)
        glass(im, box, qq); d = ImageDraw.Draw(im, 'RGBA'); a = int(255 * qq)
        d.ellipse((x + 145 - 62, y + 40, x + 145 + 62, y + 164), fill=col + (a,)); icon(d, k, x + 145, y + 102, a)
        text_c(d, y + 205, l1, F(28, 'Bold'), WHITE, a, x=x + 145); text_c(d, y + 243, l2.replace('↔', '-'), F(26, 'Medium'), (215, 228, 245), a, x=x + 145)
    q = ease((tt - 2.4) / .6); text_c(d, 1060, 'Nous construisons. Nous équipons. Nous alimentons.', F(25, 'Medium'), GOLD, int(255 * q))
    return im
def s_signs(tt, dur):
    im = bg(tt); d = ImageDraw.Draw(im, 'RGBA')
    q = ease(tt / .45); chip(d, 210, "LES SIGNES D'ALERTE", ORANGE, int(255 * q), size=34)
    items = [('auto', "Moins d'autonomie", 'elle tient moins longtemps', 1.2), ('heat', 'Elle chauffe', 'anormalement', 3.0), ('swell', 'Elle gonfle', 'le boîtier se déforme', 4.0)]
    for i, (k, t1, t2, st) in enumerate(items):
        qq = ease((tt - st) / .5)
        if qq <= 0: continue
        y = 320 + i * 220; x = 60 + int(-90 * (1 - qq)); box = (x, y, x + W - 120, y + 190)
        glass(im, box, qq, 30); d = ImageDraw.Draw(im, 'RGBA'); a = int(255 * qq); cx, cy = x + 110, y + 95
        d.ellipse((cx - 70, cy - 70, cx + 70, cy + 70), fill=(255, 255, 255, int(22 * qq)), outline=ORANGE + (a,), width=4)
        if k == 'auto':
            lv = 1 - .8 * easeio((tt - st) / 1.5); battery(d, cx - 12, cy, 52, 84, lv, level_col(lv), a, False, 4)
            d.line([(cx + 30, cy - 26), (cx + 30, cy + 24)], fill=RED + (a,), width=6); d.polygon([(cx + 18, cy + 18), (cx + 42, cy + 18), (cx + 30, cy + 36)], fill=RED + (a,))
        elif k == 'heat':
            battery(d, cx - 14, cy + 4, 52, 84, .7, GOLD, a, False, 4)
            for j in range(3):
                xx = cx + 22 + j * 0; ph = tt * 6 + j * 2
                d.line([(cx - 30 + j * 16 + 6 * math.sin(ph + m * .7), cy - 48 - m * 4) for m in range(6)], fill=(255, 110, 60, a), width=4)
        else:
            sw = 1 + .25 * (.5 + .5 * math.sin(tt * 3))
            d.rounded_rectangle((cx - 13, cy - 50, cx + 13, cy - 40), 4, fill=(230, 236, 245, a))
            d.ellipse((cx - 32 * sw, cy - 42, cx + 32 * sw, cy + 46), outline=(230, 236, 245, a), width=5, fill=(229, 57, 53, int(120 * qq)))
        d.text((x + 210, y + 75), t1, font=F(36, 'Bold'), fill=(255, 255, 255, a), anchor='lm')
        d.text((x + 210, y + 122), t2, font=F(26, 'Medium'), fill=(200, 218, 240, a), anchor='lm')
    q = ease((tt - 5.6) / .5)
    if q > 0:
        a = int(255 * q); f = F(32, 'Bold'); txt = 'Faites appel à un professionnel'; tw = d.textlength(txt, font=f)
        d.rounded_rectangle((W / 2 - tw / 2 - 40, 1010, W / 2 + tw / 2 + 40, 1090), 40, fill=RED + (a,))
        d.text((W / 2, 1050), txt, font=f, fill=(255, 255, 255, a), anchor='mm')
    return im
def s_diaspora(tt):
    im = bg(tt, (40, 20, 90, 40)); d = ImageDraw.Draw(im, 'RGBA'); q = ease(tt / .5); a = int(255 * q)
    text_c(d, 230, 'Vous êtes en France ?', F(50, 'Bold'), WHITE, a)
    # flags + plane arc
    flag_fr(im, 130, 420, 150, 100); flag_km(im, W - 288, 420, 166, 100); d = ImageDraw.Draw(im, 'RGBA')
    text_c(d, 560, 'France', F(26, 'Medium'), (210, 225, 245), a, x=205); text_c(d, 560, 'Comores', F(26, 'Medium'), (210, 225, 245), a, x=W - 205)
    pts = [(205 + (W - 410) * u, 400 - 150 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 40)]
    n = int(40 * clamp01((tt - .3) / 1.2))
    for j in range(0, max(n - 1, 0), 2): d.line([pts[j], pts[j + 1]], fill=(255, 255, 255, 200), width=4)
    if n > 1:
        px, py = pts[n - 1]; d.ellipse((px - 14, py - 14, px + 14, py + 14), fill=GOLD + (a,))
    q2 = ease((tt - .8) / .5); a2 = int(255 * q2)
    glass(im, (60, 650, W - 60, 930), q2, 30); d = ImageDraw.Draw(im, 'RGBA')
    text_c(d, 720, 'Nous gérons votre projet', F(38, 'Bold'), WHITE, a2); text_c(d, 772, 'à distance', F(38, 'Bold'), GOLD, a2)
    steps = ['Étude', 'Plan', 'Installation']
    for j, st in enumerate(steps):
        qq = ease((tt - 1.6 - j * .4) / .4); xx = 110 + j * 165
        if qq > 0:
            d.ellipse((xx - 22, 840 - 22, xx + 22, 840 + 22), fill=GREEN + (int(255 * qq),)); d.line([(xx - 9, 840), (xx - 2, 848), (xx + 10, 832)], fill=(255, 255, 255, int(255 * qq)), width=5)
            d.text((xx + 32, 840), st, font=F(26, 'Bold'), fill=(255, 255, 255, int(255 * qq)), anchor='lm')
    return im
def s_contact(tt, dur):
    im = bg(tt, (0, 60, 40, 40)); d = ImageDraw.Draw(im, 'RGBA')
    # radial glow
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse((W / 2 - 380, 40, W / 2 + 380, 600), fill=90); g = g.filter(ImageFilter.GaussianBlur(90))
    im.paste(Image.new('RGB', (W, H), (60, 140, 255)), mask=g); d = ImageDraw.Draw(im, 'RGBA')
    q = ease(tt / .7); L = with_alpha(logo(int(330 * (.8 + .2 * q))), q); lx, ly = W // 2 - L.width // 2, 175 - L.height // 2
    im.paste(L, (lx, ly), L); sweep(im, (lx, ly, lx + L.width, ly + L.height), tt, 3.0, q, L.split()[3]); d = ImageDraw.Draw(im, 'RGBA')
    q = ease((tt - .3) / .5); text_c(d, 340, 'Un projet ? Une question ?', F(44, 'Bold'), WHITE, int(255 * q))
    text_c(d, 395, "On s'occupe de tout.", F(36, 'Medium'), GOLD, int(255 * q))
    # CTA button
    qb = ease((tt - .8) / .5); pulse = 1 + .03 * math.sin(tt * 5) * (tt > 1.4); bw, bh = 610 * pulse, 100 * pulse; by = 500
    if qb > 0:
        sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle((W / 2 - bw / 2, by - bh / 2 + 10, W / 2 + bw / 2, by + bh / 2 + 16), 48, fill=int(160 * qb)); sh = sh.filter(ImageFilter.GaussianBlur(16))
        im.paste(Image.new('RGB', (W, H), (10, 80, 40)), mask=sh); d = ImageDraw.Draw(im, 'RGBA')
        d.rounded_rectangle((W / 2 - bw / 2, by - bh / 2, W / 2 + bw / 2, by + bh / 2), 48, fill=(37, 190, 95, int(255 * qb)))
        chat_icon(d, W / 2 - bw / 2 + 58, by, 34, int(255 * qb))
        d.text((W / 2 + 46, by), 'ÉCRIVEZ-NOUS SUR WHATSAPP', font=F(28, 'Bold'), fill=(255, 255, 255, int(255 * qb)), anchor='mm')
        bm = Image.new('L', (int(bw), int(bh)), 0); ImageDraw.Draw(bm).rounded_rectangle((0, 0, int(bw) - 1, int(bh) - 1), 48, fill=255)
        sweep(im, (int(W / 2 - bw / 2), int(by - bh / 2), int(W / 2 - bw / 2) + int(bw), int(by - bh / 2) + int(bh)), tt, 2.2, qb, bm); d = ImageDraw.Draw(im, 'RGBA')
        # tap ripple
        rt = (tt - 1.6) % 2.2
        if tt > 1.6 and rt < .9:
            rr = 20 + 70 * rt; d.ellipse((W / 2 + 180 - rr, by - rr, W / 2 + 180 + rr, by + rr), outline=(255, 255, 255, int(200 * (1 - rt / .9))), width=4)
    rows = [('fr', 'WhatsApp France', '+33 7 45 01 69 13'), ('km', 'Comores', '+269 487 10 26'), ('km', 'Comores', '+269 337 07 33'), ('mail', 'E-mail', 'serviceclientsoifasolair@gmail.com')]
    for i, (k, lab, val) in enumerate(rows):
        qq = ease((tt - 1.3 - i * .25) / .5)
        if qq <= 0: continue
        y = 610 + i * 112; x = 50 + int(80 * (1 - qq)); box = (x, y, x + W - 100, y + 96)
        glass(im, box, qq, 24); d = ImageDraw.Draw(im, 'RGBA'); a = int(255 * qq)
        if k == 'fr': flag_fr(im, x + 22, y + 26)
        elif k == 'km': flag_km(im, x + 22, y + 26)
        else: mail_icon(d, x + 54, y + 48, 30, a)
        d = ImageDraw.Draw(im, 'RGBA')
        if k == 'mail':
            d.text((x + 104, y + 30), lab, font=F(20, 'Medium'), fill=(190, 210, 235, a), anchor='lm'); d.text((x + 104, y + 64), val, font=F(25, 'Bold'), fill=(255, 255, 255, a), anchor='lm')
        else:
            d.text((x + 104, y + 30), lab, font=F(20, 'Medium'), fill=(190, 210, 235, a), anchor='lm'); d.text((x + 104, y + 64), val, font=F(34, 'Bold'), fill=(255, 255, 255, a), anchor='lm')
            chat_icon(d, x + W - 100 - 50, y + 48, 26, a)
    q = ease((tt - 2.6) / .5); a = int(255 * q)
    chip(d, 1085, 'Enregistrez notre numéro dès maintenant', ORANGE, a, size=26)
    text_c(d, 1160, 'Étude • Dimensionnement • Installation • Suivi', F(23, 'Medium'), (210, 225, 245), a)
    text_c(d, 1205, 'SOIFASOLAÏR — Comores • France', F(24, 'Bold'), GOLD, a)
    fo = clamp01((tt - (dur - .8)) / .8)
    if fo > 0: blk = Image.new('RGBA', (W, H), (0, 0, 0, int(255 * fo))); im.paste(blk, mask=blk)
    return im
def s_hook2(tt, dur):
    im = s_hook(tt, dur)
    q = ease((tt - .1) / .4) * (1 - clamp01((tt - 3.0) / .5))
    if q > 0:
        d = ImageDraw.Draw(im, 'RGBA'); box = (W / 2 - 260, 100, W / 2 + 260, 200)
        d.rounded_rectangle(box, 50, fill=(255, 255, 255, int(240 * q)))
        L = logo(400); L = with_alpha(L.resize((int(L.width * 80 / L.height), 80)), q)
        im.paste(L, (int(W / 2 - 245), 110), L); d = ImageDraw.Draw(im, 'RGBA')
        d.text((W / 2 + 25 + L.width / 2 - 60, 150), 'PRÉSENTE', font=F(30, 'Bold'), fill=NAVY + (int(255 * q),), anchor='mm')
        bm = Image.new('L', (520, 100), 0); ImageDraw.Draw(bm).rounded_rectangle((0, 0, 519, 99), 50, fill=255)
        sweep(im, tuple(map(int, box)), tt, 2.0, q, bm)
    return im
FN = {'signs': s_signs, 'hook': s_hook2, 'e1': s_e1, 'e2': s_e2, 'e3': s_e3, 'sol': s_sol, 'why': s_why, 'contact': s_contact}
VIG = Image.new('L', (W, H), 0); ImageDraw.Draw(VIG).ellipse((-260, -200, W + 260, H + 200), fill=255); VIG = VIG.filter(ImageFilter.GaussianBlur(120))
def post(img, k, tt, dur):
    z = 1 + .03 * tt / dur
    if k not in ('contact',):
        img = img.resize((int(W * z), int(H * z)), Image.BICUBIC).crop((int(W * (z - 1) / 2), int(H * (z - 1) / 2), int(W * (z - 1) / 2) + W, int(H * (z - 1) / 2) + H))
    sm = img.resize((W // 4, H // 4), Image.BILINEAR); br = sm.convert('L').point(lambda v: 255 if v > 200 else 0)
    glow = Image.composite(sm, Image.new('RGB', sm.size), br).filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)
    img = Image.blend(img, ImageChops.screen(img, glow), .45)
    img = Image.composite(img, Image.new('RGB', (W, H), (0, 0, 0)), VIG.point(lambda v: 150 + v * 105 // 255))
    return img
def raw(i, t):
    a, b, k = SC[i]; img = FN[k](t - a, b - a)
    if k not in ('contact', 'why') and not (k == 'hook' and t < 3.4): corner_logo(img)
    return post(img, k, t - a, b - a)
def frame(t):
    i = max(j for j, s in enumerate(SC) if t >= s[0]); a = SC[i][0]; img = raw(i, t); tt = t - a
    if i > 0 and tt < .4:
        prev = raw(i - 1, t); u = easeio(tt / .4)
        m = Image.linear_gradient('L').rotate(90).resize((W, H)).point(lambda v: 255 if v < 255 * u * 1.15 - 20 else 0)
        img = Image.composite(img, prev, m); dd = ImageDraw.Draw(img, 'RGBA'); xx = int(W * u)
        for k_, al in ((14, 60), (6, 200)): dd.rectangle((xx - k_, 0, xx + k_, H), fill=(255, 220, 140, al))
    if SC[i][2] != 'contact': subtitle(img, t)
    return img
if __name__ == '__main__':
    out = sys.argv[1]; a0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0; a1 = float(sys.argv[3]) if len(sys.argv) > 3 else TOTAL
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for n in range(int(round(a0 * 30)), int(round(a1 * 30))): ff.stdin.write(frame(n / 30).convert('RGB').tobytes())
    ff.stdin.close(); ff.wait()
