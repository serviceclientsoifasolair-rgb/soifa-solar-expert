"""SOIFASOLAÏR AI CREATIVE STUDIO V3.0 — boîte à outils Python (CPU, sans GPU, sans API payante).
Modules : qc (contrôle qualité), soustitres (SRT/VTT), export (multiformat), vfx (MediaPipe : personne, visages,
stabilisation, débruitage), photo2video (détourage + mise en scène 2,5D), audio (chaîne voix, mixage, sonie)."""
import os
STUDIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = os.path.join(STUDIO, 'kit_studio_video', 'LOGO_SOIFASOLAIR_officiel.png')
MODELES = os.path.join(STUDIO, 'modeles_ia')
def logo_carte(largeur):
    """Logo officiel (jamais modifié, seulement redimensionné) posé sur une carte blanche arrondie, lisible sur fond sombre."""
    from PIL import Image, ImageDraw
    lg = Image.open(LOGO).convert('RGBA'); w = int(largeur * .84); lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
    cw, ch = largeur, int(lg.height + largeur * .16); c = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    ImageDraw.Draw(c).rounded_rectangle((0, 0, cw - 1, ch - 1), int(ch * .16), fill=(255, 255, 255, 255))
    c.alpha_composite(lg, ((cw - lg.width) // 2, (ch - lg.height) // 2)); return c
