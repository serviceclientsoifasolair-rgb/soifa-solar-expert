"""Mini moteur 3D logiciel (PIL + numpy) : boîtes texturées, éclairage, reflets, ombres, bloom."""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.spatial import ConvexHull

def nrm(v):
    v = np.asarray(v, float); n = np.linalg.norm(v); return v / n if n > 1e-9 else v
def rotx(a):
    c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def roty(a):
    c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rotz(a):
    c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])

class Cam:
    def __init__(self, pos, tgt, fov, RW, RH):
        self.pos = np.array(pos, float); f = nrm(np.array(tgt, float) - self.pos); r = nrm(np.cross(f, [0, 1, 0])); u = np.cross(r, f)
        self.f, self.r, self.u = f, r, u; self.RW, self.RH = RW, RH; self.foc = (RH / 2) / math.tan(math.radians(fov) / 2)
    def proj(self, P):
        P = np.atleast_2d(P); d = P - self.pos; x = d @ self.r; y = d @ self.u; z = d @ self.f
        zz = np.maximum(z, 1e-3); return np.stack([self.RW / 2 + self.foc * x / zz, self.RH / 2 - self.foc * y / zz], 1), z

# coins : idx = xi*4 + yi*2 + zi
FACES = {'-z': ((1, 1, 0), (0, 1, 0), (0, 0, 0), (1, 0, 0)), '+z': ((0, 1, 1), (1, 1, 1), (1, 0, 1), (0, 0, 1)),
         '-x': ((0, 1, 0), (0, 1, 1), (0, 0, 1), (0, 0, 0)), '+x': ((1, 1, 1), (1, 1, 0), (1, 0, 0), (1, 0, 1)),
         '+y': ((0, 1, 1), (1, 1, 1), (1, 1, 0), (0, 1, 0)), '-y': ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1))}
NORM = {'-z': (0, 0, -1), '+z': (0, 0, 1), '-x': (-1, 0, 0), '+x': (1, 0, 0), '+y': (0, 1, 0), '-y': (0, -1, 0)}

class Box:
    def __init__(self, c, size, col, shin=30, ks=.25, kr=.0, rimc=(70, 75, 90), tex=None, skip=()):
        self.c = np.array(c, float); self.s = np.array(size, float); self.col = np.array(col, float); self.shin, self.ks, self.kr, self.rimc = shin, ks, kr, np.array(rimc, float)
        self.tex = tex or {}; self.R = np.eye(3); self.pivot = self.c.copy(); self.skip = skip; self.unlit = False
    def corners(self):
        lo = self.c - self.s / 2; out = {}
        for xi in (0, 1):
            for yi in (0, 1):
                for zi in (0, 1):
                    p = lo + self.s * np.array([xi, yi, zi]); out[(xi, yi, zi)] = self.R @ (p - self.pivot) + self.pivot
        return out

class Light:
    def __init__(self, kind, v, col, I, rad=10.0):
        self.kind, self.v, self.col, self.I, self.rad = kind, np.array(v, float), np.array(col, float) / 255, I, rad

def persp(src, dst):
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u); A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float))

def shade_pt(box, P, n, cam, lights, amb):
    c = box.col / 255; out = c * amb; V = nrm(cam.pos - P); spec = np.zeros(3)
    for L in lights:
        if L.kind == 'dir': Ld = nrm(L.v); att = 1.0
        else:
            dv = L.v - P; dd = np.linalg.norm(dv); Ld = dv / max(dd, 1e-6); att = 1 / (1 + (dd / L.rad) ** 2)
        df = max(0.0, float(n @ Ld)); out = out + c * L.col * L.I * df * att
        Hh = nrm(Ld + V); spec = spec + L.col * L.I * att * box.ks * max(0.0, float(n @ Hh)) ** box.shin
    fr = (1 - max(0.0, float(n @ V))) ** 3 * box.kr
    return np.clip((out + spec + fr * box.rimc / 255) * 255, 0, 255)

def draw_face(canvas, pts, tex, RW, RH):
    x0, y0 = np.floor(pts.min(0)).astype(int) - 2; x1, y1 = np.ceil(pts.max(0)).astype(int) + 2
    cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(RW, x1), min(RH, y1)
    if cx1 - cx0 < 1 or cy1 - cy0 < 1 or (x1 - x0) > RW * 4 or (y1 - y0) > RH * 4: return
    tw, th = tex.size; p = 2; src = [(p, p), (tw - p, p), (tw - p, th - p), (p, th - p)]
    dst = [(x - cx0, y - cy0) for x, y in pts]
    try: co = persp(src, dst)
    except np.linalg.LinAlgError: return
    out = tex.transform((cx1 - cx0, cy1 - cy0), Image.PERSPECTIVE, tuple(co), Image.BILINEAR)
    canvas.alpha_composite(out, (cx0, cy0))

def render_boxes(canvas, boxes, cam, lights, amb, t, mirror=False, emis_layer=None):
    RW, RH = cam.RW, cam.RH; items = []
    for b in boxes:
        C = b.corners()
        if mirror: C = {k: v * np.array([1, -1, 1]) for k, v in C.items()}
        for fn, idx in FACES.items():
            if fn in b.skip: continue
            n = b.R @ np.array(NORM[fn], float)
            if mirror: n = n * np.array([1, -1, 1])
            P = np.array([C[i] for i in idx]); ctr = P.mean(0)
            if n @ (cam.pos - ctr) <= 0: continue
            sc, z = cam.proj(P)
            if (z < .15).any(): continue
            items.append((float(((ctr - cam.pos) ** 2).sum()), b, fn, P, n, sc))
    items.sort(key=lambda x: -x[0])
    for _, b, fn, P, n, sc in items:
        bw = int(min(1400, max(8, np.ptp(sc[:, 0])))); bh = int(min(1400, max(8, np.ptp(sc[:, 1]))))
        # taille de texture ~ taille écran
        e01 = np.linalg.norm(sc[1] - sc[0]); e03 = np.linalg.norm(sc[3] - sc[0]); tw = int(min(1400, max(8, e01))) + 4; th = int(min(1400, max(8, e03))) + 4
        if b.unlit: cols = [b.col] * 4
        else: cols = [shade_pt(b, P[k], n, cam, lights, amb) for k in range(4)]
        if getattr(b, 'ao', False) and abs(n[1]) < .5:
            cols = [c * (0.45 + 0.55 * min(1.0, max(0.0, abs(P[k][1]) / 1.1))) for k, c in enumerate(cols)]
        g = np.array([[cols[0], cols[1]], [cols[3], cols[2]]], np.uint8)
        base = Image.fromarray(g, 'RGB').resize((tw, th), Image.BILINEAR).convert('RGBA')
        tx = b.tex.get(fn)
        if tx is not None:
            ov = tx(t) if callable(tx) else tx
            if ov is not None:
                ov = ov.resize((tw, th), Image.BILINEAR)
                if mirror: pass
                base.alpha_composite(ov)
                if emis_layer is not None and getattr(ov, 'emissive', False): pass
        if getattr(b, 'noise', None) is not None: base.alpha_composite(b.noise.resize((tw, th), Image.BILINEAR))
        if getattr(b, 'bevel', 0) and fn != '-y':
            bd = ImageDraw.Draw(base); bd.line([(2, 3), (tw - 2, 3)], fill=(255, 245, 230, int(b.bevel)), width=2)
        a = np.zeros((th, tw), np.uint8); a[2:-2, 2:-2] = 255; base.putalpha(Image.fromarray(a))
        draw_face(canvas, sc, base, RW, RH)

def shadows(layer, boxes, cam, Ldir, strength=200, blur=8):
    d = ImageDraw.Draw(layer); L = nrm(Ldir)
    for b in boxes:
        if getattr(b, 'noshadow', False): continue
        P = np.array(list(b.corners().values())); S = P - np.outer(P[:, 1] / max(L[1], 1e-3), L); S[:, 1] = 0
        sc, z = cam.proj(S)
        if (z < .2).any(): continue
        try: h = ConvexHull(sc); poly = [tuple(sc[i]) for i in h.vertices]
        except Exception: continue
        d.polygon(poly, fill=strength)
    return layer.filter(ImageFilter.GaussianBlur(blur))

def bloom(img, th=.62, k=1.0):
    W, H = img.size; sm = img.convert('RGB').resize((W // 6, H // 6), Image.BILINEAR); a = np.asarray(sm).astype(np.float32) / 255
    lum = a.max(2, keepdims=True); m = np.clip((lum - th) / (1 - th), 0, 1) * a
    mi = Image.fromarray((m * 255).astype(np.uint8)); b1 = np.asarray(mi.filter(ImageFilter.GaussianBlur(3))).astype(np.float32); b2 = np.asarray(mi.filter(ImageFilter.GaussianBlur(12))).astype(np.float32)
    bb = Image.fromarray(np.clip((b1 * .9 + b2 * 1.1) * k, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    base = np.asarray(img.convert('RGB')).astype(np.float32); add = np.asarray(bb).astype(np.float32)
    return Image.fromarray(np.clip(255 - (255 - base) * (255 - add) / 255, 0, 255).astype(np.uint8))
