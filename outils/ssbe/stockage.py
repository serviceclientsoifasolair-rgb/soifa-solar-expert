"""Batteries et stockage (CLAUDE.md §7).

E nominale (kWh) = V × Ah / 1000
E utile AC = E nominale × DoD × rendement conversion × f_température × f_vieillissement × (1 − réserve)
Autonomie (h) = E utile AC / puissance moyenne AC — les pertes ne sont comptées qu'une fois.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from . import unites


@dataclass
class ModuleBatterie:
    reference: str
    tension_nominale_v: float
    capacite_ah: float
    tension_min_v: float
    courant_continu_max_a: float
    courant_pointe_a: float | None = None
    duree_pointe_s: float | None = None
    dod_max: float = 0.9
    n_max_parallele: int | None = None
    chimie: str = "LiFePO4"

    @property
    def energie_nominale_kwh(self) -> float:
        return unites.kwh_nominal_batterie(self.tension_nominale_v, self.capacite_ah)


def energie_utile_ac_kwh(e_nominale_kwh: float, dod: float, rendement_conversion: float,
                         f_temperature: float = 1.0, f_vieillissement: float = 1.0,
                         reserve: float = 0.0) -> float:
    for nom, v in (("dod", dod), ("rendement", rendement_conversion),
                   ("f_temperature", f_temperature), ("f_vieillissement", f_vieillissement)):
        if not 0 < v <= 1:
            raise ValueError(f"{nom} hors ]0;1] : {v}")
    if not 0 <= reserve < 1:
        raise ValueError("réserve hors [0;1[")
    return e_nominale_kwh * dod * rendement_conversion * f_temperature * f_vieillissement * (1 - reserve)


def facteur_utile(dod, rendement, f_temp=1.0, f_vieil=1.0, reserve=0.0) -> float:
    return energie_utile_ac_kwh(1.0, dod, rendement, f_temp, f_vieil, reserve)


def energie_nominale_requise_kwh(e_utile_besoin_kwh: float, **facteurs) -> float:
    return e_utile_besoin_kwh / facteur_utile(**facteurs)


def nombre_modules_requis(e_nominale_requise_kwh: float, module: ModuleBatterie) -> int:
    return max(1, math.ceil(round(e_nominale_requise_kwh / module.energie_nominale_kwh, 9)))


def autonomie_h(e_utile_ac_kwh: float, puissance_moyenne_ac_kw: float) -> float:
    if puissance_moyenne_ac_kw <= 0:
        raise ValueError("puissance moyenne nulle")
    return e_utile_ac_kwh / puissance_moyenne_ac_kw


def courant_dc_a(puissance_ac_w: float, tension_dc_v: float, rendement_onduleur: float) -> float:
    """Courant côté batterie pour fournir P_AC, calculé à la tension MINIMALE (pire cas)."""
    return puissance_ac_w / (tension_dc_v * rendement_onduleur)


def verifier_bms(module: ModuleBatterie, n_parallele: int, puissance_ac_w: float,
                 rendement_onduleur: float, partage: float = 0.9) -> dict:
    """partage : coefficient de répartition imparfaite du courant entre modules en parallèle."""
    i_dc = courant_dc_a(puissance_ac_w, module.tension_min_v, rendement_onduleur)
    i_admis = module.courant_continu_max_a * n_parallele * (partage if n_parallele > 1 else 1.0)
    alertes = []
    if module.n_max_parallele is not None and n_parallele > module.n_max_parallele:
        alertes.append(f"{n_parallele} modules > maximum fabricant {module.n_max_parallele}")
    return {
        "courant_dc_a": i_dc,
        "courant_admissible_a": i_admis,
        "ok": i_dc <= i_admis and not alertes,
        "alertes": alertes,
    }
