"""Onduleurs (CLAUDE.md §5) : contrôles kW / kVA / surcharge / phase.

Un onduleur triphasé de S kVA ne délivre PAS S kVA sur une seule phase :
la capacité par phase est prise à S/3 sauf donnée fabricant contraire.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Onduleur:
    reference: str
    p_nominale_kw: float
    s_nominale_kva: float
    phases: int = 1
    surcharge_kva: float | None = None     # puissance de surcharge admissible
    duree_surcharge_s: float | None = None
    rendement: float = 0.95
    p_pv_max_kw: float | None = None        # puissance PV max admissible (fiche)
    courant_charge_max_a: float | None = None
    capacite_par_phase_kva: float | None = None  # si le fabricant la documente


def verifier(ond: Onduleur, pointe_kw: float, pointe_kva: float, demarrage_kva: float,
             charge_max_une_phase_kva: float | None = None, kwc: float | None = None,
             marge: float = 0.0) -> dict:
    """marge : réserve appliquée UNE fois sur la pointe probable (ex. 0,2 = 20 %)."""
    besoin_kw = pointe_kw * (1 + marge)
    besoin_kva = pointe_kva * (1 + marge)
    controles = [
        ("P nominale ≥ pointe probable (kW)", ond.p_nominale_kw >= besoin_kw, besoin_kw, ond.p_nominale_kw),
        ("S nominale ≥ pointe probable (kVA)", ond.s_nominale_kva >= besoin_kva, besoin_kva, ond.s_nominale_kva),
    ]
    if ond.surcharge_kva is None:
        controles.append(("Surcharge ≥ démarrage (kVA)", None, demarrage_kva, None))
    else:
        controles.append(("Surcharge ≥ démarrage (kVA)", ond.surcharge_kva >= demarrage_kva,
                          demarrage_kva, ond.surcharge_kva))
    if ond.phases == 3 and charge_max_une_phase_kva is not None:
        cap = ond.capacite_par_phase_kva or ond.s_nominale_kva / 3
        controles.append(("Charge la plus forte sur une phase ≤ capacité par phase (kVA)",
                          charge_max_une_phase_kva <= cap, charge_max_une_phase_kva, cap))
    if kwc is not None:
        if ond.p_pv_max_kw is None:
            controles.append(("Puissance PV ≤ maximum admissible (kWc)", None, kwc, None))
        else:
            controles.append(("Puissance PV ≤ maximum admissible (kWc)", kwc <= ond.p_pv_max_kw,
                              kwc, ond.p_pv_max_kw))
    res = [{"controle": c, "ok": ok, "valeur": v, "limite": lim,
            "statut": "OK" if ok else ("À VÉRIFIER" if ok is None else "NON")}
           for c, ok, v, lim in controles]
    return {
        "reference": ond.reference,
        "controles": res,
        "conforme": all(r["ok"] is True for r in res),
        "bloquant": any(r["ok"] is False for r in res),
    }
