"""Inventaire et bilan énergétique (CLAUDE.md §4).

E(kWh) = quantité × P(W) × heures × taux de marche / 1000
- « heures » = durée de présence/marche de l'appareil dans la journée ;
- « taux_marche » = fraction de cette durée où il consomme réellement P (compresseur, cyclage).
  Si la durée saisie est déjà une durée équivalente, mettre taux_marche = 1 (pas de double comptage).
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path

from . import unites

SCENARIOS = ("modere", "normal", "intensif")
NIVEAUX_CONFIANCE = ("CONFIRMÉ", "CALCULÉ", "ESTIMÉ", "À VÉRIFIER")


def _num(txt: str | None) -> float | None:
    if txt is None:
        return None
    txt = str(txt).strip().replace(" ", "").replace(" ", "").replace(",", ".")
    return float(txt) if txt else None


def parse_plages(txt: str) -> list[tuple[int, int]]:
    """'08-12|14-18' -> [(8,12),(14,18)] ; '20-06' traverse minuit."""
    plages = []
    for morceau in (txt or "").split("|"):
        morceau = morceau.strip()
        if not morceau:
            continue
        debut, fin = (int(x) for x in morceau.split("-"))
        if not (0 <= debut <= 24 and 0 <= fin <= 24) or debut == fin:
            raise ValueError(f"Plage horaire invalide : {morceau}")
        plages.append((debut, fin))
    return plages


def heures_actives(plages: list[tuple[int, int]]) -> list[int]:
    """Liste des heures (0..23) couvertes par les plages."""
    heures: set[int] = set()
    for debut, fin in plages:
        if debut < fin:
            heures.update(range(debut, fin))
        else:  # traverse minuit
            heures.update(range(debut, 24))
            heures.update(range(0, fin))
    return sorted(heures)


@dataclass
class Appareil:
    designation: str
    quantite: int
    puissance_w: float
    pf: float | None
    heures: dict[str, float]
    taux_marche: float
    plages: list[tuple[int, int]]
    tension_v: float | None = None
    phase: str = "mono"
    facteur_demarrage: float | None = None
    k_simultaneite: float = 1.0
    reference: str = ""
    source: str = ""
    confiance: str = "À VÉRIFIER"
    origine_puissance: str = "saisie"
    alertes: list[str] = field(default_factory=list)

    @property
    def puissance_va(self) -> float | None:
        return unites.va_depuis_w(self.puissance_w, self.pf) if self.pf else None

    def energie_kwh(self, scenario: str = "normal") -> float:
        return self.quantite * self.puissance_w * self.heures[scenario] * self.taux_marche / 1000.0


def appareil_depuis_ligne(ligne: dict) -> Appareil:
    nom = (ligne.get("designation") or "").strip()
    alertes: list[str] = []
    pf = _num(ligne.get("pf"))
    p_w = _num(ligne.get("puissance_w"))
    origine = "saisie"
    if p_w is None:
        s_va = _num(ligne.get("puissance_va"))
        i_a = _num(ligne.get("courant_a"))
        u_v = _num(ligne.get("tension_v"))
        phase = (ligne.get("phase") or "mono").strip().lower()
        if s_va is not None:
            p_w = unites.w_depuis_va(s_va, pf)  # lève DonneeManquante si pf absent
            origine = "VA × pf"
        elif i_a is not None and u_v is not None:
            fn = unites.w_depuis_courant_tri if phase.startswith("tri") else unites.w_depuis_courant_mono
            p_w = fn(i_a, u_v, pf)
            origine = "U × I × pf"
        else:
            raise unites.DonneeManquante(f"{nom} : aucune puissance exploitable (W, VA+pf ou U+I+pf)")
    if pf is None:
        alertes.append("pf inconnu : puissance apparente (kVA) non calculable")

    h_norm = _num(ligne.get("heures_normal"))
    if h_norm is None:
        raise unites.DonneeManquante(f"{nom} : durée scénario normal absente")
    heures = {
        "modere": _num(ligne.get("heures_modere")),
        "normal": h_norm,
        "intensif": _num(ligne.get("heures_intensif")),
    }
    heures["modere"] = h_norm if heures["modere"] is None else heures["modere"]
    heures["intensif"] = h_norm if heures["intensif"] is None else heures["intensif"]
    if not heures["modere"] <= heures["normal"] <= heures["intensif"]:
        alertes.append("durées non croissantes modéré ≤ normal ≤ intensif")
    for s, h in heures.items():
        if not 0 <= h <= 24:
            raise ValueError(f"{nom} : durée {s} hors 0–24 h ({h})")

    taux = _num(ligne.get("taux_marche"))
    taux = 1.0 if taux is None else taux
    if not 0 < taux <= 1:
        raise ValueError(f"{nom} : taux de marche hors ]0;1] ({taux})")

    plages = parse_plages(ligne.get("plages") or "")
    if not plages:
        raise unites.DonneeManquante(f"{nom} : plage horaire absente (profil 24 h impossible)")
    n_plage = len(heures_actives(plages))
    if heures["intensif"] > n_plage:
        alertes.append(f"durée intensive {heures['intensif']} h > plage {n_plage} h")

    confiance = (ligne.get("confiance") or "À VÉRIFIER").strip().upper()
    if confiance not in NIVEAUX_CONFIANCE:
        alertes.append(f"niveau de confiance inconnu « {confiance} »")
    fd = _num(ligne.get("facteur_demarrage"))
    k = _num(ligne.get("k_simultaneite"))

    return Appareil(
        designation=nom,
        quantite=int(_num(ligne.get("quantite")) or 0),
        puissance_w=p_w,
        pf=pf,
        heures=heures,
        taux_marche=taux,
        plages=plages,
        tension_v=_num(ligne.get("tension_v")),
        phase=(ligne.get("phase") or "mono").strip().lower(),
        facteur_demarrage=fd,
        k_simultaneite=1.0 if k is None else k,
        reference=(ligne.get("reference") or "").strip(),
        source=(ligne.get("source") or "").strip(),
        confiance=confiance,
        origine_puissance=origine,
        alertes=alertes,
    )


def lire_inventaire(chemin: Path | str) -> list[Appareil]:
    """CSV séparé par « ; », décimales « , » ou « . », lignes commençant par # ignorées."""
    with open(chemin, encoding="utf-8-sig", newline="") as f:
        lignes = [l for l in f if l.strip() and not l.lstrip().startswith("#")]
    return [appareil_depuis_ligne(l) for l in csv.DictReader(lignes, delimiter=";")]


def energie_totale_kwh(apps: list[Appareil], scenario: str = "normal") -> float:
    return sum(a.energie_kwh(scenario) for a in apps)


def profil_horaire_kwh(apps: list[Appareil], scenario: str = "normal") -> list[float]:
    """Répartit uniformément l'énergie de chaque appareil sur ses heures de plage.
    Somme du profil == énergie totale (vérifié en test)."""
    profil = [0.0] * 24
    for a in apps:
        hs = heures_actives(a.plages)
        e = a.energie_kwh(scenario)
        for h in hs:
            profil[h] += e / len(hs)
    return profil


def energie_plage_kwh(profil: list[float], debut: int, fin: int) -> float:
    return sum(profil[h] for h in heures_actives([(debut, fin)]))


def puissances(apps: list[Appareil]) -> dict:
    """Enveloppe maximale, pointe simultanée probable et pointe au démarrage.

    - enveloppe : tous les appareils en marche à pleine puissance (borne haute, non réaliste) ;
    - pointe probable : max sur 24 h de Σ q·P·k_simultanéité des appareils dont la plage couvre l'heure ;
    - démarrage : pointe probable + le plus fort surplus d'UN démarrage moteur, hypothèse de
      redémarrage séquentiel (un seul moteur démarre à la fois). Facteurs de démarrage ESTIMÉS si
      non issus de fiche ou mesure.
    """
    env_w = sum(a.quantite * a.puissance_w for a in apps)
    env_va = sum(a.quantite * (a.puissance_va or a.puissance_w) for a in apps)
    par_heure_w = [0.0] * 24
    par_heure_va = [0.0] * 24
    for a in apps:
        for h in heures_actives(a.plages):
            par_heure_w[h] += a.quantite * a.puissance_w * a.k_simultaneite
            par_heure_va[h] += a.quantite * (a.puissance_va or a.puissance_w) * a.k_simultaneite
    h_pointe = max(range(24), key=lambda h: par_heure_w[h])
    pointe_w = par_heure_w[h_pointe]
    pointe_va = par_heure_va[h_pointe]
    surplus_w, surplus_va, moteur = 0.0, 0.0, None
    sans_fd = []
    for a in apps:
        if a.facteur_demarrage is None:
            continue
        if a.facteur_demarrage <= 1:
            continue
        s_w = (a.facteur_demarrage - 1) * a.puissance_w
        s_va = (a.facteur_demarrage - 1) * (a.puissance_va or a.puissance_w)
        if s_va > surplus_va:
            surplus_w, surplus_va, moteur = s_w, s_va, a.designation
    for a in apps:
        if a.facteur_demarrage is None and any(m in a.designation.lower() for m in
                                               ("pompe", "clim", "frigo", "réfrig", "congél", "compress", "moteur")):
            sans_fd.append(a.designation)
    # Un pf inconnu fait sous-estimer les VA : signalé dans les alertes de l'appareil.
    return {
        "enveloppe_max_kw": env_w / 1000,
        "enveloppe_max_kva": env_va / 1000,
        "pointe_probable_kw": pointe_w / 1000,
        "pointe_probable_kva": pointe_va / 1000,
        "heure_pointe": h_pointe,
        "demarrage_kw": (pointe_w + surplus_w) / 1000,
        "demarrage_kva": (pointe_va + surplus_va) / 1000,
        "moteur_dimensionnant": moteur,
        "moteurs_sans_facteur_demarrage": sans_fd,
        "puissance_horaire_kw": [w / 1000 for w in par_heure_w],
    }
