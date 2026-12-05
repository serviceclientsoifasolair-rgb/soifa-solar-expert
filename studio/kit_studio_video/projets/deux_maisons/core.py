# -*- coding: utf-8 -*-
"""Style « Aurore de verre » — moteur commun (fond aurore, verre dépoli, typo, maison 3D)."""
import math, subprocess
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
KIT = '/home/user/soifa-solar-expert/studio/kit_studio_video/'
# ---------- palette ----------
INK = (10, 6, 20); WHITE = (248, 244, 255); MUTE = (190, 176, 212); DIM = (120, 106, 146)
CORAL = (255, 124, 92); ROSE = (240, 82, 138); VIOLET = (150, 128, 255); AMBER = (255, 186, 86)
MINT = (110, 240, 196); RED = (255, 92, 92); WA = (37, 211, 102)
KITC = [(255, 214, 168), (255, 150, 190), (170, 205, 255)]  # champagne, rose, glace
# ---------- polices ----------
FD = '/usr/share/fonts/opentype/inter/InterDisplay-'
@lru_cache(None)
def F(s, w='Regular'): return ImageFont.truetype(f'{FD}{w}.otf', max(6, int(s)))
@lru_cache(None)
def M(s, w='Medium'): return ImageFont.truetype(f'/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-{w}.ttf', max(6, int(s)))
# ---------- courbes ----------
def cl(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ease(x): x = cl(x); return 1 - (1 - x) ** 3
def eio(x): x = cl(x); return x * x * (3 - 2 * x)
def expo(x): x = cl(x); return 1 - 2 ** (-10 * x) if x < 1 else 1
def back(x, s=1.6): x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def win(t, a, b, fi=.35, fo=.35):  # fenêtre d'apparition
    return min(ease((t - a) / fi), 1 - ease((t - (b - fo)) / fo)) if t < b else 0.0
def lerp(a, b, u): return a + (b - a) * u
def mix(c1, c2, u): return tuple(int(lerp(a, b, u)) for a, b in zip(c1, c2))
def A(c, a): return tuple(c[:3]) + (int(cl(a) * 255),)
# ---------- fond aurore (calcul basse résolution) ----------
LW, LH = 216, 384
YY, XX = np.mgrid[0:LH, 0:LW].astype(np.float32)
YY /= LH; XX /= LW
GRAIN = (np.random.default_rng(3).normal(0, 1, (H // 2, W // 2)) * 3.2).astype(np.float32)
PAL = {'neutre': [ROSE, VIOLET, CORAL], 'nuit': [VIOLET, (90, 110, 255), ROSE], 'jour': [AMBER, CORAL, (255, 140, 120)],
       'or': [AMBER, ROSE, VIOLET], 'menthe': [MINT, VIOLET, (90, 160, 255)]}
MOODS = []  # [(t, nom)] rempli par film.py
def palette(t):
    if not MOODS: return [np.array(c, np.float32) / 255 for c in PAL['neutre']]
    prev = MOODS[0]
    for k, m in enumerate(MOODS):
        if t < m[0]: break
        prev = m
    i = MOODS.index(prev); cur = [np.array(c, np.float32) / 255 for c in PAL[prev[1]]]
    if i + 1 < len(MOODS):
        nt, nn = MOODS[i + 1]; u = eio((t - (nt - 1.6)) / 1.6)
        if u > 0:
            nxt = [np.array(c, np.float32) / 255 for c in PAL[nn]]; cur = [a + (b - a) * u for a, b in zip(cur, nxt)]
    return cur
RIB = [(.72, 1.3, .21, .30, .055, 1.0, 0.0), (.58, 1.9, -.17, .50, .07, .85, 2.1), (.83, .9, .13, .42, .045, .7, 4.0)]
def aurora(t, energy=1.0):
    cols = palette(t); img = np.zeros((LH, LW, 3), np.float32); img[:] = np.array(INK, np.float32) / 255
    for (y0, fr, sp, amp, wd, it, ph), col in zip(RIB, cols):
        cen = y0 - amp * .35 * np.sin(XX * fr * 6.283 + t * sp + ph) - .04 * np.sin(XX * 7.0 + t * .55 + ph)
        d = (YY - cen) / wd
        curtain = np.where(d < 0, np.exp(-d * d * .9) * (1 + .9 * np.clip(-d, 0, 3)) * np.exp(np.clip(d, -6, 0) * .5), np.exp(-d * d * 3))
        rays = .72 + .28 * np.sin(XX * 46 + t * .4 + ph * 3) ** 2
        img += (curtain * rays * it * .55 * energy)[..., None] * col
    v = 1 - .55 * ((XX - .5) ** 2 * 1.2 + (YY - .45) ** 2 * .9)
    img *= v[..., None]
    img = 1 - np.exp(-img * 1.35)
    return img
def bg_frames(t, energy=1.0):
    a = aurora(t, energy); lo = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    big = lo.resize((W, H), Image.BICUBIC)
    g = np.asarray(big).astype(np.float32); g[::2, ::2] += GRAIN[..., None]; big = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8))
    blur = lo.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BICUBIC)
    return big, blur
# ---------- verre dépoli ----------
BLUR = None  # fond flouté de l'image courante
@lru_cache(64)
def rmask(w, h, r):
    m = Image.new('L', (w * 2, h * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, fill=255)
    return m.resize((w, h), Image.LANCZOS)
@lru_cache(64)
def shadow(w, h, r, k=24):
    pad = k * 3; m = Image.new('L', ((w + 2 * pad) // 4, (h + 2 * pad) // 4), 0)
    ImageDraw.Draw(m).rounded_rectangle((pad // 4, pad // 4 + k // 8, (pad + w) // 4, (pad + h) // 4 + k // 8), r // 4, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(k / 4)).resize((w + 2 * pad, h + 2 * pad), Image.BICUBIC)
    return m, pad
@lru_cache(64)
def sheen(w, h):
    g = np.linspace(1, 0, h, dtype=np.float32)[:, None] ** 2.2 * np.ones((1, w), np.float32)
    g += np.clip(1 - np.abs(np.linspace(-1, 1, w, dtype=np.float32))[None, :] * 1.0, 0, 1) * 0
    return Image.fromarray((g * 46).astype(np.uint8))
def glass(img, box, r=38, a=1.0, tint=(255, 255, 255), ta=.09, edge=(255, 255, 255), ea=.38, shade=.38, glow=None, sweep=None):
    """Panneau de verre dépoli : fond flouté + teinte + reflet + liseré. a = opacité globale."""
    x0, y0, x1, y1 = [int(v) for v in box]; w, h = x1 - x0, y1 - y0
    if w < 4 or h < 4 or a <= 0.01: return
    m = rmask(w, h, r)
    if shade > 0:
        sm, pad = shadow(w, h, r)
        img.paste((0, 0, 0), (x0 - pad, y0 - pad + 10), sm.point(lambda v: int(v * shade * a)))
    region = BLUR.crop((x0, y0, x1, y1))
    region = Image.blend(region, Image.new('RGB', (w, h), tint), ta)
    img.paste(region, (x0, y0), m.point(lambda v: int(v * a)))
    ov = Image.new('RGBA', (w, h), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    shn = sheen(w, h)
    ov.paste(Image.new('RGBA', (w, h), (255, 255, 255, 255)), (0, 0), shn)
    if sweep is not None and 0 < sweep < 1:
        sx = -w * .4 + w * 1.8 * sweep
        od.polygon([(sx, 0), (sx + w * .18, 0), (sx - h * .35 + w * .18, h), (sx - h * .35, h)], fill=(255, 255, 255, 46))
    if glow: od.rounded_rectangle((1, 1, w - 2, h - 2), r, outline=A(glow, .9), width=3)
    od.rounded_rectangle((0, 0, w - 1, h - 1), r, outline=A(edge, ea), width=2)
    od.line([(r, 1), (w - r, 1)], fill=(255, 255, 255, 150), width=2)
    al = np.asarray(ov.split()[3]).astype(np.float32) * (np.asarray(m).astype(np.float32) / 255) * a
    ov.putalpha(Image.fromarray(al.astype(np.uint8)))
    img.paste(ov, (x0, y0), ov)
# ---------- texte ----------
def tw(d, s, f, tr=0): return d.textlength(s, font=f) + tr * max(0, len(s) - 1)
def text(d, xy, s, f, fill, anchor='mm', tr=0):
    if tr == 0: d.text(xy, s, font=f, fill=fill, anchor=anchor); return
    w = tw(d, s, f, tr); x = xy[0] - (w / 2 if anchor[0] == 'm' else w if anchor[0] == 'r' else 0)
    for c in s: d.text((x, xy[1]), c, font=f, fill=fill, anchor='l' + anchor[1]); x += d.textlength(c, font=f) + tr
def glowtext(img, xy, s, f, col, a=1.0, rad=14, anchor='mm', tr=0, ga=.8):
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); text(ImageDraw.Draw(lay), xy, s, f, A(col, a), anchor, tr)
    bb = lay.getbbox()
    if not bb: return
    bb = (max(0, bb[0] - rad * 3), max(0, bb[1] - rad * 3), min(W, bb[2] + rad * 3), min(H, bb[3] + rad * 3))
    sub = lay.crop(bb); g = sub.filter(ImageFilter.GaussianBlur(rad))
    g.putalpha(g.split()[3].point(lambda v: int(min(255, v * ga * 1.6))))
    img.paste(g, bb[:2], g); img.paste(sub, bb[:2], sub)
def wipe_text(img, xy, s, f, col, u, anchor='mm', tr=0):
    """Texte qui se révèle de gauche à droite avec un front lumineux."""
    if u <= 0: return
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); text(d, xy, s, f, A(col, 1), anchor, tr)
    bb = lay.getbbox()
    if not bb: return
    x = bb[0] + (bb[2] - bb[0] + 60) * cl(u)
    cut = Image.new('L', img.size, 0); ImageDraw.Draw(cut).rectangle((0, 0, x, H), fill=255)
    al = np.minimum(np.asarray(lay.split()[3]), np.asarray(cut)); lay.putalpha(Image.fromarray(al))
    img.paste(lay, (0, 0), lay)
    if u < .97:
        d2 = ImageDraw.Draw(img, 'RGBA'); d2.line([(x, bb[1] - 6), (x, bb[3] + 6)], fill=(255, 255, 255, 200), width=3)
def glow_dot(img, xy, r, col, a=1.0):
    s = int(r * 6); lay = Image.new('RGBA', (s, s), (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse((s / 2 - r, s / 2 - r, s / 2 + r, s / 2 + r), fill=A(col, a))
    lay = lay.filter(ImageFilter.GaussianBlur(r * .9)); img.paste(lay, (int(xy[0] - s / 2), int(xy[1] - s / 2)), lay)
    d = ImageDraw.Draw(img, 'RGBA'); rr = r * .32; d.ellipse((xy[0] - rr, xy[1] - rr, xy[0] + rr, xy[1] + rr), fill=(255, 255, 255, int(230 * a)))
# ---------- logo ----------
LOGO = Image.open(KIT + 'LOGO_SOIFASOLAIR_officiel.png').convert('RGBA')
@lru_cache(32)
def logo(wpx):
    wpx = int(wpx); return LOGO.resize((wpx, int(LOGO.height * wpx / LOGO.width)), Image.LANCZOS)
def logo_plaque(img, cx, cy, wpx, a=1.0, sweep=None):
    """Le logo officiel posé sur une plaque de verre nacré (jamais recoloré ni déformé)."""
    lg = logo(wpx); pw, ph = int(lg.width * 1.18), int(lg.height * 1.22)
    box = (cx - pw / 2, cy - ph / 2, cx + pw / 2, cy + ph / 2)
    glass(img, box, r=int(ph * .16), a=a, ta=.96, tint=(250, 248, 252), ea=.6, shade=.45, sweep=sweep)
    if a < 1:
        lg = lg.copy(); lg.putalpha(lg.split()[3].point(lambda v: int(v * a)))
    img.paste(lg, (int(cx - lg.width / 2), int(cy - lg.height / 2)), lg)
    return box
# ---------- mini moteur 3D : maison maquette en verre ----------
def rot(yaw, pitch):
    cy_, sy = math.cos(yaw), math.sin(yaw); cp, sp = math.cos(pitch), math.sin(pitch)
    Ry = np.array([[cy_, 0, sy], [0, 1, 0], [-sy, 0, cy_]]); Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    return Rx @ Ry
HW, HD, HH, HR = 1.25, .95, 1.0, 1.72  # demi-largeur, demi-profondeur, hauteur murs, faîtage
HV = np.array([[-HW, 0, -HD], [HW, 0, -HD], [HW, 0, HD], [-HW, 0, HD], [-HW, HH, -HD], [HW, HH, -HD], [HW, HH, HD], [-HW, HH, HD], [-HW, HR, 0], [HW, HR, 0]], float)
HF = [('mur', [0, 1, 5, 4]), ('mur', [1, 2, 6, 9, 5]), ('mur', [2, 3, 7, 6]), ('mur', [3, 0, 4, 8, 7]), ('toit', [4, 5, 9, 8]), ('toit', [6, 7, 8, 9]), ('sol', [0, 3, 2, 1])]
def wall_quad(face, u0, v0, u1, v1):
    """Quad sur la face avant (z=-HD) ou arrière : u en x, v en y."""
    z = -HD if face == 'av' else HD
    return np.array([[lerp(-HW, HW, u0), v0 * HH, z], [lerp(-HW, HW, u1), v0 * HH, z], [lerp(-HW, HW, u1), v1 * HH, z], [lerp(-HW, HW, u0), v1 * HH, z]])
def roof_quad(u0, v0, u1, v1):
    """Quad sur le pan avant du toit : u en x, v de l'égout (0) au faîtage (1)."""
    def P(u, v): return [lerp(-HW, HW, u), lerp(HH, HR, v), lerp(-HD, 0, v)]
    return np.array([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)])
WINDOWS = [wall_quad('av', .1, .35, .3, .75), wall_quad('av', .7, .35, .9, .75), wall_quad('av', .42, 0, .58, .62)]
SIDEWIN = [np.array([[HW, .35, -.45], [HW, .35, .45], [HW, .75, .45], [HW, .75, -.45]])]
PANELS = [roof_quad(.08 + i * .21, .14 + j * .42, .08 + i * .21 + .19, .14 + j * .42 + .38) for i in range(4) for j in range(2)]
def house(img, cx, cy, scale, yaw, col, a=1.0, lit=0.0, sun=0.0, pitch=-.42, edge_glow=1.0, label=None):
    """Maquette d'architecte en verre. lit = fenêtres allumées (nuit), sun = panneaux qui brillent (jour)."""
    if a <= .01: return
    R = rot(yaw, pitch); sz = int(scale * 5.0); ox, oy = sz / 2, sz * .56
    def proj(P):
        Q = (R @ (np.asarray(P) - [0, .8, 0]).T).T; z = Q[:, 2] + 7.0; f = scale * 7.0 / z
        return [(ox + q[0] * fi, oy - q[1] * fi) for q, fi in zip(Q, f)], Q[:, 2].mean()
    lay = Image.new('RGBA', (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    edges = Image.new('RGBA', (sz, sz), (0, 0, 0, 0)); de = ImageDraw.Draw(edges)
    # ombre portée au sol
    sp, _ = proj([[-HW * 1.25, 0, -HD * 1.3], [HW * 1.25, 0, -HD * 1.3], [HW * 1.25, 0, HD * 1.3], [-HW * 1.25, 0, HD * 1.3]])
    sh = Image.new('L', (sz, sz), 0); ImageDraw.Draw(sh).polygon(sp, fill=int(110 * a)); sh = sh.filter(ImageFilter.GaussianBlur(scale * .18))
    lay.paste((0, 0, 0, 255), (0, 0), sh)
    L = np.array([-.4, .8, -.5]); L /= np.linalg.norm(L)
    faces = []
    for kind, idx in HF:
        P = HV[idx]; pts, z = proj(P)
        n = np.cross(P[1] - P[0], P[2] - P[0]); n /= np.linalg.norm(n) + 1e-9
        faces.append((z, kind, pts, float(np.dot(R @ n, L))))
    faces.sort(key=lambda f: -f[0])
    for z, kind, pts, lum in faces:
        if kind == 'sol': d.polygon(pts, fill=A(col, .10 * a)); continue
        k = .5 + .5 * abs(lum); base = mix(col, (255, 255, 255), .25 * k)
        d.polygon(pts, fill=A(base, (.16 if kind == 'mur' else .26) * a * (.7 + .5 * k)))
        de.line(pts + [pts[0]], fill=A(mix(col, WHITE, .65), .95 * a), width=max(2, int(scale * .03)))
    # fenêtres
    for q in WINDOWS + SIDEWIN:
        pts, z = proj(q)
        warm = mix((40, 34, 70), AMBER, lit); d.polygon(pts, fill=A(warm, (.35 + .6 * lit) * a))
        de.line(pts + [pts[0]], fill=A(WHITE, .55 * a), width=2)
        if lit > 0: de.polygon(pts, fill=A(AMBER, .55 * lit * a))
    # panneaux solaires
    for i, q in enumerate(PANELS):
        pts, z = proj(q); shine = sun * (.55 + .45 * math.sin(i * 1.3 + sun * 3))
        d.polygon(pts, fill=A(mix((24, 38, 92), (120, 170, 255), shine * .6), .9 * a))
        d.line(pts + [pts[0]], fill=A((170, 200, 255), .8 * a), width=2)
        mid = [((pts[0][0] + pts[3][0]) / 2, (pts[0][1] + pts[3][1]) / 2), ((pts[1][0] + pts[2][0]) / 2, (pts[1][1] + pts[2][1]) / 2)]
        d.line(mid, fill=A((140, 170, 240), .5 * a), width=1)
        if sun > 0: de.polygon(pts, fill=A((200, 225, 255), .35 * shine * a))
    g = edges.filter(ImageFilter.GaussianBlur(max(3, scale * .07)))
    g.putalpha(g.split()[3].point(lambda v: int(min(255, v * 1.8 * edge_glow))))
    lay.alpha_composite(g); lay.alpha_composite(edges)
    img.paste(lay, (int(cx - ox), int(cy - oy)), lay)
# ---------- sous-titres ----------
CH = []
def captions(img, t):
    for a_, b_, s in CH:
        if a_ <= t < b_:
            f = F(44, 'SemiBold'); d = ImageDraw.Draw(img, 'RGBA'); w = tw(d, s, f)
            q = min(ease((t - a_) / .12), 1.0); y = 1745
            glass(img, (W / 2 - w / 2 - 34, y - 46, W / 2 + w / 2 + 34, y + 46), r=46, a=q, ta=.0, tint=(0, 0, 0), ea=.25, shade=.25)
            d = ImageDraw.Draw(img, 'RGBA'); ov = Image.new('RGBA', (int(w + 68), 92), (8, 4, 18, int(120 * q)))
            img.paste(ov, (int(W / 2 - w / 2 - 34), y - 46), rmask(int(w + 68), 92, 46).point(lambda v: int(v * .55 * q)))
            text(d, (W / 2, y), s, f, A(WHITE, q)); return
def make_captions(vo_times, texts):
    out = []
    for (st, du), s in zip(vo_times, texts):
        parts = []; cur = ''
        for w_ in s.split(' '):
            if len(cur) + 1 + len(w_) > 34 and cur: parts.append(cur); cur = w_
            else: cur = (cur + ' ' + w_).strip()
            if cur.endswith(('.', '?', '…', ',', ':')) and len(cur) > 14: parts.append(cur); cur = ''
        if cur: parts.append(cur)
        tot = sum(len(p) + 4 for p in parts); x = st
        for p in parts: dd = du * (len(p) + 4) / tot; out.append((x, x + dd, p)); x += dd
    return out
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
