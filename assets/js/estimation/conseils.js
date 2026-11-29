/*
 * SOIFA SOLAR EXPERT — Module 01 : moteur de conseils.
 *
 * Règles explicites, sans API externe. Chaque conseil n'apparaît que si les
 * données réellement saisies le justifient. Aucun chiffre d'économie garanti,
 * aucune donnée commerciale.
 */
(function (racine, fabrique) {
  'use strict';
  if (typeof module === 'object' && module.exports) {
    module.exports = fabrique(require('../commun/format.js'), require('./calcul.js'));
  } else {
    var S = racine.SoifaExpert = racine.SoifaExpert || {};
    S.conseils = fabrique(S.format, S.calcul);
  }
})(typeof self !== 'undefined' ? self : this, function (F, C) {
  'use strict';

  var P = F.parseNombre;
  var SEUILS = {
    partNuit: 0.4,          // ≥ 40 % de la consommation la nuit
    partClimatisation: 0.3, // ≥ 30 % de la consommation pour la climatisation
    fortePuissance: 1000    // W unitaires : usage nocturne à signaler
  };

  /**
   * @param bilan      résultat de calcul.calculerBilan
   * @param appareils  liste des appareils (même ordre que bilan.lignes)
   * @param projet     { objectif }
   * @returns [{ niveau: 'attention'|'conseil'|'info', titre, texte }]
   */
  function generer(bilan, appareils, projet) {
    var liste = Array.isArray(appareils) ? appareils : [];
    var b = bilan;
    var R = [];
    if (!b || b.etotal <= 0) return R;

    var d = b.durees;
    var paires = liste.map(function (a, i) { return { a: a, l: b.lignes[i] }; })
      .filter(function (x) { return x.l && x.l.valide; });
    var nom = function (x) { return C.nomAppareil(x.a); };

    // 1. Consommation nocturne importante
    var partNuit = b.enuit / b.etotal;
    if (partNuit >= SEUILS.partNuit) {
      R.push({
        niveau: 'attention',
        titre: 'Consommation nocturne importante',
        texte: F.pourcent(partNuit) + ' de votre consommation (' + F.kwh(b.enuit) + ' par jour) a lieu la nuit, ' +
          'quand les panneaux ne produisent pas. Cette énergie devra être stockée dans des batteries : ' +
          'c’est un élément déterminant du dimensionnement. Vérifiez que chacun de ces usages nocturnes est nécessaire.'
      });
    }

    // 2. Forte utilisation de la climatisation
    var clims = paires.filter(function (x) { return x.a.btu || x.a.climatiseur; });
    var eClim = clims.reduce(function (s, x) { return s + x.l.etotal; }, 0);
    if (eClim > 0 && eClim / b.etotal >= SEUILS.partClimatisation) {
      R.push({
        niveau: 'attention',
        titre: 'Forte utilisation de la climatisation',
        texte: 'La climatisation représente ' + F.pourcent(eClim / b.etotal) + ' de votre consommation journalière (' +
          F.kwh(eClim) + '). Quelques habitudes peuvent limiter ce poste : température de consigne autour de 25 à 26 °C, ' +
          'portes et fenêtres fermées, filtres propres, et utilisation de préférence en journée, quand les panneaux produisent.'
      });
    }

    // 3. Moteurs et compresseurs : pointes de démarrage
    var moteurs = paires.filter(function (x) { return x.a.demarrage; });
    if (moteurs.length) {
      R.push({
        niveau: 'attention',
        titre: 'Appareils à fort courant de démarrage',
        texte: C.listeNoms(moteurs.map(nom)) + (moteurs.length > 1 ? ' comportent' : ' comporte') +
          ' un moteur ou un compresseur. Au démarrage, ces appareils peuvent appeler pendant quelques instants une puissance ' +
          'nettement supérieure à leur puissance nominale. L’équipe SoifaSolaïR en tiendra compte lors de l’étude ; ' +
          'si possible, photographiez leur plaque signalétique.'
      });
    }

    // 4. Usages pouvant être déplacés en journée
    var deplacables = paires.filter(function (x) {
      return x.l.enuit > 0 && (x.a.deplacable || (x.l.puissanceUnitaire >= SEUILS.fortePuissance && !x.a.intermittent));
    });
    if (deplacables.length) {
      R.push({
        niveau: 'conseil',
        titre: 'Usages pouvant être déplacés en journée',
        texte: C.listeNoms(deplacables.map(nom)) + (deplacables.length > 1 ? ' fonctionnent' : ' fonctionne') +
          ' en partie la nuit. Si votre organisation le permet, les utiliser entre ' + d.debutJour + ' et ' + d.finJour +
          ', quand les panneaux produisent, réduit l’énergie à stocker dans les batteries.'
      });
    }

    // 5. Appareils de cuisson électrique
    var cuisson = paires.filter(function (x) { return x.a.cuisson; });
    if (cuisson.length) {
      var pMax = Math.max.apply(null, cuisson.map(function (x) { return x.l.puissanceUnitaire; }));
      R.push({
        niveau: 'info',
        titre: 'Cuisson électrique',
        texte: C.listeNoms(cuisson.map(nom)) + ' demande' + (cuisson.length > 1 ? 'nt' : '') +
          ' une puissance élevée (jusqu’à ' + F.watts(pMax) + ' par appareil). Ces appareils ont un impact important ' +
          'sur la puissance de l’onduleur ; leur utilisation simultanée avec d’autres gros appareils est à préciser.'
      });
    }

    // 6. Données techniques à confirmer
    var indicatives = paires.filter(function (x) { return !x.a.puissanceVerifiee; });
    if (indicatives.length) {
      var prioritaires = indicatives.slice().sort(function (x, y) { return y.l.etotal - x.l.etotal; }).slice(0, 3);
      R.push({
        niveau: 'info',
        titre: 'Données techniques à confirmer',
        texte: indicatives.length + ' appareil' + (indicatives.length > 1 ? 's utilisent' : ' utilise') +
          ' une puissance indicative. Relevez la puissance en watts (W) sur l’étiquette ou la notice, ' +
          'en priorité pour : ' + C.listeNoms(prioritaires.map(nom)) + '.'
      });
    }

    // 7. Simultanéité non renseignée
    if (b.nbSimultanes === 0 && paires.length > 1) {
      R.push({
        niveau: 'info',
        titre: 'Fonctionnement simultané non renseigné',
        texte: 'Indiquez à l’étape «\u00a0Utilisation\u00a0» les appareils qui peuvent fonctionner en même temps : ' +
          'cette information aide à estimer la puissance appelée au même moment.'
      });
    }

    // 8. Objectif du client
    var objectif = projet && projet.objectif;
    if (objectif === 'secours') {
      R.push({
        niveau: 'conseil',
        titre: 'Installation de secours',
        texte: 'Pour un secours pendant les coupures, distinguez les appareils indispensables (réfrigération, éclairage, ' +
          'Internet…) de ceux qui peuvent attendre le retour du réseau. Précisez-le dans vos informations complémentaires.'
      });
    } else if (objectif === 'autonomie') {
      R.push({
        niveau: 'info',
        titre: 'Autonomie solaire complète',
        texte: 'En autonomie complète, l’installation devra couvrir l’ensemble de vos besoins, y compris ' +
          'les jours peu ensoleillés. L’autonomie souhaitée sera un élément clé de l’étude.'
      });
    }

    // 9. Données mesurées
    var mesures = paires.filter(function (x) { return x.l.mode === 'mesure'; });
    if (mesures.length) {
      R.push({
        niveau: 'info',
        titre: 'Consommations mesurées',
        texte: 'Les consommations mesurées (' + C.listeNoms(mesures.map(nom)) + ') sont généralement plus fiables ' +
          'que les estimations par puissance et durée : elles ont été utilisées en priorité.'
      });
    }

    var ordre = { attention: 0, conseil: 1, info: 2 };
    return R.sort(function (x, y) { return ordre[x.niveau] - ordre[y.niveau]; });
  }

  return { generer: generer, SEUILS: SEUILS };
});
