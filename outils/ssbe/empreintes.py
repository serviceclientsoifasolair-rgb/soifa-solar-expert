"""Empreintes de contenu d'une base (SQLite locale ou Cloudflare D1) : SHA-256 par table et par objet de schéma.

Remplace la simple comparaison des nombres de lignes : deux états sont identiques si et seulement si
chaque table a la même empreinte de contenu et chaque objet de schéma le même texte SQL.
Les empreintes ne contiennent aucune donnée : elles peuvent figurer dans un rapport d'audit.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from typing import Callable

Executer = Callable[[str], list[dict]]
EXCLUS = ("sqlite_%", "_cf_%", "d1_%")
PAGE = 2000


def _norm(v):
    if isinstance(v, float) and v.is_integer():
        return int(v)  # D1 (JSON) renvoie 1 pour 1.0
    if isinstance(v, (bytes, bytearray, memoryview)):
        return {"hex": bytes(v).hex()}
    if isinstance(v, list):  # D1 renvoie les BLOB sous forme de liste d'octets
        return {"hex": bytes(v).hex()}
    return v


def empreintes(executer: Executer) -> dict:
    filtre = " AND ".join(f"name NOT LIKE '{p}'" for p in EXCLUS)
    objets = executer(f"SELECT type, name, tbl_name, sql FROM sqlite_master WHERE {filtre} ORDER BY type, name")
    schema = {f"{o['type']}:{o['name']}": hashlib.sha256((o["sql"] or "").encode()).hexdigest() for o in objets}
    tables = {}
    for o in objets:
        if o["type"] != "table":
            continue
        t = o["name"].replace('"', '""')
        h, n, depuis = hashlib.sha256(), 0, None
        while True:
            cond = f"WHERE rowid > {depuis} " if depuis is not None else ""
            lignes = executer(f'SELECT rowid AS _r, * FROM "{t}" {cond}ORDER BY rowid LIMIT {PAGE}')
            for ligne in lignes:
                depuis = ligne.pop("_r")
                h.update(json.dumps({k: _norm(v) for k, v in sorted(ligne.items())}, ensure_ascii=False,
                                    sort_keys=True, separators=(",", ":")).encode())
                h.update(b"\n")
            n += len(lignes)
            if len(lignes) < PAGE:
                break
        tables[o["name"]] = {"lignes": n, "sha256": h.hexdigest()}
    return {"schema": schema, "tables": tables}


def depuis_sqlite(chemin: str) -> dict:
    db = sqlite3.connect(f"file:{chemin}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    return empreintes(lambda sql: [dict(r) for r in db.execute(sql)])


def comparer(a: dict, b: dict, ignorer_tables: set[str] = frozenset()) -> dict:
    """Différences entre deux relevés : objets de schéma et tables (hors préfixe be_ si demandé)."""
    diff = {"schema_ajoutes": sorted(set(b["schema"]) - set(a["schema"])),
            "schema_retires": sorted(set(a["schema"]) - set(b["schema"])),
            "schema_modifies": sorted(k for k in set(a["schema"]) & set(b["schema"]) if a["schema"][k] != b["schema"][k]),
            "tables_modifiees": {}}
    for t in sorted(set(a["tables"]) | set(b["tables"])):
        if t in ignorer_tables:
            continue
        x, y = a["tables"].get(t), b["tables"].get(t)
        if x != y:
            diff["tables_modifiees"][t] = {"avant": x, "apres": y}
    return diff
