"""Registre des dossiers clients du bureau d'études (instruction permanente du 12/12/2026).

Moteur local SQLite ayant EXACTEMENT le schéma de la migration D1
(plateforme/migrations/0001_bureau_etudes.sql). Chaque écriture :
  1. est faite dans une transaction ;
  2. est relue et comparée à son empreinte SHA-256 (vérification de l'enregistrement) ;
  3. est ajoutée à la file be_file_sync pour synchronisation vers la plateforme SOIFASOLAÏR ;
  4. renvoie un Accuse (reçu) : aucun travail n'est « terminé » sans reçu vérifié.

Les fichiers originaux (photos, PDF) sont copiés dans un coffre adressé par empreinte,
en lecture seule. Le registre et le coffre ne doivent JAMAIS être versés dans un dépôt public.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import mimetypes
import os
import shutil
import sqlite3
import stat
from dataclasses import dataclass
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
MIGRATIONS = RACINE / "plateforme" / "migrations"


def migrations_a_appliquer() -> list[Path]:
    return sorted(p for p in MIGRATIONS.glob("*.sql") if not p.name.endswith(".retour.sql"))


DEFAUT_DONNEES = Path(os.environ.get("SSBE_DONNEES", RACINE / "donnees"))

STATUTS = [
    "nouvelle_demande", "etude_en_cours", "etude_terminee", "attente_validation_technique",
    "proposition_preparee", "devis_envoye", "attente_reponse", "negociation", "devis_accepte",
    "devis_refuse", "devis_expire", "commande_fournisseur", "livraison_en_cours",
    "installation_en_cours", "installation_terminee", "sav", "archive",
]


class EnregistrementEchoue(RuntimeError):
    pass


@dataclass
class Accuse:
    table: str
    cle: str
    version: int | None
    empreinte: str
    verifie: bool
    sync_id: int | None

    def __str__(self) -> str:
        v = f" v{self.version}" if self.version is not None else ""
        etat = "VÉRIFIÉ" if self.verifie else "NON VÉRIFIÉ"
        return f"ENREGISTRÉ {self.table} {self.cle}{v} — empreinte {self.empreinte[:12]} — {etat} — file sync #{self.sync_id}"


def maintenant() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def maintenant_precis() -> str:
    """Horodatage à la milliseconde : chaque modification d'une fiche doit renouveler maj_le (migration 0003)."""
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def empreinte(obj) -> str:
    txt = obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False, sort_keys=True, default=str)
    return hashlib.sha256(txt.encode("utf-8")).hexdigest()


def sha256_fichier(chemin: Path) -> str:
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


class Registre:
    def __init__(self, dossier_donnees: Path | str | None = None):
        self.racine = Path(dossier_donnees or DEFAUT_DONNEES)
        self.racine.mkdir(parents=True, exist_ok=True)
        (self.racine / "coffre").mkdir(exist_ok=True)
        self.chemin_db = self.racine / "registre.sqlite"
        self.db = sqlite3.connect(self.chemin_db)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys = ON")
        self._migrer()

    def _migrer(self) -> None:
        """Applique UNE SEULE FOIS chaque migration (jamais les scripts *.retour.sql de retour arrière)."""
        self.db.execute("CREATE TABLE IF NOT EXISTS be_migrations (nom TEXT PRIMARY KEY NOT NULL, appliquee_le "
                        "TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')))")
        faites = {r[0] for r in self.db.execute("SELECT nom FROM be_migrations")}
        for sql in migrations_a_appliquer():
            if sql.name in faites:
                continue
            self.db.executescript(sql.read_text(encoding="utf-8"))
            with self.db:
                self.db.execute("INSERT OR IGNORE INTO be_migrations(nom) VALUES (?)", (sql.name,))

    # -- outils internes --------------------------------------------------------------------
    def _prochain(self, prefixe: str, table: str, colonne: str) -> str:
        n = self.db.execute(
            f"SELECT COUNT(DISTINCT {colonne}) FROM {table} WHERE {colonne} LIKE ?", (prefixe + "%",)
        ).fetchone()[0]
        return f"{prefixe}{n + 1:03d}"

    def _inserer(self, table: str, valeurs: dict, cle_cols: tuple[str, ...], champ_empreinte: str | None,
                 contenu_empreinte) -> Accuse:
        if champ_empreinte:
            # empreinte figée AVANT d'ajouter le champ empreinte (le contenu peut être le dict lui-même)
            emp = empreinte(contenu_empreinte)
            valeurs[champ_empreinte] = emp
        cols = ", ".join(valeurs)
        marques = ", ".join("?" for _ in valeurs)
        cle = "/".join(str(valeurs[c]) for c in cle_cols)
        try:
            with self.db:
                self.db.execute(f"INSERT INTO {table} ({cols}) VALUES ({marques})", list(valeurs.values()))
                cur = self.db.execute(
                    "INSERT INTO be_file_sync (table_nom, cle, operation, charge) VALUES (?,?,?,?)",
                    (table, cle, "insert", json.dumps(valeurs, ensure_ascii=False, default=str)))
                sync_id = cur.lastrowid
        except sqlite3.Error as e:
            raise EnregistrementEchoue(f"{table} {cle} : {e}") from e
        # relecture et contrôle
        where = " AND ".join(f"{c} = ?" for c in cle_cols)
        ligne = self.db.execute(f"SELECT * FROM {table} WHERE {where}", [valeurs[c] for c in cle_cols]).fetchone()
        verifie = ligne is not None and all(
            ligne[k] == v for k, v in valeurs.items() if not isinstance(v, float)
        )
        if champ_empreinte and verifie:
            verifie = ligne[champ_empreinte] == emp
        if not verifie:
            raise EnregistrementEchoue(f"{table} {cle} : relecture non conforme")
        version = valeurs.get("version")
        return Accuse(table, cle, version, valeurs.get(champ_empreinte or "", "") or empreinte(valeurs),
                      True, sync_id)

    def _file(self, table: str, cle: str, operation: str, charge: dict) -> None:
        """À appeler DANS une transaction : ajoute l'opération à la file de synchronisation."""
        self.db.execute("INSERT INTO be_file_sync (table_nom, cle, operation, charge) VALUES (?,?,?,?)",
                        (table, cle, operation, json.dumps(charge, ensure_ascii=False, default=str)))

    def _version_suivante(self, table: str, col_id: str, ident: str) -> int:
        v = self.db.execute(f"SELECT MAX(version) FROM {table} WHERE {col_id} = ?", (ident,)).fetchone()[0]
        return (v or 0) + 1

    # -- clients et dossiers ----------------------------------------------------------------
    def creer_client(self, nom: str, **champs) -> tuple[str, Accuse]:
        annee = dt.date.today().year
        if champs.get("telephone"):
            exist = self.db.execute("SELECT id FROM be_clients WHERE telephone = ?", (champs["telephone"],)).fetchone()
            if exist:
                raise EnregistrementEchoue(f"Doublon : téléphone déjà enregistré pour {exist['id']}")
        n = self.db.execute("SELECT COUNT(*) FROM be_clients WHERE id LIKE ?", (f"CLT-{annee}-%",)).fetchone()[0]
        ident = f"CLT-{annee}-{n + 1:04d}"
        valeurs = {"id": ident, "nom": nom, **champs}
        return ident, self._inserer("be_clients", valeurs, ("id",), None, None)

    def creer_dossier(self, client_id: str, type_projet: str, date_premiere_demande: str,
                      dossier_id: str | None = None, **champs) -> tuple[str, Accuse]:
        annee = date_premiere_demande[:4]
        ident = dossier_id or self._prochain(f"SS-{annee}-", "be_dossiers", "id")
        valeurs = {"id": ident, "client_id": client_id, "type_projet": type_projet,
                   "date_premiere_demande": date_premiere_demande, **champs}
        acc = self._inserer("be_dossiers", valeurs, ("id",), None, None)
        with self.db:
            h = {"dossier_id": ident, "ancien": None, "nouveau": valeurs.get("statut", "nouvelle_demande"),
                 "raison": "création du dossier", "auteur": champs.get("responsable") or "systeme",
                 "date": maintenant()}
            self.db.execute("INSERT INTO be_statuts_historique (dossier_id, ancien, nouveau, raison, auteur, date) "
                            "VALUES (:dossier_id,:ancien,:nouveau,:raison,:auteur,:date)", h)
            self._file("be_statuts_historique", ident, "insert", h)
        return ident, acc

    MODIFIABLES = {
        "be_clients": None, "be_dossiers": None,
        "be_documents": {"categorie", "type_mime", "taille", "media_id", "confidentiel", "visible_client"},
    }

    def modifier(self, table: str, ident: str, raison: str, **champs) -> None:
        """Modifie une fiche modifiable ; l'ancienne valeur ET la raison sont historisées par trigger."""
        if table not in self.MODIFIABLES:
            raise EnregistrementEchoue("Seules les fiches client/dossier/document sont modifiables ; versionner le reste")
        if not raison or not raison.strip():
            raise EnregistrementEchoue("Raison de la modification obligatoire")
        permis = self.MODIFIABLES[table]
        if permis is not None and set(champs) - permis:
            raise EnregistrementEchoue(f"Champs non modifiables pour {table} : {sorted(set(champs) - permis)}")
        sets = ", ".join(f"{k} = ?" for k in champs) + ", maj_le = ?, raison_modif = ?"
        maj = maintenant_precis()
        try:
            with self.db:
                cur = self.db.execute(f"UPDATE {table} SET {sets} WHERE id = ?",
                                      [*champs.values(), maj, raison, ident])
                if cur.rowcount != 1:
                    raise EnregistrementEchoue(f"{table} {ident} : fiche introuvable")
                self._file(table, ident, "update", {"id": ident, "set": champs, "raison": raison, "maj_le": maj})
        except sqlite3.Error as e:
            raise EnregistrementEchoue(f"{table} {ident} : {e}") from e

    def changer_statut(self, dossier_id: str, nouveau: str, auteur: str, raison: str = "") -> None:
        if nouveau not in STATUTS:
            raise EnregistrementEchoue(f"Statut inconnu : {nouveau}")
        ancien = self.db.execute("SELECT statut FROM be_dossiers WHERE id = ?", (dossier_id,)).fetchone()
        if ancien is None:
            raise EnregistrementEchoue(f"Dossier inconnu : {dossier_id}")
        with self.db:
            h = {"dossier_id": dossier_id, "ancien": ancien["statut"], "nouveau": nouveau,
                 "raison": raison, "auteur": auteur, "date": maintenant()}
            self.db.execute("INSERT INTO be_statuts_historique (dossier_id, ancien, nouveau, raison, auteur, date) "
                            "VALUES (:dossier_id,:ancien,:nouveau,:raison,:auteur,:date)", h)
            self._file("be_statuts_historique", dossier_id, "insert", h)
        self.modifier("be_dossiers", dossier_id, raison or f"statut {nouveau}", statut=nouveau)

    # -- échanges et documents --------------------------------------------------------------
    def ajouter_echange(self, dossier_id: str, sens: str, auteur: str, resume: str, contenu: str = "",
                        canal: str = "whatsapp", date: str | None = None, confidentiel: bool = False) -> Accuse:
        date = date or maintenant()
        ident = "ECH-" + empreinte([dossier_id, date, resume, contenu])[:10].upper()
        v = {"id": ident, "dossier_id": dossier_id, "date": date, "sens": sens, "canal": canal,
             "auteur": auteur, "resume": resume, "contenu": contenu, "confidentiel": int(confidentiel)}
        return self._inserer("be_echanges", v, ("id",), "empreinte", [resume, contenu])

    def ajouter_document(self, dossier_id: str, fichier: Path | str, categorie: str, ajoute_par: str,
                         confidentiel: bool = False, visible_client: bool = False) -> Accuse:
        fichier = Path(fichier)
        sha = sha256_fichier(fichier)
        dest = self.racine / "coffre" / sha[:2] / (sha + fichier.suffix.lower())
        if not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(fichier, dest)
            dest.chmod(stat.S_IRUSR | stat.S_IRGRP)  # original en lecture seule
        if sha256_fichier(dest) != sha:
            raise EnregistrementEchoue(f"Copie corrompue de {fichier.name}")
        exist = self.db.execute("SELECT id FROM be_documents WHERE dossier_id=? AND sha256=?",
                                (dossier_id, sha)).fetchone()
        if exist:
            raise EnregistrementEchoue(f"Doublon : {fichier.name} déjà enregistré ({exist['id']})")
        v = {"id": "DOC-" + sha[:10].upper(), "dossier_id": dossier_id, "categorie": categorie,
             "nom_original": fichier.name, "type_mime": mimetypes.guess_type(fichier.name)[0],
             "taille": fichier.stat().st_size, "sha256": sha,
             "stockage": str(dest.relative_to(self.racine)), "confidentiel": int(confidentiel),
             "visible_client": int(visible_client), "ajoute_par": ajoute_par}
        return self._inserer("be_documents", v, ("id",), None, None)

    # -- études, kits, devis, contributions -------------------------------------------------
    def enregistrer_etude(self, dossier_id: str, auteur: str, statut: str, raison_version: str,
                          donnees: dict, etude_id: str | None = None) -> Accuse:
        etude_id = etude_id or self._prochain(f"ET-{dossier_id}-", "be_etudes", "id")
        version = self._version_suivante("be_etudes", "id", etude_id)
        synth = donnees.get("synthese", {})
        v = {"id": etude_id, "version": version, "dossier_id": dossier_id, "auteur": auteur,
             "date": maintenant(), "statut": statut, "raison_version": raison_version,
             "energie_jour_kwh_normal": synth.get("energie_jour_kwh_normal"),
             "pointe_kw": synth.get("pointe_probable_kw"), "pointe_kva": synth.get("pointe_probable_kva"),
             "demarrage_kva": synth.get("demarrage_kva"), "type_projet": synth.get("type_projet"),
             "donnees": json.dumps(donnees, ensure_ascii=False, sort_keys=True, default=str)}
        return self._inserer("be_etudes", v, ("id", "version"), "empreinte", v["donnees"])

    def enregistrer_kit(self, dossier_id: str, etude_id: str, etude_version: int, libelle: str,
                        technique: dict, interne: dict | None, auteur: str, raison_version: str,
                        kit_id: str | None = None) -> tuple[Accuse, Accuse | None]:
        if kit_id is None:
            n = self.db.execute("SELECT COUNT(DISTINCT id) FROM be_kits WHERE dossier_id=?", (dossier_id,)).fetchone()[0]
            kit_id = f"KIT-{dossier_id}-{chr(ord('A') + n)}"
        version = self._version_suivante("be_kits", "id", kit_id)
        t = dict(technique)
        for k in ("nomenclature", "performances"):
            if k in t and not isinstance(t[k], str):
                t[k] = json.dumps(t[k], ensure_ascii=False, sort_keys=True)
        interdits = {"prix", "achat", "marge", "cout", "fournisseur"} & {k.split("_")[0] for k in t}
        if interdits:
            raise EnregistrementEchoue(f"Données confidentielles dans la partie technique : {interdits}")
        v = {"id": kit_id, "version": version, "dossier_id": dossier_id, "etude_id": etude_id,
             "etude_version": etude_version, "libelle": libelle, "auteur": auteur,
             "raison_version": raison_version, **t}
        acc = self._inserer("be_kits", v, ("id", "version"), "empreinte", v)
        acc_int = None
        if interne:
            i = {"kit_id": kit_id, "version": version, **interne}
            if "detail" in i and not isinstance(i["detail"], str):
                i["detail"] = json.dumps(i["detail"], ensure_ascii=False, sort_keys=True)
            acc_int = self._inserer("be_kits_interne", i, ("kit_id", "version"), "empreinte", i)
        return acc, acc_int

    def enregistrer_devis(self, dossier_id: str, etude: tuple[str, int], kit: tuple[str, int],
                          montant_eur: float, taux_eur_kmf: float, validite_jours: int, auteur: str,
                          raison_version: str, numero: str | None = None, **champs) -> Accuse:
        if numero is None:
            numero = self._prochain(f"DV-{dt.date.today().year}-", "be_devis", "numero")
        version = self._version_suivante("be_devis", "numero", numero)
        v = {"numero": numero, "version": version, "dossier_id": dossier_id,
             "etude_id": etude[0], "etude_version": etude[1], "kit_id": kit[0], "kit_version": kit[1],
             "date_creation": champs.pop("date_creation", maintenant()), "validite_jours": validite_jours,
             "montant_eur": montant_eur, "montant_kmf": montant_eur * taux_eur_kmf, "taux_eur_kmf": taux_eur_kmf,
             "statut": champs.pop("statut", "brouillon"), "auteur": auteur, "raison_version": raison_version,
             **champs}
        acc = self._inserer("be_devis", v, ("numero", "version"), "empreinte", v)
        if version > 1:
            self.statut_devis(numero, version - 1, "remplace", auteur, raison_version)
        return acc

    def statut_devis(self, numero: str, version: int, statut: str, auteur: str, raison: str = "") -> None:
        h = {"numero": numero, "version": version, "statut": statut, "auteur": auteur, "raison": raison,
             "date": maintenant()}
        with self.db:
            self.db.execute("INSERT INTO be_devis_statuts (numero, version, statut, auteur, raison, date) "
                            "VALUES (:numero,:version,:statut,:auteur,:raison,:date)", h)
            self._file("be_devis_statuts", f"{numero}/{version}", "insert", h)

    def ajouter_contribution(self, dossier_id: str, agent: str, type_: str, resume: str, contenu: str,
                             **champs) -> Accuse:
        date = maintenant()
        ident = "CTR-" + empreinte([dossier_id, agent, date, resume, contenu])[:10].upper()
        v = {"id": ident, "dossier_id": dossier_id, "agent": agent, "type": type_, "resume": resume,
             "contenu": contenu, "date": date, **champs}
        return self._inserer("be_contributions", v, ("id",), "empreinte", [resume, contenu])

    # -- lecture ----------------------------------------------------------------------------
    def dossier_complet(self, dossier_id: str, interne: bool = False) -> dict:
        q = lambda sql, *a: [dict(r) for r in self.db.execute(sql, a).fetchall()]  # noqa: E731
        d = q("SELECT * FROM be_dossiers WHERE id=?", dossier_id)
        if not d:
            raise KeyError(dossier_id)
        res = {
            "dossier": d[0],
            "client": q("SELECT * FROM be_clients WHERE id=?", d[0]["client_id"])[0],
            "statuts": q("SELECT * FROM be_statuts_historique WHERE dossier_id=? ORDER BY id", dossier_id),
            "echanges": q("SELECT * FROM be_echanges WHERE dossier_id=? ORDER BY date", dossier_id),
            "documents": q("SELECT * FROM be_documents WHERE dossier_id=? ORDER BY ajoute_le", dossier_id),
            "etudes": q("SELECT id, version, auteur, date, statut, raison_version, energie_jour_kwh_normal, "
                        "pointe_kw, empreinte FROM be_etudes WHERE dossier_id=? ORDER BY id, version", dossier_id),
            "kits": q("SELECT * FROM be_kits WHERE dossier_id=? ORDER BY id, version", dossier_id),
            "devis": q("SELECT * FROM be_devis WHERE dossier_id=? ORDER BY numero, version", dossier_id),
            "contributions": q("SELECT * FROM be_contributions WHERE dossier_id=? ORDER BY date", dossier_id),
        }
        if interne:
            res["kits_interne"] = q("SELECT i.* FROM be_kits_interne i JOIN be_kits k ON k.id=i.kit_id "
                                    "AND k.version=i.version WHERE k.dossier_id=?", dossier_id)
            res["historique"] = q("SELECT * FROM be_historique WHERE element_id IN (?,?) ORDER BY id",
                                  dossier_id, d[0]["client_id"])
        return res

    def vue_client(self, dossier_id: str) -> dict:
        """Ce que l'espace personnel du client peut afficher : ni coûts, ni marges, ni notes internes."""
        q = lambda sql, *a: [dict(r) for r in self.db.execute(sql, a).fetchall()]  # noqa: E731
        d = q("SELECT id, type_projet, lieu_projet, statut, date_premiere_demande FROM be_dossiers WHERE id=?",
              dossier_id)[0]
        return {
            "dossier": d,
            "kits": q("SELECT * FROM be_vue_client_kits WHERE dossier_id=?", dossier_id),
            "devis": q("SELECT * FROM be_vue_client_devis WHERE dossier_id=?", dossier_id),
            "documents": q("SELECT id, categorie, nom_original FROM be_vue_client_documents WHERE dossier_id=?",
                           dossier_id),
            "echanges": q("SELECT date, sens, resume FROM be_echanges WHERE dossier_id=? AND confidentiel=0",
                          dossier_id),
        }

    def verifier_integrite(self) -> list[str]:
        """Recalcule les empreintes et contrôle le coffre. Liste vide = intègre."""
        anomalies = []
        for r in self.db.execute("SELECT id, version, donnees, empreinte FROM be_etudes"):
            if empreinte(r["donnees"]) != r["empreinte"]:
                anomalies.append(f"étude {r['id']} v{r['version']} : empreinte différente")
        for r in self.db.execute("SELECT id, sha256, stockage FROM be_documents"):
            p = self.racine / r["stockage"]
            if not p.exists():
                anomalies.append(f"document {r['id']} absent du coffre")
            elif sha256_fichier(p) != r["sha256"]:
                anomalies.append(f"document {r['id']} modifié")
        for r in self.db.execute("SELECT id, resume, contenu, empreinte FROM be_echanges"):
            if empreinte([r["resume"], r["contenu"]]) != r["empreinte"]:
                anomalies.append(f"échange {r['id']} : empreinte différente")
        return anomalies

    def file_attente(self) -> list[dict]:
        return [dict(r) for r in self.db.execute(
            "SELECT id, table_nom, cle, operation, etat, tentatives, derniere_erreur FROM be_file_sync "
            "WHERE etat != 'synchronise' ORDER BY id")]
