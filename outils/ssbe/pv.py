"""Photovoltaïque (CLAUDE.md §6).

E_PV ≈ kWc × HSP × PR. Une moyenne ne garantit pas la production quotidienne :
toujours évaluer aussi la journée défavorable (HSP minimale documentée).
Coefficients de température en %/°C (valeurs négatives pour Voc/Vmp/Pmax).
"""
from __future__ import annotations

import math
from dataclasses import dataclass


def production_jour_kwh(kwc: float, hsp_h: float, pr: float) -> float:
    if not 0 < pr <= 1:
        raise ValueError("Ratio de performance hors ]0;1]")
    return kwc * hsp_h * pr


def kwc_requis(energie_kwh: float, hsp_h: float, pr: float) -> float:
    return energie_kwh / (hsp_h * pr)


def nombre_modules(kwc: float, pmax_module_w: float) -> int:
    return math.ceil(round(kwc * 1000 / pmax_module_w, 9))


def surface_m2(n_modules: int, longueur_m: float, largeur_m: float, jeu_relatif: float = 0.15) -> float:
    """Surface brute modules + jeux/accès forfaitaires (à remplacer par le calepinage réel)."""
    return n_modules * longueur_m * largeur_m * (1 + jeu_relatif)


@dataclass
class Module:
    reference: str
    pmax_w: float
    voc_v: float
    vmp_v: float
    isc_a: float
    imp_a: float
    coef_voc_pct: float   # %/°C, ex. -0.25
    coef_vmp_pct: float   # %/°C (souvent ≈ coef Pmax), ex. -0.30
    coef_isc_pct: float   # %/°C, ex. +0.045
    longueur_m: float
    largeur_m: float
    gain_bifacial: float = 0.0  # fraction appliquée aux courants si bifacial


@dataclass
class EntreeMPPT:
    v_dc_max: float
    v_mppt_min: float
    v_mppt_max: float
    v_demarrage: float
    i_entree_max_a: float
    isc_max_a: float


def _corrige(valeur: float, coef_pct: float, t_c: float) -> float:
    return valeur * (1 + coef_pct / 100 * (t_c - 25))


def verifier_string(module: Module, n_serie: int, n_parallele: int, mppt: EntreeMPPT,
                    t_cellule_min_c: float, t_cellule_max_c: float) -> dict:
    """Contrôles d'une entrée MPPT. Retourne valeurs et liste de verdicts (OK / NON)."""
    voc_froid = n_serie * _corrige(module.voc_v, module.coef_voc_pct, t_cellule_min_c)
    vmp_chaud = n_serie * _corrige(module.vmp_v, module.coef_vmp_pct, t_cellule_max_c)
    vmp_froid = n_serie * _corrige(module.vmp_v, module.coef_vmp_pct, t_cellule_min_c)
    f_bif = 1 + module.gain_bifacial
    isc_chaud = n_parallele * _corrige(module.isc_a, module.coef_isc_pct, t_cellule_max_c) * f_bif
    imp_total = n_parallele * module.imp_a * f_bif
    controles = [
        ("Voc à froid ≤ tension DC max", voc_froid <= mppt.v_dc_max, voc_froid, mppt.v_dc_max),
        ("Vmp à chaud ≥ MPPT min", vmp_chaud >= mppt.v_mppt_min, vmp_chaud, mppt.v_mppt_min),
        ("Vmp à froid ≤ MPPT max", vmp_froid <= mppt.v_mppt_max, vmp_froid, mppt.v_mppt_max),
        ("Vmp à chaud ≥ tension de démarrage", vmp_chaud >= mppt.v_demarrage, vmp_chaud, mppt.v_demarrage),
        ("Imp ≤ courant d'entrée max", imp_total <= mppt.i_entree_max_a, imp_total, mppt.i_entree_max_a),
        ("Isc corrigé ≤ Isc max admissible", isc_chaud <= mppt.isc_max_a, isc_chaud, mppt.isc_max_a),
    ]
    return {
        "n_serie": n_serie,
        "n_parallele": n_parallele,
        "voc_froid_v": voc_froid,
        "vmp_chaud_v": vmp_chaud,
        "vmp_froid_v": vmp_froid,
        "isc_corrige_a": isc_chaud,
        "imp_total_a": imp_total,
        "puissance_stc_w": n_serie * n_parallele * module.pmax_w,
        "controles": [
            {"controle": c, "ok": bool(ok), "valeur": v, "limite": lim} for c, ok, v, lim in controles
        ],
        "conforme": all(ok for _, ok, _, _ in controles),
        "fusibles_string": "À VÉRIFIER selon courant inverse module et notice fabricant"
        if n_parallele >= 3 else "non requis en général pour ≤ 2 strings en parallèle — confirmer notice",
    }


def plage_serie_admissible(module: Module, mppt: EntreeMPPT, t_min: float, t_max: float) -> tuple[int, int]:
    """(n_min, n_max) de modules en série respectant tensions ; (0,0) si aucune solution."""
    ok = [n for n in range(1, 60)
          if verifier_string(module, n, 1, mppt, t_min, t_max)["controles"][0]["ok"]
          and all(c["ok"] for c in verifier_string(module, n, 1, mppt, t_min, t_max)["controles"][1:4])]
    return (min(ok), max(ok)) if ok else (0, 0)
