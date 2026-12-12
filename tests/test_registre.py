"""Tests du registre des dossiers clients — personnes et sociétés FICTIVES uniquement."""
import datetime as dt
import json
import sqlite3
from pathlib import Path

import pytest

from outils.ssbe import confidentialite, etude, pilotage, sync
from outils.ssbe.registre import migrations_a_appliquer, EnregistrementEchoue, Registre

EXEMPLE = Path(__file__).resolve().parents[1] / "projects" / "SS-2026-000"


@pytest.fixture
def reg(tmp_path):
    return Registre(tmp_path / "donnees")


@pytest.fixture
def dossier(reg):
    cid, _ = reg.creer_client("Client Fictif Test", telephone="+2690000001", ile="Fictive")
    did, _ = reg.creer_dossier(cid, "commerce", "2026-12-01T08:00:00Z", date_premiere_reponse="2026-12-01T15:00:00Z")
    return did


def _kit(reg, did, et, lib="A", marge=500.0):
    return reg.enregistrer_kit(
        did, et[0], et[1], lib,
        {"onduleur_kw": 6, "onduleur_kva": 6, "batterie_kwh_nominal": 10.24, "pv_nb_modules": 10,
         "pv_module_w": 550, "pv_kwc": 5.5, "nomenclature": [{"designation": "parafoudre DC", "quantite": 1}],
         "performances": {"production_moyenne_kwh": 20.6}, "avantages": "simple", "limites": "pas de 3e nuit"},
        {"achat_fournisseur": 2000, "cout_revient_eur": 3000, "prix_vente_eur": 3500, "marge_eur": marge,
         "marge_sur_vente": marge / 3500, "fournisseur": "FOURNISSEUR-FICTIF"},
        "claude_code", "première proposition")


def test_creation_avec_accuse_verifie(reg, dossier):
    assert dossier == "SS-2026-001"
    assert reg.db.execute("SELECT COUNT(*) FROM be_file_sync").fetchone()[0] >= 3
    d = reg.dossier_complet(dossier)
    assert d["statuts"][0]["nouveau"] == "nouvelle_demande"


def test_doublon_telephone_refuse(reg, dossier):
    with pytest.raises(EnregistrementEchoue):
        reg.creer_client("Autre", telephone="+2690000001")


def test_etude_versionnee_jamais_ecrasee(reg, dossier):
    res = etude.etudier_projet(EXEMPLE)
    a1 = reg.enregistrer_etude(dossier, "claude_code", "PRÉ-ÉTUDE", "initiale", res)
    res["synthese"]["energie_jour_kwh_normal"] = 99
    a2 = reg.enregistrer_etude(dossier, "claude_code", "PRÉ-ÉTUDE", "correction durée clim", res, etude_id=a1.cle.split("/")[0])
    assert (a1.version, a2.version) == (1, 2) and a1.verifie and a2.verifie
    with pytest.raises(sqlite3.DatabaseError):
        reg.db.execute("UPDATE be_etudes SET statut='X' WHERE version=1")
    with pytest.raises(sqlite3.DatabaseError):
        reg.db.execute("DELETE FROM be_etudes")
    assert len(reg.dossier_complet(dossier)["etudes"]) == 2


def test_kit_refuse_prix_dans_partie_technique(reg, dossier):
    et = reg.enregistrer_etude(dossier, "claude_code", "PRÉ-ÉTUDE", "initiale", {"synthese": {}})
    with pytest.raises(EnregistrementEchoue):
        reg.enregistrer_kit(dossier, "ET-SS-2026-001-001", 1, "A", {"prix_vente": 1}, None, "x", "y")
    assert et.verifie


def test_devis_versions_et_vue_client_sans_confidentiel(reg, dossier):
    reg.enregistrer_etude(dossier, "claude_code", "PRÉ-ÉTUDE", "initiale", {"synthese": {"energie_jour_kwh_normal": 11}})
    et = ("ET-SS-2026-001-001", 1)
    acc, acc_int = _kit(reg, dossier, et)
    kit = ("KIT-SS-2026-001-A", 1)
    d1 = reg.enregistrer_devis(dossier, et, kit, 3500, 491.96775, 30, "direction", "initial",
                               date_envoi="2026-12-02T09:00:00Z", statut="envoye")
    d2 = reg.enregistrer_devis(dossier, et, kit, 3400, 491.96775, 30, "direction", "remise négociée",
                               numero=d1.cle.split("/")[0], remise_eur=100, date_envoi="2026-12-05T09:00:00Z",
                               statut="envoye")
    assert d2.version == 2
    hist = reg.db.execute("SELECT statut FROM be_devis_statuts WHERE version=1").fetchall()
    assert hist[-1][0] == "remplace"
    vue = json.dumps(reg.vue_client(dossier), ensure_ascii=False)
    assert "FOURNISSEUR-FICTIF" not in vue and "marge" not in vue and "achat" not in vue
    assert "3400" in vue
    interne = reg.dossier_complet(dossier, interne=True)
    assert interne["kits_interne"][0]["marge_eur"] == 500


def test_modification_fiche_conserve_ancienne_valeur(reg, dossier):
    reg.modifier("be_clients", "CLT-%d-0001" % dt.date.today().year, "client a changé de numéro",
                 telephone="+2690000002")
    h = reg.db.execute("SELECT ancienne_valeur, raison FROM be_historique").fetchone()
    assert "+2690000001" in h[0] and h[1] == "client a changé de numéro"
    with pytest.raises(sqlite3.DatabaseError):
        reg.db.execute("DELETE FROM be_clients")


def test_statut_inconnu_refuse_et_historique(reg, dossier):
    with pytest.raises(EnregistrementEchoue):
        reg.changer_statut(dossier, "gagne", "direction")
    reg.changer_statut(dossier, "etude_en_cours", "claude_code", "inventaire reçu")
    assert [s["nouveau"] for s in reg.dossier_complet(dossier)["statuts"]] == ["nouvelle_demande", "etude_en_cours"]


def test_documents_coffre_lecture_seule_et_integrite(reg, dossier, tmp_path):
    f = tmp_path / "etiquette1.jpg"
    f.write_bytes(b"\xff\xd8fausse-photo")
    acc = reg.ajouter_document(dossier, f, "photo_etiquette", "direction")
    assert acc.verifie
    with pytest.raises(EnregistrementEchoue):
        reg.ajouter_document(dossier, f, "photo_etiquette", "direction")  # doublon
    assert reg.verifier_integrite() == []
    stock = reg.racine / reg.db.execute("SELECT stockage FROM be_documents").fetchone()[0]
    stock.chmod(0o600); stock.write_bytes(b"altere")
    assert reg.verifier_integrite()


def test_contributions_agents_identifiables(reg, dossier):
    c1 = reg.ajouter_contribution(dossier, "claude_code", "etude", "pré-étude", "11,26 kWh/j")
    c2 = reg.ajouter_contribution(dossier, "chatgpt", "divergence", "durée clim", "6 h vs 8 h",
                                  repond_a=c1.cle, impact="+1,4 kWh/j")
    rows = reg.dossier_complet(dossier)["contributions"]
    assert {r["agent"] for r in rows} == {"claude_code", "chatgpt"} and rows[1]["repond_a"] == c1.cle
    with pytest.raises(sqlite3.DatabaseError):
        reg.db.execute("UPDATE be_contributions SET resume='x'")
    assert c2.verifie


def test_tableau_de_bord(reg, dossier):
    reg.enregistrer_etude(dossier, "claude_code", "PRÉ-ÉTUDE", "initiale", {"synthese": {"energie_jour_kwh_normal": 11}})
    et = ("ET-SS-2026-001-001", 1)
    _kit(reg, dossier, et, marge=400)
    reg.enregistrer_devis(dossier, et, ("KIT-SS-2026-001-A", 1), 3500, 491.96775, 30, "direction", "initial",
                          date_envoi="2026-12-02T09:00:00Z", statut="envoye")
    reg.statut_devis("DV-%d-001" % dt.date.today().year, 1, "accepte", "direction")
    t = pilotage.tableau_de_bord(reg.db, dt.datetime(2026, 12, 12, tzinfo=dt.timezone.utc))
    assert t["clients"] == 1 and t["devis_acceptes"] == 1 and t["taux_conversion"] == 1
    assert t["ca_confirme_eur"] == 3500 and t["marge_previsionnelle_acceptee_eur"] == 400
    assert t["taux_reponse_24h"] == 1 and t["delai_moyen_premiere_reponse_h"] == pytest.approx(7)
    assert t["kwc_proposes"] == pytest.approx(5.5)
    assert "CONFIDENTIEL" in pilotage.tableau_markdown(t)


def test_relance_reponse_24h_manquante(reg):
    cid, _ = reg.creer_client("Autre Fictif")
    reg.creer_dossier(cid, "pompage", "2026-12-01T08:00:00Z")
    t = pilotage.tableau_de_bord(reg.db, dt.datetime(2026, 12, 12, tzinfo=dt.timezone.utc))
    assert t["demandes_sans_reponse_au_dela_24h"] == ["SS-2026-001"]


def test_projets_similaires(reg, dossier):
    reg.enregistrer_etude(dossier, "claude_code", "PRÉ-ÉTUDE", "i",
                          {"synthese": {"energie_jour_kwh_normal": 11, "pointe_probable_kw": 1.6, "type_projet": "commerce"}})
    r = pilotage.projets_similaires(reg.db, 12, 1.5, "commerce")
    assert r[0]["dossier_id"] == dossier and "revalider" in r[0]["avertissement"]


class FauxD1:
    """Cible distante simulée par une VRAIE base SQLite portant les mêmes migrations que D1."""
    def __init__(self, echec_sur=None, alterer=False):
        self.sql, self.echec_sur, self.alterer = [], echec_sur, alterer
        self.db = sqlite3.connect(":memory:")
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys = ON")
        for m in migrations_a_appliquer():
            self.db.executescript(m.read_text(encoding="utf-8"))

    def requete(self, sql, params=None):
        if self.echec_sur and self.echec_sur in sql and not sql.startswith("SELECT"):
            raise RuntimeError("réseau indisponible")
        self.sql.append(sql)
        try:
            with self.db:
                lignes = [dict(r) for r in self.db.execute(sql, params or [])]
        except sqlite3.Error as e:
            raise RuntimeError(str(e)) from e
        if self.alterer and sql.startswith("SELECT * FROM be_etudes"):
            for ligne in lignes:
                ligne["donnees"] = "{}"  # simule une écriture distante tronquée
        return lignes


def test_sync_simulation_puis_echec_conserve_puis_reprise(reg, dossier):
    sim = sync.synchroniser(reg, appliquer=False)
    assert sim["simulation"] and sim["a_envoyer"] >= 3
    cible = FauxD1(echec_sur="be_statuts_historique")
    b = sync.synchroniser(reg, appliquer=True, client=cible)
    assert b["echecs"] and reg.file_attente()  # rien de perdu
    cible.echec_sur = None  # le réseau revient
    b2 = sync.synchroniser(reg, appliquer=True, client=cible)
    assert not b2["echecs"] and reg.file_attente() == []


def test_controle_confidentialite():
    assert confidentialite.analyser_texte("Marge 20 % ; prix d'achat 1 200 €")
    assert not confidentialite.analyser_texte("Kit 5,5 kWc, batterie 10,24 kWh, garantie selon fabricant.")


def test_migration_identique_a_celle_de_la_plateforme(tmp_path):
    """Le schéma s'applique deux fois sans erreur (idempotent, IF NOT EXISTS)."""
    Registre(tmp_path / "a"); Registre(tmp_path / "a")


def test_replace_ne_peut_pas_ecraser_une_version(reg, dossier):
    a = reg.enregistrer_etude(dossier, "claude_code", "PRÉ-ÉTUDE", "initiale", {"synthese": {}})
    with pytest.raises(sqlite3.IntegrityError, match="conflit refusé"):
        reg.db.execute("INSERT OR REPLACE INTO be_etudes (id, version, dossier_id, auteur, date, statut, raison_version, "
                       "donnees, empreinte) VALUES (?, 1, ?, 'x', 'x', 'x', 'x', '{\"falsifie\": 1}', 'x')",
                       (a.cle.split("/")[0], dossier))
    assert "falsifie" not in reg.db.execute("SELECT donnees FROM be_etudes").fetchone()[0]
    assert reg.verifier_integrite() == []
    with pytest.raises(sqlite3.DatabaseError):
        reg.db.execute("UPDATE be_statuts SET libelle='x' WHERE code='archive'")


def test_renvoi_synchronisation_idempotent(reg, dossier):
    sync.synchroniser(reg, appliquer=True, client=FauxD1())
    ligne = reg.db.execute("SELECT charge FROM be_file_sync WHERE table_nom='be_dossiers'").fetchone()[0]
    sql, params = sync.sql_operation("be_dossiers", "insert", json.loads(ligne))
    reg.db.execute(sql, params)  # renvoi d'un enregistrement existant : sans effet, sans erreur
    assert reg.db.execute("SELECT COUNT(*) FROM be_dossiers").fetchone()[0] == 1
