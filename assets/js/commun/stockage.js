/*
 * SOIFA SOLAR EXPERT — sauvegarde locale (localStorage du navigateur).
 * Les données restent sur l'appareil du client ; rien n'est envoyé à un serveur.
 * Toutes les opérations sont protégées : navigation privée, stockage bloqué
 * ou plein ne doivent jamais empêcher l'application de fonctionner.
 */
(function (racine) {
  'use strict';
  var S = racine.SoifaExpert = racine.SoifaExpert || {};

  function disponible() {
    try {
      var t = '__soifa_test__';
      racine.localStorage.setItem(t, t);
      racine.localStorage.removeItem(t);
      return true;
    } catch (e) {
      return false;
    }
  }

  function charger(cle) {
    try {
      var brut = racine.localStorage.getItem(cle);
      if (!brut) return null;
      var donnees = JSON.parse(brut);
      return donnees && typeof donnees === 'object' ? donnees : null;
    } catch (e) {
      return null;
    }
  }

  function enregistrer(cle, donnees) {
    try {
      racine.localStorage.setItem(cle, JSON.stringify(donnees));
      return true;
    } catch (e) {
      return false;
    }
  }

  function effacer(cle) {
    try {
      racine.localStorage.removeItem(cle);
      return true;
    } catch (e) {
      return false;
    }
  }

  S.stockage = { disponible: disponible, charger: charger, enregistrer: enregistrer, effacer: effacer };
})(typeof self !== 'undefined' ? self : this);
