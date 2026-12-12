"""Ligne de commande du bureau d'études.  Usage : python -m outils.ssbe <commande> …

Chaque écriture affiche un reçu « ENREGISTRÉ … VÉRIFIÉ ». Sans reçu, le travail n'est pas terminé.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import confidentialite, etude, pilotage, sync
from .registre import EnregistrementEchoue, Registre


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="ssbe", description="SOIFASOLAÏR ENGINEERING 360")
    ap.add_argument("--donnees", help="dossier du registre (défaut : ./donnees ou $SSBE_DONNEES)")
    sp = ap.add_subparsers(dest="cmd", required=True)

    e = sp.add_parser("etude", help="calculer une pré-étude depuis projects/<ID>/inputs")
    e.add_argument("projet")
    e.add_argument("--enregistrer", metavar="SS-AAAA-NNN", help="enregistrer comme nouvelle version d'étude")
    e.add_argument("--auteur", default="claude_code")
    e.add_argument("--raison", default="pré-étude initiale")
    e.add_argument("--etude-id")

    c = sp.add_parser("nouveau-client")
    c.add_argument("nom")
    for ch in ("telephone", "whatsapp", "email", "adresse", "ile", "localite", "type_client",
               "utilisateur_id", "prospect_id", "consentement"):
        c.add_argument(f"--{ch}")

    d = sp.add_parser("nouveau-dossier")
    d.add_argument("client_id"); d.add_argument("type_projet"); d.add_argument("date_premiere_demande")
    for ch in ("id", "description_besoins", "lieu_projet", "canal", "responsable", "date_premiere_reponse"):
        d.add_argument(f"--{ch}")

    x = sp.add_parser("echange")
    x.add_argument("dossier"); x.add_argument("sens", choices=["entrant", "sortant", "interne"])
    x.add_argument("auteur"); x.add_argument("resume")
    x.add_argument("--contenu", default=""); x.add_argument("--canal", default="whatsapp")
    x.add_argument("--date"); x.add_argument("--confidentiel", action="store_true")

    o = sp.add_parser("document")
    o.add_argument("dossier"); o.add_argument("categorie"); o.add_argument("fichiers", nargs="+")
    o.add_argument("--par", default="claude_code"); o.add_argument("--confidentiel", action="store_true")
    o.add_argument("--visible-client", action="store_true")

    s = sp.add_parser("statut")
    s.add_argument("dossier"); s.add_argument("statut"); s.add_argument("--auteur", default="direction")
    s.add_argument("--raison", default="")

    k = sp.add_parser("contribution")
    k.add_argument("dossier"); k.add_argument("agent"); k.add_argument("type")
    k.add_argument("resume"); k.add_argument("--contenu", default=""); k.add_argument("--fichier")
    k.add_argument("--objet-id"); k.add_argument("--repond-a"); k.add_argument("--statut", default="ouvert")

    v = sp.add_parser("dossier"); v.add_argument("id"); v.add_argument("--interne", action="store_true")
    v.add_argument("--client", action="store_true", help="vue espace client (informations autorisées)")
    sp.add_parser("tableau")
    m = sp.add_parser("similaires"); m.add_argument("energie_kwh", type=float); m.add_argument("pointe_kw", type=float)
    m.add_argument("--type"); m.add_argument("--exclure")
    y = sp.add_parser("sync"); y.add_argument("--cible", default="essai", choices=["essai", "production"])
    y.add_argument("--appliquer", action="store_true")
    sp.add_parser("integrite")
    sp.add_parser("file")
    q = sp.add_parser("controle-client"); q.add_argument("chemin")
    h = sp.add_parser("empreintes", help="empreintes de contenu (SHA-256 par table et objet de schéma)")
    g = h.add_mutually_exclusive_group(required=True)
    g.add_argument("--sqlite"); g.add_argument("--d1", choices=["essai", "production"])
    h.add_argument("--sortie"); h.add_argument("--comparer", help="relevé JSON de référence")

    a = ap.parse_args(argv)
    try:
        return _executer(a)
    except EnregistrementEchoue as err:
        print(f"ÉCHEC D'ENREGISTREMENT : {err}\nRien n'a été perdu : corriger puis relancer.", file=sys.stderr)
        return 2


def _executer(a) -> int:
    if a.cmd == "etude":
        p = Path(a.projet)
        res = etude.etudier_projet(p)
        (p / "calculs").mkdir(exist_ok=True)
        (p / "calculs" / "resultats.json").write_text(
            json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
        (p / "calculs" / "rapport-pre-etude.md").write_text(etude.rapport_markdown(res, p.name), encoding="utf-8")
        print(etude.rapport_markdown(res, p.name))
        if a.enregistrer:
            print(Registre(a.donnees).enregistrer_etude(a.enregistrer, a.auteur, "PRÉ-ÉTUDE", a.raison, res,
                                                       etude_id=a.etude_id))
        return 0
    if a.cmd == "controle-client":
        r = confidentialite.analyser_dossier(a.chemin)
        for f, t in r.items():
            print(f"{f}:\n  " + "\n  ".join(t))
        print("AUCUNE DONNÉE CONFIDENTIELLE DÉTECTÉE" if not r else f"{len(r)} FICHIER(S) À CORRIGER")
        return 1 if r else 0

    if a.cmd == "empreintes":
        from . import empreintes as E
        if a.sqlite:
            rel = E.depuis_sqlite(a.sqlite)
        else:
            from .sync import D1
            rel = E.empreintes(D1(a.d1).requete)  # lecture seule
        if a.sortie:
            Path(a.sortie).write_text(json.dumps(rel, indent=1), encoding="utf-8")
        if a.comparer:
            d = E.comparer(json.loads(Path(a.comparer).read_text(encoding="utf-8")), rel)
            print(json.dumps(d, ensure_ascii=False, indent=1))
            return 1 if any(d.values()) else 0
        print(f"{len(rel['tables'])} tables, {len(rel['schema'])} objets de schéma")
        return 0

    reg = Registre(a.donnees)
    champs = lambda noms: {n: getattr(a, n) for n in noms if getattr(a, n, None)}  # noqa: E731
    if a.cmd == "nouveau-client":
        ident, acc = reg.creer_client(a.nom, **champs(("telephone", "whatsapp", "email", "adresse", "ile", "localite",
                                                         "type_client", "utilisateur_id", "prospect_id", "consentement")))
        print(acc)
    elif a.cmd == "nouveau-dossier":
        ch = champs(("description_besoins", "lieu_projet", "canal", "responsable", "date_premiere_reponse"))
        ident, acc = reg.creer_dossier(a.client_id, a.type_projet, a.date_premiere_demande, dossier_id=a.id, **ch)
        print(acc)
    elif a.cmd == "echange":
        print(reg.ajouter_echange(a.dossier, a.sens, a.auteur, a.resume, a.contenu, a.canal, a.date, a.confidentiel))
    elif a.cmd == "document":
        for f in a.fichiers:
            print(reg.ajouter_document(a.dossier, f, a.categorie, a.par, a.confidentiel, a.visible_client))
    elif a.cmd == "statut":
        reg.changer_statut(a.dossier, a.statut, a.auteur, a.raison)
        print(f"ENREGISTRÉ statut {a.dossier} → {a.statut}")
    elif a.cmd == "contribution":
        contenu = Path(a.fichier).read_text(encoding="utf-8") if a.fichier else a.contenu
        print(reg.ajouter_contribution(a.dossier, a.agent, a.type, a.resume, contenu,
                                       objet_id=a.objet_id, repond_a=a.repond_a, statut=a.statut))
    elif a.cmd == "dossier":
        d = reg.vue_client(a.id) if a.client else reg.dossier_complet(a.id, interne=a.interne)
        print(json.dumps(d, ensure_ascii=False, indent=1, default=str))
    elif a.cmd == "tableau":
        print(pilotage.tableau_markdown(pilotage.tableau_de_bord(reg.db)))
    elif a.cmd == "similaires":
        print(json.dumps(pilotage.projets_similaires(reg.db, a.energie_kwh, a.pointe_kw, a.type, a.exclure),
                         ensure_ascii=False, indent=1))
    elif a.cmd == "sync":
        print(json.dumps(sync.synchroniser(reg, a.cible, a.appliquer), ensure_ascii=False, indent=1))
    elif a.cmd == "integrite":
        an = reg.verifier_integrite()
        print("REGISTRE INTÈGRE" if not an else "\n".join(an))
        return 1 if an else 0
    elif a.cmd == "file":
        for o in reg.file_attente():
            print(o)
    return 0


if __name__ == "__main__":
    sys.exit(main())
