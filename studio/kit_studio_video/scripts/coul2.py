import sys, math, subprocess
sys.path.insert(0, '/home/claude/scripts')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import coul as C
from coul import W, H, FPS, NV, CY, WH, OR, RED, OK, SOFT, AN, DM, MO, cl, ease, eio, pop, glow, brackets, BG, PAN
SITE = 'www.soifasolair.com'
WA = (37, 211, 102); GOLD = (255, 196, 60)
FILES = ['i0', 'c1', 'c2', 'e1', 'r1', 'c3', 'e2', 'c4', 'c5', 'e3', 'b1', 's1', 'c6', 'c7', 'k1', 'e4', 'c8']
TXT = ["SoifaSolaïR vous ouvre les portes de l'usine.", C.TXT[0], C.TXT[1], C.TXT[2],
       "Ici, les machines déplacent et positionnent chaque élément, avec précision.", C.TXT[3], C.TXT[4], C.TXT[5], C.TXT[6], C.TXT[7],
       "Pour vous, ça veut dire une autonomie fiable, moins de pannes, et la tranquillité au quotidien.",
       "Et avant de vous proposer une batterie, nous étudions votre besoin réel. La bonne taille… pas plus, pas moins.",
       C.TXT[8], C.TXT[9], "Notre présence remplace votre absence. 100 % confiance.", C.TXT[10], C.TXT[11]]
D = [C.dur(f'/home/claude/coul/vo/{f}.wav') for f in FILES]
VO = []; t = 1.7
for i in range(len(FILES)): VO.append((t, D[i])); t += D[i] + 1.3
TOTAL = round(t + .9, 2)
SCL = [('intro', 0), ('hook', 1), ('cells', 2), ('equil', 3), ('robot', 4), ('bms', 5), ('danger', 6), ('assemb', 7), ('ctrl', 8), ('benefit', 10), ('sizing', 11), ('msg', 12), ('cta', 13), ('sub', 16)]
SC = []
for k, (n, li) in enumerate(SCL):
    a = 0 if k == 0 else VO[li][0] - .45; b = (VO[SCL[k + 1][1]][0] - .45) if k + 1 < len(SCL) else TOTAL
    SC.append((a, b, n))
# sous-titres
CH = []
for (st, d), s in zip(VO, TXT):
    parts = []; cur = ''
    for w in s.split(' '):
        if len(cur) + len(w) > 34 and cur: parts.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
        if cur.endswith(('.', '?', '…', ',')) and len(cur) > 16: parts.append(cur); cur = ''
    if cur: parts.append(cur)
    tot = sum(len(p) for p in parts); x = st
    for p in parts: dd = d * len(p) / tot; CH.append((x, x + dd, p)); x += dd
C.CH = CH
REMAP = {'[03] / BMS': '[04] / BMS', '[04] / SÉCURITÉ': '[05] / SÉCURITÉ', '[05] / ASSEMBLAGE': '[06] / ASSEMBLAGE', '[06] / CONTRÔLE': '[07] / CONTRÔLE'}
_h = C.header
C.header = lambda d, tt, code, title: _h(d, tt, REMAP.get(code, code), title)
import kw as K
LG = K.LG
def logo(scale, a=1.0):
    lg = LG.resize((int(LG.width * scale), int(LG.height * scale)), Image.LANCZOS)
    if a < 1: al = np.asarray(lg.split()[3]).astype(np.float32) * a; lg.putalpha(Image.fromarray(al.astype(np.uint8)))
    return lg
def tracked(d, xy, s, f, fill, tr):
    w = sum(d.textlength(c, font=f) for c in s) + tr * (len(s) - 1); x = xy[0] - w / 2
    for c in s: d.text((x, xy[1]), c, font=f, fill=fill, anchor='lm'); x += d.textlength(c, font=f) + tr
RNG = np.random.default_rng(4); PART = [(RNG.uniform(0, W), RNG.uniform(0, H), RNG.uniform(1, 3), RNG.uniform(.2, 1), RNG.uniform(0, 6)) for _ in range(90)]
# ---------------- INTRO DE MARQUE ----------------
def s_intro(tt, dur):
    img = Image.new('RGB', (W, H), (3, 7, 16)); cx, cy = W / 2, 820
    # rayons de soleil tournants
    q = ease(tt / 1.0); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for k in range(18):
        a0 = k * 2 * math.pi / 18 + tt * .15; L = 1400 * q
        p1 = (cx + math.cos(a0 - .05) * L, cy + math.sin(a0 - .05) * L); p2 = (cx + math.cos(a0 + .05) * L, cy + math.sin(a0 + .05) * L)
        ld.polygon([(cx, cy), p1, p2], fill=(255, 170, 40, int(38 * q)))
    img.paste(lay.filter(ImageFilter.GaussianBlur(14)), (0, 0), lay.filter(ImageFilter.GaussianBlur(14)))
    glow_l = Image.new('RGBA', (W, H), (0, 0, 0, 0)); r = 260 + 30 * math.sin(tt * 2)
    ImageDraw.Draw(glow_l).ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 150, 40, int(90 * q))); g = glow_l.filter(ImageFilter.GaussianBlur(90)); img.paste(g, (0, 0), g)
    d = ImageDraw.Draw(img, 'RGBA')
    for x, y, s, a, ph in PART:
        yy = (y - tt * 40 * s) % H; d.ellipse((x - s, yy - s, x + s, yy + s), fill=(255, 210, 140, int(140 * a * q)))
    # logo + reflet
    ql = pop(tt, .5, .8)
    if ql > 0:
        sc = 2.6 * (0.75 + .25 * min(ql, 1.05)); lg = logo(sc, min(1, ql)); x0, y0 = int(cx - lg.width / 2), int(cy - lg.height / 2)
        img.paste(lg, (x0, y0), lg)
        u = cl((tt - 1.4) / .9)
        if 0 < u < 1:
            band = Image.new('L', lg.size, 0); bd = ImageDraw.Draw(band); bx = -lg.width * .5 + lg.width * 2 * u
            bd.polygon([(bx, 0), (bx + 90, 0), (bx - 60, lg.height), (bx - 150, lg.height)], fill=200)
            band = Image.fromarray((np.asarray(band).astype(np.float32) * np.asarray(lg.split()[3]).astype(np.float32) / 255).astype(np.uint8))
            img.paste(Image.new('RGB', lg.size, (255, 255, 255)), (x0, y0), band)
    d = ImageDraw.Draw(img, 'RGBA'); q2 = ease((tt - 1.6) / .6)
    tracked(d, (cx, 1130), 'GROUPE SOIFASOLAÏR', MO(30), WH + (int(230 * q2),), 10)
    q3 = ease((tt - 2.3) / .6); d.line([(cx - 260 * q3, 1190), (cx + 260 * q3, 1190)], fill=GOLD + (200,), width=3)
    tracked(d, (cx, 1250), 'NOUS CONSTRUISONS · NOUS ÉQUIPONS · NOUS ALIMENTONS', DM(25, 700), (255, 220, 160, int(255 * q3)), 2)
    q4 = ease((tt - 3.1) / .6); d.text((cx, 1400 + 20 * (1 - q4)), "VOUS OUVRE LES PORTES DE L'USINE", font=AN(58), fill=WH + (int(255 * q4),), anchor='mm')
    return img
# ---------------- ROBOT ----------------
class Slow(C.Clip):
    def get(self, n):
        if self.p is None:
            cr = f"crop=iw*{self.crop[2]}:ih*{self.crop[3]}:iw*{self.crop[0]}:ih*{self.crop[1]}," if self.crop else ''
            vf = f"{cr}setpts=PTS/0.5,fps=30,scale={self.w}:{self.h}:force_original_aspect_ratio=increase,crop={self.w}:{self.h},format=rgb24"
            self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(self.st), '-i', self.f, '-vf', vf, '-an', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
        return super().get(n)
RB = None
def s_robot(tt, dur):
    global RB
    img = BG.copy(); d = ImageDraw.Draw(img, 'RGBA'); C.header(d, tt, '[03] / AUTOMATISATION', 'LA PRÉCISION')
    if RB is None: RB = Slow(C.B + 'b6337167-1000166732.mp4', 7.7, 1000, 860, crop=(0, .3, 1, .7))
    fr = RB.get(int(tt * FPS)); C.window(img, C.xray(fr, .3).convert('RGBA'), tt, 'BRAS ROBOTISÉ · LIGNE DE PRODUCTION'); d = ImageDraw.Draw(img, 'RGBA')
    q = C.panel(d, tt, 'TRAJECTOIRE · PRISE ET DÉPÔSE')
    # bras schématique 2 segments
    bx, by = PAN[0] + 500, PAN[3] - 60; L1, L2 = 170, 150; u = (math.sin(tt * 1.3) + 1) / 2
    tx = PAN[0] + 200 + 600 * u; ty = PAN[1] + 230 + 40 * math.sin(tt * 2.6)
    dx, dy = tx - bx, ty - by; dd = min(L1 + L2 - 1, math.hypot(dx, dy)); a2 = math.acos(cl((dd * dd - L1 * L1 - L2 * L2) / (2 * L1 * L2)) * 2 - 1 if False else max(-1, min(1, (dd * dd - L1 * L1 - L2 * L2) / (2 * L1 * L2))))
    a1 = math.atan2(dy, dx) - math.atan2(L2 * math.sin(a2), L1 + L2 * math.cos(a2))
    j = (bx + L1 * math.cos(a1), by + L1 * math.sin(a1)); e = (j[0] + L2 * math.cos(a1 + a2), j[1] + L2 * math.sin(a1 + a2))
    A = int(255 * q)
    for k in range(9): xx = PAN[0] + 200 + 75 * k; d.line([(xx, PAN[1] + 300), (xx + 40, PAN[1] + 300)], fill=CY + (int(70 * q),), width=2)
    d.line([(PAN[0] + 200, PAN[1] + 230), (PAN[0] + 800, PAN[1] + 230)], fill=CY + (int(60 * q),), width=1)
    d.rectangle((bx - 60, by, bx + 60, by + 30), fill=CY + (int(120 * q),))
    d.line([(bx, by), j], fill=WH + (A,), width=14); d.line([j, e], fill=WH + (A,), width=11)
    for p in [(bx, by), j]: d.ellipse((p[0] - 14, p[1] - 14, p[0] + 14, p[1] + 14), fill=NV + (A,), outline=CY + (A,), width=4)
    d.rectangle((e[0] - 26, e[1] + 6, e[0] + 26, e[1] + 40), fill=OR + (A,)); glow(img, e, 10, CY, q); d = ImageDraw.Draw(img, 'RGBA')
    d.text((PAN[2] - 28, PAN[1] + 34), 'X %+05.0f  Y %+05.0f' % (tx - bx, by - ty), font=MO(22), fill=CY + (A,), anchor='rm')
    return img
# ---------------- BÉNÉFICES ----------------
def icon_battery(d, cx, cy, s, lv, a):
    d.rounded_rectangle((cx - s * .5, cy - s * .8, cx + s * .5, cy + s * .8), 12, outline=WH + (a,), width=6); d.rectangle((cx - s * .18, cy - s * .92, cx + s * .18, cy - s * .8), fill=WH + (a,))
    h = (s * 1.6 - 24) * lv; d.rectangle((cx - s * .5 + 12, cy + s * .8 - 12 - h, cx + s * .5 - 12, cy + s * .8 - 12), fill=OK + (a,))
def icon_shield(d, cx, cy, s, a):
    pts = [(cx, cy - s * .9), (cx + s * .75, cy - s * .55), (cx + s * .65, cy + s * .35), (cx, cy + s * .95), (cx - s * .65, cy + s * .35), (cx - s * .75, cy - s * .55)]
    d.polygon(pts, outline=WH + (a,), fill=CY + (int(a * .25),)); d.line(pts + [pts[0]], fill=WH + (a,), width=6)
    d.line([(cx - s * .3, cy), (cx - s * .05, cy + s * .28), (cx + s * .35, cy - s * .25)], fill=OK + (a,), width=10)
def icon_moon(d, cx, cy, s, a):
    d.ellipse((cx - s * .7, cy - s * .7, cx + s * .7, cy + s * .7), fill=GOLD + (a,)); d.ellipse((cx - s * .35, cy - s * .9, cx + s * .95, cy + s * .45), fill=(8, 20, 40, 255))
    for k, (x, y) in enumerate([(.6, -.6), (.85, .1), (.3, .7)]): r = 5 + 2 * math.sin(k + time_g * 4); d.ellipse((cx + x * s - r, cy + y * s - r, cx + x * s + r, cy + y * s + r), fill=WH + (a,))
time_g = 0
def s_benefit(tt, dur):
    global time_g; time_g = tt
    img = BG.copy(); d = ImageDraw.Draw(img, 'RGBA'); C.header(d, tt, '[08] / POUR VOUS', 'CE QUE ÇA CHANGE')
    items = [('AUTONOMIE', 'FIABLE', 1.0), ('MOINS DE', 'PANNES', 2.6), ('TRANQUILLITÉ', 'AU QUOTIDIEN', 3.8)]
    for i, (a_, b_, st) in enumerate(items):
        qi = pop(tt, st, .55)
        if qi <= 0: continue
        y = 470 + i * 400; s = min(qi, 1.06); A = int(255 * min(qi, 1)); x = 60 + int(-200 * (1 - min(qi, 1)))
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle((x, y - 160, W - 60, y + 160), 34, fill=(10, 26, 52, int(235 * min(qi, 1))), outline=CY + (A,), width=3)
        img.paste(lay, (0, 0), lay); d = ImageDraw.Draw(img, 'RGBA')
        # balayage brillant
        u = cl((tt - st - .2) / .7)
        if 0 < u < 1: sx = x + (W - 60 - x) * u; d.polygon([(sx, y - 160), (sx + 70, y - 160), (sx + 10, y + 160), (sx - 60, y + 160)], fill=(255, 255, 255, 30))
        ic = (x + 160, y)
        if i == 0: icon_battery(d, ic[0], ic[1], 110 * s, eio((tt - st) / 1.6), A)
        elif i == 1: icon_shield(d, ic[0], ic[1], 110 * s, A)
        else: icon_moon(d, ic[0], ic[1], 110 * s, A)
        d.text((x + 320, y - 40), a_, font=AN(76), fill=WH + (A,), anchor='lm'); d.text((x + 320, y + 50), b_, font=AN(76), fill=CY + (A,), anchor='lm')
    return img
# ---------------- BONNE TAILLE ----------------
def s_sizing(tt, dur):
    img = BG.copy(); d = ImageDraw.Draw(img, 'RGBA'); C.header(d, tt, '[09] / ÉTUDE', 'SUR MESURE')
    # besoin : appareils qui s'empilent
    apps = ['ÉCLAIRAGE', 'RÉFRIGÉRATEUR', 'TÉLÉVISION', 'VENTILATEUR', 'POMPE']
    q = ease(tt / .5); d.text((90, 390), 'VOTRE BESOIN RÉEL', font=MO(26), fill=CY + (int(255 * q),), anchor='lm')
    for i, s in enumerate(apps):
        qi = pop(tt, .4 + i * .35)
        if qi <= 0: continue
        y = 450 + i * 108; A = int(255 * min(qi, 1)); w = 240 + 70 * ((i * 37) % 4)
        d.rounded_rectangle((90, y, 90 + w * min(qi, 1), y + 84), 16, fill=(10, 30, 60, A), outline=CY + (A,), width=2)
        d.text((116, y + 42), s, font=DM(30, 700), fill=WH + (A,), anchor='lm')
    # sélecteur de capacité
    qb = ease((tt - 2.6) / .5); y0 = 1110; x0, x1 = 120, W - 120
    if qb > 0:
        d.text((90, y0 - 40), 'LA BATTERIE ADAPTÉE', font=MO(26), fill=CY + (int(255 * qb),), anchor='lm')
        zones = [('TROP PETITE', RED), ('LA BONNE', OK), ('TROP GRANDE', OR)]; zw = (x1 - x0) / 3
        for i, (s, col) in enumerate(zones):
            d.rounded_rectangle((x0 + i * zw + 6, y0, x0 + (i + 1) * zw - 6, y0 + 110), 18, fill=col + (int(60 * qb),), outline=col + (int(255 * qb),), width=3)
            d.text((x0 + (i + .5) * zw, y0 + 55), s, font=DM(28, 800), fill=WH + (int(255 * qb),), anchor='mm')
        u = (tt - 3.0); pos = .5 + (.42 * math.cos(u * 3.2) * math.exp(-u * .9) if u > 0 else .42)
        px = x0 + (x1 - x0) * pos; d.polygon([(px - 24, y0 + 150), (px + 24, y0 + 150), (px, y0 + 118)], fill=WH + (int(255 * qb),)); d.line([(px, y0 + 150), (px, y0 + 210)], fill=WH + (int(255 * qb),), width=5)
        qs = pop(tt, 5.3, .5)
        if qs > 0:
            s = min(qs, 1.1); lay = Image.new('RGBA', (640, 170), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            ld.rounded_rectangle((8, 8, 632, 162), 18, outline=OK + (255,), width=7); ld.text((320, 85), 'DIMENSIONNÉE POUR VOUS', font=AN(54), fill=OK + (255,), anchor='mm')
            lay = lay.resize((int(640 * s), int(170 * s))).rotate(-4, expand=True, resample=Image.BICUBIC); img.paste(lay, (int(W / 2 - lay.width / 2), 1400), lay)
    return img
# ---------------- CONTACTS ----------------
def ic_handset(d, cx, cy, s, col):
    d.arc((cx - s, cy - s, cx + s, cy + s), 200, 340, fill=col, width=int(s * .38))
    for ang in (200, 340):
        a = math.radians(ang); px, py = cx + math.cos(a) * s, cy + math.sin(a) * s; d.ellipse((px - s * .32, py - s * .32, px + s * .32, py + s * .32), fill=col)
def ic_wa(d, cx, cy, r, a):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WA + (a,)); d.ellipse((cx - r * .62, cy - r * .62, cx + r * .62, cy + r * .62), outline=(255, 255, 255, a), width=max(3, int(r * .12)))
    d.polygon([(cx - r * .55, cy + r * .35), (cx - r * .7, cy + r * .72), (cx - r * .25, cy + r * .58)], fill=(255, 255, 255, a)); ic_handset(d, cx, cy + r * .05, r * .3, (255, 255, 255, a))
def ic_phone(d, cx, cy, r, a):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(20, 120, 190, a)); ic_handset(d, cx, cy + r * .1, r * .45, (255, 255, 255, a))
def ic_mail(d, cx, cy, r, a):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(235, 90, 70, a)); w, h = r * .62, r * .42
    d.rectangle((cx - w, cy - h, cx + w, cy + h), outline=(255, 255, 255, a), width=max(3, int(r * .1))); d.line([(cx - w, cy - h), (cx, cy + h * .25), (cx + w, cy - h)], fill=(255, 255, 255, a), width=max(3, int(r * .1)))
def ic_web(d, cx, cy, r, a):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(90, 90, 200, a)); rr = r * .6
    d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(255, 255, 255, a), width=4); d.ellipse((cx - rr * .45, cy - rr, cx + rr * .45, cy + rr), outline=(255, 255, 255, a), width=3); d.line([(cx - rr, cy), (cx + rr, cy)], fill=(255, 255, 255, a), width=3)
def card(img, box, icon, label, value, st, tt, col, vfont):
    qi = pop(tt, st, .55)
    if qi <= 0: return
    x0, y0, x1, y1 = box; A = int(255 * min(qi, 1)); off = int(120 * (1 - min(qi, 1)))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle((x0 + off, y0, x1 + off, y1), 26, fill=(10, 24, 48, int(240 * min(qi, 1))), outline=col + (A,), width=3)
    u = cl((tt - st - .3) / .8)
    if 0 < u < 1: sx = x0 + (x1 - x0) * u; ld.polygon([(sx, y0 + 2), (sx + 60, y0 + 2), (sx + 20, y1 - 2), (sx - 40, y1 - 2)], fill=(255, 255, 255, 38))
    img.paste(lay, (0, 0), lay); d = ImageDraw.Draw(img, 'RGBA'); h = y1 - y0; cy = (y0 + y1) / 2
    icon(d, x0 + off + h * .5, cy, h * .32, A)
    d.text((x0 + off + h * .95, cy - h * .2), label, font=MO(22), fill=col + (A,), anchor='lm')
    n = int(len(value) * cl((tt - st - .2) / .7)); shown = value[:n]
    d.text((x0 + off + h * .95, cy + h * .14), shown, font=vfont, fill=WH + (A,), anchor='lm')
    if n < len(value) and int(tt * 6) % 2 == 0: d.text((x0 + off + h * .95 + d.textlength(shown, font=vfont) + 6, cy + h * .14), '|', font=vfont, fill=CY + (A,), anchor='lm')
def phone_mock(img, tt):
    q = ease(tt / .6); x0, y0, x1, y1 = 300, 330 + int(60 * (1 - q)), 780, 1000 + int(60 * (1 - q))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle((x0 - 6, y0 - 6, x1 + 6, y1 + 6), 56, fill=(30, 36, 48, int(255 * q))); ld.rounded_rectangle((x0 + 10, y0 + 10, x1 - 10, y1 - 10), 46, fill=(236, 229, 221, int(255 * q)))
    ld.rounded_rectangle((x0 + 10, y0 + 10, x1 - 10, y0 + 120), 46, fill=(7, 94, 84, int(255 * q))); ld.rectangle((x0 + 10, y0 + 70, x1 - 10, y0 + 120), fill=(7, 94, 84, int(255 * q)))
    img.paste(lay, (0, 0), lay)
    lg = logo(.45, q); img.paste(lg, (x0 + 34, y0 + 30), lg); d = ImageDraw.Draw(img, 'RGBA')
    d.text((x0 + 44 + lg.width, y0 + 56), 'SoifaSolaïR', font=DM(28, 700), fill=(255, 255, 255, int(255 * q)), anchor='lm'); d.text((x0 + 44 + lg.width, y0 + 90), 'en ligne', font=DM(20, 500), fill=(200, 240, 230, int(255 * q)), anchor='lm')
    def bubble(x, y, w, txt, me, a, tick=False):
        f = DM(25, 500); lines = txt.split('\n'); hh = 36 * len(lines) + 30
        if me: d.rounded_rectangle((x1 - 30 - w, y, x1 - 30, y + hh), 18, fill=(217, 253, 211, a)); bx = x1 - 30 - w + 18
        else: d.rounded_rectangle((x0 + 30, y, x0 + 30 + w, y + hh), 18, fill=(255, 255, 255, a)); bx = x0 + 48
        for k, l in enumerate(lines): d.text((bx, y + 32 + k * 36), l, font=f, fill=(30, 30, 30, a), anchor='lm')
        if tick:
            for o in (0, 9): tx = x1 - 70 + o; ty = y + hh - 18; d.line([(tx, ty), (tx + 5, ty + 6), (tx + 14, ty - 6)], fill=(52, 183, 241, a), width=3)
        return hh
    a1 = int(255 * ease((tt - 1.0) / .3))
    if a1 > 0: bubble(0, y0 + 170, 330, 'Bonjour, je voudrais\nun devis batterie', True, a1, True)
    if 1.6 < tt < 2.8:
        for k in range(3):
            yy = y0 + 340 + 6 * math.sin(tt * 10 + k); d.ellipse((x0 + 60 + k * 26 - 7, yy - 7, x0 + 60 + k * 26 + 7, yy + 7), fill=(150, 150, 150, 255))
    a2 = int(255 * ease((tt - 2.8) / .3))
    if a2 > 0: bubble(0, y0 + 310, 360, "Bonjour ! Réponse\nen moins de 24 h.\nNotre équipe s'en occupe.", False, a2)
    d.text(((x0 + x1) / 2, y1 + 28), 'illustration', font=MO(18), fill=SOFT + (int(150 * q),), anchor='mm')
def s_cta(tt, dur):
    img = BG.copy(); d = ImageDraw.Draw(img, 'RGBA'); q = ease(tt / .5)
    d.text((W / 2, 200), 'PARLONS DE', font=AN(80), fill=WH + (int(255 * q),), anchor='mm'); d.text((W / 2, 285), 'VOTRE PROJET', font=AN(80), fill=CY + (int(255 * q),), anchor='mm')
    phone_mock(img, tt)
    rows = [((60, 1070, 1020, 1190), ic_wa, 'WHATSAPP · DEVIS EN MOINS DE 24 H', '+33 7 45 01 69 13', WA, AN(54)),
            ((60, 1210, 532, 1320), ic_phone, 'COMORES', '+269 487 10 26', CY, AN(40)),
            ((548, 1210, 1020, 1320), ic_phone, 'COMORES', '+269 337 07 33', CY, AN(40)),
            ((60, 1340, 1020, 1450), ic_mail, 'E-MAIL', 'serviceclientsoifasolair@gmail.com', (235, 120, 100), DM(32, 700))]
    if SITE: rows.append(((60, 1470, 1020, 1570), ic_web, 'SITE OFFICIEL', SITE, (150, 150, 255), DM(34, 700)))
    for i, (box, ic, lab, val, col, f) in enumerate(rows): card(img, box, ic, lab, val, 3.6 + i * .45, tt, col, f)
    d = ImageDraw.Draw(img, 'RGBA')
    # bandeau signature
    k1 = VO[14][0] - SC[12][0]; e4 = VO[15][0] - SC[12][0]; yb = 1640 if not SITE else 1660
    if tt > k1 - .2:
        s = 'NOTRE PRÉSENCE REMPLACE VOTRE ABSENCE · 100 % CONFIANCE' if tt < e4 - .2 else 'NOUS CONSTRUISONS · NOUS ÉQUIPONS · NOUS ALIMENTONS'
        st = k1 - .2 if tt < e4 - .2 else e4 - .2; qq = ease((tt - st) / .4)
        d.rounded_rectangle((40, yb - 36, W - 40, yb + 36), 36, fill=OR + (int(235 * qq),)); f = DM(27, 800)
        d.text((W / 2, yb), s, font=f, fill=WH + (int(255 * qq),), anchor='mm')
    return img
# ---------------- ABONNEMENT ----------------
def heart(d, cx, cy, s, col):
    d.ellipse((cx - s, cy - s * .7, cx, cy + s * .3), fill=col); d.ellipse((cx, cy - s * .7, cx + s, cy + s * .3), fill=col); d.polygon([(cx - s * .97, cy - s * .1), (cx + s * .97, cy - s * .1), (cx, cy + s * 1.05)], fill=col)
def cursor(d, x, y, a, press=False):
    s = .85 if press else 1.0; pts = [(0, 0), (0, 60), (16, 46), (28, 72), (40, 66), (28, 41), (48, 41)]
    d.polygon([(x + px * s, y + py * s) for px, py in pts], fill=(255, 255, 255, a), outline=(0, 0, 0, a))
def s_sub(tt, dur):
    img = BG.copy(); d = ImageDraw.Draw(img, 'RGBA')
    lg = logo(1.3); img.paste(lg, (int(W / 2 - lg.width / 2), 170), lg); d = ImageDraw.Draw(img, 'RGBA')
    q = ease(tt / .5); d.text((W / 2, 170 + lg.height + 60), "VOUS N'ÊTES PAS ENCORE ABONNÉ ?", font=AN(56), fill=WH + (int(255 * q),), anchor='mm')
    # 1) S'ABONNER avec curseur et cloche
    y1 = 720; clk = 1.3; done = tt > clk
    qb = pop(tt, .3)
    if qb > 0:
        s = min(qb, 1.05) * (0.94 if clk < tt < clk + .12 else 1); col = (90, 90, 100) if done else (230, 30, 40)
        d.rounded_rectangle((W / 2 - 300 * s, y1 - 70 * s, W / 2 + 300 * s, y1 + 70 * s), int(70 * s), fill=col + (255,))
        d.text((W / 2 + (10 if done else 0), y1), "ABONNÉ" if done else "S'ABONNER", font=AN(64 * min(s, 1)), fill=WH + (255,), anchor='mm')
        if done: cx_ = W / 2 + 150; d.line([(cx_ - 22, y1), (cx_ - 6, y1 + 18), (cx_ + 24, y1 - 20)], fill=WH + (255,), width=9)
        if done:
            sw = math.sin((tt - clk) * 14) * math.exp(-(tt - clk) * 2.5) * 25; bx, by = W / 2 - 190, y1
            lay = Image.new('RGBA', (120, 120), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            ld.pieslice((20, 20, 100, 100), 180, 360, fill=WH + (255,)); ld.rectangle((20, 60, 100, 85), fill=WH + (255,)); ld.ellipse((50, 85, 70, 105), fill=WH + (255,))
            lay = lay.rotate(sw, resample=Image.BICUBIC); img.paste(lay, (int(bx - 60), int(by - 60)), lay); d = ImageDraw.Draw(img, 'RGBA')
        if clk < tt < clk + .5:
            r = 40 + 300 * (tt - clk); d.ellipse((W / 2 - r, y1 - r * .4, W / 2 + r, y1 + r * .4), outline=(255, 255, 255, int(200 * (1 - (tt - clk) / .5))), width=4)
    # curseur
    if .5 < tt < 2.0:
        u = eio((tt - .5) / .7); x = W - 120 + (W / 2 + 120 - (W - 120)) * u; y = 1700 + (y1 + 10 - 1700) * u; cursor(d, x, y, 255, clk < tt < clk + .15)
    # 2) J'AIME : cœur + éclats
    y2 = 1010; ql = pop(tt, 2.2)
    if ql > 0:
        hp = pop(tt, 2.9, .4); s = 70 * (1 + .25 * math.sin(cl((tt - 2.9) / .4) * math.pi)) if tt > 2.9 else 70
        liked = tt > 2.9; d.rounded_rectangle((W / 2 - 300, y2 - 70, W / 2 + 300, y2 + 70), 70, fill=(255, 60, 100, 255) if liked else (40, 50, 70, 255))
        heart(d, W / 2 - 190, y2 - 5, s * .55, (255, 255, 255, 255)); d.text((W / 2 + 40, y2), "J'AIME", font=AN(64), fill=WH + (255,), anchor='mm')
        if 2.9 < tt < 3.9:
            u = (tt - 2.9);
            for k in range(14):
                a = k * 2 * math.pi / 14; r = 80 + 260 * ease(u); x, y = W / 2 - 190 + math.cos(a) * r, y2 + math.sin(a) * r * .7; rr = 10 * (1 - u)
                (heart(d, x, y, rr * 1.6, (255, 90, 130, int(255 * (1 - u)))) if k % 2 else d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=GOLD + (int(255 * (1 - u)),)))
    # 3) PARTAGER : avion en papier
    y3 = 1300; qs = pop(tt, 3.8)
    if qs > 0:
        d.rounded_rectangle((W / 2 - 300, y3 - 70, W / 2 + 300, y3 + 70), 70, fill=CY + (255,)); d.text((W / 2 + 40, y3), 'PARTAGER', font=AN(64), fill=NV + (255,), anchor='mm')
        u = cl((tt - 4.5) / 1.4); px = W / 2 - 190 + 700 * ease(u); py = y3 - 360 * ease(u) ** 1.5 + 0
        if u > 0:
            for k in range(14):
                v = u * k / 14; tx = W / 2 - 190 + 700 * ease(v); ty = y3 - 360 * ease(v) ** 1.5; d.ellipse((tx - 3, ty - 3, tx + 3, ty + 3), fill=WH + (160,))
        d.polygon([(px - 40, py + 20), (px + 40, py - 10), (px - 20, py - 30)], fill=WH + (255,)); d.polygon([(px - 40, py + 20), (px + 40, py - 10), (px - 10, py + 5)], fill=(200, 220, 235, 255))
    q2 = ease((tt - 5.0) / .6)
    d.text((W / 2, 1520), 'Ici, on vous apprend le solaire…', font=DM(42, 600), fill=WH + (int(255 * q2),), anchor='mm')
    d.text((W / 2, 1585), 'pour ne plus vous faire avoir.', font=DM(42, 700), fill=CY + (int(255 * q2),), anchor='mm')
    return img
FN = {'intro': s_intro, 'hook': C.s_hook, 'cells': C.s_cells, 'equil': C.s_equil, 'robot': s_robot, 'bms': C.s_bms, 'danger': C.s_danger, 'assemb': C.s_assemb,
      'ctrl': C.s_ctrl, 'benefit': s_benefit, 'sizing': s_sizing, 'msg': C.s_msg, 'cta': s_cta, 'sub': s_sub}
SLOGO = None
def raw(i, t):
    global SLOGO
    a, b, k = SC[i]; img = FN[k](t - a, b - a)
    if img.mode != 'RGB': img = img.convert('RGB')
    if k not in ('intro', 'msg', 'sub', 'cta'):
        if SLOGO is None: SLOGO = logo(.8)
        img.paste(SLOGO, (W - SLOGO.width - 40, 40), SLOGO)
    return img
def frame(t):
    i = max(j for j, s in enumerate(SC) if t >= s[0]); tt = t - SC[i][0]; img = raw(i, t)
    if i > 0 and tt < .4:
        prev = raw(i - 1, t); u = eio(tt / .4); y = int(H * u); m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rectangle((0, 0, W, y), fill=255)
        prev.paste(img, (0, 0), m); dd = ImageDraw.Draw(prev); dd.rectangle((0, y - 4, W, y + 4), fill=CY); img = prev; glow(img, (W / 2, y), 60, CY, .5)
    C.caption(img, t)
    return img.convert('RGB')
if __name__ == '__main__':
    out = sys.argv[1]; a0 = float(sys.argv[2]); a1 = min(float(sys.argv[3]), TOTAL)
    if out.endswith('.png'): frame(a0).save(out); sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for n in range(int(round(a0 * 30)), int(round(a1 * 30))): ff.stdin.write(frame(n / 30).tobytes())
    ff.stdin.close(); ff.wait()
