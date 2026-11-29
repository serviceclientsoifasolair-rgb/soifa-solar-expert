/*
 * SOIFA SOLAR EXPERT — Module 01 : moteur de calcul énergétique.
 *
 * Fonctions pures (aucun accès au DOM), testées sous Node : tests/calcul.test.js
 *
 * Formules (voir README) :
 *   P      = Quantité × Puissance unitaire (W)
 *   Ejour  = Quantité × Puissance × Heures jour / 1000   (kWh)
 *   Enuit  = Quantité × Puissance × Heures nuit / 1000   (kWh)
 *   Etotal = Ejour + Enuit
 *   Emois  = Etotal × 30     Eannée = Etotal × 365
 *
 * Modes de calcul par appareil (un seul mode à la fois : pas de double comptage) :
 *   «\u00a0nominal\u00a0»     heures saisies = heures de fonctionnement effectif.
 *   «\u00a0coefficient\u00a0» heures saisies = heures de branchement, multipliées par
 *                   le coefficient de fonctionnement choisi par le client.
 *   «\u00a0mesure\u00a0»      consommation mesurée (kWh/jour par appareil) utilisée
 *                   telle quelle ; les heures servent seulement à la répartir
 *                   entre le jour et la nuit.
 *
 * Aucun arrondi n'est appliqué ici : seuls les affichages sont arrondis.
 */
(function (racine, fabrique) {
  'use strict';
  if (typeof module === 'object' && module.exports) {
    module.exports = fabrique(require('../commun/format.js'));
  } else {
    var S = racine.SoifaExpert = racine.SoifaExpert || {};
    S.calcul = fabrique(S.format);
  }
})(typeof self !== 'undefined' ? self : this, function (F) {
  'use strict';

  var P = F.parseNombre;

  var LIMITES = {
    quantiteMax: 999,
    puissanceMax: 100000,   // W
    kwhMesureMax: 1000,     // kWh/jour par appareil
    coefficientMin: 1,      // %
    coefficientMax: 100     // %
  };

  var PERIODES_DEFAUT = { debutJour: '06:00', finJour: '18:00' };
  var MODES = ['nominal', 'coefficient', 'mesure'];

  function minutes(hhmm) {
    var m = /^(\d{1,2}):(\d{2})$/.exec(String(hhmm || '').trim());
    if (!m) return NaN;
    var h = Number(m[1]), mi = Number(m[2]);
    if (h > 23 || mi > 59) return NaN;
    return h * 60 + mi;
  }

  /** Durées (h) de la journée et de la nuit selon les heures de début et de fin de journée. */
  function dureesPeriodes(periodes) {
    var p = periodes || PERIODES_DEFAUT;
    var d = minutes(p.debutJour), f = minutes(p.finJour);
    var base = { debutJour: p.debutJour, finJour: p.finJour };
    if (isNaN(d) || isNaN(f)) {
      return Object.assign(base, { valide: false, jour: 12, nuit: 12, erreur: 'Indiquez des heures valides (format HH:MM).' });
    }
    var jour = ((f - d + 1440) % 1440) / 60;
    if (jour === 0) {
      return Object.assign(base, { valide: false, jour: 12, nuit: 12, erreur: 'Le début et la fin de la journée doivent être différents.' });
    }
    return Object.assign(base, { valide: true, jour: jour, nuit: 24 - jour, erreur: '' });
  }

  function modeDe(a) { return MODES.indexOf(a.mode) >= 0 ? a.mode : 'nominal'; }

  function validerDuree(v, max, libellePeriode) {
    if (isNaN(v)) return 'Indiquez une durée en heures (0 si l’appareil n’est pas utilisé ' + libellePeriode + ').';
    if (v < 0) return 'La durée ne peut pas être négative.';
    if (v > max) return 'Maximum ' + F.decimal(max) + ' h ' + libellePeriode + '.';
    return '';
  }

  /**
   * Vérifie un appareil. Renvoie { valide, erreurs: {champ: message}, avertissements: {champ: message} }.
   */
  function validerAppareil(a, durees) {
    var d = durees || dureesPeriodes(PERIODES_DEFAUT);
    var e = {}, w = {};
    var mode = modeDe(a);
    var q = P(a.quantite), pw = P(a.puissance), hj = P(a.heuresJour), hn = P(a.heuresNuit);

    if (!String(a.nom || '').trim()) e.nom = 'Indiquez le nom de l’appareil.';

    if (isNaN(q)) e.quantite = 'Indiquez une quantité.';
    else if (q < 1 || q !== Math.floor(q)) e.quantite = 'La quantité doit être un nombre entier, au moins 1.';
    else if (q > LIMITES.quantiteMax) e.quantite = 'Quantité maximale : ' + LIMITES.quantiteMax + '.';

    if (isNaN(pw)) e.puissance = 'Indiquez la puissance en watts (W).';
    else if (pw <= 0) e.puissance = 'La puissance doit être supérieure à 0 W.';
    else if (pw > LIMITES.puissanceMax) e.puissance = 'Valeur trop élevée : la puissance attendue est en watts (W), maximum 100 000 W.';

    var ej = validerDuree(hj, d.jour, 'pendant la journée');
    var en = validerDuree(hn, d.nuit, 'pendant la nuit');
    if (ej) e.heuresJour = ej;
    if (en) e.heuresNuit = en;
    if (!ej && !en && hj + hn > 24) e.heuresNuit = 'Le total jour + nuit ne peut pas dépasser 24 h.';

    if (mode === 'coefficient') {
      var c = P(a.coefficient);
      if (isNaN(c)) e.coefficient = 'Indiquez le coefficient de fonctionnement (en %).';
      else if (c < LIMITES.coefficientMin || c > LIMITES.coefficientMax) e.coefficient = 'Le coefficient doit être compris entre 1 et 100 %.';
    }

    if (mode === 'mesure') {
      var m = P(a.kwhMesure);
      if (isNaN(m)) e.kwhMesure = 'Indiquez la consommation mesurée en kWh par jour.';
      else if (m <= 0) e.kwhMesure = 'La consommation mesurée doit être supérieure à 0.';
      else if (m > LIMITES.kwhMesureMax) e.kwhMesure = 'Valeur trop élevée (maximum 1 000 kWh par jour et par appareil).';
      else if (!isNaN(pw) && pw > 0 && m > pw * 24 / 1000) {
        w.kwhMesure = 'Cette valeur dépasse ce que l’appareil consommerait à pleine puissance pendant 24 h (' +
          F.kwh(pw * 24 / 1000) + ') : vérifiez la mesure ou la puissance.';
      }
    } else if (!ej && !en && hj + hn === 0) {
      w.heuresJour = 'Aucune durée d’utilisation : cet appareil ne compte pas dans la consommation.';
    }

    return { valide: Object.keys(e).length === 0, erreurs: e, avertissements: w };
  }

  /** Calcule un groupe d'appareils. Les valeurs sont nulles si l'appareil est invalide. */
  function calculerAppareil(a, durees) {
    var d = durees || dureesPeriodes(PERIODES_DEFAUT);
    var v = validerAppareil(a, d);
    var r = {
      id: a.id,
      nom: String(a.nom || '').trim(),
      categorie: a.categorie || 'autre',
      mode: modeDe(a),
      valide: v.valide,
      erreurs: v.erreurs,
      avertissements: v.avertissements,
      quantite: 0,
      puissanceUnitaire: 0,
      puissanceInstallee: 0,
      ejour: 0,
      enuit: 0,
      etotal: 0,
      heuresEffectivesJour: 0,
      heuresEffectivesNuit: 0,
      repartitionParDefaut: false
    };
    if (!v.valide) return r;

    var q = P(a.quantite), pw = P(a.puissance), hj = P(a.heuresJour), hn = P(a.heuresNuit);
    r.quantite = q;
    r.puissanceUnitaire = pw;
    r.puissanceInstallee = q * pw;

    if (r.mode === 'coefficient') {
      var c = P(a.coefficient) / 100;
      r.heuresEffectivesJour = hj * c;
      r.heuresEffectivesNuit = hn * c;
      r.ejour = q * pw * hj * c / 1000;
      r.enuit = q * pw * hn * c / 1000;
    } else if (r.mode === 'mesure') {
      var total = q * P(a.kwhMesure);
      var partJour;
      if (hj + hn > 0) {
        partJour = hj / (hj + hn);
      } else {
        partJour = d.jour / 24;
        r.repartitionParDefaut = true;
      }
      r.ejour = total * partJour;
      r.enuit = total * (1 - partJour);
    } else {
      r.heuresEffectivesJour = hj;
      r.heuresEffectivesNuit = hn;
      r.ejour = q * pw * hj / 1000;
      r.enuit = q * pw * hn / 1000;
    }
    r.etotal = r.ejour + r.enuit;
    return r;
  }

  /** Bilan complet d'une liste d'appareils. */
  function calculerBilan(appareils, periodes) {
    var liste = Array.isArray(appareils) ? appareils : [];
    var durees = dureesPeriodes(periodes);
    var b = {
      durees: durees,
      lignes: [],
      nbLignes: liste.length,
      nbAppareils: 0,
      nbInvalides: 0,
      puissanceInstallee: 0,
      ejour: 0,
      enuit: 0,
      etotal: 0,
      emois: 0,
      eannee: 0,
      puissanceSimultanee: null,
      nbSimultanes: 0,
      parCategorie: {},
      classement: []
    };
    var simultanee = 0;

    liste.forEach(function (a) {
      var l = calculerAppareil(a, durees);
      b.lignes.push(l);
      if (!l.valide) { b.nbInvalides++; return; }
      b.nbAppareils += l.quantite;
      b.puissanceInstallee += l.puissanceInstallee;
      b.ejour += l.ejour;
      b.enuit += l.enuit;
      b.parCategorie[l.categorie] = (b.parCategorie[l.categorie] || 0) + l.etotal;
      if (a.simultane) {
        simultanee += l.puissanceInstallee;
        b.nbSimultanes++;
      }
    });

    b.etotal = b.ejour + b.enuit;
    b.emois = b.etotal * 30;
    b.eannee = b.etotal * 365;
    if (b.nbSimultanes > 0) b.puissanceSimultanee = simultanee;
    b.classement = b.lignes
      .filter(function (l) { return l.valide && l.etotal > 0; })
      .sort(function (x, y) { return y.etotal - x.etotal; });
    return b;
  }

  function nomAppareil(a) { return String(a.nom || '').trim() || 'Appareil sans nom'; }

  function listeNoms(noms) {
    var uniques = noms.filter(function (n, i) { return noms.indexOf(n) === i; });
    if (uniques.length <= 1) return uniques.join('');
    return uniques.slice(0, -1).join(', ') + ' et ' + uniques[uniques.length - 1];
  }

  /**
   * Hypothèses réellement utilisées par le calcul, pour le résultat et le récapitulatif.
   * Renvoie une liste de phrases.
   */
  function listerHypotheses(appareils, bilan) {
    var liste = Array.isArray(appareils) ? appareils : [];
    var b = bilan || calculerBilan(liste);
    var d = b.durees;
    var H = [];

    H.push('Journée de ' + d.debutJour + ' à ' + d.finJour + ' (' + F.decimal(d.jour) + ' h) et nuit de ' +
      d.finJour + ' à ' + d.debutJour + ' (' + F.decimal(d.nuit) + ' h).');

    var indicatives = [], interNominal = [], climatiseurs = false;
    liste.forEach(function (a, i) {
      var l = b.lignes[i];
      if (!l || !l.valide) return;
      var nom = nomAppareil(a);
      if (!a.puissanceVerifiee) indicatives.push(nom);
      if (a.btu || a.climatiseur) climatiseurs = true;

      if (l.mode === 'coefficient') {
        var c = P(a.coefficient);
        H.push(nom + ' : coefficient de fonctionnement de ' + F.decimal(c) + ' % appliqué à ' +
          F.heures(P(a.heuresJour) + P(a.heuresNuit)) + ' de branchement par jour (soit ' +
          F.heures(l.heuresEffectivesJour + l.heuresEffectivesNuit) + ' de fonctionnement effectif).');
      } else if (l.mode === 'mesure') {
        H.push(nom + ' : consommation mesurée de ' + F.decimal(P(a.kwhMesure)) +
          ' kWh par jour et par appareil, utilisée à la place du calcul puissance × durée' +
          (l.repartitionParDefaut
            ? ', répartie entre jour et nuit au prorata de la durée des périodes.'
            : ', répartie entre jour et nuit selon les heures indiquées.'));
      } else if (a.intermittent && l.etotal > 0) {
        interNominal.push(nom);
      }
    });

    if (indicatives.length) {
      H.push('Puissances indicatives ou non vérifiées sur l’étiquette : ' + listeNoms(indicatives) + '.');
    }
    if (interNominal.length) {
      H.push(listeNoms(interNominal) + ' : heures saisies considérées comme des heures de fonctionnement effectif du moteur ou du compresseur (et non comme des heures de branchement).');
    }
    if (climatiseurs) {
      H.push('Climatiseurs : calcul basé sur la puissance électrique absorbée (W), et non sur la puissance frigorifique exprimée en BTU.');
    }
    if (b.puissanceSimultanee !== null) {
      H.push('Puissance simultanée : somme des puissances des appareils indiqués comme pouvant fonctionner en même temps, hors pointes de démarrage.');
    }
    H.push('Consommations mensuelle et annuelle indicatives calculées sur 30 jours et 365 jours d’utilisation identique.');
    return H;
  }

  return {
    LIMITES: LIMITES,
    MODES: MODES,
    PERIODES_DEFAUT: PERIODES_DEFAUT,
    minutes: minutes,
    dureesPeriodes: dureesPeriodes,
    validerAppareil: validerAppareil,
    calculerAppareil: calculerAppareil,
    calculerBilan: calculerBilan,
    listerHypotheses: listerHypotheses,
    listeNoms: listeNoms,
    nomAppareil: nomAppareil
  };
});
