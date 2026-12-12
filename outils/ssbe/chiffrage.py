"""Chiffrage et logistique (CLAUDE.md §10). DOCUMENT INTERNE : ne jamais exporter vers client/.

Marge sur vente  m : prix = coût / (1 − m)      (m = marge / prix)
Majoration sur coût k : prix = coût × (1 + k)   (k = marge / coût)
Repères internes (1 200 EUR/kVA, 1 EUR = 500 KMF, douane 4 %, 3–3,5 mois) : À CONFIRMER, jamais un devis.
"""
from __future__ import annotations

from dataclasses import dataclass

from . import unites


@dataclass
class Colis:
    designation: str
    quantite: int
    longueur_m: float
    largeur_m: float
    hauteur_m: float
    poids_brut_kg: float
    statut_dimensions: str = "ESTIMÉ"  # MESURÉ / DÉCLARÉ / ESTIMÉ

    @property
    def cbm(self) -> float:
        return unites.cbm(self.longueur_m, self.largeur_m, self.hauteur_m, self.quantite)


def total_cbm(colis: list[Colis]) -> float:
    return sum(c.cbm for c in colis)


def total_poids_brut_kg(colis: list[Colis]) -> float:
    return sum(c.poids_brut_kg * c.quantite for c in colis)


def prix_depuis_marge_sur_vente(cout: float, marge: float) -> float:
    if not 0 <= marge < 1:
        raise ValueError("marge sur vente hors [0;1[")
    return cout / (1 - marge)


def prix_depuis_majoration(cout: float, majoration: float) -> float:
    return cout * (1 + majoration)


def marge_vers_majoration(marge: float) -> float:
    return marge / (1 - marge)


def majoration_vers_marge(majoration: float) -> float:
    return majoration / (1 + majoration)


def cout_de_revient(achat_devise: float, taux_change: float, frais_plateforme: float = 0.0,
                    transport_interieur: float = 0.0, fret: float = 0.0, assurance: float = 0.0,
                    taux_douane: float = 0.0, manutention: float = 0.0, installation: float = 0.0,
                    deplacement: float = 0.0, provision_sav: float = 0.0, imprevus_taux: float = 0.0) -> dict:
    """Tous les montants hors achat sont en monnaie locale de calcul (ex. EUR).
    Base douane = valeur CAF (achat + plateforme + transport intérieur + fret + assurance) — HYPOTHÈSE À VÉRIFIER
    auprès du transitaire/douane comorienne."""
    achat = achat_devise * taux_change
    caf = achat + frais_plateforme + transport_interieur + fret + assurance
    douane = caf * taux_douane
    sous_total = caf + douane + manutention + installation + deplacement + provision_sav
    imprevus = sous_total * imprevus_taux
    return {
        "achat": achat, "valeur_caf": caf, "douane": douane,
        "imprevus": imprevus, "cout_de_revient": sous_total + imprevus,
        "hypothese_base_douane": "CAF — À VÉRIFIER",
    }


def eur_vers_kmf(eur: float, taux: float = 500.0) -> float:
    """Conversion COMMERCIALE interne (repère à confirmer) — le taux officiel est environ 491,97."""
    return eur * taux
