"""Déclinaison multiformat d'un master vertical 9:16.
- Méthode 1 (recommandée, vraie mise en page) : re-rendre la composition au bon format (modèles Remotion
  « *-16x9 / *-1x1 », ou moteur PIL avec W,H adaptés).
- Méthode 2 (ce module, rapide) : composition « habillée » — fond flouté et assombri issu du master, master
  centré à pleine hauteur, bandeau de marque (logo officiel + site) dans les marges. Pas de simple recadrage.
Usage : python3 -m soifa_studio.export MASTER.mp4 SORTIE_BASE [16x9 1x1 4x5]"""
import subprocess, sys, os
import tempfile
from . import logo_carte
CIBLES = {'16x9': (1920, 1080), '1x1': (1080, 1080), '4x5': (1080, 1350), '9x16': (1080, 1920)}
def decliner(master, base, fmt):
    W, H = CIBLES[fmt]; out = f'{base}_{fmt}.mp4'
    if fmt == '9x16':
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', master, '-c', 'copy', out], check=True); return out
    mh = H if fmt == '16x9' else int(H * .92); mw = int(mh * 9 / 16)
    lw = int(min(W - mw, W) * .32) if fmt == '16x9' else int(W * .18)
    fc = (f"[0:v]split=2[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=40:2,eq=brightness=-0.18:saturation=1.1[bg];"
          f"[b]scale={mw}:{mh}[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2[v1];"
          f"[1:v]scale={lw}:-1,format=rgba[lg];")
    if fmt == '16x9':
        fc += f"[v1][lg]overlay=({(W - mw) // 2}-w)/2:(H-h)/2[v]"
    else:
        fc += f"[v1][lg]overlay=W-w-24:24[v]"
    carte = os.path.join(tempfile.gettempdir(), 'soifa_logo_carte.png'); logo_carte(600).save(carte)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', master, '-loop', '1', '-i', carte, '-filter_complex', fc, '-map', '[v]', '-map', '0:a?',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', '-movflags', '+faststart', out], check=True)
    return out
if __name__ == '__main__':
    fmts = sys.argv[3:] or ['16x9', '1x1', '4x5']
    for f in fmts: print(decliner(sys.argv[1], sys.argv[2], f))
