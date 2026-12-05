import sys, math, subprocess
sys.path.insert(0, '/home/claude/scripts')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import master as M
import master2 as M2
from master import W, H, WH, F, ease, clamp01, easeio, checkd, chip, pop
K = M.K; B2 = M.B2; U = '/mnt/user-data/uploads/'
GR = (16, 18, 22); OR = (255, 128, 32); TE = (0, 200, 182); SOFT = (200, 206, 214); OK = (70, 200, 120)
def AN(s): return ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf', max(8, int(s)))
_DM = '/usr/share/fonts/truetype/google-fonts/ofl/dmsans/DMSans[opsz,wght].ttf'
def DM(s, w=700):
    f = ImageFont.truetype(_DM, max(8, int(s)))
    try: f.set_variation_by_axes([14, w])
    except Exception: pass
    return f
K.CT = ['Renseignement, devis, étude', 'réponse en moins de 24 h', 'service 24h/24 · 7j/7']
FILES = ['n%d' % i for i in range(1, 9)]
DUR = [float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'/home/claude/atel/vo/{f}.wav'], capture_output=True, text=True).stdout) for f in FILES]
TXT = ["Un équipement SoifaSolaïR, ce n'est pas le travail d'un seul atelier. C'est plusieurs équipes, qui avancent en même temps, pour vous.",
       "Ici, les pièces métalliques sont découpées au laser, avec précision.",
       "Ailleurs, d'autres groupes câblent les coffrets, sertissent les cosses, et préparent chaque composant. Chaque groupe a un délai à respecter.",
       "Puis toutes les pièces sont rassemblées en un seul point, pour l'assemblage, sous l'œil de nos contrôleurs.",
       "Rien ne part sans être vérifié. Chaque produit est contrôlé, puis il porte nos couleurs : congélateurs, batteries, onduleurs, caméras, kits d'éclairage.",
       "Ensuite, le matériel voyage jusqu'aux Comores, où notre équipe prend le relais, jusqu'à la mise en service.",
       "C'est notre façon de travailler, unique aux Comores. Et notre service est ouvert à tous, 24 heures sur 24, 7 jours sur 7.",
       "Besoin d'un renseignement, d'un devis, ou d'une étude ? Vous avez votre réponse en moins de 24 heures. Écrivez-nous sur WhatsApp. SoifaSolaïR. Nous construisons. Nous équipons. Nous alimentons."]
VO = []; t = 0.6
for i in range(8): VO.append((t, DUR[i], TXT[i])); t += DUR[i] + 1.2
CON = t - .2; OUT = CON + 6.0
VO.append((OUT + .3, 13.92, "Vous n'êtes pas encore abonné ? Abonnez-vous, aimez la vidéo, et partagez-la pour aider les autres. Ici, on vous partage des astuces jusqu'à ce que vous compreniez le solaire et l'électricité… et surtout, pour ne plus vous faire avoir !"))
TOTAL = round(OUT + .3 + 13.92 + .8, 2)
KEYS = ['hook', 'laser', 'ateliers', 'assemb', 'couleurs', 'comores', 'unique', 'cta']
S0 = [v[0] - .5 for v in VO[:8]]
SC = [(0 if i == 0 else S0[i], S0[i + 1] if i < 7 else CON, k) for i, k in enumerate(KEYS)] + [(CON, OUT, 'contact'), (OUT, TOTAL, 'sub')]
B2.VO = VO; K.SUBS = B2.chunks()
SPAN = {k: (a, b) for a, b, k in SC}

class Clip:
    """lecteur ffmpeg : extrait (f, début) mis en 'cover' dans w×h, recadrage optionnel, assombrissement"""
    def __init__(self, f, st, w, h, crop=None, dark=.85, blur=0, speed=1.0):
        self.f, self.st, self.w, self.h, self.crop, self.dark, self.blur, self.sp = f, st, w, h, crop, dark, blur, speed; self.p = None; self.n = -1; self.last = None
    def _open(self):
        cr = f"crop=iw*{self.crop[2]}:ih*{self.crop[3]}:iw*{self.crop[0]}:ih*{self.crop[1]}," if self.crop else ''
        bl = f",boxblur={self.blur}:2" if self.blur else ''
        vf = f"{cr}setpts=PTS/{self.sp},fps=30,scale={self.w}:{self.h}:force_original_aspect_ratio=increase,crop={self.w}:{self.h}{bl},eq=contrast=1.06:saturation=0.9,colorlevels=romax={self.dark}:gomax={self.dark}:bomax={self.dark},format=rgb24"
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(self.st), '-i', self.f, '-vf', vf, '-an', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    def get(self, n):
        if self.p is None: self._open()
        while self.n < n:
            b = self.p.stdout.read(self.w * self.h * 3)
            if len(b) < self.w * self.h * 3: break
            self.last = Image.frombytes('RGB', (self.w, self.h), b); self.n += 1
        return (self.last or Image.new('RGB', (self.w, self.h), GR)).copy()
CL = {}
def clip(key, f, st, tt, w=W, h=H, **kw):
    if key not in CL: CL[key] = Clip(U + f, st, w, h, **kw)
    return CL[key].get(max(0, int(tt * 30)))
def vgrad(im, top=.55, bot=.75):
    g = np.zeros((H, 1), np.float32); y = np.linspace(0, 1, H)[:, None]
    g = np.clip((0.30 - y) / .30, 0, 1) * top + np.clip((y - .62) / .38, 0, 1) * bot
    a = Image.fromarray((g * 255).astype(np.uint8).repeat(W, 1), 'L'); im.paste(Image.new('RGB', (W, H), GR), (0, 0), a)
GRADA = None
def shade(im):
    global GRADA
    if GRADA is None:
        y = np.linspace(0, 1, H)[:, None]; g = np.clip((0.30 - y) / .30, 0, 1) * .6 + np.clip((y - .60) / .40, 0, 1) * .8
        GRADA = Image.fromarray((g * 255).astype(np.uint8).repeat(W, 1), 'L')
    im.paste(Image.new('RGB', (W, H), GR), (0, 0), GRADA)

# ---------- éléments graphiques ----------
def kicker(d, x, y, s, tt, col=OR, st=0):
    q = ease((tt - st) / .4)
    if q <= 0: return
    f = DM(28, 800); w = d.textlength(s, font=f)
    d.rectangle((x, y - 24, x + 8, y + 24), fill=col + (int(255 * q),))
    d.text((x + 24 + int(-30 * (1 - q)), y), s, font=f, fill=col + (int(255 * q),), anchor='lm')
def title(d, x, y, lines, tt, st=.15, size=104, cols=None):
    for i, s in enumerate(lines):
        q = ease((tt - st - i * .18) / .45)
        if q <= 0: continue
        col = (cols[i] if cols else WH)
        d.text((x, y + i * size * 1.08 + int(40 * (1 - q))), s, font=AN(size), fill=col + (int(255 * q),), anchor='lm')
def glow_dot(im, x, y, r, col, a=1.0):
    lay = Image.new('RGBA', (int(r * 8), int(r * 8)), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); c = r * 4
    ld.ellipse((c - r * 2.4, c - r * 2.4, c + r * 2.4, c + r * 2.4), fill=col + (int(90 * a),)); lay = lay.filter(ImageFilter.GaussianBlur(r))
    ImageDraw.Draw(lay).ellipse((c - r, c - r, c + r, c + r), fill=col + (int(255 * a),)); im.paste(lay, (int(x - c), int(y - c)), lay)
def framebox(im, box, col, a=1.0, w=4, corner=40):
    d = ImageDraw.Draw(im, 'RGBA'); x0, y0, x1, y1 = box; A = int(255 * a)
    for (x, y, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        d.line([(x, y), (x + sx * corner, y)], fill=col + (A,), width=w); d.line([(x, y), (x, y + sy * corner)], fill=col + (A,), width=w)

# ---------- scènes ----------
def s_hook(tt, dur):
    im = clip('hook', '8c3d6b4b-1000141780.mp4', 0.5, tt, dark=.8); shade(im); d = ImageDraw.Draw(im, 'RGBA')
    kicker(d, 90, 230, 'COMMENT NAÎT UN ÉQUIPEMENT', tt)
    title(d, 90, 350, ['PLUSIEURS ATELIERS.', 'UN SEUL STANDARD.'], tt, .3, 96, [WH, OR])
    # réseau d'ateliers convergeant vers le hub
    hub = (W / 2, 1180); nodes = [(190, 820, 'A'), (890, 820, 'B'), (150, 1460, 'C'), (930, 1460, 'D')]
    qa = ease((tt - 1.6) / .6)
    if qa > 0:
        for i, (x, y, s) in enumerate(nodes):
            qq = pop(tt, 1.6 + i * .25)
            if qq <= 0: continue
            n = 26
            for k in range(n):
                u = k / n
                if k % 2 == 0: d.line([(x + (hub[0] - x) * u, y + (hub[1] - y) * u), (x + (hub[0] - x) * (u + .5 / n), y + (hub[1] - y) * (u + .5 / n))], fill=SOFT + (int(140 * qa),), width=3)
            r = 46 * min(qq, 1.1); d.rounded_rectangle((x - r, y - r, x + r, y + r), 12, fill=(16, 18, 22, 230), outline=TE + (255,), width=3)
            d.text((x, y), s, font=AN(46 * min(qq, 1)), fill=TE + (255,), anchor='mm'); d.text((x, y + 72), 'ATELIER', font=DM(22, 700), fill=SOFT + (int(255 * min(qq, 1)),), anchor='mm')
            for p in range(2):
                u = ((tt - 2.2 - i * .3) * .5 + p * .5) % 1
                if tt > 2.2: glow_dot(im, x + (hub[0] - x) * u, y + (hub[1] - y) * u, 7, OR, qa)
        d = ImageDraw.Draw(im, 'RGBA'); qh = pop(tt, 2.4)
        if qh > 0:
            r = 92 * min(qh, 1.1) + 4 * math.sin(tt * 4); d.ellipse((hub[0] - r, hub[1] - r, hub[0] + r, hub[1] + r), fill=OR + (235,))
            d.text(hub, '1', font=AN(86), fill=GR + (255,), anchor='mm'); d.text((hub[0], hub[1] + 132), "POINT D'ASSEMBLAGE", font=DM(28, 800), fill=WH + (int(255 * min(qh, 1)),), anchor='mm')
    return im
def s_laser(tt, dur):
    im = clip('laser', 'db3a5956-1000139381.mp4', 20.0, tt, dark=.9); shade(im); d = ImageDraw.Draw(im, 'RGBA')
    kicker(d, 90, 230, 'ATELIER A · DÉCOUPE', tt, TE); title(d, 90, 340, ['DÉCOUPE LASER'], tt, .2, 100)
    # réticule
    q = ease((tt - .4) / .5); cx, cy = W / 2 + 40 * math.sin(tt * .9), 980 + 20 * math.cos(tt * 1.3); r = 110
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=OR + (int(220 * q),), width=3)
    for a in range(4):
        ang = a * math.pi / 2 + tt * .6; d.line([(cx + math.cos(ang) * (r - 30), cy + math.sin(ang) * (r - 30)), (cx + math.cos(ang) * (r + 30), cy + math.sin(ang) * (r + 30))], fill=OR + (int(255 * q),), width=4)
    # tracé de découpe animé (pièce)
    qp = ease((tt - 1.0) / .5)
    if qp > 0:
        x0, y0 = 120, 1290; d.rounded_rectangle((x0, y0, x0 + 400, y0 + 400), 14, fill=(10, 12, 16, int(215 * qp)), outline=(255, 255, 255, int(60 * qp)), width=2)
        pts = [(60, 60), (340, 60), (340, 180), (260, 180), (260, 340), (60, 340), (60, 60)]
        L = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)); prog = clamp01((tt - 1.3) / 2.4) * L; acc = 0; last = None
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]; l = math.dist(a, b)
            if acc + l <= prog: d.line([(x0 + a[0], y0 + a[1]), (x0 + b[0], y0 + b[1])], fill=OR + (255,), width=5); last = b
            elif acc < prog:
                u = (prog - acc) / l; e = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u); d.line([(x0 + a[0], y0 + a[1]), (x0 + e[0], y0 + e[1])], fill=OR + (255,), width=5); last = e
            acc += l
        d.ellipse((x0 + 140, y0 + 230, x0 + 200, y0 + 290), outline=OR + (int(255 * clamp01((tt - 3.6) / .3)),), width=5)
        if last and prog < L: glow_dot(im, x0 + last[0], y0 + last[1], 8, (255, 230, 170))
        d = ImageDraw.Draw(im, 'RGBA'); d.text((x0 + 200, y0 + 430), 'TRACÉ DE DÉCOUPE', font=DM(22, 800), fill=SOFT + (int(220 * qp),), anchor='mm')
    return im
TRI = [('3c5dc676-1000072590.mp4', 8.0, 'ATELIER B', 'Coffrets câblés', None), ('7670fd31-1000072592.mp4', 3.0, 'ATELIER C', 'Cosses serties', None),
       ('9fc2b4c6-1000126347.mp4', 4.0, 'ATELIER D', 'Froid commercial', (0, 0, 1, .7))]
def s_ateliers(tt, dur):
    im = Image.new('RGB', (W, H), GR); d = ImageDraw.Draw(im, 'RGBA')
    kicker(d, 90, 200, 'EN PARALLÈLE', tt, OR); title(d, 90, 300, ['CHACUN SA PARTIE'], tt, .1, 88)
    ph = 300; top = 400
    for i, (f, st, lab, sub, cr) in enumerate(TRI):
        q = ease((tt - .3 - i * .35) / .5)
        if q <= 0: continue
        y = top + i * (ph + 24); x = int(-W * (1 - q)) if i % 2 == 0 else int(W * (1 - q))
        fr = clip('tri%d' % i, f, st, tt, 1000, ph, crop=cr, dark=.92); im.paste(fr, (40 + x, y)); d = ImageDraw.Draw(im, 'RGBA')
        d.rectangle((40 + x, y + ph - 70, 40 + x + 1000, y + ph), fill=(0, 0, 0, 140))
        d.text((70 + x, y + ph - 35), lab, font=DM(26, 800), fill=TE + (255,), anchor='lm'); d.text((290 + x, y + ph - 35), sub, font=DM(30, 600), fill=WH + (255,), anchor='lm')
        framebox(im, (40 + x, y, 1040 + x, y + ph), TE, q, 3, 30); d = ImageDraw.Draw(im, 'RGBA')
    # diagramme de Gantt : 4 groupes, une seule échéance
    qg = ease((tt - 2.4) / .5)
    if qg > 0:
        gx0, gx1, gy = 230, 900, 1430; dl = gx1 - 40
        d.text((90, gy - 50), 'PLANNING DE PRODUCTION', font=DM(24, 800), fill=SOFT + (int(255 * qg),), anchor='lm')
        sp = [(.0, .62), (.1, .8), (.05, .7), (.2, .9)]
        for i, (a, b) in enumerate(sp):
            y = gy + i * 62; d.text((90, y + 18), 'Groupe ' + 'ABCD'[i], font=DM(26, 700), fill=WH + (int(255 * qg),), anchor='lm')
            d.rounded_rectangle((gx0, y, gx1, y + 36), 8, fill=(255, 255, 255, int(22 * qg)))
            u = clamp01((tt - 2.8 - i * .2) / (2.2 + i * .4)); xa = gx0 + (dl - gx0) * a; xb = xa + (dl - xa) * u
            d.rounded_rectangle((xa, y, max(xa + 12, xb), y + 36), 8, fill=(OR if u < 1 else OK) + (int(255 * qg),))
            if u >= 1: checkd(d, gx1 + 50, y + 18, 18, 255, OK)
        d.line([(dl, gy - 20), (dl, gy + 4 * 62)], fill=WH + (int(200 * qg),), width=3)
        d.text((dl, gy - 30), 'ÉCHÉANCE', font=DM(20, 800), fill=WH + (int(255 * qg),), anchor='md')
    return im
def s_assemb(tt, dur):
    im = clip('asm', '3c5dc676-1000072590.mp4', 20.0, tt, dark=.85); shade(im); d = ImageDraw.Draw(im, 'RGBA')
    kicker(d, 90, 230, 'UN SEUL POINT', tt, OR); title(d, 90, 340, ['ASSEMBLAGE', 'CONTRÔLÉ'], tt, .2, 100, [WH, TE])
    # pièces qui convergent
    cx, cy = W / 2, 1000; qb = ease((tt - .6) / .4)
    for i in range(8):
        ang = i * math.pi / 4 + .3; u = easeio(clamp01((tt - .6 - i * .12) / 1.4)); R = 520 * (1 - u) + 10
        x, y = cx + math.cos(ang) * R, cy + math.sin(ang) * R * .7; s = 22
        if u < 1: d.rounded_rectangle((x - s, y - s, x + s, y + s), 6, fill=(OR if i % 2 else TE) + (int(240 * qb),))
    qq = pop(tt, 2.3)
    if qq > 0:
        r = 120 * min(qq, 1.08); d.rounded_rectangle((cx - r, cy - r * .8, cx + r, cy + r * .8), 18, fill=(16, 18, 22, 220), outline=OR + (255,), width=4)
        d.text((cx, cy), 'ASSEMBLAGE', font=DM(30 * min(qq, 1), 800), fill=WH + (255,), anchor='mm')
    # badge contrôleur + balayage
    if tt > 3.0:
        y = 1200 + (tt - 3.0) % 1.6 / 1.6 * 300; d.line([(80, y), (W - 80, y)], fill=TE + (180,), width=3)
        lay = Image.new('RGBA', (W, 60), TE + (0,)); ImageDraw.Draw(lay).rectangle((80, 0, W - 80, 60), fill=TE + (40,)); im.paste(lay, (0, int(y) - 60), lay); d = ImageDraw.Draw(im, 'RGBA')
    for i, s in enumerate(['Pièces réunies', 'Assemblage', 'Contrôle']):
        q2 = pop(tt, 3.0 + i * .7)
        if q2 > 0: chip(d, 1560 + i * 0, '', OR, 0) if False else None
        if q2 > 0:
            x = 120 + i * 300; d.rounded_rectangle((x, 1560, x + 280, 1630), 35, fill=(16, 18, 22, int(220 * min(q2, 1))), outline=TE + (255,), width=2)
            checkd(d, x + 38, 1595, 16, 255 * min(q2, 1), OK); d.text((x + 64, 1595), s, font=DM(26, 700), fill=WH + (int(255 * min(q2, 1)),), anchor='lm')
    return im
PROD = [('18dd7b98-1000056193.mp4', 6.0, 'CONTRÔLE QUALITÉ', (0, .22, .78, .78)), ('b91663dc-1000116160.mp4', 0.0, 'CONGÉLATEURS', None), ('94f160fe-1000107628.mp4', 2.0, 'BATTERIES', None),
        ('70d5f50d-1000134736.mp4', 7.6, 'ONDULEURS', None), ('1cc0c1fd-1000146451.mp4', 15.5, 'CAMÉRAS', None), ('73a53b95-1000146486.mp4', 5.6, "KITS D'ÉCLAIRAGE", None)]
CUTS = [0, 3.0, 6.55, 7.4, 8.3, 9.25]
def s_couleurs(tt, dur):
    j = max(i for i, c in enumerate(CUTS) if tt >= c); lt = tt - CUTS[j]; f, st, lab, cr = PROD[j]
    im = clip('pr%d' % j, f, st, lt, dark=.92, crop=cr)
    if j > 0 and lt < .35:  # iris
        prev = clip('pr%d' % (j - 1), PROD[j - 1][0], PROD[j - 1][1], tt - CUTS[j - 1], dark=.92); m = Image.new('L', (W, H), 0); r = easeio(lt / .35) * 1150
        ImageDraw.Draw(m).ellipse((W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r), fill=255); prev.paste(im, (0, 0), m); im = prev
        d = ImageDraw.Draw(im, 'RGBA'); d.ellipse((W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r), outline=OR + (255,), width=8)
    shade(im); d = ImageDraw.Draw(im, 'RGBA')
    if j == 0:
        kicker(d, 90, 230, 'AVANT LE DÉPART', tt, OR); title(d, 90, 340, ['RIEN NE PART', 'SANS CONTRÔLE'], tt, .15, 96, [WH, OR])
        y = 900 + (tt % 1.2) / 1.2 * 500; d.line([(60, y), (W - 60, y)], fill=TE + (220,), width=4)
    else:
        kicker(d, 90, 230, 'À NOS COULEURS', 1, TE)
        q = ease(lt / .3); d.text((90, 350 + int(30 * (1 - q))), lab, font=AN(100), fill=WH + (int(255 * q),), anchor='lm')
        for k in range(5):
            x = 90 + k * 52; d.rounded_rectangle((x, 450, x + 40, 462), 4, fill=(OR if k < j else (255, 255, 255)) + (230 if k < j else 60,))
        qs = pop(lt, .5)
        if qs > 0:
            s = min(qs, 1.12); w, h = 330 * s, 88 * s; lay = Image.new('RGBA', (int(w) + 20, int(h) + 20), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            ld.rounded_rectangle((10, 10, w + 10, h + 10), 14, outline=OK + (240,), width=6); ld.text((w / 2 + 10, h / 2 + 10), 'CONTRÔLÉ', font=AN(52 * s), fill=OK + (240,), anchor='mm')
            lay = lay.rotate(-7, expand=True, resample=Image.BICUBIC); im.paste(lay, (int(W - 120 - lay.width), 1500), lay)
    return im
def s_comores(tt, dur):
    if tt < 4.6: im = clip('cm1', '7dcb7594-1000131090.mp4', 2.0, tt, dark=.9)
    else: im = clip('cm2', 'edace177-1000132632.mp4', 0.0, tt - 4.6, dark=.9, crop=(0, 0, 1, .62))
    shade(im); d = ImageDraw.Draw(im, 'RGBA')
    kicker(d, 90, 230, 'DESTINATION', tt, TE); title(d, 90, 340, ['AUX COMORES,', 'ON PREND LE RELAIS'], tt, .15, 92, [WH, TE])
    # route en étapes
    qa = ease((tt - .8) / .5)
    if qa > 0:
        st = ['Ateliers', 'Assemblage', 'Comores', 'Mise en service']; y = 1520; x0, x1 = 130, W - 130
        d.rounded_rectangle((70, y - 120, W - 70, y + 110), 24, fill=(16, 18, 22, int(200 * qa)))
        d.line([(x0, y), (x1, y)], fill=(255, 255, 255, int(70 * qa)), width=4); u = clamp01((tt - 1.0) / 4.5); d.line([(x0, y), (x0 + (x1 - x0) * u, y)], fill=OR + (255,), width=6)
        for i, s in enumerate(st):
            x = x0 + (x1 - x0) * i / 3; on = u >= i / 3 - .001
            d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(OR if on else GR) + (255,), outline=OR + (int(255 * qa),), width=3)
            d.text((x, y + 50), s, font=DM(24, 700), fill=(WH if on else SOFT) + (int(255 * qa),), anchor='mm')
        glow_dot(im, x0 + (x1 - x0) * u, y, 9, (255, 220, 160), qa)
    return im
def s_unique(tt, dur):
    im = clip('uq', '52c2ede8-1000130253.mp4', 0.0, tt, dark=.8, blur=4); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, H), fill=GR + (120,))
    kicker(d, 90, 230, 'NOTRE MÉTHODE', tt, OR); title(d, 90, 340, ['UNIQUE', 'AUX COMORES'], tt, .15, 110, [WH, OR])
    # cadran 24 h
    cx, cy, R = W / 2, 1030, 250; qa = ease((tt - 2.4) / .6)
    if qa > 0:
        d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=(255, 255, 255, int(60 * qa)), width=10)
        sweep = 360 * clamp01((tt - 2.6) / 2.6); d.arc((cx - R, cy - R, cx + R, cy + R), -90, -90 + sweep, fill=OR + (255,), width=12)
        for h in range(24):
            a = h / 24 * 2 * math.pi - math.pi / 2; r1 = R - 34 if h % 6 else R - 50
            d.line([(cx + math.cos(a) * r1, cy + math.sin(a) * r1), (cx + math.cos(a) * (R - 18), cy + math.sin(a) * (R - 18))], fill=WH + (int(200 * qa),), width=3 if h % 6 else 5)
        a = math.radians(-90 + sweep); d.line([(cx, cy), (cx + math.cos(a) * (R - 70), cy + math.sin(a) * (R - 70))], fill=OR + (255,), width=6); d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=OR + (255,))
        d.text((cx, cy + 90), '24 H / 24', font=AN(64), fill=WH + (int(255 * qa),), anchor='mm')
        days = ['L', 'M', 'M', 'J', 'V', 'S', 'D']
        for i, s in enumerate(days):
            q2 = pop(tt, 4.6 + i * .18); x = W / 2 + (i - 3) * 120; y = 1420
            if q2 > 0:
                r = 46 * min(q2, 1.1); d.ellipse((x - r, y - r, x + r, y + r), fill=TE + (255,)); d.text((x, y), s, font=AN(44 * min(q2, 1)), fill=GR + (255,), anchor='mm')
        q3 = ease((tt - 6.0) / .5); d.text((W / 2, 1540), '7 JOURS SUR 7 · POUR TOUT LE MONDE', font=DM(32, 800), fill=WH + (int(255 * q3),), anchor='mm')
    return im
def s_cta(tt, dur):
    im = clip('cta', 'b91663dc-1000116160.mp4', 7.0, tt, dark=.7); shade(im); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, H), fill=GR + (70,))
    kicker(d, 90, 230, 'SERVICE RAPIDE', tt, OR); title(d, 90, 340, ['RÉPONSE EN', 'MOINS DE 24 H'], tt, .15, 104, [WH, OR])
    for i, s in enumerate(['Renseignement', 'Devis', 'Étude']):
        q = pop(tt, .5 + i * .8)
        if q > 0:
            y = 640 + i * 110; x = 90 + int(-60 * (1 - min(q, 1))); a = int(255 * min(q, 1))
            d.rounded_rectangle((x, y, x + 560, y + 86), 43, fill=(16, 18, 22, int(210 * min(q, 1))), outline=TE + (a,), width=3)
            checkd(d, x + 48, y + 43, 18, a, OK); d.text((x + 82, y + 43), s, font=DM(36, 700), fill=WH + (a,), anchor='lm')
    # anneau compte à rebours
    cx, cy, R = 850, 1120, 150; qa = ease((tt - 3.0) / .5)
    if qa > 0:
        d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(16, 18, 22, int(200 * qa)), outline=(255, 255, 255, int(50 * qa)), width=10)
        rem = 1 - .75 * clamp01((tt - 3.2) / 3.0); d.arc((cx - R, cy - R, cx + R, cy + R), -90, -90 + 360 * rem, fill=OR + (255,), width=12)
        d.text((cx, cy - 10), '< 24', font=AN(84), fill=WH + (int(255 * qa),), anchor='mm'); d.text((cx, cy + 60), 'HEURES', font=DM(24, 800), fill=SOFT + (int(255 * qa),), anchor='mm')
    q2 = pop(tt, 5.0)
    if q2 > 0: chip(d, 1420, 'WhatsApp +33 7 45 01 69 13', (37, 211, 102), 255 * min(1, q2), 42)
    q3 = ease((tt - 7.6) / .6)
    if q3 > 0:
        for i, s in enumerate(['NOUS CONSTRUISONS.', 'NOUS ÉQUIPONS.', 'NOUS ALIMENTONS.']):
            qq = ease((tt - 7.6 - i * .6) / .4); d.text((W / 2, 1560 + i * 62), s, font=AN(50), fill=(OR if i == 2 else WH) + (int(255 * qq),), anchor='mm')
    return im
FN = {'hook': s_hook, 'laser': s_laser, 'ateliers': s_ateliers, 'assemb': s_assemb, 'couleurs': s_couleurs, 'comores': s_comores, 'unique': s_unique, 'cta': s_cta, 'contact': K.s_contact, 'sub': K.s_sub}
def raw(i, t):
    a, b, k = SC[i]; img = FN[k](t - a, b - a)
    if k not in ('contact', 'sub'): img.paste(K.LG, (W - K.LG.width - 36, 36), K.LG)
    return img
def frame(t):
    i = max(j for j, s in enumerate(SC) if t >= s[0]); tt = t - SC[i][0]; img = raw(i, t)
    if i > 0 and tt < .42:  # volet diagonal à arête orange
        prev = raw(i - 1, t); u = easeio(tt / .42); off = -H * .35 + (W + H * .7) * u
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon([(0, 0), (off + H * .35, 0), (off - H * .35, H), (0, H)], fill=255)
        prev.paste(img, (0, 0), m); dd = ImageDraw.Draw(prev); dd.line([(off + H * .35, 0), (off - H * .35, H)], fill=OR, width=14); img = prev
    if SC[i][2] != 'contact': K.subtitle(img, t)
    return img
if __name__ == '__main__':
    out = sys.argv[1]; a0 = float(sys.argv[2]); a1 = min(float(sys.argv[3]), TOTAL)
    if out.endswith('.png'):
        frame(a0).convert('RGB').save(out); sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for n in range(int(round(a0 * 30)), int(round(a1 * 30))): ff.stdin.write(frame(n / 30).convert('RGB').tobytes())
    ff.stdin.close(); ff.wait()
