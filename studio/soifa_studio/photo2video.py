"""Photo produit → vidéo de présentation 2,5D (CPU).
Étapes : détourage (canal alpha fourni, sinon OpenCV GrabCut) → studio virtuel (fond dégradé, projecteur, sol) →
ombre de contact + reflet au sol → caméra (travelling avant) + parallaxe → reflet lumineux qui balaie le produit →
particules → textes fournis par l'utilisateur uniquement (aucune caractéristique inventée).
Usage : python3 -m soifa_studio.photo2video PHOTO OUT.mp4 --titre "..." --ligne "..." --ligne "..." [--duree 8]
Limites : GrabCut marche bien sur fond uni/contrasté ; sur fond chargé, fournir un PNG détouré.
Aucune vraie rotation 360° sans plusieurs photos : on simule seulement un mouvement de caméra."""
import argparse, math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from . import logo_carte
FD = '/usr/share/fonts/opentype/inter/InterDisplay-'
def F(s, w='Bold'): return ImageFont.truetype(f'{FD}{w}.otf', int(s))
def detourer(path):
    im = Image.open(path)
    if im.mode == 'RGBA' and np.asarray(im)[..., 3].min() < 250: return im
    rgb = np.asarray(im.convert('RGB')); h, w = rgb.shape[:2]; mask = np.zeros((h, w), np.uint8)
    rect = (int(w * .04), int(h * .04), int(w * .92), int(h * .92)); bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    cv2.grabCut(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), mask, rect, bg, fg, 6, cv2.GC_INIT_WITH_RECT)
    a = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(a)               # garder la plus grande pièce
    if n > 1: k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); a = np.where(lab == k, 255, 0).astype(np.uint8)
    a = cv2.GaussianBlur(cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)), (0, 0), 1.2)
    out = Image.fromarray(rgb).convert('RGBA'); out.putalpha(Image.fromarray(a)); return out.crop(out.getbbox())
def ease(x): x = max(0., min(1., x)); return 1 - (1 - x) ** 3
def rendre(photo, out, titre='', lignes=(), duree=8.0, W=1080, H=1920, fps=30, accent=(255, 107, 87)):
    prod = detourer(photo); s = min(W * .78 / prod.width, H * .42 / prod.height); prod = prod.resize((int(prod.width * s), int(prod.height * s)), Image.LANCZOS)
    yy = np.linspace(0, 1, H)[:, None]; base = (np.array([46, 62, 100]) * (1 - yy[..., None]) + np.array([14, 20, 38]) * yy[..., None]) * np.ones((1, W, 1))
    BG = Image.fromarray(base.astype(np.uint8)); spot = Image.new('L', (W, H), 0); ImageDraw.Draw(spot).ellipse((W * .1, H * .18, W * .9, H * .78), fill=110)
    spot = spot.filter(ImageFilter.GaussianBlur(160)); BG.paste((255, 236, 210), (0, 0), spot)
    sol_y = int(H * .70); fl = Image.new('RGBA', (W, H - sol_y), (255, 255, 255, 0)); ImageDraw.Draw(fl).rectangle((0, 0, W, 3), fill=(255, 255, 255, 40)); BG.paste(fl, (0, sol_y), fl)
    refl = prod.transpose(Image.FLIP_TOP_BOTTOM); g = np.linspace(.35, 0, refl.height)[:, None]; ra = (np.asarray(refl)[..., 3] * g).astype(np.uint8); refl.putalpha(Image.fromarray(ra))
    sh = Image.new('L', (W, 200), 0); ImageDraw.Draw(sh).ellipse((W / 2 - prod.width * .45, 70, W / 2 + prod.width * .45, 130), fill=190); sh = sh.filter(ImageFilter.GaussianBlur(22))
    rng = np.random.default_rng(5); P = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1.5, 4), rng.uniform(.3, 1)) for _ in range(70)]
    lg = logo_carte(230)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    N = int(duree * fps)
    for n in range(N):
        t = n / fps; u = n / max(1, N - 1); z = 1 + .10 * ease(u)                       # travelling avant
        dx = 30 * math.sin(u * math.pi * .9)                                         # léger déplacement latéral
        bgz = BG.resize((int(W * (1 + .04 * u)), int(H * (1 + .04 * u))), Image.BILINEAR)
        img = bgz.crop(((bgz.width - W) // 2 - int(dx * .3), (bgz.height - H) // 2, (bgz.width - W) // 2 - int(dx * .3) + W, (bgz.height - H) // 2 + H))
        pw, ph = int(prod.width * z), int(prod.height * z); pr = prod.resize((pw, ph), Image.BILINEAR); px = int(W / 2 - pw / 2 + dx); py = sol_y - ph
        a_in = ease(t / .8); img.paste((0, 0, 0), (0, sol_y - 100), sh.point(lambda v: int(v * a_in)))
        rf = refl.resize((pw, ph), Image.BILINEAR); rf.putalpha(rf.split()[3].point(lambda v: int(v * a_in))); img.paste(rf, (px, sol_y + 4), rf)
        pa = pr.copy(); pa.putalpha(pa.split()[3].point(lambda v: int(v * a_in))); img.paste(pa, (px, py + int(40 * (1 - a_in))), pa)
        sw = (t - 1.0) / 1.4                                                         # reflet lumineux masqué par le produit
        if 0 < sw < 1:
            band = Image.new('L', (pw, ph), 0); bx = -pw * .3 + pw * 1.6 * sw
            ImageDraw.Draw(band).polygon([(bx, 0), (bx + pw * .12, 0), (bx - ph * .3 + pw * .12, ph), (bx - ph * .3, ph)], fill=120)
            band = Image.fromarray((np.asarray(band, np.float32) * np.asarray(pr.split()[3], np.float32) / 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))
            img.paste((255, 255, 255), (px, py), band)
        d = ImageDraw.Draw(img, 'RGBA')
        for x, y, r, a in P:
            yy_ = (y - t * 30 * r) % H; d.ellipse((x - r, yy_ - r, x + r, yy_ + r), fill=(255, 220, 160, int(120 * a * a_in)))
        qt = ease((t - 1.6) / .6)
        if titre and qt > 0: d.text((W / 2, H * .12 + 30 * (1 - qt)), titre, font=F(84, 'Black'), fill=(255, 255, 255, int(255 * qt)), anchor='mm')
        for k, l in enumerate(lignes):
            q = ease((t - 2.4 - k * .5) / .5)
            if q <= 0: continue
            y = int(H * .78) + k * 96; w = d.textlength(l, font=F(44, 'Bold')) + 80
            d.rounded_rectangle((W / 2 - w / 2, y, W / 2 + w / 2, y + 76), 38, fill=accent + (int(235 * q),)); d.text((W / 2, y + 38), l, font=F(44, 'Bold'), fill=(255, 255, 255, int(255 * q)), anchor='mm')
        img.paste(lg, (W - lg.width - 40, 40), lg)
        ff.stdin.write(img.convert('RGB').tobytes())
    ff.stdin.close(); ff.wait(); return out
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('photo'); ap.add_argument('out'); ap.add_argument('--titre', default=''); ap.add_argument('--ligne', action='append', default=[]); ap.add_argument('--duree', type=float, default=8)
    a = ap.parse_args(); rendre(a.photo, a.out, a.titre, a.ligne, a.duree)
