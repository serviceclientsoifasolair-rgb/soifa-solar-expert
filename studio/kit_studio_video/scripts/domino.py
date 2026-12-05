import sys, math, random, subprocess
sys.path.insert(0, '/home/claude/scripts')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from eng3d import *
W, H = 1080, 1920; SS = 1.5; RW, RH = int(W * SS), int(H * SS); FPS = 30
OR = (255, 128, 32); CU = (214, 140, 82); WH = (255, 255, 255)
def AN(s): return ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf', max(8, int(s)))
_DM = '/usr/share/fonts/truetype/google-fonts/ofl/dmsans/DMSans[opsz,wght].ttf'
def DM(s, w=500):
    f = ImageFont.truetype(_DM, max(8, int(s)))
    try: f.set_variation_by_axes([14, w])
    except Exception: pass
    return f
def cl(x): return max(0.0, min(1.0, x))
def ease(x): x = cl(x); return 1 - (1 - x) ** 3
def eio(x): x = cl(x); return x * x * (3 - 2 * x)
def lerp(a, b, u): return np.array(a, float) + (np.array(b, float) - np.array(a, float)) * u
T_FLASH = 7.5; TOTAL = 21.6
RNG = np.random.default_rng(5)

# ======================= SCÈNE 1 : LA MAISON =======================
def tex_glass(w, h, mull, warm):
    def f(t):
        e = WIN(t)
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        y = np.linspace(0, 1, h)[:, None]
        hot = np.array([255, 190, 115]) * (0.55 + .45 * y) if warm else np.array([255, 205, 140]) * (0.6 + .4 * y)
        dark = np.array([14, 18, 26]) + 20 * (1 - y)
        g = (dark + (hot - dark) * e).astype(np.uint8); g = np.repeat(g[:, None, :], w, 1)
        im.paste(Image.fromarray(g, 'RGB'), (0, 0))
        # plafonniers et silhouettes intérieures
        if e > .02:
            for k in range(3):
                cx = int(w * (.2 + .3 * k)); d.ellipse((cx - 60, -30, cx + 60, 30), fill=(255, 245, 220, int(230 * e)))
            d.rectangle((int(w * .12), int(h * .62), int(w * .42), int(h * .8)), fill=(70, 45, 30, int(160 * e)))
            d.rectangle((int(w * .62), int(h * .5), int(w * .66), int(h * .95)), fill=(60, 40, 25, int(140 * e)))
        for k in range(1, mull):
            x = int(w * k / mull); d.rectangle((x - 3, 0, x + 3, h), fill=(20, 20, 22, 255))
        d.rectangle((0, 0, w, 6), fill=(20, 20, 22, 255)); d.rectangle((0, h - 6, w, h), fill=(20, 20, 22, 255))
        # reflet de verre
        d.polygon([(int(w * .05), 0), (int(w * .18), 0), (int(w * .02), h), (0, h)], fill=(255, 255, 255, 18))
        return im
    return f
def tex_wood(w, h):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for x in range(0, w, 14): d.line([(x, 0), (x, h)], fill=(0, 0, 0, 70), width=2)
    return im
def tex_panel(w, h):
    im = Image.new('RGBA', (w, h), (18, 30, 62, 255)); d = ImageDraw.Draw(im)
    for i in range(1, 6): d.line([(w * i / 6, 0), (w * i / 6, h)], fill=(70, 90, 130, 200), width=2)
    for j in range(1, 10): d.line([(0, h * j / 10), (w, h * j / 10)], fill=(70, 90, 130, 200), width=2)
    d.rectangle((0, 0, w - 1, h - 1), outline=(170, 175, 185, 255), width=5)
    d.polygon([(0, 0), (w * .5, 0), (0, h * .4)], fill=(120, 150, 210, 40)); return im
GW = tex_glass(900, 330, 6, True); UW = tex_glass(500, 260, 3, False)
def WIN(t):  # intensité des lumières intérieures
    if t < 3.7: return 1.0
    if t < 4.9:
        return [1, .15, 1, .05, .8, 0, .6, .1, .9, 0, 0, .3, 0][int((t - 3.7) * 11) % 13]
    return 0.0
_nz = np.random.default_rng(9).normal(0, 1, (256, 256)); NOISE = Image.fromarray(np.clip(128 + _nz * 40, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
NOISE = Image.merge('RGBA', (NOISE, NOISE, NOISE, Image.new('L', (256, 256), 22)))
def front_tex(t):
    im = Image.new('RGBA', (1200, 450), (0, 0, 0, 0)); g = GW(t).resize((int(1200 * .75), int(450 * .833))); im.paste(g, (int(1200 * .05), int(450 * .117)))
    d = ImageDraw.Draw(im); e = WIN(t); d.rectangle((int(1200 * .05), int(450 * .95), int(1200 * .8), int(450 * .96)), fill=(255, 220, 170, int(160 * e)))
    return im
def up_tex(t):
    im = tex_wood(975, 390).copy(); g = UW(t).resize((int(975 * .525), int(390 * .62))); im.paste(g, (int(975 * .085), int(390 * .21)))
    d = ImageDraw.Draw(im); d.rectangle((0, 384, 975, 390), fill=(255, 210, 150, int(255 * WIN(t))))  # bandeau LED sous porte-à-faux
    return im
def house_boxes(t):
    B = []
    g = Box((0, 1.5, 0), (8, 3, 5), (150, 146, 140), shin=12, ks=.06, tex={'-z': front_tex}); g.ao = True; g.noise = NOISE; g.bevel = 70
    up = Box((1.2, 4.3, -.3), (6.5, 2.6, 4.4), (52, 46, 42), shin=18, ks=.1, tex={'-z': up_tex, '-x': tex_wood(660, 264)}); up.bevel = 50
    roof = Box((1.2, 5.66, -.3), (7.2, .14, 5.1), (190, 188, 182), shin=10, ks=.05); roof.bevel = 120
    B += [g, up, roof]
    for i in range(3):
        for j in range(2):
            p = Box((-.9 + i * 1.95, 5.95, -1.6 + j * 2.2), (1.8, .05, 1.9), (18, 30, 62), shin=60, ks=.9, tex={'+y': tex_panel(300, 320)})
            p.R = rotx(math.radians(-14)); p.pivot = p.c.copy(); B.append(p)
    cof = Box((-4.06, 1.5, -1.2), (.1, .55, .42), (150, 152, 158), shin=40, ks=.4); cof.bevel = 120; B.append(cof)
    B.append(Box((-1.0, .03, -6.5), (2.0, .06, 8.0), (52, 52, 56), shin=8, ks=.05))
    B.append(Box((1.5, .02, -8.0), (16, .04, 7), (22, 30, 22), shin=4, ks=.02))  # pelouse
    for k in range(4):
        z = -3.6 - k * 1.6; e = WIN(t) if t < 4.9 else 0
        for sx in (-2.3, .3):
            bl = Box((sx, .35, z), (.16, .7, .16), (34, 34, 36)); B.append(bl)
            lamp = Box((sx, .66, z), (.18, .05, .18), lerp((40, 40, 40), (255, 225, 170), e)); lamp.unlit = True; lamp.noshadow = True; B.append(lamp)
    pl = Box((5.6, .45, -2.6), (2.6, .9, 1.0), (70, 72, 70), shin=6, ks=.03); pl.ao = True; pl.bevel = 60; B.append(pl)
    return B, cof
STARS = [(RNG.uniform(0, RW), RNG.uniform(0, RH * .45), RNG.uniform(.4, 1.6), RNG.uniform(.3, 1)) for _ in range(260)]
SPARKS = []
def scene_house(t):
    u = eio(t / 7.6); pos = lerp((-7.5, 8.2, -19.5), (-8.2, 4.2, -12.0), u); tgt = lerp((.6, 2.6, 0), (-2.6, 1.8, -.6), eio((t - 4.2) / 3.2) * .9)
    if t > 6.7: k = ease((t - 6.7) / .8); pos = lerp(pos, (-5.2, 1.6, -1.35), k * .85); tgt = lerp(tgt, (-4.06, 1.5, -1.2), k)
    cam = Cam(pos, tgt, 40, RW, RH)
    e = WIN(t); dim = .35 if t > 4.9 else 1.0
    lights = [Light('dir', (-.45, .8, -.5), (150, 170, 220), .55 * dim ** .8), Light('pt', (.6, 1.4, -3.6), (255, 185, 110), 2.6 * e, 4.0), Light('pt', (-1.0, .9, -6.0), (255, 200, 140), 1.2 * e, 3.0),
              Light('pt', (2.2, 4.2, -3.3), (255, 200, 140), 1.4 * e, 3.5)]
    if 4.2 < t < 5.0 and int(t * 40) % 3 == 0: lights.append(Light('pt', (-4.3, 1.6, -1.2), (255, 220, 180), 3.0, 2.5))
    if t >= 5.0: lights.append(Light('pt', (-4.25, 1.5, -1.2), (255, 60, 20), .9 + .3 * math.sin(t * 6), 1.6))
    boxes, cof = house_boxes(t)
    # ciel
    y = np.linspace(0, 1, RH)[:, None]; top = np.array([5, 8, 18]); hor = np.array([22, 32, 56]) * (0.7 + .3 * dim)
    sky = (top + (hor - top) * y ** 1.6); img = Image.fromarray(np.repeat(sky[:, None, :], RW, 1).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(img)
    for sx, sy, r, a in STARS: d.ellipse((sx - r, sy - r, sx + r, sy + r), fill=(255, 255, 255, int(160 * a)))
    hz = cam.proj(cam.pos + nrm(cam.f * np.array([1, 0, 1])) * 3000 * np.array([1, 0, 1]) + np.array([0, -cam.pos[1], 0]))[0][0][1]
    hz = int(max(0, min(RH, hz)))
    gy = np.linspace(0, 1, RH - hz)[:, None]; grd = (np.array([16, 18, 24]) * (1 - gy) + np.array([6, 7, 9]) * gy)
    img.paste(Image.fromarray(np.repeat(grd[:, None, :], RW, 1).astype(np.uint8)), (0, hz))
    # brume d'horizon
    fog = Image.new('RGBA', (RW, RH), (0, 0, 0, 0)); ImageDraw.Draw(fog).rectangle((0, hz - 60, RW, hz + 40), fill=(60, 75, 110, 70)); img.alpha_composite(fog.filter(ImageFilter.GaussianBlur(40)))
    # reflets sol mouillé
    ref = Image.new('RGBA', (RW, RH), (0, 0, 0, 0)); render_boxes(ref, boxes, cam, lights, .12, t, mirror=True)
    ref = ref.filter(ImageFilter.GaussianBlur(6)); a = np.asarray(ref.split()[3]).astype(np.float32) * .30; ref.putalpha(Image.fromarray(a.astype(np.uint8))); img.alpha_composite(ref)
    sh = shadows(Image.new('L', (RW, RH), 0), boxes, cam, (-.45, .8, -.5), 150, 10); img.paste(Image.new('RGBA', (RW, RH), (0, 0, 0, 255)), (0, 0), sh.point(lambda v: int(v * .6)))
    render_boxes(img, boxes, cam, lights, .14 + .06 * dim, t)
    # étincelles du coffret
    global SPARKS
    if 4.2 < t < 5.2:
        for _ in range(10): SPARKS.append([np.array([-4.12, 1.5 + RNG.uniform(-.2, .2), -1.2 + RNG.uniform(-.15, .15)]), np.array([RNG.uniform(-2.5, -.4), RNG.uniform(-.5, 2.5), RNG.uniform(-1.5, 1.5)]), t])
    dd = ImageDraw.Draw(img)
    keep = []
    for p, v, t0 in SPARKS:
        age = t - t0
        if age < 0 or age > .7: continue
        P = p + v * age + np.array([0, -4.9 * age * age, 0]); P2 = p + v * max(0, age - .04) + np.array([0, -4.9 * max(0, age - .04) ** 2, 0])
        s, z = cam.proj(np.array([P, P2]))
        if (z > .2).all(): dd.line([tuple(s[0]), tuple(s[1])], fill=(255, 220, 160, int(255 * (1 - age / .7))), width=4)
        keep.append([p, v, t0])
    SPARKS = keep
    if t >= 5.0:  # braise rouge
        s, z = cam.proj(np.array([[-4.13, 1.5, -1.2]])); r = (26 + 6 * math.sin(t * 6)) * (1 + 6 * ease((t - 6.9) / .6))
        gl = Image.new('RGBA', (RW, RH), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((s[0][0] - r * 3, s[0][1] - r * 3, s[0][0] + r * 3, s[0][1] + r * 3), fill=(255, 70, 20, 120))
        img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(r * 1.2))); ImageDraw.Draw(img).ellipse((s[0][0] - r * .4, s[0][1] - r * .4, s[0][0] + r * .4, s[0][1] + r * .4), fill=(255, 200, 150, 255))
    out = bloom(img, .6, 1.1)
    # exposition : coupure
    if 4.9 <= t < 5.05: out = Image.blend(out, Image.new('RGB', out.size, (0, 0, 0)), .6)
    if t > 7.0:  # flash vers la scène 2
        out = Image.blend(out, Image.new('RGB', out.size, (255, 150, 80)), ease((t - 7.0) / .5) * .9)
    return out

# ======================= SCÈNE 2 : LES DOMINOS =======================
NAMES = ['COSSE', 'CÂBLE', 'PROTECTION', 'BATTERIE', 'ONDULEUR', 'TABLEAU', 'MAISON']
N = len(NAMES); SP = .95; TH, HT, WD = .22, 1.5, .78
T_TIP = 12.95
def chain():
    ts = []; t = T_TIP; Ts = []
    for i in range(N):
        T = .55 if i == 0 else .30; ts.append(t); Ts.append(T); t += T
    return ts, Ts
TS, TT = chain(); THC = math.asin((SP - TH) / HT)
def ang(i, t):
    ts, T = TS[i], TT[i]
    if t < ts: return 0.0
    if t < ts + T: return THC * ((t - ts) / T) ** 2
    if i == N - 1:
        u = cl((t - ts - T) / .35); return THC + (math.radians(84) - THC) * (u * u) - (math.radians(4) * math.sin(cl((t - ts - T - .35) / .3) * math.pi) if t > ts + T + .35 else 0)
    nu = cl((t - TS[i + 1]) / (TT[i + 1] + .5)); return THC + (math.radians(58) - THC) * eio(nu)
def hit(i, t): return cl(1 - (t - TS[i]) / 1.2) if t >= TS[i] else 0.0
LAB = {}
def label(i, t):
    key = (i, round(hit(i, t), 2), round((t * 3) % 1, 1) if i == 0 else 0)
    if key in LAB: return LAB[key]
    w, h = 320, 640; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((18, 18, w - 18, h - 18), 14, outline=CU + (150,), width=3)
    d.text((w / 2, 90), '%02d' % (i + 1), font=DM(40, 700), fill=OR + (255,), anchor='mm')
    s = NAMES[i]; sz = 92
    while d.textlength(s, font=AN(sz)) > w - 60: sz -= 2
    hcol = lerp(WH, (255, 150, 60), hit(i, t)); d.text((w / 2, h / 2 + 40), s, font=AN(sz), fill=tuple(int(c) for c in hcol) + (255,), anchor='mm')
    d.line([(w / 2 - 40, h - 110), (w / 2 + 40, h - 110)], fill=CU + (200,), width=3)
    if i == 0 and t < TS[0] + .8:  # point chaud (simulation thermique)
        pul = .75 + .25 * math.sin(t * 7); hot = Image.new('RGBA', (w, h), (0, 0, 0, 0)); hd = ImageDraw.Draw(hot)
        for r, c, a in [(150, (255, 40, 20), 70), (100, (255, 110, 20), 120), (55, (255, 210, 90), 200), (22, (255, 255, 220), 255)]:
            hd.ellipse((w / 2 - r, h - 190 - r, w / 2 + r, h - 190 + r), fill=c + (int(a * pul),))
        im.alpha_composite(hot.filter(ImageFilter.GaussianBlur(16)))
    if len(LAB) > 400: LAB.clear()
    LAB[key] = im; return im
def domino_boxes(t):
    B = []
    for i in range(N):
        x = i * SP; b = Box((x, HT / 2, 0), (TH, HT, WD), (16, 16, 19), shin=70, ks=.55, kr=1.0, rimc=(120, 110, 105), tex={'-x': (lambda tt, i=i: label(i, tt))})
        b.pivot = np.array([x + TH / 2, 0, 0]); b.R = rotz(-ang(i, t)); B.append(b)
    return B
EMB = []
def scene_dom(t):
    lt = t - T_FLASH
    k1 = eio(lt / 3.0); pos = lerp((-1.55, 1.05, -1.25), (-1.9, 1.25, -1.7), k1); tgt = lerp((0, .55, 0), (0, .6, 0), k1)
    k2 = eio((t - 10.4) / 2.6); pos = lerp(pos, (-3.4, 1.9, -3.0), k2); tgt = lerp(tgt, (1.6, .55, .2), k2)
    k3 = eio((t - 13.0) / 3.4); pos = lerp(pos, (-.4, 2.9, -5.2), k3); tgt = lerp(tgt, (3.6, .35, .3), k3)
    k4 = eio((t - 16.3) / 5.0); pos = lerp(pos, (0.2, 4.6, -6.6), k4 * .6)
    cam = Cam(pos, tgt, 38, RW, RH); boxes = domino_boxes(t)
    lights = [Light('pt', (1.2, 4.5, -1.6), (255, 240, 225), 1.6, 5.0), Light('pt', (6.5, 1.6, 3.0), (255, 140, 60), 1.0, 5.0), Light('dir', (-.6, .5, -.6), (120, 140, 190), .25)]
    if t < TS[0] + .8: lights.append(Light('pt', (-.2, .4, 0), (255, 90, 30), 1.2 * (.8 + .2 * math.sin(t * 7)), 1.0))
    img = Image.new('RGBA', (RW, RH), (4, 4, 6, 255))
    # sol studio : flaque de lumière
    fp, _ = cam.proj(np.array([[2.8, 0, 0]])); gl = Image.new('RGBA', (RW, RH), (0, 0, 0, 0))
    ImageDraw.Draw(gl).ellipse((fp[0][0] - RW * .9, fp[0][1] - RW * .35, fp[0][0] + RW * .9, fp[0][1] + RW * .35), fill=(70, 62, 58, 255)); img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(180)))
    ref = Image.new('RGBA', (RW, RH), (0, 0, 0, 0)); render_boxes(ref, boxes, cam, lights, .05, t, mirror=True)
    ref = ref.filter(ImageFilter.GaussianBlur(3)); a = np.asarray(ref.split()[3]).astype(np.float32) * .38; ref.putalpha(Image.fromarray(a.astype(np.uint8))); img.alpha_composite(ref)
    sh = shadows(Image.new('L', (RW, RH), 0), boxes, cam, (-.25, .9, .35), 200, 14); img.paste(Image.new('RGBA', (RW, RH), (0, 0, 0, 255)), (0, 0), sh.point(lambda v: int(v * .75)))
    render_boxes(img, boxes, cam, lights, .04, t)
    # braises / chaleur qui monte du domino 1, impacts
    global EMB
    d = ImageDraw.Draw(img)
    if t < TS[0] + .6 and RNG.random() < .8: EMB.append([np.array([-TH / 2 - .02, .45 + RNG.uniform(-.05, .05), RNG.uniform(-.15, .15)]), np.array([RNG.uniform(-.15, .05), RNG.uniform(.3, .7), RNG.uniform(-.1, .1)]), t, 1.6])
    for i in range(1, N):
        if abs(t - TS[i]) < 1 / 60:
            for _ in range(14): EMB.append([np.array([i * SP - TH / 2, HT * math.cos(THC), RNG.uniform(-.3, .3)]), np.array([RNG.uniform(-.6, .6), RNG.uniform(.2, 1.2), RNG.uniform(-.6, .6)]), t, .6])
    keep = []
    for p, v, t0, life in EMB:
        age = t - t0
        if age < 0 or age > life: continue
        P = p + v * age; s, z = cam.proj(np.array([P]))
        if z[0] > .2:
            r = 4 * (1 - age / life) + 1.5; d.ellipse((s[0][0] - r, s[0][1] - r, s[0][0] + r, s[0][1] + r), fill=(255, 170, 90, int(255 * (1 - age / life))))
        keep.append([p, v, t0, life])
    EMB = keep
    out = bloom(img, .55, 1.2)
    if lt < .6: out = Image.blend(out, Image.new('RGB', out.size, (255, 150, 80)), (1 - ease(lt / .6)) * .9)
    return out

# ======================= FINITION =======================
def vign():
    y, x = np.mgrid[0:H, 0:W]; r = np.sqrt(((x - W / 2) / (W * .75)) ** 2 + ((y - H / 2) / (H * .62)) ** 2); return np.clip(1 - .55 * np.clip(r - .45, 0, 1) ** 1.4, 0, 1)[:, :, None].astype(np.float32)
VG = vign(); GRAIN = [np.random.default_rng(k).normal(0, 5, (H, W, 1)).astype(np.float32) for k in range(4)]
CAPS = [(0.8, 3.3, 'Une maison. Une nuit ordinaire.'), (5.6, 6.9, 'Puis… plus rien.'), (8.6, 10.9, 'Et si la panne avait commencé six mois plus tôt…'),
        (10.9, 13.2, '…avec un détail de deux millimètres ?'), (16.4, 18.2, "Bienvenue dans l'effet domino.")]
def caption(img, t):
    for a, b, s in CAPS:
        if a <= t < b:
            q = ease((t - a) / .35) * (1 - ease((t - b + .3) / .3)); d = ImageDraw.Draw(img, 'RGBA'); f = DM(46, 500)
            sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((W / 2, 1712), s, font=f, fill=(0, 0, 0, int(220 * q)), anchor='mm'); img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
            d.text((W / 2, 1710 + 8 * (1 - q)), s, font=f, fill=(255, 255, 255, int(255 * q)), anchor='mm')
def tracked(d, xy, s, f, fill, tr):
    w = sum(d.textlength(c, font=f) for c in s) + tr * (len(s) - 1); x = xy[0] - w / 2
    for c in s: d.text((x, xy[1]), c, font=f, fill=fill, anchor='lm'); x += d.textlength(c, font=f) + tr
LOGO = Image.open('/home/claude/scripts/logo.png').convert('RGBA') if False else None
def titles(img, t):
    if 15.9 < t < 19.6:
        q = ease((t - 15.9) / .9) * (1 - ease((t - 19.1) / .5)); d = ImageDraw.Draw(img, 'RGBA')
        tracked(d, (W / 2, 360), "L'EFFET", DM(44, 400), (255, 255, 255, int(230 * q)), 22 * (1 + .4 * (1 - q)))
        f = AN(200); m = Image.new('L', img.size, 0); ImageDraw.Draw(m).text((W / 2, 520 + 30 * (1 - q)), 'DOMINO', font=f, anchor='mm', fill=int(255 * q))
        y = np.linspace(0, 1, H)[:, None]; gcol = (np.array([255, 214, 160]) * (1 - y * 3).clip(0, 1)[..., None] if False else None)
        grad = Image.fromarray(np.repeat((np.array([255, 205, 150]) + (np.array([235, 110, 30]) - np.array([255, 205, 150])) * np.clip((y - .22) / .1, 0, 1))[:, None, :], W, 1).astype(np.uint8)).convert('RGBA')
        img.paste(grad, (0, 0), m)
        q2 = ease((t - 16.7) / .6) * (1 - ease((t - 19.1) / .5)); d.text((W / 2, 690), 'Comment un détail fait tomber toute une installation', font=DM(34, 400), fill=(220, 220, 225, int(255 * q2)), anchor='mm')
def endcard(img, t):
    if t < 19.4: return img
    q = ease((t - 19.4) / .6); img = Image.blend(img.convert('RGB'), Image.new('RGB', img.size, (4, 4, 6)), q * .85).convert('RGBA')
    import kw as K
    lg = K.LG; s = 2.2 * (0.9 + .1 * q); lg = lg.resize((int(lg.width * s), int(lg.height * s)), Image.LANCZOS)
    a = np.asarray(lg.split()[3]).astype(np.float32) * q; lg.putalpha(Image.fromarray(a.astype(np.uint8))); img.alpha_composite(lg, (int(W / 2 - lg.width / 2), int(800 - lg.height / 2)))
    d = ImageDraw.Draw(img, 'RGBA'); q2 = ease((t - 20.0) / .6)
    tracked(d, (W / 2, 1060), 'NOUS CONSTRUISONS · NOUS ÉQUIPONS · NOUS ALIMENTONS', DM(26, 600), (255, 255, 255, int(220 * q2)), 3)
    tracked(d, (W / 2, 1140), 'LA SUITE ARRIVE', DM(30, 700), OR + (int(255 * q2),), 10)
    return img
def frame(t):
    sc = scene_house(t) if t < T_FLASH else scene_dom(t)
    im = sc.resize((W, H), Image.LANCZOS); a = np.asarray(im).astype(np.float32)
    a = a * VG + GRAIN[int(t * FPS) % 4]
    a = a * np.array([1.0, .985, .96]) + np.array([2, 1, 0])  # étalonnage chaud léger
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
    titles(im, t); im = endcard(im, t); im = im.convert('RGBA'); caption(im, t)
    return im.convert('RGB')
if __name__ == '__main__':
    out = sys.argv[1]; a0 = float(sys.argv[2]); a1 = min(float(sys.argv[3]), TOTAL)
    if out.endswith('.png'):
        # pour les étincelles/braises, simuler les frames précédentes rapidement
        frame(a0).save(out); sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for n in range(int(round(a0 * 30)), int(round(a1 * 30))): ff.stdin.write(frame(n / 30).tobytes())
    ff.stdin.close(); ff.wait()
