-- SOIFASOLAÏR ENGINEERING 360 — Registre des dossiers clients du bureau d'études
-- Extension de la base existante « soifasolair-plateforme » (Cloudflare D1 / SQLite).
-- Préfixe be_ : n'altère aucune table existante. Liens facultatifs vers utilisateurs (CLI-…),
-- prospects, bureau_projets et medias pour éviter les doublons.
--
-- Principes :
--  * Études, kits, devis, contributions, statuts, échanges : AJOUT SEULEMENT (versions immuables,
--    triggers anti-modification / anti-suppression).
--  * Fiches client et dossier : modifiables, chaque ancienne valeur est copiée dans be_historique.
--  * Données confidentielles (prix fournisseurs, marges, échanges internes entre agents) isolées
--    dans des tables *_interne / confidentiel=1 ; la vue be_vue_client n'expose que l'autorisé.
--  * Chaque enregistrement porte une empreinte SHA-256 du contenu (vérification de l'enregistrement).

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS be_clients (
  id TEXT PRIMARY KEY,                       -- CLT-AAAA-NNNN
  nom TEXT NOT NULL,                         -- nom et prénom ou raison sociale
  type_client TEXT,                          -- particulier, professionnel, entreprise, institution…
  telephone TEXT,                            -- format international +269…
  whatsapp TEXT,
  email TEXT,
  adresse TEXT,
  ile TEXT, localite TEXT, gps TEXT,
  utilisateur_id TEXT,                       -- lien plateforme : utilisateurs.id (CLI-…) si compte client
  prospect_id TEXT,                          -- lien plateforme : prospects.id
  consentement TEXT,                         -- base légale / accord de conservation
  cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
  maj_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
  archive INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_be_clients_tel ON be_clients(telephone);

CREATE TABLE IF NOT EXISTS be_statuts (      -- référentiel des statuts commerciaux (ordre = cycle de vie)
  code TEXT PRIMARY KEY, libelle TEXT NOT NULL, ordre INTEGER NOT NULL,
  statut_prospect TEXT, statut_bureau_projet TEXT  -- correspondances plateforme existante
);
INSERT OR IGNORE INTO be_statuts VALUES
 ('nouvelle_demande','Nouvelle demande',1,'nouveau','prospect'),
 ('etude_en_cours','Étude en cours',2,'qualifie','prospect'),
 ('etude_terminee','Étude terminée',3,'qualifie','prospect'),
 ('attente_validation_technique','En attente de validation technique',4,'qualifie','prospect'),
 ('proposition_preparee','Proposition préparée',5,'qualifie','prospect'),
 ('devis_envoye','Devis envoyé',6,'devis_envoye','devis_envoye'),
 ('attente_reponse','En attente de réponse',7,'devis_envoye','devis_envoye'),
 ('negociation','En négociation',8,'devis_envoye','devis_envoye'),
 ('devis_accepte','Devis accepté',9,'devis_accepte','signe'),
 ('devis_refuse','Devis refusé',10,'perdu','annule'),
 ('devis_expire','Devis expiré',11,'perdu','annule'),
 ('commande_fournisseur','Commande fournisseur',12,'commande','en_cours'),
 ('livraison_en_cours','Livraison en cours',13,'commande','en_cours'),
 ('installation_en_cours','Installation en cours',14,'commande','en_cours'),
 ('installation_terminee','Installation terminée',15,'vente','termine'),
 ('sav','Service après-vente',16,'vente','termine'),
 ('archive','Dossier archivé',17,NULL,NULL);

CREATE TABLE IF NOT EXISTS be_dossiers (
  id TEXT PRIMARY KEY,                       -- SS-AAAA-NNN
  client_id TEXT NOT NULL REFERENCES be_clients(id),
  type_projet TEXT NOT NULL,
  description_besoins TEXT,
  lieu_projet TEXT,
  date_premiere_demande TEXT NOT NULL,       -- ISO 8601 (horodatage de réception : engagement 24 h)
  date_premiere_reponse TEXT,                -- premier retour client (accusé ou résultat)
  canal TEXT,                                -- whatsapp, appel, visite, formulaire, e-mail
  statut TEXT NOT NULL DEFAULT 'nouvelle_demande' REFERENCES be_statuts(code),
  responsable TEXT,
  date_relance TEXT,
  bureau_projet_id TEXT,                     -- lien plateforme : bureau_projets.id
  cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
  maj_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
);

CREATE TABLE IF NOT EXISTS be_historique (   -- anciennes valeurs des fiches modifiables
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  table_nom TEXT NOT NULL, element_id TEXT NOT NULL,
  ancienne_valeur TEXT NOT NULL, raison TEXT,
  date TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
);

CREATE TABLE IF NOT EXISTS be_statuts_historique (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  dossier_id TEXT NOT NULL REFERENCES be_dossiers(id),
  ancien TEXT, nouveau TEXT NOT NULL REFERENCES be_statuts(code),
  raison TEXT, auteur TEXT NOT NULL,
  date TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
);

CREATE TABLE IF NOT EXISTS be_echanges (
  id TEXT PRIMARY KEY,                       -- ECH-…
  dossier_id TEXT NOT NULL REFERENCES be_dossiers(id),
  date TEXT NOT NULL,
  sens TEXT NOT NULL CHECK (sens IN ('entrant','sortant','interne')),
  canal TEXT, auteur TEXT NOT NULL, resume TEXT NOT NULL, contenu TEXT,
  confidentiel INTEGER NOT NULL DEFAULT 0,   -- 1 = interne (jamais dans l'espace client)
  empreinte TEXT NOT NULL,
  enregistre_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
);

CREATE TABLE IF NOT EXISTS be_documents (
  id TEXT PRIMARY KEY,                       -- DOC-…
  dossier_id TEXT NOT NULL REFERENCES be_dossiers(id),
  categorie TEXT NOT NULL,                   -- photo_etiquette, demande, plan, schema, devis_pdf, audit, fiche_technique…
  nom_original TEXT NOT NULL, type_mime TEXT, taille INTEGER,
  sha256 TEXT NOT NULL,                      -- empreinte du fichier ORIGINAL (lecture seule)
  stockage TEXT NOT NULL,                    -- clé coffre (local) ou medias.id / R2
  media_id TEXT,                             -- lien plateforme : medias.id
  confidentiel INTEGER NOT NULL DEFAULT 0,
  visible_client INTEGER NOT NULL DEFAULT 0,
  ajoute_par TEXT NOT NULL,
  ajoute_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
);

CREATE TABLE IF NOT EXISTS be_etudes (       -- une ligne par VERSION, jamais modifiée
  id TEXT NOT NULL,                          -- ET-SS-AAAA-NNN-NN
  version INTEGER NOT NULL,
  dossier_id TEXT NOT NULL REFERENCES be_dossiers(id),
  auteur TEXT NOT NULL,                      -- claude_code, chatgpt, direction, technicien:…
  date TEXT NOT NULL,
  statut TEXT NOT NULL,                      -- PRÉ-ÉTUDE, CONTRE-EXPERTISE, EXÉCUTION À VALIDER, VALIDÉE…
  raison_version TEXT NOT NULL,              -- motif de la nouvelle version / correction
  energie_jour_kwh_normal REAL, pointe_kw REAL, pointe_kva REAL, demarrage_kva REAL,
  type_projet TEXT,                          -- pour la recherche de projets similaires
  donnees TEXT NOT NULL,                     -- JSON : inventaire, hypothèses, calculs, profils, simulations, recommandations
  empreinte TEXT NOT NULL,
  enregistre_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
  PRIMARY KEY (id, version)
);

CREATE TABLE IF NOT EXISTS be_kits (         -- configuration technique (visible client si proposée)
  id TEXT NOT NULL,                          -- KIT-SS-AAAA-NNN-A
  version INTEGER NOT NULL,
  dossier_id TEXT NOT NULL REFERENCES be_dossiers(id),
  etude_id TEXT NOT NULL, etude_version INTEGER NOT NULL,
  libelle TEXT NOT NULL,                     -- économique fiable / équilibrée / premium
  onduleur_kw REAL, onduleur_kva REAL, onduleur_ref TEXT,
  batterie_kwh_nominal REAL, batterie_kwh_utile REAL, batterie_ref TEXT,
  pv_nb_modules INTEGER, pv_module_w REAL, pv_kwc REAL, pv_ref TEXT,
  nomenclature TEXT NOT NULL DEFAULT '[]',   -- JSON protections + accessoires (sans prix)
  performances TEXT NOT NULL DEFAULT '{}',   -- JSON production, autonomie par scénario…
  avantages TEXT, limites TEXT,
  retenu INTEGER NOT NULL DEFAULT 0,
  auteur TEXT NOT NULL, raison_version TEXT NOT NULL,
  empreinte TEXT NOT NULL,
  enregistre_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
  PRIMARY KEY (id, version)
);

CREATE TABLE IF NOT EXISTS be_kits_interne ( -- CONFIDENTIEL : prix fournisseurs, logistique, marge
  kit_id TEXT NOT NULL, version INTEGER NOT NULL,
  devise_achat TEXT, achat_fournisseur REAL, taux_change REAL, date_change TEXT,
  transport REAL, douane REAL, installation REAL, autres_frais REAL,
  cout_revient_eur REAL, prix_vente_eur REAL, prix_vente_kmf REAL,
  marge_eur REAL, marge_sur_vente REAL,
  fournisseur TEXT, detail TEXT NOT NULL DEFAULT '{}',
  empreinte TEXT NOT NULL,
  enregistre_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
  PRIMARY KEY (kit_id, version),
  FOREIGN KEY (kit_id, version) REFERENCES be_kits(id, version)
);

CREATE TABLE IF NOT EXISTS be_devis (
  numero TEXT NOT NULL,                      -- DV-AAAA-NNN
  version INTEGER NOT NULL,
  dossier_id TEXT NOT NULL REFERENCES be_dossiers(id),
  etude_id TEXT NOT NULL, etude_version INTEGER NOT NULL,
  kit_id TEXT NOT NULL, kit_version INTEGER NOT NULL,
  date_creation TEXT NOT NULL, date_envoi TEXT,
  validite_jours INTEGER NOT NULL,
  montant_eur REAL NOT NULL, montant_kmf REAL NOT NULL, taux_eur_kmf REAL NOT NULL,
  remise_eur REAL NOT NULL DEFAULT 0, remise_motif TEXT,
  conditions_paiement TEXT, delai_livraison TEXT, delai_installation TEXT, garanties TEXT,
  pdf_document_id TEXT,                      -- be_documents.id du PDF original
  statut TEXT NOT NULL,                      -- brouillon, envoye, accepte, refuse, expire, remplace
  auteur TEXT NOT NULL, raison_version TEXT NOT NULL,
  empreinte TEXT NOT NULL,
  enregistre_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
  PRIMARY KEY (numero, version),
  FOREIGN KEY (kit_id, kit_version) REFERENCES be_kits(id, version),
  FOREIGN KEY (etude_id, etude_version) REFERENCES be_etudes(id, version)
);

CREATE TABLE IF NOT EXISTS be_devis_statuts ( -- suivi du statut d'un devis sans réécrire sa version
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  numero TEXT NOT NULL, version INTEGER NOT NULL,
  statut TEXT NOT NULL CHECK (statut IN ('brouillon','envoye','accepte','refuse','expire','remplace')),
  date TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')), auteur TEXT NOT NULL, raison TEXT,
  FOREIGN KEY (numero, version) REFERENCES be_devis(numero, version)
);

CREATE TABLE IF NOT EXISTS be_contributions ( -- audits, contre-expertises, divergences, corrections
  id TEXT PRIMARY KEY,                       -- CTR-…
  dossier_id TEXT NOT NULL REFERENCES be_dossiers(id),
  agent TEXT NOT NULL,                       -- claude_code, chatgpt, direction, nuage, technicien:…
  type TEXT NOT NULL CHECK (type IN ('etude','audit','contre_expertise','divergence','correction','conclusion_commune','validation','note')),
  objet_type TEXT, objet_id TEXT, objet_version INTEGER,
  resume TEXT NOT NULL, contenu TEXT NOT NULL,
  hypotheses TEXT, impact TEXT, correction TEXT, responsable TEXT,
  statut TEXT NOT NULL DEFAULT 'ouvert' CHECK (statut IN ('ouvert','resolu','rejete','information')),
  repond_a TEXT,                             -- CTR-… auquel cette contribution répond
  confidentiel INTEGER NOT NULL DEFAULT 1,   -- échanges entre agents : internes par défaut
  empreinte TEXT NOT NULL,
  date TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
);

CREATE TABLE IF NOT EXISTS be_file_sync (    -- file d'attente vers la plateforme (enregistrement différé)
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  table_nom TEXT NOT NULL, cle TEXT NOT NULL, operation TEXT NOT NULL,
  charge TEXT NOT NULL,
  etat TEXT NOT NULL DEFAULT 'en_attente' CHECK (etat IN ('en_attente','synchronise','echec')),
  tentatives INTEGER NOT NULL DEFAULT 0, derniere_erreur TEXT,
  cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')), synchronise_le TEXT
);

-- Immutabilité des enregistrements versionnés ------------------------------------------------
CREATE TRIGGER IF NOT EXISTS be_etudes_no_upd BEFORE UPDATE ON be_etudes BEGIN SELECT RAISE(ABORT,'be_etudes : version immuable, créer une nouvelle version'); END;
CREATE TRIGGER IF NOT EXISTS be_etudes_no_del BEFORE DELETE ON be_etudes BEGIN SELECT RAISE(ABORT,'be_etudes : suppression interdite'); END;
CREATE TRIGGER IF NOT EXISTS be_kits_no_upd BEFORE UPDATE ON be_kits BEGIN SELECT RAISE(ABORT,'be_kits : version immuable'); END;
CREATE TRIGGER IF NOT EXISTS be_kits_no_del BEFORE DELETE ON be_kits BEGIN SELECT RAISE(ABORT,'be_kits : suppression interdite'); END;
CREATE TRIGGER IF NOT EXISTS be_kits_int_no_upd BEFORE UPDATE ON be_kits_interne BEGIN SELECT RAISE(ABORT,'be_kits_interne : version immuable'); END;
CREATE TRIGGER IF NOT EXISTS be_kits_int_no_del BEFORE DELETE ON be_kits_interne BEGIN SELECT RAISE(ABORT,'be_kits_interne : suppression interdite'); END;
CREATE TRIGGER IF NOT EXISTS be_devis_no_upd BEFORE UPDATE ON be_devis BEGIN SELECT RAISE(ABORT,'be_devis : version immuable, créer une nouvelle version'); END;
CREATE TRIGGER IF NOT EXISTS be_devis_no_del BEFORE DELETE ON be_devis BEGIN SELECT RAISE(ABORT,'be_devis : suppression interdite'); END;
CREATE TRIGGER IF NOT EXISTS be_contrib_no_upd BEFORE UPDATE ON be_contributions BEGIN SELECT RAISE(ABORT,'be_contributions : ajout seulement, répondre par une nouvelle contribution'); END;
CREATE TRIGGER IF NOT EXISTS be_contrib_no_del BEFORE DELETE ON be_contributions BEGIN SELECT RAISE(ABORT,'be_contributions : suppression interdite'); END;
CREATE TRIGGER IF NOT EXISTS be_echanges_no_upd BEFORE UPDATE ON be_echanges BEGIN SELECT RAISE(ABORT,'be_echanges : ajout seulement'); END;
CREATE TRIGGER IF NOT EXISTS be_echanges_no_del BEFORE DELETE ON be_echanges BEGIN SELECT RAISE(ABORT,'be_echanges : suppression interdite'); END;
CREATE TRIGGER IF NOT EXISTS be_docs_no_del BEFORE DELETE ON be_documents BEGIN SELECT RAISE(ABORT,'be_documents : suppression interdite'); END;
CREATE TRIGGER IF NOT EXISTS be_docs_sha_fixe BEFORE UPDATE OF sha256, stockage, nom_original ON be_documents BEGIN SELECT RAISE(ABORT,'be_documents : original en lecture seule'); END;
CREATE TRIGGER IF NOT EXISTS be_stat_hist_no_upd BEFORE UPDATE ON be_statuts_historique BEGIN SELECT RAISE(ABORT,'historique immuable'); END;
CREATE TRIGGER IF NOT EXISTS be_stat_hist_no_del BEFORE DELETE ON be_statuts_historique BEGIN SELECT RAISE(ABORT,'historique immuable'); END;
CREATE TRIGGER IF NOT EXISTS be_hist_no_upd BEFORE UPDATE ON be_historique
  WHEN OLD.raison IS NOT NULL OR NEW.ancienne_valeur IS NOT OLD.ancienne_valeur OR NEW.element_id IS NOT OLD.element_id BEGIN SELECT RAISE(ABORT,'historique immuable'); END;
CREATE TRIGGER IF NOT EXISTS be_hist_no_del BEFORE DELETE ON be_historique BEGIN SELECT RAISE(ABORT,'historique immuable'); END;
CREATE TRIGGER IF NOT EXISTS be_dstat_no_upd BEFORE UPDATE ON be_devis_statuts BEGIN SELECT RAISE(ABORT,'historique immuable'); END;
CREATE TRIGGER IF NOT EXISTS be_dstat_no_del BEFORE DELETE ON be_devis_statuts BEGIN SELECT RAISE(ABORT,'historique immuable'); END;
CREATE TRIGGER IF NOT EXISTS be_clients_no_del BEFORE DELETE ON be_clients BEGIN SELECT RAISE(ABORT,'be_clients : archiver au lieu de supprimer'); END;
CREATE TRIGGER IF NOT EXISTS be_dossiers_no_del BEFORE DELETE ON be_dossiers BEGIN SELECT RAISE(ABORT,'be_dossiers : archiver au lieu de supprimer'); END;

-- Conservation des anciennes valeurs des fiches modifiables
CREATE TRIGGER IF NOT EXISTS be_clients_hist AFTER UPDATE ON be_clients BEGIN
  INSERT INTO be_historique(table_nom, element_id, ancienne_valeur) VALUES ('be_clients', OLD.id,
    json_object('nom',OLD.nom,'type_client',OLD.type_client,'telephone',OLD.telephone,'whatsapp',OLD.whatsapp,
      'email',OLD.email,'adresse',OLD.adresse,'ile',OLD.ile,'localite',OLD.localite,'gps',OLD.gps,
      'utilisateur_id',OLD.utilisateur_id,'prospect_id',OLD.prospect_id,'archive',OLD.archive,'maj_le',OLD.maj_le));
END;
CREATE TRIGGER IF NOT EXISTS be_dossiers_hist AFTER UPDATE ON be_dossiers BEGIN
  INSERT INTO be_historique(table_nom, element_id, ancienne_valeur) VALUES ('be_dossiers', OLD.id,
    json_object('type_projet',OLD.type_projet,'description_besoins',OLD.description_besoins,'lieu_projet',OLD.lieu_projet,
      'statut',OLD.statut,'responsable',OLD.responsable,'date_relance',OLD.date_relance,
      'date_premiere_reponse',OLD.date_premiere_reponse,'bureau_projet_id',OLD.bureau_projet_id,'maj_le',OLD.maj_le));
END;

-- Vues --------------------------------------------------------------------------------------
CREATE VIEW IF NOT EXISTS be_etudes_courantes AS
  SELECT e.* FROM be_etudes e
  WHERE e.version = (SELECT MAX(version) FROM be_etudes x WHERE x.id = e.id);
CREATE VIEW IF NOT EXISTS be_devis_courants AS
  SELECT d.*, COALESCE((SELECT s.statut FROM be_devis_statuts s WHERE s.numero=d.numero AND s.version=d.version
                        ORDER BY s.id DESC LIMIT 1), d.statut) AS statut_actuel
  FROM be_devis d WHERE d.version = (SELECT MAX(version) FROM be_devis x WHERE x.numero = d.numero);
-- Espace client : uniquement les informations autorisées (aucun coût, marge, fournisseur ni note interne)
CREATE VIEW IF NOT EXISTS be_vue_client_kits AS
  SELECT k.dossier_id, k.id, k.version, k.libelle, k.onduleur_kw, k.onduleur_kva,
         k.batterie_kwh_nominal, k.batterie_kwh_utile, k.pv_nb_modules, k.pv_module_w, k.pv_kwc,
         k.performances, k.avantages, k.limites
  FROM be_kits k;
CREATE VIEW IF NOT EXISTS be_vue_client_devis AS
  SELECT numero, version, dossier_id, kit_id, date_envoi, validite_jours, montant_eur, montant_kmf,
         remise_eur, conditions_paiement, delai_livraison, delai_installation, garanties, pdf_document_id, statut_actuel
  FROM be_devis_courants WHERE date_envoi IS NOT NULL;
