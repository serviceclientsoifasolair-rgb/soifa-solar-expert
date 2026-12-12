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

from .registre import Registre, maintenant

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
            raise RuntimeError(f"HTTP {e.code} : {e.read()[:300]!r}") from e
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
        return f"UPDATE {table} SET {sets}, maj_le = ? WHERE id = ?", [*champs.values(), maintenant(), charge["id"]]
    raise ValueError(f"Opération inconnue : {operation}")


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
            client.requete(sql, params)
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
