/*
 * SOIFA SOLAR EXPERT — Module 01 : récapitulatif texte et lien WhatsApp.
 *
 * Le message est du texte brut (jamais du HTML). Le lien est construit avec
 * encodeURIComponent() : accents, sauts de ligne et caractères spéciaux sont
 * encodés. Rien n'est envoyé automatiquement : le client vérifie le message
 * dans WhatsApp et appuie lui-même sur « Envoyer ».
 */
(function (racine, fabrique) {
  'use strict';
  if (typeof module === 'object' && module.exports) {
    module.exports = fabrique(require('../commun/format.js'));
  } else {
    var S = racine.SoifaExpert = racine.SoifaExpert || {};
    S.message = fabrique(S.format);
  }
})(typeof self !== 'undefined' ? self : this, function (F) {
  'use strict';

  var P = F.parseNombre;
  var NP = 'Non précisé';
  var FORMATS = ['complet', 'compact', 'minimal'];

  function texte(v) { return String(v === null || v === undefined ? '' : v).replace(/\r\n?/g, '\n').trim(); }
  function uneLigne(v) { return texte(v).replace(/\s*\n+\s*/g, ' / '); }
  function ou(v, defaut) { var t = uneLigne(v); return t || defaut; }

  function localisation(c) {
    var ile = c.ile === 'Autre localisation' ? (uneLigne(c.ileAutre) || 'Autre localisation') : uneLigne(c.ile);
    return [uneLigne(c.ville), ile].filter(Boolean).join(', ');
  }

  function blocProjet(d) {
    var c = d.client || {};
    var L = ['*MON PROJET*'];
    L.push('Nom : ' + ou(c.nom, NP));
    if (uneLigne(c.entreprise)) L.push('Entreprise : ' + uneLigne(c.entreprise));
    L.push('Téléphone : ' + ou(c.telephone, 'ce numéro WhatsApp'));
    L.push('Localisation : ' + (localisation(c) || NP));
    L.push('Type de projet : ' + ou(d.projet && d.projet.type, NP));
    L.push('Type de bâtiment : ' + ou(c.batiment, NP));
    L.push('Objectif : ' + ou(d.projet && d.projet.objectif, NP));
    L.push('Réseau électrique : ' + ou(c.reseau, NP));
    if (uneLigne(c.coupuresFrequence)) L.push('Fréquence des coupures : ' + uneLigne(c.coupuresFrequence));
    if (uneLigne(c.coupuresDuree)) L.push('Durée habituelle des coupures : ' + uneLigne(c.coupuresDuree));
    L.push('Autonomie souhaitée : ' + ou(c.autonomie, NP));
    return L;
  }

  function nomDe(a) { return uneLigne(a.nom) || 'Appareil sans nom'; }

  function blocAppareils(d, compact) {
    var b = d.bilan;
    var L = ['*MES ÉQUIPEMENTS* (' + b.nbAppareils + ' appareil' + (b.nbAppareils > 1 ? 's' : '') + ')'];
    d.appareils.forEach(function (a, i) {
      var l = b.lignes[i] || {};
      var q = P(a.quantite), p = P(a.puissance), hj = P(a.heuresJour), hn = P(a.heuresNuit);
      var conso = l.valide ? F.kwh(l.etotal) + '/jour' : 'données incomplètes';

      if (compact) {
        var detailMode = l.mode === 'coefficient' ? ' (coef. ' + F.decimal(P(a.coefficient)) + ' %)'
          : l.mode === 'mesure' ? ' (mesuré : ' + F.decimal(P(a.kwhMesure)) + ' kWh/j)' : '';
        L.push((i + 1) + '. ' + nomDe(a) + ' – ' + F.entier(q) + ' × ' + F.watts(p) + ' – jour ' + F.heures(hj) +
          ' / nuit ' + F.heures(hn) + detailMode + ' – ' + conso);
        return;
      }

      L.push((i + 1) + '. ' + nomDe(a));
      L.push('Quantité : ' + F.entier(q));
      L.push('Puissance unitaire : ' + F.watts(p) + (a.puissanceVerifiee ? ' (relevée sur l’étiquette)' : ' (indicative, à vérifier)'));
      if (a.btu) L.push('Puissance frigorifique : ' + F.entier(a.btu) + ' BTU');
      if (l.mode === 'coefficient') {
        L.push('Branchement jour : ' + F.heures(hj));
        L.push('Branchement nuit : ' + F.heures(hn));
        L.push('Coefficient de fonctionnement : ' + F.decimal(P(a.coefficient)) + ' %');
      } else {
        if (l.mode === 'mesure') L.push('Consommation mesurée : ' + F.decimal(P(a.kwhMesure)) + ' kWh/jour par appareil');
        L.push('Utilisation jour : ' + F.heures(hj));
        L.push('Utilisation nuit : ' + F.heures(hn));
      }
      if (a.simultane) L.push('Fonctionnement simultané possible : oui');
      L.push('Consommation : ' + conso);
      if (uneLigne(a.observations)) L.push('Observations : ' + uneLigne(a.observations));
      L.push('');
    });
    if (L[L.length - 1] === '') L.pop();
    return L;
  }

  function blocBilan(d) {
    var b = d.bilan, p = b.durees;
    var L = ['*MON BILAN ÉNERGÉTIQUE*'];
    L.push('Nombre d’appareils : ' + b.nbAppareils);
    L.push('Puissance totale installée : ' + F.watts(b.puissanceInstallee) + ' (' + F.kw(b.puissanceInstallee) + ')');
    if (b.puissanceSimultanee !== null) {
      L.push('Puissance simultanée estimée : ' + F.watts(b.puissanceSimultanee) + ' (' + F.kw(b.puissanceSimultanee) + ')');
    }
    L.push('Consommation journée (' + p.debutJour + '–' + p.finJour + ') : ' + F.kwh(b.ejour));
    L.push('Consommation nuit (' + p.finJour + '–' + p.debutJour + ') : ' + F.kwh(b.enuit));
    L.push('Consommation totale : ' + F.kwh(b.etotal) + '/jour');
    L.push('Consommation mensuelle indicative : ' + F.kwh(b.emois) + ' (30 jours)');
    L.push('Consommation annuelle indicative : ' + F.kwh(b.eannee) + ' (365 jours)');
    return L;
  }

  /**
   * Construit le message.
   * @param d { projet:{type, objectif}, client:{…}, appareils:[…], bilan, hypotheses:[…] }
   * @param format 'complet' | 'compact' (une ligne par appareil) | 'minimal' (sans la liste)
   */
  function construire(d, format) {
    var f = FORMATS.indexOf(format) >= 0 ? format : 'complet';
    var L = [];
    L.push('Bonjour SoifaSolaïR,');
    L.push('');
    L.push('Je souhaite obtenir une étude pour mon projet énergétique.');
    L.push('');
    L = L.concat(blocProjet(d));
    L.push('');
    if (f === 'minimal') {
      L.push('*MES ÉQUIPEMENTS*');
      L.push(d.bilan.nbAppareils + ' appareils renseignés. La liste détaillée est trop longue pour un seul lien WhatsApp : ' +
        'je vous l’envoie dans un message séparé.');
    } else {
      L = L.concat(blocAppareils(d, f === 'compact'));
    }
    L.push('');
    L = L.concat(blocBilan(d));
    L.push('');
    if (f !== 'minimal' && d.hypotheses && d.hypotheses.length) {
      L.push('*HYPOTHÈSES ET INFORMATIONS À CONFIRMER*');
      d.hypotheses.forEach(function (h) { L.push('- ' + uneLigne(h)); });
      L.push('');
    }
    L.push('*OBSERVATIONS*');
    L.push(texte(d.client && d.client.complement) || 'Aucune.');
    L.push('');
    L.push('Je souhaite être accompagné par votre équipe pour déterminer la solution adaptée.');
    L.push('');
    L.push('Merci.');
    L.push('');
    L.push('Bilan réalisé avec SOIFA SOLAR EXPERT.');
    return L.join('\n');
  }

  function lienWhatsApp(numero, message) {
    return 'https://wa.me/' + String(numero).replace(/\D/g, '') + '?text=' + encodeURIComponent(message);
  }

  /**
   * Choisit le format le plus complet dont le lien reste sous la limite.
   * Renvoie { format, message, lien, messageComplet }.
   */
  function preparer(d, numero, limite) {
    var complet = construire(d, 'complet');
    for (var i = 0; i < FORMATS.length; i++) {
      var m = i === 0 ? complet : construire(d, FORMATS[i]);
      var lien = lienWhatsApp(numero, m);
      if (lien.length <= limite || i === FORMATS.length - 1) {
        return { format: FORMATS[i], message: m, lien: lien, messageComplet: complet };
      }
    }
    return null;
  }

  return { construire: construire, lienWhatsApp: lienWhatsApp, preparer: preparer, FORMATS: FORMATS };
});
