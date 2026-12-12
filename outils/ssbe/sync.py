"""Synchronisation du registre local vers la plateforme SOIFASOLAÏR (Cloudflare D1).

Par défaut : SIMULATION (aucune écriture distante). L'envoi réel exige --appliquer ET une cible
autorisée par la direction. En cas d'échec, l'opération reste dans la file (état « echec »,
erreur consignée) et sera retentée : aucun travail n'est perdu.

Configuration (variables d'environnement, jamais de secret dans le dépôt) :
  SSBE_CF_COMPTE         identifiant du compte Cloudflare
  SSBE_D1_ESSAI          identifiant de la base soifasolair-plateforme-essai
  SSBE_D1_PRODUCTION     identifiant de la base soifasolair-plateforme-production
  CLOUDFLARE_API_TOKEN   jeton (facultatif si un proxy authentifiant est en place)
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

from .registre import Registre, maintenant, maintenant_precis

API = "https://api.cloudflare.com/client/v4/accounts/{compte}/d1/database/{db}/query"
TABLES_AUTORISEES = {
    "be_clients", "be_dossiers", "be_statuts_historique", "be_echanges", "be_documents", "be_etudes",
    "be_kits", "be_kits_interne", "be_devis", "be_devis_statuts", "be_contributions",
}


class D1:
    def __init__(self, cible: str):
        self.compte = os.environ.get("SSBE_CF_COMPTE")
        self.db = os.environ.get(f"SSBE_D1_{cible.upper()}")
        if not (self.compte and self.db):
            raise RuntimeError(f"Configuration manquante : SSBE_CF_COMPTE et SSBE_D1_{cible.upper()}")
        self.jeton = os.environ.get("CLOUDFLARE_API_TOKEN")

    def requete(self, sql: str, params: list | None = None) -> list[dict]:
        corps = json.dumps({"sql": sql, "params": params or []}).encode()
        req = urllib.request.Request(API.format(compte=self.compte, db=self.db), data=corps, method="POST",
                                     headers={"Content-Type": "application/json"})
        if self.jeton:
            req.add_header("Authorization", f"Bearer {self.jeton}")
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.load(r)
        except urllib.error.HTTPError as e:
            brut = e.read().decode("utf-8", "replace")
            try:
                messages = "; ".join(x.get("message", "") for x in json.loads(brut).get("errors", []))
            except ValueError:
                messages = brut[:300]
            raise RuntimeError(f"HTTP {e.code} : {messages}") from e
        if not d.get("success"):
            raise RuntimeError(str(d.get("errors")))
        return d["result"][0]["results"]


def sql_operation(table: str, operation: str, charge: dict) -> tuple[str, list]:
    if table not in TABLES_AUTORISEES:
        raise ValueError(f"Table non autorisée : {table}")
    if operation == "insert":
        cols = list(charge)
        # INSERT OR IGNORE : rejouer une opération déjà synchronisée est sans effet (idempotence)
        return (f"INSERT OR IGNORE INTO {table} ({', '.join(cols)}) VALUES ({', '.join('?' for _ in cols)})",
                [charge[c] for c in cols])
    if operation == "update":
        champs = charge["set"]
        sets = ", ".join(f"{k} = ?" for k in champs)
        return (f"UPDATE {table} SET {sets}, maj_le = ?, raison_modif = ? WHERE id = ?",
                [*champs.values(), charge.get("maj_le") or maintenant_precis(), charge["raison"], charge["id"]])
    raise ValueError(f"Opération inconnue : {operation}")


CLES = {"be_etudes": ("id", "version"), "be_kits": ("id", "version"), "be_kits_interne": ("kit_id", "version"),
        "be_devis": ("numero", "version")}
AUTO = {"be_statuts_historique", "be_devis_statuts"}  # identifiant auto : relecture par contenu complet


def relecture_distante(client: "D1", table: str, operation: str, charge: dict) -> None:
    """Relit la ligne sur la cible et la compare à ce qui a été envoyé. Lève une erreur si non conforme :
    aucune opération n'est marquée « synchronisée » sans cette confirmation."""
    if operation == "update":
        cles, attendu = ("id",), {"id": charge["id"], **charge["set"], "raison_modif": charge["raison"]}
        if charge.get("maj_le"):
            attendu["maj_le"] = charge["maj_le"]
    elif table in AUTO:
        cles, attendu = tuple(charge), charge
    else:
        cles, attendu = CLES.get(table, ("id",)), charge
    where = " AND ".join(f"{c} IS ?" for c in cles)
    lignes = client.requete(f"SELECT * FROM {table} WHERE {where}", [attendu[c] for c in cles])
    if len(lignes) != 1:
        raise RuntimeError(f"relecture distante : {len(lignes)} ligne(s) trouvée(s) au lieu de 1")
    ligne = lignes[0]
    for k, v in attendu.items():
        r = ligne.get(k)
        if isinstance(v, float) or isinstance(r, float):
            ok = v is not None and r is not None and abs(float(v) - float(r)) <= 1e-9 * max(1.0, abs(float(v)))
        else:
            ok = r == v
        if not ok:
            raise RuntimeError(f"relecture distante : {k} diffère")


def synchroniser(reg: Registre, cible: str = "essai", appliquer: bool = False, client: D1 | None = None) -> dict:
    file = [dict(r) for r in reg.db.execute(
        "SELECT * FROM be_file_sync WHERE etat != 'synchronise' ORDER BY id")]
    bilan = {"cible": cible, "simulation": not appliquer, "a_envoyer": len(file), "ok": 0, "echecs": []}
    if not appliquer:
        bilan["apercu"] = [sql_operation(o["table_nom"], o["operation"], json.loads(o["charge"]))[0][:120]
                           for o in file[:20]]
        return bilan
    client = client or D1(cible)
    presentes = {r["name"] for r in client.requete("SELECT name FROM sqlite_master WHERE name LIKE 'be_%'")}
    if "be_dossiers" not in presentes:
        raise RuntimeError("Migration 0001_bureau_etudes.sql non appliquée sur la cible : rien n'a été envoyé")
    for o in file:
        try:
            sql, params = sql_operation(o["table_nom"], o["operation"], json.loads(o["charge"]))
            charge = json.loads(o["charge"])
            try:
                client.requete(sql, params)
            except Exception as erreur_ecriture:
                # rejeu d'une opération déjà appliquée mais non confirmée : acceptée SEULEMENT si la relecture
                # distante montre exactement le contenu envoyé ; sinon l'erreur d'origine est consignée
                try:
                    relecture_distante(client, o["table_nom"], o["operation"], charge)
                except Exception:
                    raise erreur_ecriture from None
                bilan.setdefault("deja_presents", []).append(o["id"])
            else:
                relecture_distante(client, o["table_nom"], o["operation"], charge)
            with reg.db:
                reg.db.execute("UPDATE be_file_sync SET etat='synchronise', synchronise_le=?, tentatives=tentatives+1 "
                               "WHERE id=?", (maintenant(), o["id"]))
            bilan["ok"] += 1
        except Exception as e:  # noqa: BLE001 — toute erreur est consignée, l'opération reste en file
            with reg.db:
                reg.db.execute("UPDATE be_file_sync SET etat='echec', tentatives=tentatives+1, derniere_erreur=? "
                               "WHERE id=?", (str(e)[:500], o["id"]))
            bilan["echecs"].append({"id": o["id"], "table": o["table_nom"], "cle": o["cle"], "erreur": str(e)[:200]})
            if o["operation"] == "insert" and o["table_nom"] in ("be_clients", "be_dossiers"):
                break  # les enregistrements dépendants échoueraient aussi : on s'arrête proprement
    return bilan
