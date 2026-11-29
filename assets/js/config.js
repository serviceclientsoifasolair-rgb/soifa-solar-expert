/*
 * SOIFA SOLAR EXPERT — configuration générale.
 * Modifier ici le numéro WhatsApp de destination (format international,
 * sans « + », sans espaces ni zéro initial) et son affichage.
 */
(function (racine) {
  'use strict';
  var S = racine.SoifaExpert = racine.SoifaExpert || {};

  S.config = {
    entreprise: 'SoifaSolaïR SARL',
    nomApplication: 'SOIFA SOLAR EXPERT',
    slogan: 'Nous construisons. Nous équipons. Nous alimentons.',

    // Numéro officiel : +33 7 45 01 69 13
    whatsapp: '33745016913',
    whatsappAffiche: '+33\u00a07\u00a045\u00a001\u00a069\u00a013',

    // Clé de sauvegarde locale (navigateur du client uniquement).
    cleStockage: 'soifa-solar-expert:bilan-energetique:v1',

    // Longueur maximale du lien WhatsApp avant de basculer sur un message
    // condensé (les liens très longs peuvent être tronqués par certains
    // navigateurs ou téléphones).
    longueurMaxLien: 4000
  };
})(typeof self !== 'undefined' ? self : this);
