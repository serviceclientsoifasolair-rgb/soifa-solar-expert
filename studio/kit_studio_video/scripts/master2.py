import sys, subprocess, math
sys.path.insert(0, '/home/claude/scripts')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import master as M
import lumiere as LU
from master import W, H, WH, GOLD, GOLD2, SOFT, GRN, F, S, tcx, para, hair, ease, clamp01, easeio, card, checkd, chip, pop
U = '/mnt/user-data/uploads/'
A = U + 'fd1243e5-1000166028.mp4'; B = U + 'fd868260-1000166027.mp4'; C = U + '6c3db843-1000166026.mp4'; D = U + '9d728387-1000133150.mp4'; E = U + '1000133599.mp4'
Fv = U + '99563b4c-1000133148.mp4'; G = U + '84bc4858-1000137622.mp4'; Hh = U + 'db7f8725-1000154970.mp4'; I = U + '356718a6-1000154969.mp4'; J = U + 'ae60a6dd-1000157160.mp4'
K_ = U + '3d9b5966-1000133149.mp4'; L = U + '9a1a6218-1000165437.mp4'; Mm = U + 'da39e8b8-1000165438.mp4'; N = U + '740e9697-1000160943.mp4'; O = U + 'ebdeece4-1000155059.mp4'
SHOTS = {'intro_a': [(A, 5, 6), (B, 40, 99)], 'intro_b': [(C, 0, 7), (J, 0, 99)], 'intro_c': [(E, 60, 99)], 'r1_t': [(Fv, 5, 99)], 'r1_path': [(B, 10, 99)],
         'r1_prices': [(J, 0, 11.8), (L, 0, 5), (Mm, 0, 99)], 'r1_add': [(K_, 0, 4.5), (J, 4, 7), (Fv, 0, 99)], 'r1_stock': [(N, 0, 8.2), (Mm, 0, 4.4), (L, 0, 99)],
         'r1_sim': [(Fv, 0, 13.6), (E, 30, 99)], 'r2_t': [(A, 60, 99)], 'r2_visit': [(B, 20, 8), (A, 30, 99)], 'r2_plan': [(K_, 0, 4.5), (E, 5, 99)], 'r2_end': [(A, 80, 99)],
         'r3_t': [(D, 0, 99)], 'r3_q': [(O, 0, 4.7), (D, 5, 99)], 'r3_tech': [(G, 0, 7), (D, 12, 99)], 'r3_choice': [(D, 14, 99)], 'r4_t': [(E, 40, 99)], 'r4_split': [(C, 10, 99)],
         'r4_chain': [(E, 70, 99)], 'r4_pts': [(Fv, 0, 8), (E, 85, 99)], 'r5_t': [(G, 10, 99)], 'r5_doc': [(G, 15, 99)], 'r5_call': [(E, 48, 11), (J, 2, 99)], 'r5_end': [(E, 95, 99)],
         'concl': [(D, 3, 15), (Fv, 2, 8), (E, 20, 99)], 'brand': [(E, 100, 99)]}
DARK = {'intro_c': 1, 'r1_t': 2, 'r2_t': 2, 'r3_t': 2, 'r4_t': 2, 'r5_t': 2, 'r2_end': 2, 'r5_end': 2, 'brand': 2, 'r1_prices': 1, 'r1_sim': 1, 'r2_plan': 1, 'r3_tech': 1, 'r4_pts': 1, 'r5_doc': 1, 'r5_call': 1, 'r4_chain': 1, 'r1_stock': 1, 'r4_split': 1}
DUR = {}
def dur(f):
    if f not in DUR: DUR[f] = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
    return DUR[f]
class Reader:
    def __init__(self, f, st, need, lvl):
        self.f, self.st, self.need, self.lvl = f, st, need, lvl; self.p = None; self.idx = -1; self.last = None; self.crop = None
    def open(self):
        avail = max(.5, dur(self.f) - self.st - .05); sp = min(1.0, avail / max(self.need, .1))
        dk = {0: 'colorlevels=romax=0.82:gomax=0.82:bomax=0.82', 1: 'colorlevels=romax=0.55:gomax=0.55:bomax=0.55', 2: 'boxblur=18:2,colorlevels=romax=0.45:gomax=0.45:bomax=0.45'}[self.lvl]
        cr = (f"crop=iw*{self.crop[2]}:ih*{self.crop[3]}:iw*{self.crop[0]}:ih*{self.crop[1]}," if self.crop else "")
        vf = (f"{cr}setpts=PTS/{sp},fps=30,split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:3,colorlevels=romax=0.5:gomax=0.5:bomax=0.5[bg];"
              f"[b]scale={W}:-2,crop={W}:'min(ih,{H})'[fg];[bg][fg]overlay=0:(H-h)/2,eq=contrast=1.05:saturation=0.88,{dk},format=rgb24")
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(self.st), '-i', self.f, '-filter_complex', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); self.idx = -1
    def get(self, n):
        if self.p is None or n < self.idx: self.open()
        while self.idx < n:
            b = self.p.stdout.read(W * H * 3)
            if len(b) < W * H * 3: break
            self.last = b; self.idx += 1
        return Image.frombytes('RGB', (W, H), self.last) if self.last else Image.new('RGB', (W, H), (8, 10, 16))
READ = {}
_gr = np.zeros((H, W, 4), np.uint8); y = np.arange(H)
a = np.clip(np.maximum((520 - y) / 520 * 190, (y - 1250) / 670 * 235), 0, 255); _gr[..., 3] = a[:, None]; _gr[..., :3] = (6, 8, 14)
GRAD = Image.fromarray(_gr, 'RGBA')
CUR = [None]
def footage(k, tt):
    if k not in SHOTS: return None
    t0 = 0
    for j, (f, st, d) in enumerate(SHOTS[k]):
        last = j == len(SHOTS[k]) - 1
        if tt < t0 + d or last:
            key = (k, j)
            if key not in READ:
                need = d if not last else max(1, dict((kk, b - a_) for a_, b, kk in M.SC)[k] - t0 + .6)
                READ[key] = Reader(f, st, need, DARK.get(k, 0))
            im = READ[key].get(int((tt - t0) * 30)); im.paste(GRAD, (0, 0), GRAD); return im
        t0 += d
def bg(col=GOLD, y=760, k=1.0):
    return CUR[0].copy() if CUR[0] is not None else M.BASE.copy()
M.bg = bg; LU.house = lambda *a, **k: None
def s_intro_a(tt, dur_):
    im = bg(); d = ImageDraw.Draw(im, 'RGBA'); q = ease((tt - .3) / .7)
    tcx(d, 300, "L'investissement", S(78), WH, 255 * q); tcx(d, 395, "d'une vie", S(78), GOLD2, 255 * q); hair(d, 470, 255 * ease((tt - 1) / .6), 220)
    return im
def s_r1_stock(tt, dur_):
    im = bg(); d = ImageDraw.Draw(im, 'RGBA')
    tcx(d, 220, 'Approvisionnement direct', S(60), WH, 255 * ease(tt / .5))
    q = ease((tt - 1.0) / .6); a_ = int(255 * q); d = card(im, (60, 330, W - 60, 720), q)
    tcx(d, 380, 'Circuit classique', F(32, 'Medium'), SOFT, a_)
    for i, s in enumerate(['Fabricant', 'Grossiste', 'Revendeur', 'Magasin', 'Vous']):
        x = 145 + i * 197; d.rounded_rectangle((x - 88, 420, x + 88, 480), 30, outline=SOFT + (a_,), width=2); d.text((x, 450), s, font=F(24), fill=SOFT + (a_,), anchor='mm')
    q2 = ease((tt - 5.0) / .6); a2 = int(255 * q2); tcx(d, 560, 'Avec SoifaSolaïR', F(34), GOLD2, a2)
    for i, s in enumerate(['Fabricant', 'Stock SoifaSolaïR', 'Vous']):
        x = 200 + i * 340; d.rounded_rectangle((x - 145, 610, x + 145, 680), 35, fill=(GRN if i == 1 else (40, 60, 50)) + (a2,)); d.text((x, 645), s, font=F(28), fill=WH + (a2,), anchor='mm')
    q4 = pop(tt, 11.5)
    if q4 > 0:
        s_ = min(q4, 1.1); d = card(im, (W / 2 - 340 * s_, 1080, W / 2 + 340 * s_, 1080 + 190 * s_), 1, GRN)
        tcx(d, 1080 + 80 * s_, "jusqu'à -50 %", F(76 * s_), GRN, 255); tcx(d, 1080 + 148 * s_, 'sur certaines références', F(32 * s_, 'Medium'), WH, 255)
    return im
def s_r3_q(tt, dur_):
    im = bg(); d = ImageDraw.Draw(im, 'RGBA')
    tcx(d, 280, 'Votre maison évoluera.', S(64), WH, 255 * ease(tt / .5)); tcx(d, 375, 'Vos besoins aussi.', S(64), GOLD2, 255 * ease((tt - 1.6) / .5))
    para(d, 1180, 'Pourquoi une installation qui vous limiterait demain ?', S(50), WH, 255 * ease((tt - 4.0) / .6), W - 180, 66)
    return im
def s_concl(tt, dur_):
    im = bg(); d = ImageDraw.Draw(im, 'RGBA')
    q = ease(tt / .6); para(d, 230, 'Bien plus que des murs et un toit.', S(58), WH, 255 * q, W - 180, 74)
    for i, s in enumerate(['Investissement', 'Confort', 'Famille', 'Avenir']):
        qq = ease((tt - 3.2 - i * .5) / .4)
        if qq > 0: chip(d, 420, s, GOLD, 255 * qq, 28, x=170 + i * 247, tc_=(25, 20, 10))
    st = M.DUR[32] + 1.2 + M.DUR[33] + 1.2
    if M.DUR[32] + .8 < tt < st:
        para(d, 1150, 'Avant d’acheter votre matériel, avant de choisir votre installateur…', S(50), GOLD2, 255 * ease((tt - M.DUR[32] - .8) / .6), W - 180, 66)
    if tt >= st:
        d = card(im, (110, 880, W - 110, 1330), ease((tt - st) / .5))
        for i, s in enumerate(['Économies sur le matériel', 'Installation étudiée', 'Technologies modernes', 'Interlocuteur unique', 'Partenaire à vos côtés']):
            qq = ease((tt - st - i * 1.6) / .4)
            if qq > 0: y_ = 950 + i * 80; checkd(d, 180, y_, 24, 255 * qq, GOLD); d.text((230, y_), s, font=F(38), fill=WH + (int(255 * qq),), anchor='lm')
    return im
_doc = M.FN['r5_doc']
def s_r5_doc(tt, dur_):
    im = _doc(tt, dur_); d = ImageDraw.Draw(im, 'RGBA'); return im
M.FN.update(intro_a=s_intro_a, r1_stock=s_r1_stock, r3_q=s_r3_q, concl=s_concl)
_raw = M.raw
def raw(i, t):
    a_, b, k = M.SC[i]; CUR[0] = footage(k, t - a_); img = M.FN[k](t - a_, b - a_)
    if k not in ('contact', 'sub', 'brand', 'intro_c'): img.paste(M.K.LG, (W - M.K.LG.width - 36, 36), M.K.LG)
    return img
M.raw = raw
if __name__ == '__main__':
    out = sys.argv[1]; a0 = float(sys.argv[2]); a1 = min(float(sys.argv[3]), M.TOTAL)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for n in range(int(round(a0 * 30)), int(round(a1 * 30))): ff.stdin.write(M.frame(n / 30).convert('RGB').tobytes())
    ff.stdin.close(); ff.wait()
