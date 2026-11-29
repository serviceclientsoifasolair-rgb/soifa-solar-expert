/*
 * SOIFA SOLAR EXPERT — lecture et affichage des nombres (français).
 * Module commun, réutilisable par les futurs modules.
 * Fonctionne dans le navigateur (window.SoifaExpert.format) et sous Node (tests).
 */
(function (racine, fabrique) {
  'use strict';
  if (typeof module === 'object' && module.exports) {
    module.exports = fabrique();
  } else {
    var S = racine.SoifaExpert = racine.SoifaExpert || {};
    S.format = fabrique();
  }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  var MOTIF_NOMBRE = /^-?(\d+(\.\d*)?|\.\d+)$/;

  /**
   * Convertit une saisie (« 1,5 », « 0.25 », 12) en nombre.
   * Renvoie NaN pour une saisie vide ou invalide.
   */
  function parseNombre(v) {
    if (typeof v === 'number') return isFinite(v) ? v : NaN;
    if (v === null || v === undefined) return NaN;
    var s = String(v).trim().replace(/[\s  ]/g, '').replace(',', '.');
    if (s === '' || !MOTIF_NOMBRE.test(s)) return NaN;
    return parseFloat(s);
  }

  function nombre(n, decimales) {
    if (!isFinite(n)) n = 0;
    var arrondi = Number(n.toFixed(decimales));
    if (arrondi === 0) arrondi = 0; // évite « -0 »
    return arrondi.toLocaleString('fr-FR', {
      minimumFractionDigits: decimales,
      maximumFractionDigits: decimales
    });
  }

  /** Nombre avec au plus 2 décimales, sans zéros inutiles (1,5 ; 0,25 ; 12). */
  function decimal(n) {
    if (!isFinite(n)) n = 0;
    var arrondi = Math.round(n * 100) / 100;
    if (arrondi === 0) arrondi = 0;
    return arrondi.toLocaleString('fr-FR', { maximumFractionDigits: 2 });
  }

  function entier(n) { return nombre(n, 0); }

  /** Énergie en kWh : 2 décimales, sans décimale au-delà de 1 000 kWh. */
  function kwh(n) {
    return nombre(n, Math.abs(n) >= 1000 ? 0 : 2) + ' kWh';
  }

  /** Puissance en W (entier). */
  function watts(n) { return nombre(n, 0) + ' W'; }

  /** Puissance en kW à partir d'une valeur en W. */
  function kw(nWatts) { return nombre(nWatts / 1000, 2) + ' kW'; }

  /** Durée décimale en texte lisible : 1,5 → « 1 h 30 », 0,25 → « 15 min ». */
  function heures(h) {
    if (!isFinite(h) || h <= 0) return '0 h';
    var minutes = Math.round(h * 60);
    var hh = Math.floor(minutes / 60);
    var mm = minutes % 60;
    if (hh === 0) return mm + ' min';
    if (mm === 0) return hh + ' h';
    return hh + ' h ' + (mm < 10 ? '0' : '') + mm;
  }

  function pourcent(fraction) { return nombre(fraction * 100, 0) + ' %'; }

  /** Valeur à afficher dans un champ de saisie (virgule décimale). */
  function saisie(v) {
    if (v === null || v === undefined) return '';
    if (typeof v === 'number') return isFinite(v) ? String(v).replace('.', ',') : '';
    return String(v);
  }

  /** Minuscules sans accents, pour la recherche. */
  function normaliser(s) {
    return String(s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
  }

  return {
    parseNombre: parseNombre,
    nombre: nombre,
    decimal: decimal,
    entier: entier,
    kwh: kwh,
    watts: watts,
    kw: kw,
    heures: heures,
    pourcent: pourcent,
    saisie: saisie,
    normaliser: normaliser
  };
});
