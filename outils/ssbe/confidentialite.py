"""Contrôle des exports client : aucune donnée confidentielle (CLAUDE.md §2, §9, §11)."""
from __future__ import annotations

import re
from pathlib import Path

MOTIFS_INTERDITS = [
    (r"\bprix\s+(d['’]achat|fournisseur)", "prix fournisseur"),
    (r"\bco[uû]t\s+(d['’]achat|de\s+revient)", "coût d'achat / de revient"),
    (r"\bmarge\b", "marge"),
    (r"\bmajoration\b", "majoration"),
    (r"\bIBAN\b|\bBIC\b|\bSWIFT\b", "identifiant bancaire"),
    (r"\b(api[_ -]?key|token|mot\s+de\s+passe|password)\b", "secret"),
    (r"\bachat_fournisseur\b|\bcout_revient\b|\bmarge_eur\b", "champ interne"),
    (r"\bFOB\b|\bEXW\b|\bIncoterm", "conditions fournisseur"),
    (r"\b(contre-expertise|ChatGPT|Claude)\b", "échange interne entre agents"),
]


def analyser_texte(texte: str) -> list[str]:
    trouves = []
    for motif, libelle in MOTIFS_INTERDITS:
        for m in re.finditer(motif, texte, flags=re.IGNORECASE):
            debut = max(0, m.start() - 30)
            trouves.append(f"{libelle} : «…{texte[debut:m.end() + 30].strip()}…»")
    return trouves


def analyser_dossier(chemin: Path | str) -> dict[str, list[str]]:
    res = {}
    for p in Path(chemin).rglob("*"):
        if p.is_file() and p.suffix.lower() in (".md", ".txt", ".html", ".csv", ".json"):
            t = analyser_texte(p.read_text(encoding="utf-8", errors="ignore"))
            if t:
                res[str(p)] = t
    return res
