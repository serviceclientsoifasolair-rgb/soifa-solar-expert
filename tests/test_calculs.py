"""Tests des calculs — jeu synthétique, aucune donnée personnelle. Valeurs attendues calculées à la main."""
import math
from pathlib import Path

import pytest

from outils.ssbe import chiffrage, energie, etude, onduleur, pv, stockage, unites

RACINE = Path(__file__).resolve().parents[1]
EXEMPLE = RACINE / "projects" / "SS-2026-000"


# --- unités ---------------------------------------------------------------------------------
def test_conversion_courant_exige_facteur_de_puissance():
    with pytest.raises(unites.DonneeManquante):
        unites.w_depuis_courant_mono(5, 230, None)
    assert unites.w_depuis_courant_mono(5, 230, 0.9) == pytest.approx(1035)


def test_triphase_et_va():
    assert unites.w_depuis_courant_tri(10, 400, 0.85) == pytest.approx(math.sqrt(3) * 400 * 10 * 0.85)
    assert unites.va_depuis_w(800, 0.8) == pytest.approx(1000)
    with pytest.raises(ValueError):
        unites.va_depuis_w(800, 1.2)


def test_btu_est_frigorifique():
    assert unites.btu_h_vers_w_frigorifique(12000) == pytest.approx(3516.85, rel=1e-4)


def test_cbm_et_garde_unites():
    assert unites.cbm(1.2, 0.8, 0.5, 3) == pytest.approx(1.44)
    with pytest.raises(ValueError):
        unites.cbm(120, 80, 50)  # saisie en cm détectée


def test_kwh_batterie():
    assert unites.kwh_nominal_batterie(51.2, 100) == pytest.approx(5.12)


# --- énergie --------------------------------------------------------------------------------
def _app(**k):
    base = dict(designation="x", quantite=1, puissance_w=100, pf=0.8, heures_normal=10, taux_marche=1, plages="08-18")
    base.update(k)
    return energie.appareil_depuis_ligne({c: str(v) for c, v in base.items()})


def test_energie_formule_et_taux_de_marche_une_seule_fois():
    a = _app(quantite=2, puissance_w=150, heures_normal=24, taux_marche=0.4, plages="00-24")
    assert a.energie_kwh() == pytest.approx(2 * 150 * 24 * 0.4 / 1000)


def test_durees_scenarios_par_defaut():
    a = _app()
    assert a.heures == {"modere": 10, "normal": 10, "intensif": 10}


def test_puissance_depuis_courant_sans_pf_refusee():
    with pytest.raises(unites.DonneeManquante):
        energie.appareil_depuis_ligne({"designation": "clim", "quantite": "1", "courant_a": "5",
                                       "tension_v": "230", "heures_normal": "6", "plages": "12-18"})


def test_plage_traversant_minuit():
    assert energie.heures_actives(energie.parse_plages("22-02")) == [0, 1, 22, 23]
    with pytest.raises(ValueError):
        energie.parse_plages("10-10")


def test_alerte_duree_superieure_a_plage():
    a = _app(heures_normal=12, plages="08-18")
    assert any("plage" in x for x in a.alertes)


def test_inventaire_exemple_totaux_independants():
    apps = energie.lire_inventaire(EXEMPLE / "inputs" / "inventaire.csv")
    # recalcul indépendant, ligne par ligne, du scénario normal
    attendu = (150 * 24 * 0.4 + 200 * 24 * 0.5 + 8 * 10 * 7 + 2 * 60 * 10 + 1035 * 6 * 0.7
               + 80 * 5 + 4 * 10 * 4 + 750 * 1) / 1000
    assert energie.energie_totale_kwh(apps, "normal") == pytest.approx(attendu)
    for s in energie.SCENARIOS:
        assert sum(energie.profil_horaire_kwh(apps, s)) == pytest.approx(energie.energie_totale_kwh(apps, s))
    assert (energie.energie_totale_kwh(apps, "modere") < energie.energie_totale_kwh(apps, "normal")
            < energie.energie_totale_kwh(apps, "intensif"))


def test_pointes_ordonnees():
    apps = energie.lire_inventaire(EXEMPLE / "inputs" / "inventaire.csv")
    p = energie.puissances(apps)
    assert p["pointe_probable_kw"] <= p["enveloppe_max_kw"]
    assert p["demarrage_kva"] >= p["pointe_probable_kva"]
    assert "Pompe de surface" in p["moteurs_sans_facteur_demarrage"]


# --- PV -------------------------------------------------------------------------------------
MOD = pv.Module("M", 550, 49.9, 41.9, 14.0, 13.13, -0.26, -0.34, 0.048, 2.278, 1.134)
MPPT = pv.EntreeMPPT(500, 120, 450, 150, 18, 22)


def test_voc_froid_calcul_main():
    r = pv.verifier_string(MOD, 5, 1, MPPT, 15, 70)
    assert r["voc_froid_v"] == pytest.approx(5 * 49.9 * (1 + -0.26 / 100 * (15 - 25)))
    assert r["vmp_chaud_v"] == pytest.approx(5 * 41.9 * (1 - 0.34 / 100 * 45))
    assert r["conforme"]


def test_string_trop_court_refuse_au_demarrage():
    r = pv.verifier_string(MOD, 4, 1, MPPT, 15, 70)
    assert not r["conforme"]
    assert [c for c in r["controles"] if not c["ok"]][0]["controle"].startswith("Vmp à chaud ≥ tension de démarrage")


def test_string_trop_long_refuse_voc():
    r = pv.verifier_string(MOD, 10, 1, MPPT, 15, 70)
    assert not r["controles"][0]["ok"]


def test_deux_strings_depassent_courant():
    assert not pv.verifier_string(MOD, 5, 2, MPPT, 15, 70)["conforme"]


def test_production_et_nombre_modules():
    assert pv.production_jour_kwh(5.5, 5, 0.75) == pytest.approx(20.625)
    assert pv.nombre_modules(3.3, 550) == 6  # pas d'arrondi parasite 6,0000001 -> 7
    assert pv.plage_serie_admissible(MOD, MPPT, 15, 70) == (5, 9)


# --- stockage -------------------------------------------------------------------------------
def test_energie_utile_et_autonomie():
    e = stockage.energie_utile_ac_kwh(10.24, 0.9, 0.92, 0.97, 0.9, 0.1)
    assert e == pytest.approx(10.24 * 0.9 * 0.92 * 0.97 * 0.9 * 0.9)
    assert stockage.autonomie_h(e, 0.5) == pytest.approx(e / 0.5)
    with pytest.raises(ValueError):
        stockage.energie_utile_ac_kwh(10, 1.2, 0.9)


def test_courant_dc_tension_minimale_et_bms():
    bat = stockage.ModuleBatterie("B", 51.2, 100, 44.8, 100, n_max_parallele=2)
    assert stockage.courant_dc_a(6000, 44.8, 0.95) == pytest.approx(6000 / (44.8 * 0.95))
    assert not stockage.verifier_bms(bat, 1, 6000, 0.95)["ok"]
    assert stockage.verifier_bms(bat, 2, 6000, 0.95)["ok"]
    assert not stockage.verifier_bms(bat, 3, 6000, 0.95)["ok"]  # au-delà du maximum fabricant


# --- onduleur -------------------------------------------------------------------------------
def test_triphase_capacite_par_phase():
    o = onduleur.Onduleur("T", 15, 15, phases=3, surcharge_kva=20)
    r = onduleur.verifier(o, 6, 7, 10, charge_max_une_phase_kva=6)
    assert r["bloquant"]  # 6 kVA sur une phase > 15/3


def test_surcharge_inconnue_a_verifier():
    o = onduleur.Onduleur("M", 6, 6)
    r = onduleur.verifier(o, 2, 2.2, 4)
    assert not r["conforme"] and not r["bloquant"]


# --- chiffrage ------------------------------------------------------------------------------
def test_marge_et_majoration_distinctes():
    assert chiffrage.prix_depuis_marge_sur_vente(1000, 0.2) == pytest.approx(1250)
    assert chiffrage.prix_depuis_majoration(1000, 0.2) == pytest.approx(1200)
    assert chiffrage.marge_vers_majoration(0.2) == pytest.approx(0.25)
    assert chiffrage.majoration_vers_marge(0.25) == pytest.approx(0.2)


def test_cout_de_revient_douane_sur_caf():
    r = chiffrage.cout_de_revient(1000, 1.0, fret=200, assurance=10, taux_douane=0.04, installation=100)
    assert r["valeur_caf"] == pytest.approx(1210)
    assert r["douane"] == pytest.approx(48.4)
    assert r["cout_de_revient"] == pytest.approx(1358.4)


# --- étude complète -------------------------------------------------------------------------
def test_etude_exemple_reproductible():
    r1 = etude.etudier_projet(EXEMPLE)
    r2 = etude.etudier_projet(EXEMPLE)
    assert r1["synthese"] == r2["synthese"]
    assert all(sc["controle_somme_profil"] for sc in r1["scenarios"].values())
    for v in r1["variantes"]:
        assert v["pv"]["n_modules"] % 5 == 0  # strings complets
        assert v["conforme"]
