"""Pré-étude reproductible : inventaire.csv + hypotheses.json -> résultats (dict JSON) + rapport.

Pertes comptées UNE fois :
- côté charges : aucune (énergie AC consommée) ;
- côté PV : ratio de performance PR (température, salissures, câbles, MPPT, onduleur) ;
- côté batterie : facteurs DoD × rendement de conversion × température × vieillissement × réserve
  appliqués à l'énergie de nuit, PV majoré du rendement aller-retour sur la part stockée.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from . import energie, onduleur, pv, stockage


def charger_hypotheses(chemin: Path | str) -> dict:
    return json.loads(Path(chemin).read_text(encoding="utf-8"))


def _valeur(h: dict, cle: str):
    """Les hypothèses sont {valeur, statut, source} ; accepte aussi une valeur brute."""
    v = h[cle]
    return v["valeur"] if isinstance(v, dict) else v


def calculer(inventaire: list[energie.Appareil], hyp: dict) -> dict:
    g = hyp["general"]
    solaire = (_valeur(g, "heure_debut_solaire"), _valeur(g, "heure_fin_solaire"))
    res: dict = {"scenarios": {}, "alertes": []}
    for a in inventaire:
        for al in a.alertes:
            res["alertes"].append(f"{a.designation} : {al}")

    for s in energie.SCENARIOS:
        profil = energie.profil_horaire_kwh(inventaire, s)
        total = energie.energie_totale_kwh(inventaire, s)
        jour = energie.energie_plage_kwh(profil, *solaire)
        res["scenarios"][s] = {
            "energie_jour_kwh": total,
            "energie_diurne_kwh": jour,
            "energie_nocturne_kwh": total - jour,
            "profil_horaire_kwh": profil,
            "controle_somme_profil": abs(sum(profil) - total) < 1e-9,
        }
    p = energie.puissances(inventaire)
    res["puissances"] = p
    if p["moteurs_sans_facteur_demarrage"]:
        res["alertes"].append("Facteur de démarrage absent (À VÉRIFIER par fiche ou pince à mesure d'appel) : "
                              + ", ".join(p["moteurs_sans_facteur_demarrage"]))

    hp = hyp["pv"]
    hsp_moy, hsp_def, pr = _valeur(hp, "hsp_moyenne_h"), _valeur(hp, "hsp_defavorable_h"), _valeur(hp, "pr")
    hb = hyp["batterie"]
    fac = dict(dod=_valeur(hb, "dod"), rendement=_valeur(hb, "rendement_conversion"),
               f_temp=_valeur(hb, "f_temperature"), f_vieil=_valeur(hb, "f_vieillissement"),
               reserve=_valeur(hb, "reserve"))
    rendement_stockage = _valeur(hb, "rendement_aller_retour")

    variantes = []
    for v in hyp["variantes"]:
        sc = res["scenarios"][v.get("scenario", "normal")]
        # énergie PV requise : diurne directe + nocturne via batterie (pertes aller-retour une fois)
        e_pv_req = sc["energie_diurne_kwh"] + sc["energie_nocturne_kwh"] / rendement_stockage
        mod = pv.Module(**v["module"])
        kwc_min = pv.kwc_requis(e_pv_req, hsp_moy, pr)
        n_mod = max(pv.nombre_modules(kwc_min, mod.pmax_w), v.get("modules_min", 0))
        if "modules_force" in v:
            n_mod = v["modules_force"]
        n_serie = v["n_serie"]
        if v.get("arrondi_strings", True) and "modules_force" not in v:
            n_mod = math.ceil(n_mod / n_serie) * n_serie  # strings complets uniquement
        kwc = n_mod * mod.pmax_w / 1000
        mppt = pv.EntreeMPPT(**v["mppt"])
        n_strings = math.ceil(n_mod / n_serie)
        n_mppt = v["onduleur"].get("nb_mppt", 1)
        par_mppt = math.ceil(n_strings / n_mppt)
        string = pv.verifier_string(mod, n_serie, par_mppt, mppt,
                                    _valeur(hp, "t_cellule_min_c"), _valeur(hp, "t_cellule_max_c"))
        if n_strings * n_serie != n_mod:
            res["alertes"].append(f"{v['nom']} : {n_mod} modules non répartissables en strings de {n_serie}")

        bat = stockage.ModuleBatterie(**v["batterie"])
        besoin_utile = sc["energie_nocturne_kwh"] * v.get("nuits_autonomie", 1)
        e_nom_req = stockage.energie_nominale_requise_kwh(besoin_utile, **fac)
        n_bat = max(stockage.nombre_modules_requis(e_nom_req, bat), v.get("batteries_min", 0))
        if "batteries_force" in v:
            n_bat = v["batteries_force"]
        e_nom = n_bat * bat.energie_nominale_kwh
        e_utile = stockage.energie_utile_ac_kwh(e_nom, fac["dod"], fac["rendement"], fac["f_temp"],
                                                fac["f_vieil"], fac["reserve"])
        p_nuit_moy = sc["energie_nocturne_kwh"] / max(1, 24 - (solaire[1] - solaire[0]))
        ond = onduleur.Onduleur(**{k: x for k, x in v["onduleur"].items() if k != "nb_mppt"})
        verif_ond = onduleur.verifier(ond, p["pointe_probable_kw"], p["pointe_probable_kva"], p["demarrage_kva"],
                                      kwc=kwc, marge=_valeur(g, "marge_onduleur"))
        bms = stockage.verifier_bms(bat, n_bat, ond.p_nominale_kw * 1000, ond.rendement)
        prod_moy = pv.production_jour_kwh(kwc, hsp_moy, pr)
        prod_def = pv.production_jour_kwh(kwc, hsp_def, pr)
        variantes.append({
            "nom": v["nom"], "libelle": v.get("libelle", ""),
            "pv": {"module": mod.reference, "n_modules": n_mod, "kwc": kwc, "kwc_min_calcule": kwc_min,
                   "e_pv_requise_kwh": e_pv_req, "production_moyenne_kwh": prod_moy,
                   "production_defavorable_kwh": prod_def,
                   "couverture_moyenne": prod_moy / e_pv_req, "couverture_defavorable": prod_def / e_pv_req,
                   "surface_m2": pv.surface_m2(n_mod, mod.longueur_m, mod.largeur_m),
                   "n_strings": n_strings, "strings_par_mppt": par_mppt, "string": string},
            "batterie": {"module": bat.reference, "n_modules": n_bat, "e_nominale_kwh": e_nom,
                         "e_utile_ac_kwh": e_utile, "e_nominale_requise_kwh": e_nom_req,
                         "autonomie_nuit_h": stockage.autonomie_h(e_utile, p_nuit_moy) if p_nuit_moy else None,
                         "couverture_nuit": e_utile / sc["energie_nocturne_kwh"] if sc["energie_nocturne_kwh"] else None,
                         "bms": bms},
            "onduleur": verif_ond,
            "conforme": string["conforme"] and verif_ond["conforme"] and bms["ok"],
        })
    res["variantes"] = variantes
    n = res["scenarios"]["normal"]
    res["synthese"] = {
        "type_projet": hyp.get("projet", {}).get("type_projet"),
        "energie_jour_kwh_normal": n["energie_jour_kwh"],
        "energie_jour_kwh_modere": res["scenarios"]["modere"]["energie_jour_kwh"],
        "energie_jour_kwh_intensif": res["scenarios"]["intensif"]["energie_jour_kwh"],
        "pointe_probable_kw": p["pointe_probable_kw"],
        "pointe_probable_kva": p["pointe_probable_kva"],
        "demarrage_kva": p["demarrage_kva"],
        "enveloppe_max_kw": p["enveloppe_max_kw"],
    }
    return res


def etudier_projet(dossier: Path | str) -> dict:
    dossier = Path(dossier)
    inv = energie.lire_inventaire(dossier / "inputs" / "inventaire.csv")
    hyp = charger_hypotheses(dossier / "inputs" / "hypotheses.json")
    res = calculer(inv, hyp)
    res["inventaire"] = [
        {"designation": a.designation, "quantite": a.quantite, "puissance_w": a.puissance_w, "pf": a.pf,
         "heures": a.heures, "taux_marche": a.taux_marche, "energie_normal_kwh": a.energie_kwh("normal"),
         "origine_puissance": a.origine_puissance, "source": a.source, "confiance": a.confiance}
        for a in inv]
    res["hypotheses"] = hyp
    return res


def f(x, d=2):
    return "—" if x is None else f"{x:,.{d}f}".replace(",", " ").replace(".", ",")


def rapport_markdown(res: dict, ref: str) -> str:
    s = res["synthese"]
    L = [f"# Pré-étude {ref} — DOCUMENT INTERNE", "",
         "Statut : PRÉ-ÉTUDE — calculs reproductibles, à contre-expertiser. Plans de principe uniquement.", "",
         "## Bilan énergétique", "",
         "| Scénario | Énergie/jour (kWh) | Diurne (kWh) | Nocturne (kWh) |", "|---|---:|---:|---:|"]
    for k, sc in res["scenarios"].items():
        L.append(f"| {k} | {f(sc['energie_jour_kwh'])} | {f(sc['energie_diurne_kwh'])} | {f(sc['energie_nocturne_kwh'])} |")
    p = res["puissances"]
    L += ["", f"- Pointe simultanée probable : **{f(p['pointe_probable_kw'])} kW / {f(p['pointe_probable_kva'])} kVA** "
          f"(vers {p['heure_pointe']} h)",
          f"- Pointe avec un démarrage moteur ({p['moteur_dimensionnant'] or '—'}) : {f(p['demarrage_kva'])} kVA (ESTIMÉ)",
          f"- Enveloppe maximale (tout en marche) : {f(p['enveloppe_max_kw'])} kW", "", "## Variantes", "",
          "| Variante | PV | Batterie (nominale / utile AC) | Onduleur | Production moy. / défav. | Conforme |",
          "|---|---|---|---|---|---|"]
    for v in res["variantes"]:
        L.append(f"| {v['nom']} | {v['pv']['n_modules']} × {v['pv']['module']} = {f(v['pv']['kwc'])} kWc "
                 f"| {v['batterie']['n_modules']} × = {f(v['batterie']['e_nominale_kwh'])} / {f(v['batterie']['e_utile_ac_kwh'])} kWh "
                 f"| {v['onduleur']['reference']} | {f(v['pv']['production_moyenne_kwh'])} / {f(v['pv']['production_defavorable_kwh'])} kWh "
                 f"| {'OUI' if v['conforme'] else 'NON / À VÉRIFIER'} |")
    L += ["", "## Contrôles par variante", ""]
    for v in res["variantes"]:
        L.append(f"### {v['nom']}")
        for c in v["pv"]["string"]["controles"]:
            L.append(f"- {'OK' if c['ok'] else 'NON'} — {c['controle']} : {f(c['valeur'])} / limite {f(c['limite'])}")
        for c in v["onduleur"]["controles"]:
            L.append(f"- {c['statut']} — {c['controle']} : {f(c['valeur'])} / limite {f(c['limite'])}")
        b = v["batterie"]["bms"]
        L.append(f"- {'OK' if b['ok'] else 'NON'} — Courant DC à tension minimale {f(b['courant_dc_a'])} A "
                 f"≤ admissible BMS {f(b['courant_admissible_a'])} A")
        L.append("")
    if res["alertes"]:
        L += ["## Alertes", ""] + [f"- {a}" for a in res["alertes"]]
    return "\n".join(L) + "\n"
