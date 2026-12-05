"""Plans de calepinage vus de dessus (cotes en mètres)."""
import json
from PIL import Image, ImageDraw, ImageFont
L, l, G, P = 2.382, 1.134, 0.02, 0.6
FB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'; FR = '/usr/share/fonts/opentype/inter/Inter-Regular.otf'
def F(s, b=False): return ImageFont.truetype(FB if b else FR, s)
COL = [(46, 125, 210), (240, 140, 40), (40, 160, 90), (200, 60, 90)]
def cote(d, p0, p1, txt, off, vertical=False, f=None):
    f = f or F(22); x0, y0 = p0; x1, y1 = p1
    if not vertical:
        y = y0 + off; d.line([(x0, y), (x1, y)], fill=(40, 40, 40), width=2)
        for x in (x0, x1): d.line([(x, y - 10), (x, y + 10)], fill=(40, 40, 40), width=2)
        d.text(((x0 + x1) / 2, y - 6), txt, font=f, fill=(20, 20, 20), anchor='mb')
    else:
        x = x0 + off; d.line([(x, y0), (x, y1)], fill=(40, 40, 40), width=2)
        for y in (y0, y1): d.line([(x - 10, y), (x + 10, y)], fill=(40, 40, 40), width=2)
        t = Image.new('RGBA', (400, 40), (0, 0, 0, 0)); ImageDraw.Draw(t).text((200, 20), txt, font=f, fill=(20, 20, 20), anchor='mm'); t = t.rotate(90, expand=True)
        return t, (int(x - 34), int((y0 + y1) / 2 - 200))
def plan(roofX, roofY, ori, rangs, par, chaines, passage, titre, out, S=90):
    w, dpt = (l, L) if ori == 'Portrait' else (L, l)
    lr = par * w + (par - 1) * G; prof = rangs * dpt + (rangs - 1) * G + ((P - G) if passage else 0)
    m = 140; Wp, Hp = int(roofX * S + 2 * m + 120), int(roofY * S + 2 * m + 260)
    im = Image.new('RGB', (Wp, Hp), 'white'); d = ImageDraw.Draw(im)
    d.text((m, 30), titre, font=F(30, True), fill=(20, 30, 60))
    ox, oy = m + 60, m + 80; d.rectangle((ox, oy, ox + roofX * S, oy + roofY * S), outline=(30, 30, 30), width=4, fill=(236, 239, 243))
    x0 = ox + (roofX - lr) / 2 * S; y0 = oy + (roofY - prof) / 2 * S
    # marges 300 mm (pointillé)
    for k in range(0, int(roofX * S), 16): d.line([(ox + k, oy + .3 * S), (ox + k + 8, oy + .3 * S)], fill=(200, 80, 80)); d.line([(ox + k, oy + (roofY - .3) * S), (ox + k + 8, oy + (roofY - .3) * S)], fill=(200, 80, 80))
    for k in range(0, int(roofY * S), 16): d.line([(ox + .3 * S, oy + k), (ox + .3 * S, oy + k + 8)], fill=(200, 80, 80)); d.line([(ox + (roofX - .3) * S, oy + k), (ox + (roofX - .3) * S, oy + k + 8)], fill=(200, 80, 80))
    y = y0
    for r in range(rangs):
        if passage and r == rangs // 2:
            d.rectangle((x0, y, x0 + lr * S, y + (P - G) * S), fill=(255, 245, 200)); d.text((x0 + lr * S / 2, y + (P - G) * S / 2), "passage d'entretien 600 mm", font=F(18, True), fill=(120, 90, 0), anchor='mm'); y += (P - G) * S
        for k in range(par):
            ci = chaines(r, k); x = x0 + k * (w + G) * S
            d.rectangle((x, y, x + w * S, y + dpt * S), fill=COL[ci], outline=(20, 20, 20), width=1)
            d.text((x + w * S / 2, y + dpt * S / 2), f'C{ci + 1}', font=F(16, True), fill='white', anchor='mm')
        # rails (2 par rangée)
        for f_ in (.25, .75): d.line([(x0 - 6, y + dpt * S * f_), (x0 + lr * S + 6, y + dpt * S * f_)], fill=(90, 90, 90), width=2)
        y += (dpt + G) * S
    cote(d, (ox, oy + roofY * S), (ox + roofX * S, oy + roofY * S), f'{roofX:.2f} m (toiture)', 60, f=F(24, True))
    t, p = cote(d, (ox, oy), (ox, oy + roofY * S), f'{roofY:.2f} m (toiture)', -40, True, F(24, True)); im.paste(t, (p[0] - 20, p[1]), t)
    cote(d, (x0, y0), (x0 + lr * S, y0), f'{lr:.3f} m', -18)
    t, p = cote(d, (x0 + lr * S, y0), (x0 + lr * S, y0 + prof * S), f'{prof:.3f} m', 26, True); im.paste(t, (p[0] + 40, p[1]), t)
    mx, my = (roofX - lr) / 2, (roofY - prof) / 2
    d.text((m, Hp - 120), f"Marges libres : {mx:.3f} m de chaque côté dans le sens {roofX:.0f} m · {my:.3f} m de chaque côté dans le sens {roofY:.0f} m", font=F(20, True), fill=(150, 30, 30))
    leg = f"{ori} · {rangs} rangées de {par} · C1 à C4 = chaînes de 8 · traits gris = rails (2 par rangée) · pointillé rouge = marge minimale 300 mm"
    d.text((m, Hp - 90), leg, font=F(18), fill=(60, 60, 60)); d.text((m, Hp - 60), "Pré-étude — à valider sur place (charpente, obstacles, ombrages, orientation).", font=F(18), fill=(60, 60, 60))
    im.save(out)
# recommandé : disposition 1, rangées parallèles au côté de 10 m, passage au milieu
plan(10.0, 15.0, 'Portrait', 4, 8, lambda r, k: r, True, 'Disposition 1 recommandée — Portrait 4 × 8 sur toiture 10 m × 15 m', 'plan_recommande_disposition1.png')
plan(15.0, 10.0, 'Paysage', 8, 4, lambda r, k: r // 2, False, 'Disposition 4 (variante) — Paysage 8 × 4 sur toiture 15 m × 10 m', 'plan_variante_disposition4.png')
