"""Conversions d'unités explicites — SoifaSolaïR Engineering 360.

Règle : ne jamais confondre W, VA, kW, kVA, kWh, kWc, Ah, A et V.
Chaque fonction porte l'unité dans son nom. Aucune conversion intensité -> watts
sans facteur de puissance (CLAUDE.md §3).
"""
from __future__ import annotations

import math

SQRT3 = math.sqrt(3)
BTU_H_PAR_W = 3.412142  # 1 W = 3,412142 BTU/h (puissance FRIGORIFIQUE, pas électrique)


class DonneeManquante(ValueError):
    """Levée quand une conversion exigerait une donnée absente (ex. facteur de puissance)."""


def _pf_valide(pf: float | None) -> float:
    if pf is None:
        raise DonneeManquante(
            "Facteur de puissance absent : conversion A/VA -> W interdite sans fiche ou mesure."
        )
    if not 0 < pf <= 1:
        raise ValueError(f"Facteur de puissance hors plage ]0;1] : {pf}")
    return pf


def w_depuis_va(s_va: float, pf: float | None) -> float:
    return s_va * _pf_valide(pf)


def va_depuis_w(p_w: float, pf: float | None) -> float:
    return p_w / _pf_valide(pf)


def w_depuis_courant_mono(i_a: float, u_v: float, pf: float | None) -> float:
    """P = U × I × cos φ (monophasé)."""
    return u_v * i_a * _pf_valide(pf)


def w_depuis_courant_tri(i_a: float, u_ll_v: float, pf: float | None) -> float:
    """P = √3 × U(entre phases) × I × cos φ (triphasé équilibré)."""
    return SQRT3 * u_ll_v * i_a * _pf_valide(pf)


def courant_mono_a(p_w: float, u_v: float, pf: float | None) -> float:
    return p_w / (u_v * _pf_valide(pf))


def courant_tri_a(p_w: float, u_ll_v: float, pf: float | None) -> float:
    return p_w / (SQRT3 * u_ll_v * _pf_valide(pf))


def kwh(p_w: float, heures: float) -> float:
    return p_w * heures / 1000.0


def kwh_nominal_batterie(u_v: float, c_ah: float) -> float:
    """E nominale (kWh) = V × Ah / 1000."""
    return u_v * c_ah / 1000.0


def btu_h_vers_w_frigorifique(btu_h: float) -> float:
    """Puissance frigorifique en W. Ce N'EST PAS la consommation électrique."""
    return btu_h / BTU_H_PAR_W


def cbm(longueur_m: float, largeur_m: float, hauteur_m: float, quantite: int = 1) -> float:
    """Volume en m³ à partir des dimensions EMBALLÉES en mètres."""
    for v in (longueur_m, largeur_m, hauteur_m):
        if v <= 0:
            raise ValueError("Dimension nulle ou négative")
        if v > 20:
            raise ValueError(f"Dimension {v} m suspecte : saisie en cm ou mm ?")
    return longueur_m * largeur_m * hauteur_m * quantite


def arrondi_presentation(valeur: float, decimales: int = 2) -> float:
    """Arrondi réservé à l'affichage final ; ne pas réinjecter dans un calcul."""
    return round(valeur, decimales)
