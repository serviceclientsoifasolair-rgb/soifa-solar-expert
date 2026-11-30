"""Habillage d'un plan Blender : logo officiel sur carte, titre, sous-ligne, mention « rendu 3D ». Usage :
python3 habiller.py DOSSIER_IMAGES OUT.mp4 "Titre" "Sous-ligne" [mention]"""
import sys, os, glob, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from PIL import Image, ImageDraw, ImageFont
from soifa_studio import logo_carte
D, OUT, T1, T2 = sys.argv[1:5]; MENTION = sys.argv[5] if len(sys.argv) > 5 else 'rendu 3D · photo produit réelle'
FD = '/usr/share/fonts/opentype/inter/InterDisplay-'
fs = sorted(glob.glob(D + '/f*.png')); W, H = 1080, 1920; lg = logo_carte(190)
import numpy as np
GR = Image.fromarray((np.linspace(170, 0, 420)[:, None] * np.ones((1, 1080))).astype('uint8'))
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
for n, f in enumerate(fs):
    t = n / 30; im = Image.open(f).convert('RGB').resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(im, 'RGBA')
    # vignette douce pour la lisibilité
    im.paste((6, 8, 16), (0, 0), GR); d = ImageDraw.Draw(im, 'RGBA')
    q = ease((t - .3) / .6); im.paste(lg, (40, int(40 + 15 * (1 - q))), lg.split()[3].point(lambda v: int(v * q)))
    q1 = ease((t - 1.0) / .6); q2 = ease((t - 1.6) / .6)
    d.text((W / 2, 225 + 25 * (1 - q1)), T1, font=ImageFont.truetype(FD + 'Black.otf', 74), fill=(255, 255, 255, int(255 * q1)), anchor='mm')
    d.text((W / 2, 300 + 25 * (1 - q2)), T2, font=ImageFont.truetype(FD + 'Medium.otf', 38), fill=(255, 196, 140, int(255 * q2)), anchor='mm')
    d.text((W - 30, H - 30), MENTION, font=ImageFont.truetype('/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf', 20), fill=(220, 220, 230, 170), anchor='rd')
    ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait(); print('OK', OUT)
