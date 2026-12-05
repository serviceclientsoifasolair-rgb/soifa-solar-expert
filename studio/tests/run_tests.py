"""Tests réels de la boîte à outils. Usage (depuis studio/) : python3 tests/run_tests.py
Produit les démonstrations dans studio/demos/ et un rapport tests/resultats.json."""
import json, os, subprocess, sys, time, traceback
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
STUDIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, STUDIO); os.chdir(STUDIO)
from soifa_studio import qc, soustitres, export, vfx, photo2video, audio
D = 'demos'; os.makedirs(D, exist_ok=True)
KARIM = 'kit_studio_video/livraison/karim_amina_1min/VIDEO_KARIM_AMINA_1MIN_FINAL.mp4'
R = {}
def test(nom):
    def deco(fn):
        t0 = time.time()
        try: R[nom] = {'ok': True, 'detail': fn(), 'secondes': round(time.time() - t0, 1)}
        except Exception as e: R[nom] = {'ok': False, 'erreur': repr(e), 'trace': traceback.format_exc()[-600:]}
        print(('OK ' if R[nom]['ok'] else 'KO ') + nom, R[nom].get('detail', R[nom].get('erreur')))
    return deco
@test('qc_video_karim')
def _(): r = qc.controle(KARIM, '9x16', planche_out=f'{D}/qc_karim_planche.png'); return {k: r[k] for k in ('verdict', 'problemes', 'lufs', 'crete_dbtp', 'duree')}
@test('soustitres_srt_vtt')
def _():
    sys.path.insert(0, 'kit_studio_video/projets/deux_maisons'); sys.path.insert(0, 'kit_studio_video/projets/karim_amina_1min')
    import importlib; fm = importlib.import_module('film')
    c = soustitres.ecrire([(a, d, fm.screen(s)) for (a, d), (_, s) in zip(fm.VOT, fm.VOTXT)], f'{D}/karim_amina'); assert max(len(t) for *_, t in c) <= 34; return f'{len(c)} sous-titres, max {max(len(t) for *_, t in c)} car.'
@test('export_multiformat')
def _():
    outs = [export.decliner(KARIM, f'{D}/karim_amina', f) for f in ('16x9', '1x1', '4x5')]
    return {os.path.basename(o): qc.controle(o, o.rsplit('_', 1)[1][:-4])['verdict'] for o in outs}
@test('photo2video_detourage')
def _():
    # photo de test : armoire stylisée sur fond gris uni (ce n'est pas un vrai produit)
    W, H = 900, 1200; im = Image.new('RGB', (W, H), (214, 216, 220)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((260, 180, 640, 1060), 28, fill=(238, 240, 244), outline=(150, 156, 166), width=6)
    d.rounded_rectangle((300, 230, 600, 420), 14, fill=(40, 46, 60)); d.rectangle((340, 270, 560, 330), fill=(20, 120, 90))
    for k in range(4): d.rounded_rectangle((300, 470 + k * 140, 600, 580 + k * 140), 12, fill=(60, 70, 90))
    n = (np.random.default_rng(1).normal(0, 4, (H, W, 3)) + np.asarray(im)).clip(0, 255).astype(np.uint8); Image.fromarray(n).save(f'{D}/photo_test_armoire.jpg')
    cut = photo2video.detourer(f'{D}/photo_test_armoire.jpg'); cut.save(f'{D}/photo_test_detouree.png')
    a = np.asarray(cut)[..., 3]; assert .5 < (a > 128).mean() < 1.0
    photo2video.rendre(f'{D}/photo_test_armoire.jpg', f'{D}/photo2video_demo.mp4', 'Présentation produit', ['Exemple de mise en scène', 'Textes fournis par vous'], 7)
    return {'taille_detouree': cut.size, 'qc': qc.controle(f'{D}/photo2video_demo.mp4', '9x16')['problemes']}
@test('vfx_texte_derriere_personne_et_visages')
def _():
    # Vérifie le chargement des modèles et le traitement image par image (pas de rush avec personne disponible ici).
    src = f'{D}/extrait_ref.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '30', '-t', '2', '-i', '/root/.claude/uploads/6f2dfda0-28ff-5387-9a17-4d8825ee84ed/228848ce-VIDEO_DANS_LES_COULISSES_D_UNE_BATTERIE_V2_FINAL.mp4', '-vf', 'scale=540:960', '-an', src], check=True)
    vfx.texte_derriere(src, f'{D}/vfx_texte_derriere_test.mp4', 'SOLAIRE'); n = vfx.flouter_visages(src, f'{D}/vfx_visages_test.mp4')
    vfx.stabiliser(src, f'{D}/vfx_stab_test.mp4'); return {'visages_detectes': n, 'remarque': 'mécanique testée ; à valider sur une vraie vidéo avec présentateur'}
@test('remotion_intro')
def _():
    r = subprocess.run(['node', 'render.mjs', 'IntroMarque-1x1', '../demos/remotion_intro_1x1.mp4', '{"annonce":"Test Remotion"}'], cwd='remotion', capture_output=True, text=True)
    assert 'OK' in r.stdout, r.stderr[-400:]; return qc.probe('demos/remotion_intro_1x1.mp4')
json.dump(R, open('tests/resultats.json', 'w'), ensure_ascii=False, indent=2, default=str)
print('\nRÉSUMÉ :', sum(v['ok'] for v in R.values()), '/', len(R), 'tests OK')
