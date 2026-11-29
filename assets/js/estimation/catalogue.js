/*
 * SOIFA SOLAR EXPERT — Module 01 : catalogue des appareils.
 *
 * Les puissances sont INDICATIVES (valeurs courantes du marché) et servent
 * uniquement à aider le client qui ne connaît pas ses appareils. Elles sont
 * toujours modifiables et signalées « à vérifier sur l'étiquette ».
 *
 * Champs :
 *   puissance   puissance électrique unitaire indicative (W)
 *   jour / nuit durées proposées par défaut (h) — modifiables
 *   quantite    quantité proposée (1 par défaut)
 *   intermittent  appareil à compresseur/thermostat : ne tourne pas en continu
 *   demarrage     moteur ou compresseur : pointe de courant au démarrage
 *   deplacable    usage pouvant souvent être programmé en journée
 *   btu           puissance frigorifique d'un climatiseur (BTU/h)
 *   perso         appareil personnalisé (nom libre)
 */
(function (racine, fabrique) {
  'use strict';
  if (typeof module === 'object' && module.exports) {
    module.exports = fabrique();
  } else {
    var S = racine.SoifaExpert = racine.SoifaExpert || {};
    S.catalogue = fabrique();
  }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  var CATEGORIES = [
    { cle: 'refrigeration', nom: 'Réfrigération', icone: 'flocon', couleur: '#00A69C' },
    { cle: 'confort', nom: 'Confort et climatisation', icone: 'clim', couleur: '#075E56' },
    { cle: 'eclairage', nom: 'Éclairage', icone: 'ampoule', couleur: '#E5BF00' },
    { cle: 'multimedia', nom: 'Multimédia et informatique', icone: 'tv', couleur: '#3D6FB6' },
    { cle: 'cuisine', nom: 'Cuisine et électroménager', icone: 'microondes', couleur: '#D9792B' },
    { cle: 'pro', nom: 'Pompage et équipements professionnels', icone: 'engrenage', couleur: '#5E6B7A' },
    { cle: 'autre', nom: 'Appareils personnalisés', icone: 'prise', couleur: '#9AA8B8' }
  ];

  var APPAREILS = [
    // Réfrigération
    { cle: 'refrigerateur', nom: 'Réfrigérateur', categorie: 'refrigeration', icone: 'frigo', puissance: 150, jour: 6, nuit: 4, intermittent: true, demarrage: true },
    { cle: 'congelateur-coffre', nom: 'Congélateur coffre', categorie: 'refrigeration', icone: 'flocon', puissance: 120, jour: 7, nuit: 5, intermittent: true, demarrage: true },
    { cle: 'congelateur-vertical', nom: 'Congélateur vertical', categorie: 'refrigeration', icone: 'frigo', puissance: 150, jour: 7, nuit: 5, intermittent: true, demarrage: true },
    { cle: 'vitrine-refrigeree', nom: 'Vitrine réfrigérée', categorie: 'refrigeration', icone: 'vitrine', puissance: 350, jour: 8, nuit: 4, intermittent: true, demarrage: true },
    { cle: 'chambre-froide', nom: 'Chambre froide', categorie: 'refrigeration', icone: 'flocon', puissance: 1500, jour: 8, nuit: 6, intermittent: true, demarrage: true },
    { cle: 'machine-glacons', nom: 'Machine à glaçons', categorie: 'refrigeration', icone: 'flocon', puissance: 400, jour: 6, nuit: 2, intermittent: true, demarrage: true },

    // Confort et climatisation
    { cle: 'ventilateur', nom: 'Ventilateur', categorie: 'confort', icone: 'ventilateur', puissance: 60, jour: 6, nuit: 6 },
    { cle: 'clim-9000', nom: 'Climatiseur 9\u00a0000\u00a0BTU', categorie: 'confort', icone: 'clim', puissance: 800, jour: 4, nuit: 4, btu: 9000, intermittent: true, demarrage: true },
    { cle: 'clim-12000', nom: 'Climatiseur 12\u00a0000\u00a0BTU', categorie: 'confort', icone: 'clim', puissance: 1100, jour: 4, nuit: 4, btu: 12000, intermittent: true, demarrage: true },
    { cle: 'clim-18000', nom: 'Climatiseur 18\u00a0000\u00a0BTU', categorie: 'confort', icone: 'clim', puissance: 1700, jour: 4, nuit: 4, btu: 18000, intermittent: true, demarrage: true },
    { cle: 'clim-24000', nom: 'Climatiseur 24\u00a0000\u00a0BTU', categorie: 'confort', icone: 'clim', puissance: 2300, jour: 4, nuit: 4, btu: 24000, intermittent: true, demarrage: true },
    { cle: 'clim-autre', nom: 'Autre climatiseur', categorie: 'confort', icone: 'clim', puissance: 1000, jour: 4, nuit: 4, climatiseur: true, intermittent: true, demarrage: true },

    // Éclairage
    { cle: 'ampoule-led', nom: 'Ampoule LED', categorie: 'eclairage', icone: 'ampoule', puissance: 10, jour: 0, nuit: 5, quantite: 6 },
    { cle: 'projecteur-led', nom: 'Projecteur LED', categorie: 'eclairage', icone: 'projecteur', puissance: 50, jour: 0, nuit: 8 },
    { cle: 'eclairage-exterieur', nom: 'Éclairage extérieur', categorie: 'eclairage', icone: 'ampoule', puissance: 15, jour: 0, nuit: 12, quantite: 2 },
    { cle: 'eclairage-commercial', nom: 'Éclairage commercial', categorie: 'eclairage', icone: 'ampoule', puissance: 36, jour: 10, nuit: 2, quantite: 4 },

    // Multimédia et informatique
    { cle: 'television', nom: 'Télévision', categorie: 'multimedia', icone: 'tv', puissance: 100, jour: 3, nuit: 3 },
    { cle: 'ordinateur-portable', nom: 'Ordinateur portable', categorie: 'multimedia', icone: 'portable', puissance: 60, jour: 4, nuit: 2 },
    { cle: 'ordinateur-fixe', nom: 'Ordinateur fixe', categorie: 'multimedia', icone: 'ordinateur', puissance: 200, jour: 6, nuit: 1 },
    { cle: 'routeur', nom: 'Routeur Internet', categorie: 'multimedia', icone: 'wifi', puissance: 12, jour: 12, nuit: 12 },
    { cle: 'camera', nom: 'Caméra de surveillance', categorie: 'multimedia', icone: 'camera', puissance: 6, jour: 12, nuit: 12, quantite: 2 },
    { cle: 'console', nom: 'Console de jeux', categorie: 'multimedia', icone: 'manette', puissance: 150, jour: 1, nuit: 2 },
    { cle: 'chargeur', nom: 'Chargeur de téléphone', categorie: 'multimedia', icone: 'telephone', puissance: 10, jour: 1, nuit: 2, quantite: 3 },
    { cle: 'imprimante', nom: 'Imprimante', categorie: 'multimedia', icone: 'imprimante', puissance: 50, jour: 0.5, nuit: 0 },

    // Cuisine et électroménager
    { cle: 'micro-ondes', nom: 'Micro-ondes', categorie: 'cuisine', icone: 'microondes', puissance: 1000, jour: 0.25, nuit: 0.25 },
    { cle: 'bouilloire', nom: 'Bouilloire', categorie: 'cuisine', icone: 'bouilloire', puissance: 2000, jour: 0.25, nuit: 0, deplacable: true, cuisson: true },
    { cle: 'machine-cafe', nom: 'Machine à café', categorie: 'cuisine', icone: 'cafe', puissance: 1000, jour: 0.25, nuit: 0 },
    { cle: 'blender', nom: 'Blender', categorie: 'cuisine', icone: 'blender', puissance: 400, jour: 0.25, nuit: 0, demarrage: true },
    { cle: 'extracteur-jus', nom: 'Extracteur de jus', categorie: 'cuisine', icone: 'blender', puissance: 300, jour: 0.25, nuit: 0, demarrage: true },
    { cle: 'plaque-electrique', nom: 'Plaque électrique', categorie: 'cuisine', icone: 'plaque', puissance: 1500, jour: 1, nuit: 0.5, cuisson: true },
    { cle: 'four-electrique', nom: 'Four électrique', categorie: 'cuisine', icone: 'four', puissance: 2000, jour: 0.5, nuit: 0.5, cuisson: true },
    { cle: 'machine-laver', nom: 'Machine à laver', categorie: 'cuisine', icone: 'lavelinge', puissance: 500, jour: 1, nuit: 0, deplacable: true, demarrage: true },
    { cle: 'fer-repasser', nom: 'Fer à repasser', categorie: 'cuisine', icone: 'fer', puissance: 1200, jour: 0.5, nuit: 0, deplacable: true },

    // Pompage et équipements professionnels
    { cle: 'pompe-eau', nom: 'Pompe à eau', categorie: 'pro', icone: 'goutte', puissance: 750, jour: 1, nuit: 0, demarrage: true, deplacable: true },
    { cle: 'surpresseur', nom: 'Surpresseur', categorie: 'pro', icone: 'goutte', puissance: 750, jour: 1, nuit: 0.5, demarrage: true, intermittent: true },
    { cle: 'machine-coudre', nom: 'Machine à coudre', categorie: 'pro', icone: 'outil', puissance: 100, jour: 6, nuit: 0, demarrage: true },
    { cle: 'moulin', nom: 'Moulin électrique', categorie: 'pro', icone: 'engrenage', puissance: 1500, jour: 1, nuit: 0, demarrage: true, deplacable: true },
    { cle: 'scie', nom: 'Scie électrique', categorie: 'pro', icone: 'outil', puissance: 1800, jour: 1, nuit: 0, demarrage: true },
    { cle: 'compresseur', nom: 'Compresseur', categorie: 'pro', icone: 'engrenage', puissance: 1500, jour: 1, nuit: 0, demarrage: true, intermittent: true },
    { cle: 'machine-production', nom: 'Machine de production', categorie: 'pro', icone: 'engrenage', puissance: 2000, jour: 6, nuit: 0, demarrage: true },
    { cle: 'equipement-pro-autre', nom: 'Autre équipement professionnel', categorie: 'pro', icone: 'outil', puissance: 1000, jour: 2, nuit: 0 },

    // Appareil personnalisé
    { cle: 'perso', nom: '', categorie: 'autre', icone: 'prise', puissance: 100, jour: 1, nuit: 0, perso: true }
  ];

  var INDEX = {};
  APPAREILS.forEach(function (a) { INDEX[a.cle] = a; });
  var INDEX_CAT = {};
  CATEGORIES.forEach(function (c) { INDEX_CAT[c.cle] = c; });

  /** 1 BTU/h = 0,29307 W de puissance frigorifique (froid produit, pas électricité consommée). */
  var WATTS_PAR_BTU = 0.29307107;

  function trouver(cle) { return INDEX[cle] || INDEX.perso; }
  function categorie(cle) { return INDEX_CAT[cle] || INDEX_CAT.autre; }
  function parCategorie(cleCategorie) {
    return APPAREILS.filter(function (a) { return a.categorie === cleCategorie && !a.perso; });
  }
  function estClimatiseur(a) { return !!(a && (a.btu || a.climatiseur)); }

  return {
    CATEGORIES: CATEGORIES,
    APPAREILS: APPAREILS,
    WATTS_PAR_BTU: WATTS_PAR_BTU,
    trouver: trouver,
    categorie: categorie,
    parCategorie: parCategorie,
    estClimatiseur: estClimatiseur
  };
});
