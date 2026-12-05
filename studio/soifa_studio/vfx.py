"""Effets visuels sur vidéos existantes (CPU, MediaPipe — modèles officiels Google dans studio/modeles_ia).
- masque_personne : silhouette d'une personne (selfie_segmenter).
- texte_derriere : texte placé DERRIÈRE la personne (calque texte, puis personne recollée par-dessus).
- flouter_visages : floute automatiquement les visages (règle de marque : visages des ouvriers).
- stabiliser : ffmpeg vidstab en 2 passes. débruiter_audio : ffmpeg afftdn.
Usage : python3 -m soifa_studio.vfx texte IN.mp4 OUT.mp4 "TEXTE" | visages IN.mp4 OUT.mp4 | stab IN.mp4 OUT.mp4"""
import os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
from . import MODELES
FONT = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
def _seg():
    o = vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=os.path.join(MODELES, 'selfie_segmenter.tflite')), output_confidence_masks=True)
    return vision.ImageSegmenter.create_from_options(o)
def _faces():
    o = vision.FaceDetectorOptions(base_options=BaseOptions(model_asset_path=os.path.join(MODELES, 'blaze_face_short_range.tflite')), min_detection_confidence=.45)
    return vision.FaceDetector.create_from_options(o)
def masque_personne(seg, rgb):
    r = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)))
    m = r.confidence_masks[0].numpy_view().astype(np.float32); return cv2.GaussianBlur(m, (0, 0), 1.5)
def _frames(src):
    cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS) or 30
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    def gen():
        while True:
            ok, f = cap.read()
            if not ok: break
            yield cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
    return gen(), fps, w, h
def _writer(out, fps, w, h, src):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-', '-i', src,
                             '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', out], stdin=subprocess.PIPE)
def texte_derriere(src, out, texte, couleur=(255, 255, 255), y_rel=.32):
    frames, fps, w, h = _frames(src); seg = _seg(); ff = _writer(out, fps, w, h, src)
    f = ImageFont.truetype(FONT, int(w * .2)); lay = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((w / 2, h * y_rel), texte, font=f, fill=couleur + (255,), anchor='mm'); L = np.asarray(lay).astype(np.float32) / 255
    for k, rgb in enumerate(frames):
        m = masque_personne(seg, rgb)[..., None]; u = min(1, k / (fps * .6))
        txt = rgb * (1 - L[..., 3:] * u) + L[..., :3] * 255 * L[..., 3:] * u
        res = txt * (1 - m) + rgb * m; ff.stdin.write(res.astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait(); return out
def flouter_visages(src, out, marge=.25):
    frames, fps, w, h = _frames(src); fd = _faces(); ff = _writer(out, fps, w, h, src); n = 0
    for rgb in frames:
        r = fd.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb))); img = rgb.copy()
        for det in r.detections:
            b = det.bounding_box; mx, my = int(b.width * marge), int(b.height * marge)
            x0, y0, x1, y1 = max(0, b.origin_x - mx), max(0, b.origin_y - my), min(w, b.origin_x + b.width + mx), min(h, b.origin_y + b.height + my)
            if x1 > x0 and y1 > y0: img[y0:y1, x0:x1] = cv2.GaussianBlur(img[y0:y1, x0:x1], (0, 0), max(8, (x1 - x0) / 6)); n += 1
        ff.stdin.write(img.tobytes())
    ff.stdin.close(); ff.wait(); return n
def stabiliser(src, out):
    t = out + '.trf'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', f'vidstabdetect=shakiness=6:result={t}', '-f', 'null', '-'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', f'vidstabtransform=input={t}:smoothing=20:zoom=2,unsharp=5:5:0.6', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'copy', out], check=True)
    os.remove(t); return out
def debruiter_audio(src, out):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', 'highpass=f=70,afftdn=nf=-25,lowpass=f=12000', out], check=True); return out
if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'texte': texte_derriere(sys.argv[2], sys.argv[3], sys.argv[4])
    elif c == 'visages': print('visages floutés :', flouter_visages(sys.argv[2], sys.argv[3]))
    elif c == 'stab': stabiliser(sys.argv[2], sys.argv[3])
