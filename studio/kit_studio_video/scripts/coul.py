import sys, math, subprocess
sys.path.insert(0, '/home/claude/scripts')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H = 1080, 1920; FPS = 30
NV = (6, 14, 30); CY = (90, 220, 255); WH = (255, 255, 255); OR = (255, 128, 32); RED = (255, 70, 60); OK = (80, 230, 150); SOFT = (170, 200, 225)
B = '/home/claude/banque/batteries/'; P = '/home/claude/coul/ph/'
def AN(s): return ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf', max(8, int(s)))
_DM = '/usr/share/fonts/truetype/google-fonts/ofl/dmsans/DMSans[opsz,wght].ttf'
def DM(s, w=600):
    f = ImageFont.truetype(_DM, max(8, int(s)))
    try: f.set_variation_by_axes([14, w])
    except Exception: pass
    return f
def MO(s): return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', max(8, int(s)))
def cl(x): return max(0.0, min(1.0, x))
def ease(x): x = cl(x); return 1 - (1 - x) ** 3
def eio(x): x = cl(x); return x * x * (3 - 2 * x)
def pop(t, st, d=.45):
    u = (t - st) / d
    if u <= 0: return 0.0
    if u >= 1: return 1.0
    return 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2
FILES = ['c1', 'c2', 'e1', 'c3', 'e2', 'c4', 'c5', 'e3', 'c6', 'c7', 'e4', 'c8']
TXT = ["Ce que vous ne voyez jamais… dans une batterie solaire.",
       "Une batterie, ce sont d'abord des cellules, reliées entre elles avec précision. Une seule mauvaise connexion, et c'est tout l'ensemble qui souffre.",
       "Et toutes les cellules doivent rester équilibrées. Sinon, la plus faible fatigue toutes les autres.",
       "Au centre, le BMS. C'est le cerveau de la batterie. Il surveille chaque cellule, en permanence, et coupe en cas de danger.",
       "Sans lui, une cellule peut se surcharger, chauffer… et abîmer toute la batterie.",
       "Chaque câble est serré, chaque connexion vérifiée. Un détail mal fait ici, c'est une panne dans six mois.",
       "Puis vient le contrôle, avant le départ vers les Comores.",
       "Nos contrôleurs vérifient l'ensemble, avant l'expédition. Rien ne part sans leur accord.",
       "Une batterie, ce n'est pas qu'une boîte. C'est ce qu'il y a dedans qui fait la différence. Chez SoifaSolaïR, on vous montre l'intérieur.",
       "Besoin d'un devis ou d'une étude ? Réponse en moins de 24 heures. Écrivez-nous sur WhatsApp.",
       "SoifaSolaïR. Nous construisons. Nous équipons. Nous alimentons.",
       "Abonnez-vous, aimez et partagez pour aider les autres. Ici, on vous apprend le solaire… pour ne plus vous faire avoir."]
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
D = [dur(f'/home/claude/coul/vo/{f}.wav') for f in FILES]
VO = []; t = .6
for i in range(12): VO.append((t, D[i])); t += D[i] + 1.3
TOTAL = round(t + .7, 2)
# scènes : (index de la ligne de départ)
SC_LINES = [('hook', 0), ('cells', 1), ('equil', 2), ('bms', 3), ('danger', 4), ('assemb', 5), ('ctrl', 6), ('msg', 8), ('cta', 9), ('sub', 11)]
SC = []
for k, (n, li) in enumerate(SC_LINES):
    a = 0 if k == 0 else VO[li][0] - .45; b = (VO[SC_LINES[k + 1][1]][0] - .45) if k + 1 < len(SC_LINES) else TOTAL
    SC.append((a, b, n))
# ---------- sous-titres par morceaux ----------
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
def caption(img, t):
    for a, b, s in CH:
        if a <= t < b + .15:
            d = ImageDraw.Draw(img, 'RGBA'); f = DM(44, 650); w = d.textlength(s, font=f); q = ease((t - a) / .2)
            x0 = W / 2 - w / 2 - 26; y = 1745
            d.rounded_rectangle((x0, y - 42, W / 2 + w / 2 + 26, y + 42), 12, fill=(4, 10, 22, int(200 * q)))
            d.rectangle((x0, y - 42, x0 + 6, y + 42), fill=CY + (int(255 * q),))
            d.text((W / 2 + 3, y), s, font=f, fill=WH + (int(255 * q),), anchor='mm'); return
# ---------- lecteurs ----------
class Clip:
    def __init__(self, f, st, w, h, crop=None, blurbox=None):
        self.f, self.st, self.w, self.h, self.crop, self.bb = f, st, w, h, crop, blurbox; self.p = None; self.n = -1; self.last = None
    def get(self, n):
        if self.p is None:
            cr = f"crop=iw*{self.crop[2]}:ih*{self.crop[3]}:iw*{self.crop[0]}:ih*{self.crop[1]}," if self.crop else ''
            vf = f"{cr}fps=30,scale={self.w}:{self.h}:force_original_aspect_ratio=increase,crop={self.w}:{self.h},format=rgb24"
            self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(self.st), '-i', self.f, '-vf', vf, '-an', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
        while self.n < n:
            b = self.p.stdout.read(self.w * self.h * 3)
            if len(b) < self.w * self.h * 3: break
            self.last = Image.frombytes('RGB', (self.w, self.h), b); self.n += 1
        im = (self.last or Image.new('RGB', (self.w, self.h))).copy()
        if self.bb:
            for x0, y0, x1, y1 in self.bb:
                bx = (int(x0 * self.w), int(y0 * self.h), int(x1 * self.w), int(y1 * self.h)); im.paste(im.crop(bx).filter(ImageFilter.GaussianBlur(20)), bx)
        return im
CL = {}
def clip(k, f, st, tt, w, h, **kw):
    if k not in CL: CL[k] = Clip(f, st, w, h, **kw)
    return CL[k].get(int(tt * FPS))
PH = {}
def photo(name, w, h, tt, dur, z0=1.0, z1=1.15, c0=(.5, .5), c1=(.5, .5)):
    if name not in PH: PH[name] = Image.open(P + name).convert('RGB')
    im = PH[name]; u = eio(tt / max(dur, .1)); z = z0 + (z1 - z0) * u; cx = c0[0] + (c1[0] - c0[0]) * u; cy = c0[1] + (c1[1] - c0[1]) * u
    iw, ih = im.size; s = max(w / iw, h / ih) * z; cw, chh = w / s, h / s
    x0 = min(max(0, cx * iw - cw / 2), iw - cw); y0 = min(max(0, cy * ih - chh / 2), ih - chh)
    return im.transform((w, h), Image.EXTENT, (x0, y0, x0 + cw, y0 + chh), Image.BICUBIC)
def xray(im, k=.45):
    a = np.asarray(im).astype(np.float32); l = a @ np.array([.3, .59, .11], np.float32); l = l[..., None] / 255
    duo = np.array(NV, np.float32) * (1 - l) + np.array([150, 225, 255], np.float32) * l
    return Image.fromarray(np.clip(a * (1 - k) + duo * k, 0, 255).astype(np.uint8))
# ---------- décor ----------
def bg():
    y = np.linspace(0, 1, H)[:, None]; g = np.array([4, 9, 20]) * (1 - y) + np.array([8, 20, 40]) * y
    im = Image.fromarray(np.repeat(g[:, None, :], W, 1).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
    for x in range(0, W, 60): d.line([(x, 0), (x, H)], fill=(90, 220, 255, 10))
    for yy in range(0, H, 60): d.line([(0, yy), (W, yy)], fill=(90, 220, 255, 10))
    return im
BG = bg()
def brackets(d, box, col=CY, a=255, L=46, w=4):
    x0, y0, x1, y1 = box
    for (x, y, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        d.line([(x, y), (x + sx * L, y)], fill=col + (a,), width=w); d.line([(x, y), (x, y + sy * L)], fill=col + (a,), width=w)
def header(d, tt, code, title):
    q = ease(tt / .5)
    d.text((60, 175), code, font=MO(26), fill=CY + (int(230 * q),), anchor='lm')
    d.line([(60 + d.textlength(code, font=MO(26)) + 20, 175), (60 + d.textlength(code, font=MO(26)) + 20 + 300 * q, 175)], fill=CY + (int(160 * q),), width=2)
    d.text((60, 245 + 20 * (1 - q)), title, font=AN(78), fill=WH + (int(255 * q),), anchor='lm')
WIN = (40, 320, 1040, 1180)
def window(img, fr, tt, tag=''):
    q = ease(tt / .5); x0, y0, x1, y1 = WIN; w, h = x1 - x0, y1 - y0
    fr = fr.resize((w, h)) if fr.size != (w, h) else fr
    m = Image.new('L', (w, h), 0); hh = int(h * q); ImageDraw.Draw(m).rectangle((0, h // 2 - hh // 2, w, h // 2 + hh // 2), fill=255)
    img.paste(fr, (x0, y0), m); d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle(WIN, outline=CY + (int(90 * q),), width=2); brackets(d, (x0 - 10, y0 - 10, x1 + 10, y1 + 10), CY, int(255 * q))
    # ligne de balayage
    sy = y0 + ((tt * .45) % 1) * h; lay = Image.new('RGBA', (w, 80), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for k in range(80): ld.line([(0, k), (w, k)], fill=CY + (int(40 * (k / 80) ** 2),))
    img.paste(lay, (x0, int(sy) - 80), lay); d = ImageDraw.Draw(img, 'RGBA'); d.line([(x0, sy), (x1, sy)], fill=CY + (150,), width=2)
    if tag: d.text((x0 + 20, y1 - 24), tag, font=MO(22), fill=CY + (int(220 * q),), anchor='lm')
    d.text((x1 - 20, y0 + 26), 'REC ● ' + '%05.1f' % tt, font=MO(20), fill=(255, 90, 90, int(200 * q)), anchor='rm')
PAN = (40, 1215, 1040, 1660)
def panel(d, tt, label):
    q = ease((tt - .2) / .5); d.rounded_rectangle(PAN, 18, fill=(6, 16, 34, int(225 * q)), outline=CY + (int(80 * q),), width=2)
    d.text((PAN[0] + 28, PAN[1] + 34), label, font=MO(22), fill=CY + (int(220 * q),), anchor='lm'); return q
def glow(img, xy, r, col, a=1.0):
    lay = Image.new('RGBA', (int(r * 6), int(r * 6)), (0, 0, 0, 0)); c = r * 3; ImageDraw.Draw(lay).ellipse((c - r * 1.6, c - r * 1.6, c + r * 1.6, c + r * 1.6), fill=col + (int(110 * a),))
    lay = lay.filter(ImageFilter.GaussianBlur(r * .8)); ImageDraw.Draw(lay).ellipse((c - r * .5, c - r * .5, c + r * .5, c + r * .5), fill=(255, 255, 255, int(255 * a))); img.paste(lay, (int(xy[0] - c), int(xy[1] - c)), lay)
# schéma : 16 cellules en série (2 rangées de 8)
def cells_geo():
    g = []; x0, y0 = PAN[0] + 60, PAN[1] + 90; cw, ch, gap = 98, 120, 14
    for r in range(2):
        for c in range(8):
            cc = c if r == 0 else 7 - c; g.append((x0 + cc * (cw + gap), y0 + r * (ch + 60), cw, ch))
    return g
GEO = cells_geo()
def draw_cells(img, tt, q, levels=None, hot=-1, flow=True, cut=False):
    d = ImageDraw.Draw(img, 'RGBA')
    path = [(x + w / 2, y + h / 2) for x, y, w, h in GEO]
    for i in range(len(path) - 1):
        u = cl((tt - .3 - i * .06) / .2); a, b = path[i], path[i + 1]
        d.line([a, (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)], fill=CY + (int(150 * q),), width=4)
    for i, (x, y, w, h) in enumerate(GEO):
        qi = pop(tt, .2 + i * .05)
        if qi <= 0: continue
        a = int(255 * min(qi, 1)); col = RED if i == hot else CY
        d.rounded_rectangle((x, y, x + w, y + h), 10, fill=(8, 22, 44, int(240 * min(qi, 1))), outline=col + (a,), width=3)
        lv = 1.0 if levels is None else levels[i]
        d.rectangle((x + 10, y + h - 10 - (h - 20) * lv, x + w - 10, y + h - 10), fill=(RED if i == hot else (CY if lv > .35 else OR)) + (int(150 * min(qi, 1)),))
        d.text((x + w / 2, y + 18), '%02d' % (i + 1), font=MO(18), fill=WH + (a,), anchor='mm')
    if flow and not cut:
        for k in range(5):
            u = ((tt * .35 + k / 5) % 1) * (len(path) - 1); i = int(u); f = u - i; a, b = path[i], path[min(i + 1, len(path) - 1)]
            glow(img, (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f), 9, CY, q)
# ---------- scènes ----------
def s_hook(tt, dur):
    fr = clip('hook', B + 'b6337167-1000166732.mp4', 3.0, tt, W, H, crop=(0, .3, 1, .7)); img = xray(fr, .35)
    d = ImageDraw.Draw(img, 'RGBA'); d.rectangle((0, 0, W, H), fill=NV + (70,))
    brackets(d, (50, 120, W - 50, 1660), CY, int(255 * ease(tt / .6)), 70, 5)
    q = ease((tt - .3) / .6); d.text((W / 2, 700 + 30 * (1 - q)), 'DANS LES COULISSES', font=AN(110), fill=WH + (int(255 * q),), anchor='mm')
    q2 = ease((tt - .8) / .6); d.text((W / 2, 830 + 30 * (1 - q2)), "D'UNE BATTERIE", font=AN(110), fill=CY + (int(255 * q2),), anchor='mm')
    q3 = ease((tt - 1.6) / .5); d.text((W / 2, 950), 'RADIOGRAPHIE · MODE INSPECTION', font=MO(28), fill=SOFT + (int(230 * q3),), anchor='mm')
    return img
def s_cells(tt, dur):
    img = BG.copy(); d = ImageDraw.Draw(img, 'RGBA'); header(d, tt, '[01] / CELLULES', 'LES CELLULES')
    fr = photo('ligne.jpg', 1000, 860, tt, 4.0, 1.0, 1.12, (.48, .55), (.45, .6)) if tt < 4.0 else photo('cells.jpg', 1000, 860, tt - 4, dur - 4, 1.3, 1.05, (.25, .35), (.5, .45))
    window(img, xray(fr, .3).convert('RGBA'), tt, 'LIGNE DE PRODUCTION' if tt < 4 else 'CELLULES + BARRETTES'); d = ImageDraw.Draw(img, 'RGBA')
    q = panel(d, tt, 'SCHÉMA · CELLULES EN SÉRIE'); draw_cells(img, tt - .6, q)
    if tt > 6.3:  # mauvaise connexion
        d = ImageDraw.Draw(img, 'RGBA'); x, y, w, h = GEO[5]; bl = (int(tt * 4) % 2)
        d.line([(x - 8, y + h / 2), (x + 2, y + h / 2)], fill=(RED if bl else OR) + (255,), width=8); glow(img, (x - 4, y + h / 2), 14, RED, .9)
        d.text((PAN[2] - 28, PAN[1] + 34), '⚠ CONNEXION 05/06', font=MO(22), fill=RED + (255,), anchor='rm')
    return img
def s_equil(tt, dur):
    img = BG.copy(); d = ImageDraw.Draw(img, 'RGBA'); header(d, tt, '[02] / ÉQUILIBRAGE', "L'ÉQUILIBRE")
    fr = photo('cells.jpg', 1000, 860, tt, dur, 1.25, 1.4, (.7, .7), (.8, .62)); window(img, xray(fr, .3).convert('RGBA'), tt, 'TOUTES LES CELLULES AU MÊME NIVEAU'); d = ImageDraw.Draw(img, 'RGBA')
    q = panel(d, tt, 'NIVEAU DE CHAQUE CELLULE')
    u = eio((tt - 3.2) / 2.4); weak = 11
    lv = []
    for i in range(16):
        base = .82 - .04 * math.sin(i * 1.7)
        if i == weak: base = .82 - .55 * eio((tt - .8) / 1.8)
        lv.append(base + (.8 - base) * u)
    draw_cells(img, tt, q, lv, flow=False)
    d = ImageDraw.Draw(img, 'RGBA')
    if .8 < tt < 3.4: d.text((PAN[2] - 28, PAN[1] + 34), 'CELLULE 12 · FAIBLE', font=MO(22), fill=OR + (255,), anchor='rm')
    if tt >= 3.4: d.text((PAN[2] - 28, PAN[1] + 34), 'ÉQUILIBRÉ ✓', font=MO(22), fill=OK + (int(255 * ease((tt - 3.4) / .4)),), anchor='rm')
    return img
def bms_hub(img, tt, q, warn=False, cut=False):
    d = ImageDraw.Draw(img, 'RGBA'); cx, cy = W / 2, PAN[1] + 250
    tags = [('TENSION', -330), ('TEMPÉRATURE', 0), ('PROTECTION', 330)]
    for i, (s, dx) in enumerate(tags):
        qi = pop(tt, .6 + i * .5)
        if qi <= 0: continue
        x = cx + dx; y = PAN[1] + 110; a = int(255 * min(qi, 1)); col = (RED if (warn and s == 'TEMPÉRATURE') else CY)
        d.line([(cx, cy - 60), (x, y + 32)], fill=col + (int(160 * min(qi, 1)),), width=3)
        d.rounded_rectangle((x - 140, y - 32, x + 140, y + 32), 32, fill=(8, 22, 44, int(240 * min(qi, 1))), outline=col + (a,), width=3)
        d.text((x, y), s, font=MO(26), fill=WH + (a,), anchor='mm')
        u = ((tt * .8 + i * .3) % 1); glow(img, (cx + (x - cx) * u, cy - 60 + (y + 32 - cy + 60) * u), 7, col, min(qi, 1)); d = ImageDraw.Draw(img, 'RGBA')
    qc = pop(tt, .2)
    if qc > 0:
        s = 110 * min(qc, 1.08); col = RED if cut else CY
        d.rounded_rectangle((cx - s, cy - s * .55, cx + s, cy + s * .55), 14, fill=(8, 22, 44, 250), outline=col + (255,), width=4)
        for k in range(-4, 5): d.line([(cx + k * 22, cy - s * .55 - 14), (cx + k * 22, cy - s * .55)], fill=col + (200,), width=4); d.line([(cx + k * 22, cy + s * .55), (cx + k * 22, cy + s * .55 + 14)], fill=col + (200,), width=4)
        d.text((cx, cy - 8), 'BMS', font=AN(56), fill=WH + (255,), anchor='mm'); d.text((cx, cy + 38), 'COUPURE' if cut else 'SURVEILLANCE', font=MO(20), fill=col + (255,), anchor='mm')
def s_bms(tt, dur):
    img = BG.copy(); d = ImageDraw.Draw(img, 'RGBA'); header(d, tt, '[03] / BMS', 'LE CERVEAU')
    if tt < 3.0: fr = clip('bmsv', B + 'ebdc88e9-1000166738.mp4', 0.0, tt, 1000, 860)
    else: fr = photo('bms.jpg', 1000, 860, tt - 3.0, dur - 3.0, 1.15, 1.45, (.62, .45), (.72, .42))
    window(img, xray(fr, .25).convert('RGBA'), tt, 'CARTE BMS · CÂBLAGE'); d = ImageDraw.Draw(img, 'RGBA')
    q = panel(d, tt, 'BMS · SURVEILLANCE PERMANENTE'); bms_hub(img, tt, q)
    return img
def s_danger(tt, dur):
    img = BG.copy(); d = ImageDraw.Draw(img, 'RGBA'); header(d, tt, '[04] / SÉCURITÉ', 'SANS LUI…')
    fr = photo('cells.jpg', 1000, 860, tt, dur, 1.6, 1.9, (.55, .3), (.6, .32)); a = xray(fr, .35)
    heat = Image.new('RGBA', a.size, (0, 0, 0, 0)); r = 160 + 60 * eio(tt / 2.5); hd = ImageDraw.Draw(heat)
    for rr, c, al in [(r, (255, 40, 20), 90), (r * .6, (255, 120, 30), 120), (r * .3, (255, 220, 120), 160)]: hd.ellipse((500 - rr, 430 - rr, 500 + rr, 430 + rr), fill=c + (int(al * cl(tt / 1.2)),))
    a = a.convert('RGBA'); a.alpha_composite(heat.filter(ImageFilter.GaussianBlur(40)))
    window(img, a, tt, 'SIMULATION · ÉCHAUFFEMENT'); d = ImageDraw.Draw(img, 'RGBA')
    q = panel(d, tt, 'DÉFAUT DÉTECTÉ'); cut = tt > 3.0; bms_hub(img, tt + 3, q, warn=True, cut=cut)
    d = ImageDraw.Draw(img, 'RGBA')
    if tt > 1.0 and not cut and int(tt * 5) % 2 == 0: d.text((W / 2, PAN[3] - 40), '⚠ SURCHAUFFE', font=MO(28), fill=RED + (255,), anchor='mm')
    if cut: d.text((W / 2, PAN[3] - 40), 'BATTERIE PROTÉGÉE ✓', font=MO(28), fill=OK + (int(255 * ease((tt - 3) / .4)),), anchor='mm')
    return img
def s_assemb(tt, dur):
    img = BG.copy(); d = ImageDraw.Draw(img, 'RGBA'); header(d, tt, '[05] / ASSEMBLAGE', 'CHAQUE DÉTAIL')
    if tt < 4.2: fr = clip('asv', B + 'ebdc88e9-1000166738.mp4', 11.0, tt, 1000, 860)
    else: fr = photo('cuve.jpg', 1000, 860, tt - 4.2, dur - 4.2, 1.5, 1.2, (.5, .2), (.5, .3))
    window(img, xray(fr, .2).convert('RGBA'), tt, 'SERRAGE · CONNEXIONS'); d = ImageDraw.Draw(img, 'RGBA')
    q = panel(d, tt, 'CHECK-LIST ASSEMBLAGE')
    for i, s in enumerate(['Câbles serrés', 'Connexions vérifiées', 'Carte BMS raccordée']):
        qi = pop(tt, .8 + i * 1.1)
        if qi <= 0: continue
        y = PAN[1] + 120 + i * 100; a = int(255 * min(qi, 1))
        d.rounded_rectangle((PAN[0] + 40, y - 38, PAN[2] - 40, y + 38), 12, fill=(8, 22, 44, a), outline=CY + (int(120 * min(qi, 1)),), width=2)
        d.ellipse((PAN[0] + 64, y - 20, PAN[0] + 104, y + 20), outline=OK + (a,), width=4); d.line([(PAN[0] + 74, y), (PAN[0] + 82, y + 9), (PAN[0] + 96, y - 9)], fill=OK + (a,), width=5)
        d.text((PAN[0] + 130, y), s, font=DM(36, 650), fill=WH + (a,), anchor='lm')
    return img
def s_ctrl(tt, dur):
    img = BG.copy(); d = ImageDraw.Draw(img, 'RGBA'); header(d, tt, '[06] / CONTRÔLE', 'AVANT LE DÉPART')
    fr = clip('ctv', B + '00df8779-1000166739.mp4', .3, tt * .9, 1000, 860, crop=(.63, 0, .37, 1), blurbox=[(0, .5, .3, 1)])
    window(img, xray(fr, .25).convert('RGBA'), tt, 'ARMOIRE BATTERIE · INSPECTION'); d = ImageDraw.Draw(img, 'RGBA')
    q = panel(d, tt, 'CONTRÔLE FINAL'); u = eio((tt - .6) / 5.5)
    x0, x1, y = PAN[0] + 60, PAN[2] - 60, PAN[1] + 130
    d.rounded_rectangle((x0, y - 22, x1, y + 22), 22, fill=(255, 255, 255, int(25 * q))); d.rounded_rectangle((x0, y - 22, x0 + max(44, (x1 - x0) * u), y + 22), 22, fill=(OK if u >= 1 else CY) + (int(230 * q),))
    d.text((x1, y - 50), '%3d %%' % int(u * 100), font=MO(26), fill=WH + (int(255 * q),), anchor='rm'); d.text((x0, y - 50), 'VÉRIFICATION', font=MO(26), fill=SOFT + (int(255 * q),), anchor='lm')
    qs = pop(tt, 6.4, .5)
    if qs > 0:
        s = min(qs, 1.1); lay = Image.new('RGBA', (760, 200), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle((10, 10, 750, 190), 20, outline=OK + (255,), width=8); ld.text((380, 78), 'VALIDÉ', font=AN(80), fill=OK + (255,), anchor='mm'); ld.text((380, 148), 'PRÊT POUR LES COMORES', font=MO(30), fill=OK + (255,), anchor='mm')
        lay = lay.resize((int(760 * s), int(200 * s))).rotate(-5, expand=True, resample=Image.BICUBIC); img.paste(lay, (int(W / 2 - lay.width / 2), int(PAN[1] + 300 - lay.height / 2)), lay)
    return img
def s_msg(tt, dur):
    fr = photo('pallet.jpg', W, H, tt, dur, 1.05, 1.3, (.45, .55), (.55, .6)); img = xray(fr.filter(ImageFilter.GaussianBlur(7)), .4); d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle((0, 0, W, H), fill=NV + (150,))
    q = ease((tt - .3) / .6); d.text((W / 2, 520 + 30 * (1 - q)), "CE N'EST PAS", font=AN(100), fill=WH + (int(255 * q),), anchor='mm')
    q2 = ease((tt - .9) / .6); d.text((W / 2, 640 + 30 * (1 - q2)), "QU'UNE BOÎTE", font=AN(100), fill=WH + (int(255 * q2),), anchor='mm')
    q3 = ease((tt - 3.0) / .6); d.text((W / 2, 820), "C'EST CE QU'IL Y A DEDANS", font=AN(70), fill=CY + (int(255 * q3),), anchor='mm'); d.text((W / 2, 905), 'QUI FAIT LA DIFFÉRENCE', font=AN(70), fill=CY + (int(255 * q3),), anchor='mm')
    q4 = ease((tt - 5.6) / .7)
    if q4 > 0:
        import kw as K
        lg = K.LG; s = 1.9; lg = lg.resize((int(lg.width * s), int(lg.height * s)), Image.LANCZOS); a = np.asarray(lg.split()[3]).astype(np.float32) * q4; lg.putalpha(Image.fromarray(a.astype(np.uint8)))
        img.paste(lg, (int(W / 2 - lg.width / 2), 1160), lg); d = ImageDraw.Draw(img, 'RGBA'); d.text((W / 2, 1160 + lg.height + 50), 'ON VOUS MONTRE L’INTÉRIEUR', font=MO(28), fill=WH + (int(230 * q4),), anchor='mm')
    return img
def s_cta(tt, dur):
    img = BG.copy(); d = ImageDraw.Draw(img, 'RGBA')
    q = ease(tt / .5); d.text((W / 2, 260), 'DEVIS OU ÉTUDE', font=AN(96), fill=WH + (int(255 * q),), anchor='mm'); d.text((W / 2, 370), 'RÉPONSE EN MOINS DE 24 H', font=AN(64), fill=CY + (int(255 * q),), anchor='mm')
    rows = [('WHATSAPP', '+33 7 45 01 69 13', (37, 211, 102)), ('COMORES', '+269 487 10 26', CY), ('COMORES', '+269 337 07 33', CY), ('E-MAIL', 'serviceclientsoifasolair@gmail.com', SOFT)]
    for i, (k, v, col) in enumerate(rows):
        qi = pop(tt, .6 + i * .35)
        if qi <= 0: continue
        y = 560 + i * 170; a = int(255 * min(qi, 1)); x = 70 + int(80 * (1 - min(qi, 1)))
        d.rounded_rectangle((x, y - 66, W - 70, y + 66), 22, fill=(8, 22, 44, int(235 * min(qi, 1))), outline=col + (a,), width=3)
        d.rectangle((x, y - 66, x + 10, y + 66), fill=col + (a,))
        d.text((x + 50, y - 24), k, font=MO(24), fill=col + (a,), anchor='lm'); d.text((x + 50, y + 22), v, font=(DM(30, 700) if '@' in v else AN(52)), fill=WH + (a,), anchor='lm')
    q5 = ease((tt - 5.8) / .6)
    for i, s in enumerate(['NOUS CONSTRUISONS.', 'NOUS ÉQUIPONS.', 'NOUS ALIMENTONS.']):
        qq = ease((tt - 6.6 - i * .55) / .4) if tt > 6.6 else 0; d.text((W / 2, 1290 + i * 80), s, font=AN(62), fill=(CY if i == 2 else WH) + (int(255 * qq),), anchor='mm')
    return img
def s_sub(tt, dur):
    img = BG.copy(); d = ImageDraw.Draw(img, 'RGBA')
    import kw as K
    lg = K.LG; s = 1.5; lg = lg.resize((int(lg.width * s), int(lg.height * s)), Image.LANCZOS); img.paste(lg, (int(W / 2 - lg.width / 2), 250), lg); d = ImageDraw.Draw(img, 'RGBA')
    items = [('ABONNEZ-VOUS', OR), ('AIMEZ', (255, 80, 110)), ('PARTAGEZ', CY)]
    for i, (s_, col) in enumerate(items):
        qi = pop(tt, .4 + i * .6)
        if qi <= 0: continue
        y = 720 + i * 190; sc = min(qi, 1.1); a = int(255 * min(qi, 1))
        d.rounded_rectangle((W / 2 - 330 * sc, y - 70 * sc, W / 2 + 330 * sc, y + 70 * sc), int(70 * sc), fill=col + (int(235 * min(qi, 1)),))
        d.text((W / 2, y), s_, font=AN(70 * min(sc, 1)), fill=WH + (a,), anchor='mm')
    q = ease((tt - 3.0) / .6); d.text((W / 2, 1360), 'Ici, on vous apprend le solaire…', font=DM(42, 600), fill=WH + (int(255 * q),), anchor='mm')
    d.text((W / 2, 1420), 'pour ne plus vous faire avoir.', font=DM(42, 600), fill=CY + (int(255 * q),), anchor='mm')
    return img
FN = {'hook': s_hook, 'cells': s_cells, 'equil': s_equil, 'bms': s_bms, 'danger': s_danger, 'assemb': s_assemb, 'ctrl': s_ctrl, 'msg': s_msg, 'cta': s_cta, 'sub': s_sub}
LOGO = None
def raw(i, t):
    a, b, k = SC[i]; img = FN[k](t - a, b - a)
    if k not in ('msg', 'sub'):
        import kw as K
        global LOGO
        if LOGO is None: LOGO = K.LG.resize((int(K.LG.width * .8), int(K.LG.height * .8)), Image.LANCZOS)
        img.paste(LOGO, (W - LOGO.width - 40, 40), LOGO)
    return img
def frame(t):
    i = max(j for j, s in enumerate(SC) if t >= s[0]); tt = t - SC[i][0]; img = raw(i, t)
    if i > 0 and tt < .4:  # transition : balayage cyan vertical
        prev = raw(i - 1, t); u = eio(tt / .4); y = int(H * u); m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rectangle((0, 0, W, y), fill=255)
        prev.paste(img, (0, 0), m); d = ImageDraw.Draw(prev); d.rectangle((0, y - 4, W, y + 4), fill=CY); img = prev
        glow(img, (W / 2, y), 60, CY, .5)
    caption(img, t)
    return img.convert('RGB')
if __name__ == '__main__':
    out = sys.argv[1]; a0 = float(sys.argv[2]); a1 = min(float(sys.argv[3]), TOTAL)
    if out.endswith('.png'): frame(a0).save(out); sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for n in range(int(round(a0 * 30)), int(round(a1 * 30))): ff.stdin.write(frame(n / 30).tobytes())
    ff.stdin.close(); ff.wait()
