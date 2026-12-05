"""Calepinage toiture — kit 20 kVA (PI NUK26N220828) — 32 panneaux NUUKO NKM630N-132BDR12 (2382 × 1134 × 30 mm)."""
import json
L, l = 2.382, 1.134; G = 0.020; M5, M3 = 0.500, 0.300; P = 0.600; TOIT = (13.0, 10.5)
DISP = [("1", "Portrait", 4, 8), ("2", "Portrait", 8, 4), ("3", "Portrait", 2, 16), ("4", "Paysage", 8, 4), ("5", "Paysage", 4, 8)]
CHAINES = {"1": "1 chaîne = 1 rangée de 8", "2": "1 chaîne = 2 rangées entières de 4", "3": "1 rangée de 16 = 2 chaînes de 8 côte à côte",
           "4": "1 chaîne = 2 rangées entières de 4", "5": "1 chaîne = 1 rangée de 8"}
def calc(n, ori, rangs, par):
    w, d = (l, L) if ori == "Portrait" else (L, l)          # w : le long de la rangée ; d : profondeur d'une rangée
    long_r = par * w + (par - 1) * G                        # longueur d'une rangée
    prof = rangs * d + (rangs - 1) * G                       # profondeur du champ (sans passage)
    prof_p = prof - G + P if rangs >= 2 else None            # passage de 600 mm au milieu (remplace un joint de 20 mm)
    return long_r, prof, prof_p
res = []
for n, ori, rangs, par in DISP:
    a, b, bp = calc(n, ori, rangs, par)
    r = dict(n=n, orientation=ori, rangees=rangs, par_rangee=par, champ_long=round(a, 3), champ_prof=round(b, 3),
             champ_prof_passage=round(bp, 3) if bp else None, toit_min_500=(round(a + 2 * M5, 3), round(b + 2 * M5, 3)),
             toit_min_300=(round(a + 2 * M3, 3), round(b + 2 * M3, 3)), rails_m=round(2 * rangs * a, 2), chaines=CHAINES[n], sens={})
    r['surface_min_500'] = round(r['toit_min_500'][0] * r['toit_min_500'][1], 2); r['surface_min_300'] = round(r['toit_min_300'][0] * r['toit_min_300'][1], 2)
    for sens, (X, Y) in {"rangées // 13 m": TOIT, "rangées // 10,5 m": (TOIT[1], TOIT[0])}.items():
        mx = (X - a) / 2; my = (Y - b) / 2; myp = (Y - bp) / 2 if bp else None
        r['sens'][sens] = dict(rentre=mx >= M3 and my >= M3, marge_le_long=round(mx, 3), marge_en_travers=round(my, 3),
                               conforme_500=mx >= M5 and my >= M5, passage_ok_500=bool(bp) and mx >= M5 and myp >= M5,
                               marge_en_travers_avec_passage=round(myp, 3) if myp is not None else None)
    res.append(r)
json.dump(res, open('resultats_13x10_5.json', 'w'), ensure_ascii=False, indent=1)
for r in res:
    print(f"{r['n']} {r['orientation']} {r['rangees']}×{r['par_rangee']} : champ {r['champ_long']} × {r['champ_prof']} m | toit min (0,5) {r['toit_min_500']} = {r['surface_min_500']} m² | (0,3) {r['toit_min_300']} = {r['surface_min_300']} m² | rails {r['rails_m']} m")
    for s, v in r['sens'].items(): print('    ', s, v)
