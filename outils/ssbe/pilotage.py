"""Tableau de bord de la direction et bibliothèque d'expérience (projets similaires).

CONFIDENTIEL — Direction : contient chiffre d'affaires et marges.
"""
from __future__ import annotations

import datetime as dt
import json
import sqlite3

STATUTS_INSTALLES = ("installation_terminee", "sav")
DELAI_RELANCE_JOURS = 7


def _d(txt: str | None) -> dt.datetime | None:
    if not txt:
        return None
    txt = txt.replace("Z", "+00:00")
    d = dt.datetime.fromisoformat(txt if "T" in txt or " " in txt else txt + "T00:00:00+00:00")
    return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)


def tableau_de_bord(db: sqlite3.Connection, aujourd_hui: dt.datetime | None = None) -> dict:
    now = aujourd_hui or dt.datetime.now(dt.timezone.utc)
    one = lambda sql, *a: db.execute(sql, a).fetchone()[0]  # noqa: E731
    rows = lambda sql, *a: [dict(r) for r in db.execute(sql, a).fetchall()]  # noqa: E731

    devis = rows("SELECT * FROM be_devis_courants")
    par_statut = {}
    for d in devis:
        par_statut.setdefault(d["statut_actuel"], []).append(d)
    acceptes = par_statut.get("accepte", [])
    refuses = par_statut.get("refuse", [])
    expires = par_statut.get("expire", [])
    envoyes = [d for d in devis if d["date_envoi"]]
    en_attente = par_statut.get("envoye", [])
    decides = len(acceptes) + len(refuses) + len(expires)

    def marge(liste):
        tot = 0.0
        for d in liste:
            r = db.execute("SELECT marge_eur FROM be_kits_interne WHERE kit_id=? AND version=?",
                           (d["kit_id"], d["kit_version"])).fetchone()
            tot += (r[0] or 0) if r else 0
        return tot

    kits_proposes = rows("SELECT k.* FROM be_kits k WHERE k.version=(SELECT MAX(version) FROM be_kits x WHERE x.id=k.id)")
    installes = rows(
        "SELECT k.* FROM be_kits k JOIN be_dossiers d ON d.id=k.dossier_id WHERE k.retenu=1 AND d.statut IN (?,?) "
        "AND k.version=(SELECT MAX(version) FROM be_kits x WHERE x.id=k.id)", *STATUTS_INSTALLES)

    dossiers = rows("SELECT * FROM be_dossiers")
    delais_h, dans_24h, sans_reponse_retard = [], 0, []
    relances = []
    for d in dossiers:
        dem, rep = _d(d["date_premiere_demande"]), _d(d["date_premiere_reponse"])
        if rep:
            h = (rep - dem).total_seconds() / 3600
            delais_h.append(h)
            dans_24h += h <= 24
        elif (now - dem).total_seconds() > 24 * 3600 and d["statut"] != "archive":
            sans_reponse_retard.append(d["id"])
        rel = _d(d["date_relance"])
        if rel and rel <= now and d["statut"] not in ("archive", "devis_refuse", "installation_terminee"):
            relances.append({"dossier": d["id"], "motif": "date de relance atteinte"})
    for d in en_attente:
        env = _d(d["date_envoi"])
        if env and (now - env).days >= DELAI_RELANCE_JOURS:
            relances.append({"dossier": d["dossier_id"], "motif": f"devis {d['numero']} sans réponse depuis {(now - env).days} j"})
        fin = env + dt.timedelta(days=d["validite_jours"]) if env else None
        if fin and fin < now:
            relances.append({"dossier": d["dossier_id"], "motif": f"devis {d['numero']} expiré le {fin.date()} : statut à mettre à jour"})

    return {
        "genere_le": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "clients": one("SELECT COUNT(*) FROM be_clients"),
        "dossiers": len(dossiers),
        "nouvelles_demandes": sum(d["statut"] == "nouvelle_demande" for d in dossiers),
        "etudes_realisees": one("SELECT COUNT(DISTINCT id) FROM be_etudes"),
        "versions_etudes": one("SELECT COUNT(*) FROM be_etudes"),
        "etudes_en_cours": sum(d["statut"] in ("etude_en_cours", "attente_validation_technique") for d in dossiers),
        "devis_envoyes": len(envoyes),
        "devis_acceptes": len(acceptes), "devis_refuses": len(refuses), "devis_expires": len(expires),
        "taux_conversion": len(acceptes) / decides if decides else None,
        "ca_potentiel_eur": sum(d["montant_eur"] - (d["remise_eur"] or 0) for d in en_attente),
        "ca_confirme_eur": sum(d["montant_eur"] - (d["remise_eur"] or 0) for d in acceptes),
        "marge_previsionnelle_eur": marge(acceptes + en_attente),
        "marge_previsionnelle_acceptee_eur": marge(acceptes),
        "marge_reelle_eur": None,  # à saisir après réception (coûts réels) — non calculable aujourd'hui
        "kwc_proposes": sum(k["pv_kwc"] or 0 for k in kits_proposes),
        "kwc_installes": sum(k["pv_kwc"] or 0 for k in installes),
        "kwh_stockage_proposes": sum(k["batterie_kwh_nominal"] or 0 for k in kits_proposes),
        "kwh_stockage_installes": sum(k["batterie_kwh_nominal"] or 0 for k in installes),
        "relances": relances,
        "delai_moyen_premiere_reponse_h": sum(delais_h) / len(delais_h) if delais_h else None,
        "taux_reponse_24h": dans_24h / len(delais_h) if delais_h else None,
        "demandes_sans_reponse_au_dela_24h": sans_reponse_retard,
        "file_sync_en_attente": one("SELECT COUNT(*) FROM be_file_sync WHERE etat != 'synchronise'"),
    }


def tableau_markdown(t: dict) -> str:
    pct = lambda x: "—" if x is None else f"{x * 100:.0f} %"  # noqa: E731
    heures = lambda x: "—" if x is None else f"{x:.1f} h"  # noqa: E731
    eur = lambda x: "—" if x is None else f"{x:,.0f} €".replace(",", " ")  # noqa: E731
    L = ["# Tableau de bord — Bureau d'études SOIFASOLAÏR ENGINEERING 360",
         "", "**CONFIDENTIEL — Direction.** Généré le " + t["genere_le"], "",
         "| Indicateur | Valeur |", "|---|---:|",
         f"| Clients | {t['clients']} |", f"| Dossiers | {t['dossiers']} |",
         f"| Nouvelles demandes | {t['nouvelles_demandes']} |",
         f"| Études réalisées (versions) | {t['etudes_realisees']} ({t['versions_etudes']}) |",
         f"| Études en cours | {t['etudes_en_cours']} |",
         f"| Devis envoyés | {t['devis_envoyes']} |",
         f"| Acceptés / refusés / expirés | {t['devis_acceptes']} / {t['devis_refuses']} / {t['devis_expires']} |",
         f"| Taux de conversion | {pct(t['taux_conversion'])} |",
         f"| CA potentiel (devis en attente) | {eur(t['ca_potentiel_eur'])} |",
         f"| CA confirmé | {eur(t['ca_confirme_eur'])} |",
         f"| Marge prévisionnelle (acceptés + en attente) | {eur(t['marge_previsionnelle_eur'])} |",
         f"| Marge réelle | {eur(t['marge_reelle_eur'])} |",
         f"| PV proposé / installé | {t['kwc_proposes']:.2f} / {t['kwc_installes']:.2f} kWc |",
         f"| Stockage proposé / installé | {t['kwh_stockage_proposes']:.2f} / {t['kwh_stockage_installes']:.2f} kWh |",
         f"| Délai moyen de première réponse | {heures(t['delai_moyen_premiere_reponse_h'])} |",
         f"| Réponses sous 24 h | {pct(t['taux_reponse_24h'])} |",
         f"| Enregistrements en attente de synchronisation | {t['file_sync_en_attente']} |", ""]
    if t["relances"] or t["demandes_sans_reponse_au_dela_24h"]:
        L.append("## À traiter")
        L += [f"- {r['dossier']} : {r['motif']}" for r in t["relances"]]
        L += [f"- {d} : aucune réponse enregistrée après 24 h" for d in t["demandes_sans_reponse_au_dela_24h"]]
    return "\n".join(L) + "\n"


def projets_similaires(db: sqlite3.Connection, energie_kwh: float, pointe_kw: float,
                       type_projet: str | None = None, exclure_dossier: str | None = None, n: int = 5) -> list[dict]:
    """Classe les études courantes par proximité (énergie et pointe, écart relatif, + type de projet).
    Sert de RÉFÉRENCE : ne jamais reprendre automatiquement hypothèses ou prix d'un ancien projet."""
    res = []
    for r in db.execute("SELECT id, version, dossier_id, type_projet, energie_jour_kwh_normal, pointe_kw, date "
                        "FROM be_etudes_courantes WHERE energie_jour_kwh_normal IS NOT NULL"):
        if exclure_dossier and r["dossier_id"] == exclure_dossier:
            continue
        de = abs(r["energie_jour_kwh_normal"] - energie_kwh) / max(energie_kwh, 1e-9)
        dp = abs((r["pointe_kw"] or 0) - pointe_kw) / max(pointe_kw, 1e-9)
        malus = 0 if (type_projet is None or r["type_projet"] == type_projet) else 0.5
        score = de + dp + malus
        kits = [dict(k) for k in db.execute(
            "SELECT id, version, libelle, pv_kwc, batterie_kwh_nominal, onduleur_kva, retenu FROM be_kits "
            "WHERE etude_id=? AND etude_version=?", (r["id"], r["version"]))]
        res.append({**dict(r), "ecart_score": score, "kits": kits,
                    "avertissement": "Référence uniquement : hypothèses et prix à revalider pour le nouveau client."})
    return sorted(res, key=lambda x: x["ecart_score"])[:n]


def exporter_json(t: dict) -> str:
    return json.dumps(t, ensure_ascii=False, indent=2)
