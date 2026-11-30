import numpy as np, cv2, subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter


_orig_text = ImageDraw.ImageDraw.text
def _text_alpha(self, xy, text, fill=None, font=None, anchor=None, **kw):
    img = getattr(self, '_image', None)
    if fill is not None and isinstance(fill, tuple) and len(fill) == 4 and fill[3] < 255 and img is not None and img.mode == 'RGB':
        if fill[3] <= 0: return
        l, t, r, b = self.textbbox(xy, text, font=font, anchor=anchor)
        l, t = int(l) - 2, int(t) - 2; r, b = int(r) + 2, int(b) + 2
        lay = Image.new('RGBA', (max(1, r - l), max(1, b - t)), (0, 0, 0, 0))
        ImageDraw.Draw(lay).text((xy[0] - l, xy[1] - t), text, fill=fill[:3] + (255,), font=font, anchor=anchor, **kw)
        a = lay.split()[3].point(lambda v: v * fill[3] // 255); lay.putalpha(a)
        img.paste(lay, (l, t), lay); return
    return _orig_text(self, xy, text, fill=fill, font=font, anchor=anchor, **kw)
ImageDraw.ImageDraw.text = _text_alpha

W, H, FPS = 720, 1280, 30
TOTAL = 115.0
FD = '/usr/share/fonts/truetype/google-fonts/'
def F(size, w='Bold'): return ImageFont.truetype(FD + f'Poppins-{w}.ttf', size)
BLUE = (21, 101, 192); NAVY = (10, 31, 61); ORANGE = (247, 150, 0); YEL = (255, 202, 40)
GREEN = (67, 160, 71); WHITE = (255, 255, 255); GOLD = (255, 205, 90)
U = '/mnt/user-data/uploads/'
LOGO = Image.open('/home/claude/work/logo_soifa.png').convert('RGBA')

def clamp01(x): return max(0.0, min(1.0, x))
def ease(x): x = clamp01(x); return 1 - (1 - x) ** 3
def easeio(x): x = clamp01(x); return x * x * (3 - 2 * x)

_lc = {}
def logo(width):
    width = int(width)
    if width not in _lc:
        h = int(LOGO.height * width / LOGO.width)
        _lc[width] = LOGO.resize((width, h), Image.LANCZOS)
    return _lc[width]

def with_alpha(im, a):
    if a >= 0.999: return im
    im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a))); return im

def vgrad(c1, c2):
    t = np.linspace(0, 1, H)[:, None, None]
    arr = np.array(c1)[None, None, :] * (1 - t) + np.array(c2)[None, None, :] * t
    return Image.fromarray(np.repeat(arr, W, axis=1).astype(np.uint8), 'RGB')
LIGHT = vgrad((255, 255, 255), (222, 236, 250))
DARK = vgrad((8, 22, 46), (18, 58, 115))

EMO = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
_emc = {}
def emoji(ch, size):
    k = (ch, size)
    if k not in _emc:
        im = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((80, 80), ch, font=EMO, embedded_color=True, anchor='mm')
        im = im.crop(im.getbbox() or (0, 0, 160, 160)); r = size / max(im.size)
        _emc[k] = im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)
    return _emc[k]

def contour_logo(width, stroke=8):
    L = logo(width); pad = stroke + 14
    a = np.array(L.split()[3]); A = np.zeros((L.height + 2 * pad, L.width + 2 * pad), np.uint8)
    A[pad:pad + L.height, pad:pad + L.width] = a
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * stroke + 1, 2 * stroke + 1))
    ring = cv2.GaussianBlur(cv2.dilate(A, k), (3, 3), 0)
    shadow = cv2.GaussianBlur(cv2.dilate(A, k), (0, 0), 6)
    out = Image.new('RGBA', (A.shape[1], A.shape[0]), (0, 0, 0, 0))
    sh = Image.new('RGBA', out.size, (0, 0, 0, 0)); sh.putalpha(Image.fromarray((shadow * 0.4).astype(np.uint8)))
    out.alpha_composite(sh, (0, 3))
    wh = Image.new('RGBA', out.size, (255, 255, 255, 0)); wh.putalpha(Image.fromarray(ring))
    out.alpha_composite(wh); out.alpha_composite(L, (pad, pad))
    return out
_cl = {}
def contour_logo_c(width):
    width = int(round(width / 4) * 4)
    if width not in _cl: _cl[width] = contour_logo(width)
    return _cl[width]
CORNER = contour_logo(170, 6)

def bottom_band(start=900):
    arr = np.zeros((H, W, 4), np.uint8)
    for y in range(start, H): arr[y, :, 3] = int(min(1, (y - start) / 220) * 230)
    arr[..., :3] = (6, 18, 38)
    return Image.fromarray(arr, 'RGBA')
BAND = bottom_band()
TOPSHADE = Image.fromarray(np.dstack([np.zeros((H, W, 3), np.uint8), np.tile((np.clip(1 - np.arange(H) / 200, 0, 1) * 70).astype(np.uint8)[:, None], (1, W))]), 'RGBA')

# ------------------------------------------------------------ media sources
def compose(frame_rgb, z):
    """frame_rgb: np array RGB. Returns PIL 720x1280 with cover or blurred-fit."""
    h, w = frame_rgb.shape[:2]
    if h / w >= 1.4:  # vertical -> cover
        s = max(W / w, H / h) * z
        fr = cv2.resize(frame_rgb, (int(w * s) + 1, int(h * s) + 1), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
        oy, ox = (fr.shape[0] - H) // 2, (fr.shape[1] - W) // 2
        return Image.fromarray(fr[oy:oy + H, ox:ox + W])
    # landscape/square: blurred cover background + fitted foreground
    s = max(W / w, H / h)
    small = cv2.resize(frame_rgb, (max(1, int(w * s / 10)), max(1, int(h * s / 10))), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), 4)
    bg = cv2.resize(small, (int(w * s) + 1, int(h * s) + 1), interpolation=cv2.INTER_LINEAR)
    oy, ox = (bg.shape[0] - H) // 2, (bg.shape[1] - W) // 2
    bg = (bg[oy:oy + H, ox:ox + W].astype(np.float32) * 0.82).astype(np.uint8)
    img = Image.fromarray(bg)
    fs = (W * 1.0 / w) * z if w / h > 0.9 else (W * 0.92 / w) * z
    fw, fh = int(w * fs), int(h * fs)
    fg = Image.fromarray(cv2.resize(frame_rgb, (fw, fh), interpolation=cv2.INTER_AREA if fs < 1 else cv2.INTER_LINEAR))
    x0 = (W - fw) // 2; y0 = int(560 - fh / 2)
    img.paste(fg, (x0, y0))
    return img

class Img:
    def __init__(self, path, z0=1.0, z1=1.08):
        self.a = np.array(Image.open(path).convert('RGB')); self.z0, self.z1 = z0, z1
    def frame(self, p): return compose(self.a, self.z0 + (self.z1 - self.z0) * easeio(p))

class Vid:
    def __init__(self, path, start, dur, z0=1.0, z1=1.05):
        self.path, self.start, self.dur, self.z0, self.z1 = path, start, dur, z0, z1; self.frames = None
    def load(self):
        cap = cv2.VideoCapture(self.path); fps = cap.get(5) or 30
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(self.start * fps)); self.frames = []
        for _ in range(int(self.dur * fps) + 2):
            ok, f = cap.read()
            if not ok: break
            h, w = f.shape[:2]
            s = (max(W / w, H / h) if h / w >= 1.4 else W / w) * 1.15
            if s < 1: f = cv2.resize(f, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
            self.frames.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
        self.fps = fps
    def frame(self, p):
        if self.frames is None: self.load()
        i = min(len(self.frames) - 1, int(p * self.dur * self.fps))
        return compose(self.frames[i], self.z0 + (self.z1 - self.z0) * p)
    def free(self): self.frames = None

class Store:  # cleaned clip with tracked logo overlay
    def __init__(self, path, start, dur):
        self.v = Vid(path, start, dur, 1.0, 1.04); self.pos = np.load(path.replace('.mp4', '_pos.npy')); self.s0 = int(start * 30)
    def frame(self, p):
        img = self.v.frame(p); z = 1.0 + 0.04 * p
        pi = min(self.s0 + int(p * self.v.dur * 30), len(self.pos) - 1)
        if not np.isnan(self.pos[pi, 0]):
            cx, cy, sc = self.pos[pi]
            ox = (720 * z - W) / 2; oy = (1280 * z - H) / 2
            cl = contour_logo_c(236 * sc * z)
            img.paste(cl, (int(cx * z - ox - cl.width / 2), int(cy * z - oy - cl.height / 2)), cl)
        return img

# ------------------------------------------------------------ overlays
def caption(img, t, title, sub=None, kicker=None):
    img.paste(BAND, mask=BAND)
    d = ImageDraw.Draw(img, 'RGBA')
    q = ease((t - 0.15) / 0.6); a = int(255 * q); dx = int(-50 * (1 - q))
    y = 1120
    if kicker:
        d.text((44 + dx, y - 62), kicker.upper(), font=F(22, 'Bold'), fill=GOLD + (a,), anchor='lm')
    d.text((44 + dx, y), title, font=F(44, 'Bold'), fill=(255, 255, 255, a), anchor='lm')
    if sub:
        q2 = ease((t - 0.5) / 0.6)
        d.text((44, y + 55), sub, font=F(27, 'Medium'), fill=(225, 232, 245, int(255 * q2)), anchor='lm')
        d.rectangle((44, y + 88, 44 + int(150 * q2), y + 92), fill=ORANGE + (int(255 * q2),))
    return img

def corner_logo(img, a=1.0):
    img.paste(TOPSHADE, mask=TOPSHADE)
    c = with_alpha(CORNER, a); img.paste(c, (8, 10), c)

def text_c(d, y, s, font, fill, a=255, x=None):
    d.text((W // 2 if x is None else x, y), s, font=font, fill=fill + (a,), anchor='mm')

# ------------------------------------------------------------ scenes
def s_logo_intro(t, dur):
    img = LIGHT.copy(); d = ImageDraw.Draw(img, 'RGBA')
    cx, cy = W // 2, 520
    # rays
    for i in range(16):
        ang = math.radians(t * 8 + i * 22.5)
        L = 900 * ease(t / 1.6)
        pts = [(cx, cy), (cx + L * math.cos(ang - .04), cy + L * math.sin(ang - .04)), (cx + L * math.cos(ang + .04), cy + L * math.sin(ang + .04))]
        d.polygon(pts, fill=(255, 196, 40, 16))
    # glow
    g = ease((t - 0.2) / 1.2)
    for r, al in [(260, 18), (190, 24), (130, 30)]:
        rr = r * g; d.ellipse((cx - rr, cy - 90 - rr, cx + rr, cy - 90 + rr), fill=(255, 210, 80, al))
    # logo reveal: scale + fade
    q = ease((t - 0.6) / 1.4)
    if q > 0:
        L = with_alpha(logo(int(560 * (0.82 + 0.18 * q))), q)
        img.paste(L, (cx - L.width // 2, cy - L.height // 2), L)
    d = ImageDraw.Draw(img, 'RGBA')
    q2 = ease((t - 2.4) / 0.8); a2 = int(255 * q2)
    text_c(d, 820 + 20 * (1 - q2), 'Énergie solaire  •  Projets clé en main', F(30, 'Medium'), NAVY, a2)
    q3 = ease((t - 3.2) / 0.8); a3 = int(255 * q3)
    d.rounded_rectangle((W // 2 - 150, 880, W // 2 + 150, 936), 28, fill=BLUE + (a3,))
    text_c(d, 908, 'COMORES', F(28, 'Bold'), WHITE, a3)
    return img

def s_cards(title, items, bg, subtitle=None):
    def fn(t, dur):
        img = bg.copy() if not callable(bg) else bg(t / dur)
        if img.mode != 'RGB': img = img.convert('RGB')
        dark = Image.new('RGBA', (W, H), (6, 18, 40, 175)); img.paste(dark, mask=dark)
        d = ImageDraw.Draw(img, 'RGBA')
        a0 = int(255 * ease(t / 0.5))
        text_c(d, 250, title[0], F(52, 'Bold'), WHITE, a0)
        if len(title) > 1: text_c(d, 318, title[1], F(52, 'Bold'), GOLD, a0)
        for i, it in enumerate(items):
            q = ease((t - 0.5 - i * 0.45) / 0.5)
            if q <= 0: continue
            a = int(255 * q); y = 450 + i * 130; x = 80 + int(40 * (1 - q))
            d.rounded_rectangle((x - 20, y - 50, W - 60, y + 50), 26, fill=(255, 255, 255, int(26 * q)), outline=GOLD + (a,), width=2)
            d.ellipse((x, y - 22, x + 44, y + 22), fill=ORANGE + (a,))
            d.text((x + 22, y), str(i + 1), font=F(24, 'Bold'), fill=(255, 255, 255, a), anchor='mm')
            d.text((x + 66, y), it, font=F(31, 'Medium'), fill=(255, 255, 255, a), anchor='lm')
        if subtitle:
            q = ease((t - 0.6 - len(items) * 0.45) / 0.5)
            text_c(d, 450 + len(items) * 130 + 20, subtitle, F(28, 'Medium'), GOLD, int(255 * q))
        corner_logo(img)
        return img
    return fn

def s_study(t, dur):
    p = t / dur
    img = Image.new('RGB', (W, H), (11, 37, 69)); d = ImageDraw.Draw(img, 'RGBA')
    for x in range(0, W, 30): d.line((x, 0, x, H), fill=(40, 80, 130, 90 if x % 150 else 160))
    for y in range(0, H, 30): d.line((0, y, W, y), fill=(40, 80, 130, 90 if y % 150 else 160))
    a0 = int(255 * ease(t / 0.5))
    d.text((W // 2, 175), 'ÉTUDE & CONCEPTION', font=F(44, 'Bold'), fill=(255, 255, 255, a0), anchor='mm')
    d.text((W // 2, 228), 'Ingénieurs  •  Designers', font=F(28, 'Medium'), fill=GOLD + (a0,), anchor='mm')
    X0, Y0, X1, Y1 = 110, 320, 610, 900; lc = (230, 240, 255, 255)
    pw = clamp01(p / 0.25)
    per = [(X0, Y1, X0, Y0), (X0, Y0, X1, Y0), (X1, Y0, X1, Y1), (X1, Y1, 420, Y1)]
    tot = sum(abs(a - c) + abs(b - e) for a, b, c, e in per); acc = 0; lim = pw * tot
    for a, b, c, e in per:
        L_ = abs(a - c) + abs(b - e)
        if acc >= lim: break
        f = min(1, (lim - acc) / L_); d.line((a, b, a + (c - a) * f, b + (e - b) * f), fill=lc, width=7); acc += L_
    if pw >= 1:
        d.line((X0, Y1, 300, Y1), fill=lc, width=7)
        d.arc((180, Y1 - 120, 420, Y1 + 120), 270, 360, fill=YEL + (255,), width=3)
    items = [((190, 420, 236, 760), (247, 150, 0)), ((285, 420, 331, 760), (247, 150, 0)), ((380, 420, 426, 760), (247, 150, 0)),
             ((X0 + 8, 360, X0 + 38, 840), (66, 165, 245)), ((480, Y0 + 10, X1 - 10, 440), (120, 200, 255)),
             ((480, 470, X1 - 10, 590), (255, 202, 40)), ((470, 780, 590, 850), (67, 160, 71))]
    for k, (b, c) in enumerate(items):
        q = clamp01((p - 0.27 - k * 0.05) / 0.08)
        if q <= 0: continue
        x0, y0, x1, y1 = b; d.rectangle((x0, y0, x1, y0 + (y1 - y0) * ease(q)), fill=c + (int(140 * q),), outline=c + (int(255 * q),), width=3)
    q = clamp01((p - 0.7) / 0.12)
    if q > 0:
        c = YEL + (int(255 * q),)
        d.line((X0, Y0 - 34, X1, Y0 - 34), fill=c, width=2); d.text(((X0 + X1) / 2, Y0 - 54), 'Plan sur mesure', font=F(24, 'Bold'), fill=c, anchor='mm')
    # designer cursor sketch
    q = clamp01((p - 0.75) / 0.2)
    if q > 0:
        a = int(255 * q)
        d.rounded_rectangle((70, 960, W - 70, 1150), 26, fill=(255, 255, 255, int(22 * q)), outline=GOLD + (a,), width=2)
        d.text((W // 2, 1010), 'Analyse de vos besoins', font=F(30, 'Medium'), fill=(255, 255, 255, a), anchor='mm')
        d.text((W // 2, 1058), 'Design de votre espace', font=F(30, 'Medium'), fill=(255, 255, 255, a), anchor='mm')
        d.text((W // 2, 1106), 'Dimensionnement énergie', font=F(30, 'Medium'), fill=GOLD + (a,), anchor='mm')
    corner_logo(img)
    return img

def s_surmesure(t, dur):
    img = LIGHT.copy(); d = ImageDraw.Draw(img, 'RGBA')
    q = ease(t / 0.6); a = int(255 * q)
    text_c(d, 470, 'Chaque projet est', F(46, 'Medium'), NAVY, a)
    s = 0.7 + 0.3 * ease((t - 0.3) / 0.6)
    big = Image.new('RGBA', (W, 200), (0, 0, 0, 0)); bd = ImageDraw.Draw(big)
    bd.text((W // 2, 100), 'SUR MESURE', font=F(86, 'Bold'), fill=ORANGE + (255,), anchor='mm')
    big = big.resize((int(W * s), int(200 * s)), Image.LANCZOS); big = with_alpha(big, ease((t - 0.3) / 0.5))
    img.paste(big, (W // 2 - big.width // 2, 570 - big.height // 2), big)
    d = ImageDraw.Draw(img, 'RGBA')
    q2 = ease((t - 1.0) / 0.6)
    d.rectangle((W // 2 - int(160 * q2), 660, W // 2 + int(160 * q2), 666), fill=BLUE + (255,))
    L = with_alpha(logo(260), ease((t - 1.3) / 0.6)); img.paste(L, (W // 2 - L.width // 2, 760), L)
    return img

def s_sectors(t, dur):
    img = DARK.copy(); d = ImageDraw.Draw(img, 'RGBA')
    a0 = int(255 * ease(t / 0.4))
    text_c(d, 170, 'NOUS RÉALISONS', F(50, 'Bold'), WHITE, a0)
    text_c(d, 232, 'vos espaces professionnels', F(32, 'Medium'), GOLD, a0)
    tiles = [('🛒', 'Magasins'), ('🛍️', 'Boutiques'), ('🏢', 'Bureaux'), ('🏫', 'Établissements'),
             ('🏨', 'Hôtellerie'), ('🍽️', 'Restauration'), ('🧊', 'Chaîne du froid'), ('☀️', 'Énergie solaire')]
    cols = [ORANGE, (236, 64, 122), BLUE, (0, 137, 123), (126, 58, 220), (245, 124, 20), (66, 165, 245), YEL]
    for i, (e, l1) in enumerate(tiles):
        q = ease((t - 0.3 - i * 0.32) / 0.4)
        if q <= 0: continue
        cx = 190 + (i % 2) * 340; cy = 360 + (i // 2) * 175; a = int(255 * q); sc = 0.88 + 0.12 * q
        w2, h2 = int(150 * sc), int(70 * sc)
        d.rounded_rectangle((cx - w2, cy - h2, cx + w2, cy + h2), 24, fill=(255, 255, 255, int(24 * q)), outline=cols[i] + (a,), width=3)
        em = with_alpha(emoji(e, int(58 * sc)), q); img.paste(em, (cx - w2 + 20, cy - em.height // 2), em)
        d = ImageDraw.Draw(img, 'RGBA')
        d.text((cx - w2 + 94, cy), l1, font=F(25 if len(l1) > 12 else 28, 'Bold'), fill=(255, 255, 255, a), anchor='lm')
    corner_logo(img)
    return img

def s_cta(t, dur):
    img = DARK.copy(); d = ImageDraw.Draw(img, 'RGBA')
    q = ease(t / 0.5); a = int(255 * q)
    text_c(d, 330, 'Vous avez un projet ?', F(50, 'Bold'), WHITE, a)
    q2 = ease((t - 0.8) / 0.6); a2 = int(255 * q2)
    text_c(d, 410, 'Nous nous occupons de tout.', F(38, 'Medium'), GOLD, a2)
    q3 = ease((t - 1.6) / 0.6); a3 = int(255 * q3)
    d.rounded_rectangle((60, 520, W - 60, 900), 30, fill=(255, 255, 255, int(235 * q3)))
    text_c(d, 575, 'Contactez-nous', F(36, 'Bold'), BLUE, a3)
    rows = [('WhatsApp France', '+33 7 45 01 69 13'), ('Comores', '+269 487 10 26'), ('Comores', '+269 337 07 33')]
    for i, (k, v) in enumerate(rows):
        y = 650 + i * 68
        d.text((105, y), k, font=F(24, 'Regular'), fill=(90, 100, 120, a3), anchor='lm')
        d.text((W - 105, y), v, font=F(32, 'Bold'), fill=NAVY + (a3,), anchor='rm')
    text_c(d, 858, 'serviceclientsoifasolair@gmail.com', F(25, 'Medium'), (70, 85, 110), a3)
    q4 = ease((t - 2.4) / 0.5); a4 = int(255 * q4)
    d.rounded_rectangle((110, 960, W - 110, 1040), 40, fill=GREEN + (a4,))
    text_c(d, 1000, 'Demandez votre étude', F(32, 'Bold'), WHITE, a4)
    corner_logo(img)
    return img

def s_outro(t, dur):
    img = LIGHT.copy(); d = ImageDraw.Draw(img, 'RGBA')
    cx, cy = W // 2, 400
    for i in range(16):
        ang = math.radians(-t * 6 + i * 22.5); L = 950
        d.polygon([(cx, cy), (cx + L * math.cos(ang - .035), cy + L * math.sin(ang - .035)), (cx + L * math.cos(ang + .035), cy + L * math.sin(ang + .035))], fill=(255, 196, 40, 13))
    q = ease(t / 1.0)
    L = with_alpha(logo(int(540 * (0.85 + 0.15 * q))), q); img.paste(L, (cx - L.width // 2, cy - L.height // 2), L)
    d = ImageDraw.Draw(img, 'RGBA')
    # slogan words timed to voice (p17 starts 101.4 => t = 2.4 into outro at 99.0)
    words = [('Nous construisons.', 2.45, NAVY), ('Nous équipons.', 3.55, BLUE), ('Nous alimentons.', 4.6, ORANGE)]
    for i, (w_, ts, c) in enumerate(words):
        q = ease((t - ts) / 0.5)
        if q <= 0: continue
        y = 700 + i * 72 + int(18 * (1 - q))
        text_c(d, y, w_, F(48, 'Bold'), c, int(255 * q))
    q = ease((t - 7.6) / 0.7); a = int(255 * q)
    d.rectangle((W // 2 - int(170 * q), 940, W // 2 + int(170 * q), 944), fill=GOLD + (a,))
    text_c(d, 995, 'L’énergie solaire, à vos côtés.', F(36, 'Medium'), NAVY, a)
    q = ease((t - 9.6) / 0.7); a = int(255 * q)
    text_c(d, 1090, 'Réalisateur de projets concrets', F(26, 'Bold'), (60, 75, 100), a)
    text_c(d, 1128, 'Clé en main  •  Rien au hasard', F(26, 'Medium'), (60, 75, 100), a)
    text_c(d, 1200, '+33 7 45 01 69 13  •  +269 487 10 26', F(24, 'Medium'), BLUE, a)
    fo = clamp01((t - (dur - 1.0)) / 1.0)
    if fo > 0:
        blk = Image.new('RGBA', (W, H), (255, 255, 255, int(255 * fo))); img.paste(blk, mask=blk)
    return img

def media_scene(src, title=None, sub=None, kicker=None, logo_corner=True):
    def fn(t, dur):
        img = src.frame(t / dur)
        if logo_corner: corner_logo(img)
        if title: caption(img, t, title, sub, kicker)
        return img
    return fn

def montage(srcs, title=None, sub=None, kicker=None):
    def fn(t, dur):
        n = len(srcs); seg = dur / n; k = min(n - 1, int(t / seg)); lt = t - k * seg
        img = srcs[k].frame(lt / seg)
        if k > 0 and lt < 0.25:
            prev = srcs[k - 1].frame(1.0); img = Image.blend(prev, img, lt / 0.25)
        corner_logo(img)
        if title: caption(img, t, title, sub, kicker)
        return img
    return fn

# ------------------------------------------------------------ timeline
C = '/home/claude/work/clean/'
I = lambda n, z0=1.0, z1=1.08: Img(U + n, z0, z1)
SCENES = [  # (start, end, fn)
    (0.0, 7.0, s_logo_intro),
    (7.0, 11.0, media_scene(I('6f7b7a85-image.png', 1.0, 1.10), 'Votre partenaire', 'De l’étude à la réalisation', 'SoifaSolaïR')),
    (11.0, 17.6, s_cards(('NOTRE RÔLE',), ['Vous accompagner', 'Sécuriser vos investissements', 'Donner vie à vos projets'],
                         lambda p: Img.__new__(Img))),
    (17.6, 25.0, s_study),
    (25.0, 28.6, s_surmesure),
    (28.6, 35.6, montage([Vid(U + 'da39e8b8-1000165438.mp4', 0.3, 2.6), Vid(U + '9a1a6218-1000165437.mp4', 0.5, 2.4), Vid(U + '84bc4858-1000137622.mp4', 2.0, 2.4)],
                         'Exécution', 'Fabrication • Livraison • Installation')),
    (35.6, 40.6, media_scene(Vid(U + 'ae60a6dd-1000157160.mp4', 2.0, 5.0, 1.0, 1.06), 'Projets concrets', 'Clé en main • Rien au hasard')),
    (40.6, 47.0, s_sectors),
    (47.0, 52.6, media_scene(Store(C + '6747087c-1000165874.mp4', 9.4, 5.6), 'Vos espaces', 'Prêts à accueillir vos clients', logo_corner=False)),
    (52.6, 60.6, montage([Vid(U + '740e9697-1000160943.mp4', 1.0, 4.0, 1.08, 1.12), I('1c9fcb6e-image.png', 1.0, 1.08)],
                         'Chaîne du froid', 'Chambres froides & congélateurs solaires')),
    (60.6, 65.4, media_scene(I('f33555a1-image.png', 1.0, 1.10), 'Systèmes solaires', 'Conçus pour vos besoins')),
    (65.4, 70.6, montage([Vid(U + '84bc4858-1000137622.mp4', 12.0, 1.8), I('23ef31af-image.png', 1.05, 1.12), I('6228e421-image.png', 1.05, 1.12)],
                         'Équipements', 'Onduleurs • Batteries • Câbles • Protections')),
    (70.6, 76.2, montage([I('cd4b6f6e-image.png', 1.0, 1.06), I('265b43e3-image.png', 1.0, 1.06)],
                         'De la maison', 'aux grandes installations')),
    (76.2, 83.6, montage([I('aae56ae2-image.png', 1.0, 1.08), I('f89a84bd-image.jpg', 1.0, 1.06)],
                         'Énergie fiable', 'Jour et nuit, même pendant les coupures')),
    (83.6, 90.6, s_cards(('NOTRE DEVOIR',), ['Un travail sérieux', 'Des installations durables', 'Un suivi à chaque étape'], None)),
    (90.6, 99.0, s_cta),
    (99.0, 115.0, s_outro),
]
# fix card backgrounds
_role_bg = Vid(U + '27f22c66-1000158797.mp4', 4.0, 7.0, 1.05, 1.12)
_duty_bg = Vid(U + '27f22c66-1000158797.mp4', 20.0, 7.5, 1.05, 1.12)
SCENES[2] = (11.0, 17.6, s_cards(('NOTRE RÔLE',), ['Vous accompagner', 'Sécuriser vos investissements', 'Donner vie à vos projets'], lambda p: _role_bg.frame(p)))
SCENES[14] = (83.6, 90.6, s_cards(('NOTRE DEVOIR',), ['Un travail sérieux', 'Des installations durables', 'Un suivi à chaque étape'], lambda p: _duty_bg.frame(p)))
XF = 9
def _objs_of(fn):
    out = []
    for c in (fn.__closure__ or []):
        v = c.cell_contents
        if isinstance(v, Vid): out.append(v)
        elif isinstance(v, Store): out.append(v.v)
        elif isinstance(v, list): out += [x for x in v if isinstance(x, Vid)]
        elif callable(v) and getattr(v, '__closure__', None): out += _objs_of(v)
    return out

if __name__ == '__main__':
    out = sys.argv[1]
    only = float(sys.argv[2]) if len(sys.argv) > 2 else None
    if only is not None:  # preview single time
        for s, e, fn in SCENES:
            if s <= only < e: fn(only - s, e - s).convert('RGB').save(out); break
        sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    N = int(TOTAL * FPS)
    for i in range(N):
        t = i / FPS
        k = next(j for j, (s, e, _) in enumerate(SCENES) if s <= t < e or j == len(SCENES) - 1)
        s, e, fn = SCENES[k]
        im = fn(t - s, e - s).convert('RGB')
        # crossfade from previous scene in first XF frames
        if k > 0 and (t - s) < XF / FPS:
            ps, pe, pfn = SCENES[k - 1]
            prev = pfn(pe - ps - 1e-3, pe - ps).convert('RGB')
            im = Image.blend(prev, im, (t - s) / (XF / FPS))
        ff.stdin.write(im.tobytes())
        if i % 300 == 0: print('frame', i, flush=True)
        if k >= 2:
            for obj in _objs_of(SCENES[k - 2][2]):
                obj.free()
    ff.stdin.close(); ff.wait()
