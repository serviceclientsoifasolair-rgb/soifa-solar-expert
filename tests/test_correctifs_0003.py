"""Correctifs de la contre-expertise M-2026-003 (migration 0003) — données FICTIVES uniquement."""
import sqlite3

import pytest

from outils.ssbe import sync
from outils.ssbe.registre import EnregistrementEchoue, Registre
from tests.test_registre import FauxD1, _kit

ET = ("ET-SS-2026-001-001", 1)
KIT = ("KIT-SS-2026-001-A", 1)


@pytest.fixture
def reg(tmp_path):
    return Registre(tmp_path / "donnees")


@pytest.fixture
def dossier(reg):
    cid, _ = reg.creer_client("Client Fictif Test", telephone="+2690000001")
    did, _ = reg.creer_dossier(cid, "commerce", "2026-12-01T08:00:00Z")
    reg.enregistrer_etude(did, "claude_code", "PRÉ-ÉTUDE", "initiale", {"synthese": {}})
    _kit(reg, did, ET)
    return did


@pytest.fixture
def autre(reg, dossier):
    cid, _ = reg.creer_client("Autre Client Fictif", telephone="+2690000002")
    did, _ = reg.creer_dossier(cid, "residentiel", "2026-12-02T08:00:00Z")
    reg.enregistrer_etude(did, "claude_code", "PRÉ-ÉTUDE", "initiale", {"synthese": {}})
    return did


def test_reouverture_conserve_les_donnees_et_ignore_les_scripts_de_retour(tmp_path):
    r = Registre(tmp_path / "d"); r.creer_client("Fictif", telephone="+2690000009"); r.db.close()
    r2 = Registre(tmp_path / "d")
    assert r2.db.execute("SELECT COUNT(*) FROM be_clients").fetchone()[0] == 1
    noms = [x[0] for x in r2.db.execute("SELECT nom FROM be_migrations ORDER BY nom")]
    assert noms[:3] == ["0001_bureau_etudes.sql", "0002_renfort_immutabilite.sql",
                        "0003_correctifs_contre_expertise.sql"]
    assert not any(n.endswith(".retour.sql") for n in noms)


def test_kit_et_devis_d_un_autre_dossier_refuses(reg, dossier, autre):
    with pytest.raises(EnregistrementEchoue, match="autre dossier"):
        _kit(reg, autre, ET)  # étude du premier dossier
    with pytest.raises(EnregistrementEchoue, match="autre dossier"):
        reg.enregistrer_devis(autre, ("ET-SS-2026-002-001", 1), KIT, 3500, 491.96775, 30, "direction", "x")


def test_pdf_du_devis_doit_appartenir_au_dossier(reg, dossier, autre, tmp_path):
    f = tmp_path / "devis.pdf"; f.write_bytes(b"%PDF fictif")
    doc = reg.ajouter_document(autre, f, "devis_pdf", "direction")
    with pytest.raises(EnregistrementEchoue, match="autre dossier"):
        reg.enregistrer_devis(dossier, ET, KIT, 3500, 491.96775, 30, "direction", "x", pdf_document_id=doc.cle)


def test_renvoi_identique_ignore_renvoi_divergent_refuse(reg, dossier):
    ligne = dict(reg.db.execute("SELECT * FROM be_etudes").fetchone())
    del ligne["enregistre_le"]
    cols = ", ".join(ligne); marques = ", ".join("?" for _ in ligne)
    reg.db.execute(f"INSERT OR IGNORE INTO be_etudes ({cols}) VALUES ({marques})", list(ligne.values()))
    assert reg.db.execute("SELECT COUNT(*) FROM be_etudes").fetchone()[0] == 1
    ligne["statut"] = "VALIDÉE"
    with pytest.raises(sqlite3.IntegrityError, match="conflit refusé"):
        reg.db.execute(f"INSERT OR IGNORE INTO be_etudes ({cols}) VALUES ({marques})", list(ligne.values()))


def test_cles_nulles_versions_et_indicateurs(reg, dossier):
    with pytest.raises(sqlite3.IntegrityError):
        reg.db.execute("INSERT INTO be_clients (id, nom) VALUES (NULL, 'x')")
    with pytest.raises(sqlite3.IntegrityError):
        reg.db.execute("INSERT INTO be_etudes (id, version, dossier_id, auteur, date, statut, raison_version, donnees, "
                       "empreinte) VALUES ('ET-X', 0, ?, 'a', 'd', 's', 'r', '{}', 'e')", (dossier,))
    with pytest.raises(sqlite3.IntegrityError):
        reg.db.execute("INSERT INTO be_documents (id, dossier_id, categorie, nom_original, sha256, stockage, "
                       "ajoute_par, confidentiel, visible_client) VALUES ('DOC-X', ?, 'c', 'n', 's', 'k', 'a', 1, 1)",
                       (dossier,))


def test_historique_strictement_en_ajout(reg, dossier):
    reg.modifier("be_dossiers", dossier, "relance planifiée", date_relance="2026-12-20")
    h = reg.db.execute("SELECT raison FROM be_historique WHERE element_id=?", (dossier,)).fetchone()
    assert h[0] == "relance planifiée"
    with pytest.raises(sqlite3.IntegrityError):
        reg.db.execute("UPDATE be_historique SET raison='autre'")
    with pytest.raises(sqlite3.IntegrityError):
        reg.db.execute("UPDATE be_dossiers SET lieu_projet='x' WHERE id=?", (dossier,))  # sans raison


def test_document_metadonnees_historisees_identite_figee(reg, dossier, tmp_path):
    f = tmp_path / "photo.jpg"; f.write_bytes(b"\xff\xd8 fictif")
    doc = reg.ajouter_document(dossier, f, "photo_etiquette", "direction")
    reg.modifier("be_documents", doc.cle, "photo autorisée par le client", visible_client=1)
    h = reg.db.execute("SELECT ancienne_valeur, raison FROM be_historique WHERE table_nom='be_documents'").fetchone()
    assert '"visible_client":0' in h[0] and h[1] == "photo autorisée par le client"
    with pytest.raises(EnregistrementEchoue):
        reg.modifier("be_documents", doc.cle, "x", sha256="0" * 64)
    with pytest.raises(sqlite3.IntegrityError):
        reg.db.execute("UPDATE be_documents SET dossier_id='SS-2026-999', raison_modif='x' WHERE id=?", (doc.cle,))
    with pytest.raises(EnregistrementEchoue):
        reg.modifier("be_documents", doc.cle, "erreur", confidentiel=1)  # confidentiel ET visible client


def test_nouveau_statut_refuse(reg):
    with pytest.raises(sqlite3.IntegrityError):
        reg.db.execute("INSERT INTO be_statuts (code, libelle, ordre) VALUES ('nouveau', 'x', 99)")


def test_vues_client_limitees_aux_versions_proposees(reg, dossier):
    _kit(reg, dossier, ET, lib="B")  # kit B jamais proposé
    reg.enregistrer_devis(dossier, ET, KIT, 3500, 491.96775, 30, "direction", "brouillon", statut="brouillon",
                          date_envoi="2026-12-03T09:00:00Z")
    assert reg.vue_client(dossier)["devis"] == [] and reg.vue_client(dossier)["kits"] == []
    num = reg.db.execute("SELECT numero FROM be_devis").fetchone()[0]
    reg.statut_devis(num, 1, "envoye", "direction")
    v = reg.vue_client(dossier)
    assert [(k["id"], k["version"]) for k in v["kits"]] == [KIT]
    assert len(v["devis"]) == 1


def test_synchronisation_confirmee_par_relecture_distante(reg, dossier):
    cible = FauxD1()
    b = sync.synchroniser(reg, appliquer=True, client=cible)
    assert not b["echecs"] and reg.file_attente() == []
    assert cible.db.execute("SELECT COUNT(*) FROM be_kits_interne").fetchone()[0] == 1
    # rejeu complet : idempotent, aucun doublon (y compris historiques à identifiant auto)
    reg.db.execute("UPDATE be_file_sync SET etat='echec'"); reg.db.commit()
    b2 = sync.synchroniser(reg, appliquer=True, client=cible)
    assert not b2["echecs"]
    assert cible.db.execute("SELECT COUNT(*) FROM be_statuts_historique").fetchone()[0] == \
        reg.db.execute("SELECT COUNT(*) FROM be_statuts_historique").fetchone()[0]


def test_relecture_distante_non_conforme_reste_en_file(reg, dossier):
    b = sync.synchroniser(reg, appliquer=True, client=FauxD1(alterer=True))
    assert any(e["table"] == "be_etudes" for e in b["echecs"])
    assert any(o["table_nom"] == "be_etudes" for o in reg.file_attente())


def test_modification_synchronisee_avec_raison(reg, dossier):
    cible = FauxD1()
    sync.synchroniser(reg, appliquer=True, client=cible)
    reg.modifier("be_dossiers", dossier, "relance", date_relance="2026-12-20")
    assert not sync.synchroniser(reg, appliquer=True, client=cible)["echecs"]
    assert cible.db.execute("SELECT raison FROM be_historique").fetchone()[0] == "relance"


def test_rejeu_d_une_modification_deja_appliquee(reg, dossier):
    cible = FauxD1()
    sync.synchroniser(reg, appliquer=True, client=cible)
    reg.modifier("be_dossiers", dossier, "relance", date_relance="2026-12-20")
    sync.synchroniser(reg, appliquer=True, client=cible)
    reg.db.execute("UPDATE be_file_sync SET etat='echec' WHERE operation='update'"); reg.db.commit()
    b = sync.synchroniser(reg, appliquer=True, client=cible)  # le trigger refuse, la relecture confirme
    assert not b["echecs"] and b.get("deja_presents")
    assert cible.db.execute("SELECT COUNT(*) FROM be_historique").fetchone()[0] == 1


def test_empreintes_detectent_une_seule_cellule_modifiee(tmp_path):
    from outils.ssbe import empreintes as E
    db = sqlite3.connect(tmp_path / "b.sqlite")
    db.executescript("CREATE TABLE t (a INTEGER, b TEXT); INSERT INTO t VALUES (1,'x'),(2,'y');"); db.commit()
    avant = E.depuis_sqlite(str(tmp_path / "b.sqlite"))
    assert E.comparer(avant, E.depuis_sqlite(str(tmp_path / "b.sqlite")))["tables_modifiees"] == {}
    db.execute("UPDATE t SET b='z' WHERE a=2"); db.commit()  # même nombre de lignes
    d = E.comparer(avant, E.depuis_sqlite(str(tmp_path / "b.sqlite")))
    assert list(d["tables_modifiees"]) == ["t"]
