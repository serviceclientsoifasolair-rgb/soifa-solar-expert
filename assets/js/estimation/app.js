/*
 * SOIFA SOLAR EXPERT — Module 01 : application «\u00a0Mon bilan énergétique\u00a0».
 *
 * Parcours en 5 étapes : projet → équipements → utilisation → résultats → transmission.
 * L'état est un simple objet JavaScript, sauvegardé localement (localStorage).
 * Tout l'affichage passe par dom.h() : aucun texte saisi n'est interprété comme du HTML.
 */
(function (W, doc) {
  'use strict';

  var S = W.SoifaExpert;
  var F = S.format, C = S.calcul, CAT = S.catalogue, CONS = S.conseils, MSG = S.message;
  var D = S.dom, ST = S.stockage, CFG = S.config;
  var h = D.h, ic = D.icone, P = F.parseNombre;

  // ======================================================================
  // Référentiels
  // ======================================================================

  var ETAPES = [
    { titre: 'Votre projet', court: 'Projet',
      intro: 'Quelques questions pour comprendre votre besoin. Comptez environ 5 minutes pour l’ensemble du bilan.' },
    { titre: 'Vos équipements', court: 'Appareils',
      intro: 'Touchez les appareils que vous utilisez ou prévoyez d’utiliser. Vous préciserez ensuite leur nombre, leur puissance et leurs heures d’utilisation.' },
    { titre: 'Utilisation de vos appareils', court: 'Utilisation',
      intro: 'Pour chaque appareil, indiquez la quantité, la puissance et les heures d’utilisation le jour et la nuit. Les durées acceptent les décimales : 0,25\u00a0h = 15\u00a0minutes, 0,5\u00a0h = 30\u00a0minutes, 1,5\u00a0h = 1\u00a0heure\u00a030.' },
    { titre: 'Vos résultats énergétiques', court: 'Résultats',
      intro: 'Voici l’estimation de vos besoins électriques. Vous pouvez revenir modifier vos appareils : les résultats sont recalculés immédiatement.' },
    { titre: 'Transmission à SoifaSolaïR', court: 'Envoi',
      intro: 'Complétez vos coordonnées, vérifiez le message, puis ouvrez WhatsApp pour l’envoyer vous-même à SoifaSolaïR.' }
  ];

  var TYPES_PROJET = [
    { cle: 'maison', nom: 'Maison ou appartement', icone: 'maison' },
    { cle: 'commerce', nom: 'Commerce ou boutique', icone: 'boutique' },
    { cle: 'restaurant', nom: 'Restaurant', icone: 'restaurant' },
    { cle: 'poissonnerie', nom: 'Poissonnerie', icone: 'poisson' },
    { cle: 'atelier', nom: 'Atelier professionnel', icone: 'outil' },
    { cle: 'bureau', nom: 'Bureau', icone: 'bureau' },
    { cle: 'agricole', nom: 'Exploitation agricole', icone: 'plante' },
    { cle: 'ecole', nom: 'Établissement scolaire', icone: 'ecole' },
    { cle: 'autre', nom: 'Autre activité', icone: 'autre' }
  ];

  var OBJECTIFS = [
    { cle: 'autonomie', nom: 'Autonomie solaire complète', desc: 'Ne plus dépendre du réseau électrique', icone: 'soleil' },
    { cle: 'reduction', nom: 'Réduction de la consommation du réseau', desc: 'Produire une partie de mon électricité', icone: 'baisse' },
    { cle: 'secours', nom: 'Secours en cas de coupure électrique', desc: 'Garder le courant pendant les coupures', icone: 'eclair' },
    { cle: 'nouveau', nom: 'Nouveau bâtiment sans électricité', desc: 'Aucune alimentation électrique pour le moment', icone: 'maison' },
    { cle: 'extension', nom: 'Extension d’une installation existante', desc: 'J’ai déjà des panneaux ou des batteries', icone: 'plus' },
    { cle: 'inconnu', nom: 'Je ne sais pas encore', desc: 'Je souhaite être conseillé', icone: 'question' }
  ];

  var ILES = ['Grande Comore', 'Anjouan', 'Mohéli', 'Mayotte', 'Autre localisation'];
  var BATIMENTS = ['Maison individuelle', 'Appartement', 'Immeuble', 'Local commercial', 'Bureau', 'Atelier ou entrepôt',
    'Bâtiment agricole', 'Établissement scolaire', 'Bâtiment en construction', 'Autre'];
  var RESEAUX = ['Oui, raccordé au réseau électrique', 'Non, pas de réseau électrique', 'Raccordement prévu ou en cours'];
  var FREQUENCES = ['Rarement', 'Quelques fois par mois', 'Plusieurs fois par semaine', 'Tous les jours', 'Je ne sais pas'];
  var DUREES_COUPURE = ['Moins d’une heure', 'De 1 à 4 heures', 'De 4 à 12 heures', 'Plus de 12 heures', 'Variable'];
  var AUTONOMIES = ['Quelques heures (coupures courtes)', 'Une nuit complète', 'Environ 24 heures', 'Plusieurs jours',
    'Autonomie totale, sans réseau', 'Je ne sais pas encore'];

  var AVERTISSEMENT = [
    'Ce bilan constitue une estimation préliminaire de votre consommation électrique. Il ne remplace pas une étude technique réalisée par un professionnel.',
    'Les puissances, les conditions d’utilisation, les pointes de démarrage et les besoins d’autonomie devront être vérifiés avant tout dimensionnement définitif.'
  ];

  var CHAMPS_APPAREIL = ['nom', 'quantite', 'puissance', 'heuresJour', 'heuresNuit', 'coefficient', 'kwhMesure'];
  var CHAMPS_CLIENT_PERSONNELS = ['nom', 'entreprise', 'telephone', 'ville', 'ileAutre', 'complement'];
  var COULEUR_JOUR = '#FFD600', COULEUR_NUIT = '#075E56';

  // ======================================================================
  // État
  // ======================================================================

  function etatInitial() {
    return {
      version: 1,
      etape: 1,
      projet: { type: '', typeAutre: '', objectif: '' },
      periodes: { debutJour: C.PERIODES_DEFAUT.debutJour, finJour: C.PERIODES_DEFAUT.finJour },
      appareils: [],
      client: { nom: '', entreprise: '', telephone: '', ile: '', ileAutre: '', ville: '', batiment: '', reseau: '',
        coupuresFrequence: '', coupuresDuree: '', autonomie: '', complement: '' },
      memoriserCoordonnees: false,
      prochainId: 1,
      majLe: ''
    };
  }

  function uiInitial() {
    return { reprise: null, touches: {}, tentative3: false, tentative5: false, filtre: 'tous', recherche: '',
      minuteur: null, toastMinuteur: null };
  }

  var etat = etatInitial();
  var ui = uiInitial();

  var el = {
    etape: doc.getElementById('etape'),
    progression: doc.getElementById('progression'),
    nav: doc.getElementById('barre-nav'),
    navTotal: doc.getElementById('nav-total'),
    prec: doc.getElementById('btn-precedent'),
    suiv: doc.getElementById('btn-suivant'),
    suivTexte: doc.getElementById('btn-suivant-texte'),
    toast: doc.getElementById('toast'),
    impression: doc.getElementById('impression'),
    recommencer: doc.getElementById('btn-recommencer'),
    logo: doc.getElementById('logo'),
    logoTexte: doc.getElementById('logo-texte')
  };

  function chaine(v, max) {
    var s = typeof v === 'string' ? v : (typeof v === 'number' && isFinite(v) ? String(v) : '');
    return max ? s.slice(0, max) : s;
  }
  function valeur(v) { return typeof v === 'number' && isFinite(v) ? v : chaine(v, 20); }

  /** Normalise un appareil (création ou données restaurées : on ne fait confiance à rien). */
  function normaliserAppareil(a) {
    var m = CAT.trouver(chaine(a.cle));
    return {
      id: 0,
      cle: m.cle,
      nom: chaine(a.nom, 80),
      categorie: m.categorie,
      quantite: valeur(a.quantite),
      puissance: valeur(a.puissance),
      heuresJour: valeur(a.heuresJour),
      heuresNuit: valeur(a.heuresNuit),
      simultane: !!a.simultane,
      observations: chaine(a.observations, 300),
      mode: C.MODES.indexOf(a.mode) >= 0 ? a.mode : 'nominal',
      coefficient: valeur(a.coefficient),
      kwhMesure: valeur(a.kwhMesure),
      puissanceVerifiee: !!a.puissanceVerifiee,
      intermittent: m.perso ? !!a.intermittent : !!m.intermittent,
      demarrage: m.perso ? !!a.demarrage : !!m.demarrage,
      deplacable: !!m.deplacable,
      cuisson: !!m.cuisson,
      btu: m.btu || 0,
      climatiseur: CAT.estClimatiseur(m),
      perso: !!m.perso
    };
  }

  function restaurer(d) {
    if (!d || d.version !== 1) return null;
    var e = etatInitial();
    if (d.projet) {
      e.projet.type = TYPES_PROJET.some(function (t) { return t.cle === d.projet.type; }) ? d.projet.type : '';
      e.projet.typeAutre = chaine(d.projet.typeAutre, 120);
      e.projet.objectif = OBJECTIFS.some(function (o) { return o.cle === d.projet.objectif; }) ? d.projet.objectif : '';
    }
    if (d.periodes) {
      var dp = C.dureesPeriodes({ debutJour: chaine(d.periodes.debutJour), finJour: chaine(d.periodes.finJour) });
      if (dp.valide) e.periodes = { debutJour: dp.debutJour, finJour: dp.finJour };
    }
    if (Array.isArray(d.appareils)) {
      e.appareils = d.appareils.filter(function (a) { return a && typeof a === 'object'; }).slice(0, 200)
        .map(function (a, i) { var x = normaliserAppareil(a); x.id = i + 1; return x; });
    }
    e.prochainId = e.appareils.length + 1;
    if (d.client && typeof d.client === 'object') {
      Object.keys(e.client).forEach(function (k) { e.client[k] = chaine(d.client[k], k === 'complement' ? 1000 : 120); });
    }
    e.memoriserCoordonnees = !!d.memoriserCoordonnees;
    var n = Number(d.etape);
    e.etape = n >= 1 && n <= 5 ? Math.floor(n) : 1;
    e.majLe = chaine(d.majLe, 40);
    return e;
  }

  function nouvelAppareil(cle) {
    var m = CAT.trouver(cle), d = C.dureesPeriodes(etat.periodes);
    var a = normaliserAppareil({
      cle: m.cle, nom: m.nom, quantite: m.quantite || 1, puissance: m.puissance,
      heuresJour: Math.min(m.jour, d.jour), heuresNuit: Math.min(m.nuit, d.nuit),
      mode: 'nominal', coefficient: 50, kwhMesure: ''
    });
    a.id = etat.prochainId++;
    return a;
  }

  function trouverAppareil(id) {
    id = Number(id);
    for (var i = 0; i < etat.appareils.length; i++) if (etat.appareils[i].id === id) return etat.appareils[i];
    return null;
  }
  function indexAppareil(id) {
    id = Number(id);
    for (var i = 0; i < etat.appareils.length; i++) if (etat.appareils[i].id === id) return i;
    return -1;
  }
  function compte(cle) { return etat.appareils.filter(function (a) { return a.cle === cle; }).length; }
  function calculer() { return C.calculerBilan(etat.appareils, etat.periodes); }

  // ======================================================================
  // Sauvegarde locale
  // ======================================================================

  function sauvegarder() {
    if (ui.reprise) return; // ne pas écraser une estimation que le client n'a pas encore choisi de reprendre
    clearTimeout(ui.minuteur);
    ui.minuteur = setTimeout(sauvegarderMaintenant, 250);
  }

  function sauvegarderMaintenant() {
    clearTimeout(ui.minuteur);
    ui.minuteur = null;
    if (ui.reprise) return;
    var copie = JSON.parse(JSON.stringify(etat));
    copie.majLe = new Date().toISOString();
    // Données personnelles : conservées uniquement si le client l'a demandé.
    if (!etat.memoriserCoordonnees) CHAMPS_CLIENT_PERSONNELS.forEach(function (k) { copie.client[k] = ''; });
    ST.enregistrer(CFG.cleStockage, copie);
  }

  // ======================================================================
  // Libellés
  // ======================================================================

  function libelleType() {
    var t = TYPES_PROJET.filter(function (x) { return x.cle === etat.projet.type; })[0];
    if (!t) return '';
    if (t.cle === 'autre' && etat.projet.typeAutre.trim()) return 'Autre activité : ' + etat.projet.typeAutre.trim();
    return t.nom;
  }
  function libelleObjectif() {
    var o = OBJECTIFS.filter(function (x) { return x.cle === etat.projet.objectif; })[0];
    return o ? o.nom : '';
  }
  function plageJour(d) { return d.debutJour + '–' + d.finJour; }
  function plageNuit(d) { return d.finJour + '–' + d.debutJour; }
  function pluriel(n, mot) { return n + ' ' + mot + (n > 1 ? 's' : ''); }

  // ======================================================================
  // Petits composants
  // ======================================================================

  function styler(noeud, proprietes) {
    Object.keys(proprietes).forEach(function (k) { noeud.style.setProperty(k, proprietes[k]); });
    return noeud;
  }

  function alerte(type, icone, titre, texte) {
    return h('div', { class: 'alerte alerte-' + type }, ic(icone),
      h('div', null, titre ? h('strong', null, titre) : null, texte || null));
  }

  function zoneErreurs() { return h('div', { id: 'zone-erreurs', class: 'zone-erreurs' }); }

  function afficherErreur(texte, cible) {
    var z = doc.getElementById('zone-erreurs');
    if (z) {
      D.vider(z);
      z.appendChild(h('div', { class: 'alerte alerte-erreur', role: 'alert' }, ic('alerte'), h('div', null, texte)));
    }
    if (cible) {
      var parent = cible.closest('details');
      while (parent) { parent.open = true; parent = parent.parentElement && parent.parentElement.closest('details'); }
      cible.focus({ preventScroll: true });
      cible.scrollIntoView({ block: 'center', behavior: 'smooth' });
    } else if (z) {
      z.scrollIntoView({ block: 'center', behavior: 'smooth' });
    }
  }

  function effacerErreur() {
    var z = doc.getElementById('zone-erreurs');
    if (z) D.vider(z);
  }

  function toast(message) {
    el.toast.textContent = message;
    el.toast.classList.add('visible');
    clearTimeout(ui.toastMinuteur);
    ui.toastMinuteur = setTimeout(function () { el.toast.classList.remove('visible'); }, 3200);
  }

  /**
   * Fenêtre de confirmation intégrée à la page (remplace window.confirm, désactivé dans
   * certains navigateurs intégrés). action() n'est appelée que si le client confirme.
   */
  function confirmer(message, libelleOk, action) {
    var retour = doc.activeElement;
    var fermer = function () {
      doc.removeEventListener('keydown', clavier, true);
      if (fond.parentNode) fond.parentNode.removeChild(fond);
      if (retour && retour.isConnected && retour.focus) retour.focus({ preventScroll: true });
    };
    var clavier = function (e) {
      if (e.key === 'Escape') { e.preventDefault(); fermer(); }
      if (e.key === 'Tab') { // garder le focus dans la fenêtre
        var b = [annuler, ok], i = b.indexOf(doc.activeElement);
        e.preventDefault();
        b[(i + (e.shiftKey ? -1 : 1) + b.length) % b.length].focus();
      }
    };
    var annuler = h('button', { type: 'button', class: 'btn btn-secondaire', 'data-confirmer': 'non', onclick: fermer }, 'Annuler');
    var ok = h('button', { type: 'button', class: 'btn btn-danger-plein', 'data-confirmer': 'oui',
      onclick: function () { fermer(); action(); } }, libelleOk);
    var fond = h('div', { class: 'modale-fond', onclick: function (e) { if (e.target === fond) fermer(); } },
      h('div', { class: 'modale', role: 'alertdialog', 'aria-modal': 'true', 'aria-labelledby': 'modale-texte' },
        h('p', { id: 'modale-texte', class: 'modale-texte' }, message),
        h('div', { class: 'modale-actions' }, annuler, ok)));
    doc.body.appendChild(fond);
    doc.addEventListener('keydown', clavier, true);
    annuler.focus();
  }

  function boutonEtape(n, texte, classe, icone) {
    return h('button', { type: 'button', class: 'btn ' + (classe || 'btn-secondaire'), 'data-action': 'vers-etape', 'data-etape': n },
      icone ? ic(icone) : null, texte);
  }

  // ======================================================================
  // Rendu général
  // ======================================================================

  function rendre() {
    rendreProgression();
    rendreEtape();
    rendreNav();
  }

  function rendreProgression() {
    D.vider(el.progression);
    ETAPES.forEach(function (e, i) {
      var n = i + 1;
      var statut = n < etat.etape ? 'fait' : (n === etat.etape ? 'actif' : '');
      el.progression.appendChild(h('li', { class: statut },
        h('button', {
          type: 'button', 'data-etape': n, 'aria-current': n === etat.etape ? 'step' : null,
          'aria-label': 'Étape ' + n + ' sur 5 : ' + e.titre + (n < etat.etape ? ' (complétée)' : '')
        },
        h('span', { class: 'progression-trait' }),
        h('span', { class: 'progression-label' }, h('span', { class: 'progression-num' }, n + '. '), e.court))));
    });
  }

  function rendreEtape() {
    var e = ETAPES[etat.etape - 1];
    D.vider(el.etape);
    el.etape.appendChild(h('div', { class: 'etape-entete' },
      h('p', { class: 'etape-compteur' }, 'Étape ' + etat.etape + ' sur 5'),
      h('h1', { class: 'etape-titre', id: 'titre-etape', tabindex: '-1' }, e.titre),
      h('p', { class: 'etape-intro' }, e.intro)));
    var corps = h('div', { class: 'etape-corps' });
    el.etape.appendChild(corps);
    [rendreEtape1, rendreEtape2, rendreEtape3, rendreEtape4, rendreEtape5][etat.etape - 1](corps);
    doc.title = e.titre + ' – SOIFA SOLAR EXPERT';
  }

  function rendreNav(bilan) {
    el.nav.hidden = false;
    el.prec.style.visibility = etat.etape === 1 ? 'hidden' : 'visible';
    el.suiv.hidden = etat.etape === 5;
    el.suivTexte.textContent = etat.etape === 3 ? 'Voir mon bilan' : (etat.etape === 4 ? 'Transmettre' : 'Suivant');
    D.vider(el.navTotal);
    if (etat.etape === 2) {
      var n = etat.appareils.length;
      el.navTotal.appendChild(h('b', null, n ? pluriel(n, 'appareil') : 'Aucun appareil'));
      el.navTotal.appendChild(doc.createTextNode(n > 1 ? 'sélectionnés' : 'sélectionné'));
    } else if (etat.etape >= 3 && etat.appareils.length) {
      var b = bilan || calculer();
      el.navTotal.appendChild(h('b', null, F.kwh(b.etotal) + '/jour'));
      el.navTotal.appendChild(doc.createTextNode(b.nbInvalides ? 'à compléter' : 'total estimé'));
    }
  }

  function focusTitre() {
    W.scrollTo(0, 0);
    var t = doc.getElementById('titre-etape');
    if (t) t.focus({ preventScroll: true });
  }

  // ======================================================================
  // Navigation et validation
  // ======================================================================

  function validerEtape(n, afficher) {
    if (n === 1) {
      var manque = [];
      if (!etat.projet.type) manque.push('le type de projet');
      if (!etat.projet.objectif) manque.push('votre objectif');
      if (manque.length) {
        if (afficher) {
          var nom = !etat.projet.type ? 'type' : 'objectif';
          afficherErreur('Pour continuer, choisissez ' + manque.join(' et ') + '.', el.etape.querySelector('input[name="' + nom + '"]'));
        }
        return false;
      }
    }
    if (n === 2 || n === 3 || n === 4) {
      if (!etat.appareils.length) {
        if (afficher) afficherErreur('Sélectionnez au moins un appareil pour continuer.');
        return false;
      }
    }
    if (n === 3 || n === 4) {
      var b = calculer();
      if (!b.durees.valide || b.nbInvalides) {
        if (afficher && etat.etape === 3) {
          ui.tentative3 = true;
          majEtape3();
          var noms = b.lignes.filter(function (l) { return !l.valide; })
            .map(function (l) { return l.nom || 'appareil sans nom'; });
          var texte = !b.durees.valide ? 'Vérifiez les heures de début et de fin de journée.'
            : (b.nbInvalides > 1 ? b.nbInvalides + ' appareils sont incomplets' : 'Un appareil est incomplet') +
              ' : ' + C.listeNoms(noms) + '. Les champs concernés sont signalés en rouge.';
          afficherErreur(texte, el.etape.querySelector('[aria-invalid="true"]'));
        }
        return false;
      }
    }
    if (afficher) effacerErreur();
    return true;
  }

  function allerA(n) {
    n = Math.max(1, Math.min(5, n));
    if (n === etat.etape) return;
    if (n > etat.etape) {
      for (var e = etat.etape; e < n; e++) {
        if (!validerEtape(e, false)) {
          if (e !== etat.etape) { etat.etape = e; rendre(); focusTitre(); }
          validerEtape(e, true);
          return;
        }
      }
    }
    if (ui.reprise) { ui.reprise = null; } // le client a choisi de poursuivre une nouvelle estimation
    etat.etape = n;
    sauvegarder();
    rendre();
    focusTitre();
  }

  // ======================================================================
  // Étape 1 — Projet
  // ======================================================================

  function bandeauReprise() {
    var r = ui.reprise, date = '';
    if (r.majLe) {
      var dt = new Date(r.majLe);
      if (!isNaN(dt.getTime())) {
        date = 'Dernière modification le ' + dt.toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' }) +
          ' à ' + dt.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' }) + '. ';
      }
    }
    return h('section', { class: 'alerte alerte-succes reprise', 'aria-labelledby': 'titre-reprise' },
      h('div', null,
        h('strong', { id: 'titre-reprise' }, 'Une estimation en cours a été retrouvée sur cet appareil.'),
        date + pluriel(r.appareils.length, 'appareil') + ' déjà renseigné' + (r.appareils.length > 1 ? 's' : '') + '.'),
      h('div', { class: 'actions' },
        h('button', { type: 'button', class: 'btn btn-principal', 'data-action': 'reprendre' }, 'Reprendre mon estimation'),
        h('button', { type: 'button', class: 'btn btn-secondaire', 'data-action': 'ignorer-reprise' }, 'Commencer une nouvelle estimation')));
  }

  function carteChoix(nom, item, coche) {
    var id = 'choix-' + nom + '-' + item.cle;
    return h('label', { class: 'choix', for: id },
      h('input', { class: 'choix-input', type: 'radio', name: nom, id: id, value: item.cle, checked: coche, 'data-projet': nom }),
      h('span', { class: 'choix-corps' },
        h('span', { class: 'choix-icone' }, ic(item.icone)),
        h('span', { class: 'choix-nom' }, item.nom, item.desc ? h('span', { class: 'choix-desc' }, item.desc) : null)));
  }

  function rendreEtape1(corps) {
    if (ui.reprise) corps.appendChild(bandeauReprise());
    corps.appendChild(zoneErreurs());

    corps.appendChild(h('section', { class: 'panneau' },
      h('fieldset', null,
        h('legend', { class: 'sous-titre' }, ic('maison'), 'Type de projet'),
        h('div', { class: 'grille-choix' }, TYPES_PROJET.map(function (t) { return carteChoix('type', t, etat.projet.type === t.cle); })),
        h('div', { class: 'champ-form', id: 'zone-type-autre', hidden: etat.projet.type !== 'autre' },
          h('label', { for: 'type-autre' }, 'Précisez votre activité ', h('span', { class: 'facultatif' }, '(facultatif)')),
          h('input', { type: 'text', id: 'type-autre', 'data-projet': 'typeAutre', value: etat.projet.typeAutre, maxlength: 120, autocomplete: 'off', placeholder: 'Ex. boulangerie, hôtel, salon de coiffure…' })))));

    corps.appendChild(h('section', { class: 'panneau' },
      h('fieldset', null,
        h('legend', { class: 'sous-titre' }, ic('soleil'), 'Votre objectif'),
        h('div', { class: 'grille-choix large' }, OBJECTIFS.map(function (o) { return carteChoix('objectif', o, etat.projet.objectif === o.cle); })))));

    var zoneAutre = doc.getElementById('zone-type-autre');
    if (zoneAutre) zoneAutre.style.marginTop = '14px';
  }

  // ======================================================================
  // Étape 2 — Équipements
  // ======================================================================

  function carteCatalogue(m) {
    var n = compte(m.cle);
    return h('button', {
      type: 'button', class: 'carte-appareil', 'data-action': 'basculer', 'data-cle': m.cle,
      'aria-pressed': String(n > 0), 'data-recherche': F.normaliser(m.nom + ' ' + CAT.categorie(m.categorie).nom)
    },
    h('span', { class: 'carte-appareil-icone' }, ic(m.icone)),
    h('span', { class: 'carte-appareil-nom' }, m.nom),
    h('span', { class: 'carte-appareil-p' }, '≈ ' + F.watts(m.puissance) + (m.btu ? ' électriques' : '') + ' (indicatif)'),
    h('span', { class: 'carte-appareil-nb', 'data-nb': '' }, n > 1 ? n + ' lignes' : ''),
    h('span', { class: 'carte-appareil-etat' }, ic('coche')));
  }

  function rendreEtape2(corps) {
    corps.appendChild(zoneErreurs());

    var filtres = [{ cle: 'tous', nom: 'Toutes les catégories' }].concat(CAT.CATEGORIES.filter(function (c) { return c.cle !== 'autre'; }));
    corps.appendChild(h('div', { class: 'panneau' },
      h('div', { class: 'recherche champ' },
        h('label', { for: 'recherche', class: 'visuellement-cache' }, 'Rechercher un appareil'),
        ic('loupe'),
        h('input', { type: 'search', id: 'recherche', class: 'saisie', placeholder: 'Rechercher un appareil (ex. congélateur)', value: ui.recherche, autocomplete: 'off', 'data-action': 'recherche', enterkeyhint: 'search' })),
      h('div', { class: 'filtres', role: 'group', 'aria-label': 'Filtrer par catégorie' },
        filtres.map(function (c) {
          return h('button', { type: 'button', class: 'filtre', 'data-action': 'filtre', 'data-cat': c.cle, 'aria-pressed': String(ui.filtre === c.cle) }, c.nom);
        }))));
    var filtresZone = corps.lastChild.querySelector('.filtres');
    filtresZone.style.marginTop = '12px';

    CAT.CATEGORIES.filter(function (c) { return c.cle !== 'autre'; }).forEach(function (c) {
      var pastille = styler(h('span', { class: 'categorie-pastille' }, ic(c.icone)), { background: c.couleur });
      corps.appendChild(h('section', { class: 'categorie', 'data-categorie': c.cle, 'aria-labelledby': 'cat-' + c.cle },
        h('h2', { class: 'categorie-titre', id: 'cat-' + c.cle }, pastille, c.nom),
        h('div', { class: 'grille-appareils' }, CAT.parCategorie(c.cle).map(carteCatalogue))));
    });

    var nPerso = compte('perso');
    var pastillePerso = styler(h('span', { class: 'categorie-pastille' }, ic('prise')), { background: CAT.categorie('autre').couleur });
    corps.appendChild(h('section', { class: 'categorie', 'data-categorie': 'autre', 'aria-labelledby': 'cat-autre' },
      h('h2', { class: 'categorie-titre', id: 'cat-autre' }, pastillePerso, 'Appareil non listé'),
      h('div', { class: 'grille-appareils' },
        h('button', { type: 'button', class: 'carte-appareil carte-perso', 'data-action': 'ajouter-perso', 'aria-pressed': String(nPerso > 0), 'data-perso': '' },
          h('span', { class: 'carte-appareil-icone' }, ic('plus')),
          h('span', { class: 'carte-appareil-nom' }, 'Ajouter un appareil personnalisé'),
          h('span', { class: 'carte-appareil-p' }, 'Nom libre, puissance à indiquer'),
          h('span', { class: 'carte-appareil-nb', 'data-nb': '' }, nPerso ? pluriel(nPerso, 'ajouté') : ''),
          h('span', { class: 'carte-appareil-etat' }, ic('coche'))))));

    corps.appendChild(h('p', { class: 'aucun-resultat', id: 'aucun-resultat', hidden: true },
      'Aucun appareil ne correspond à votre recherche. Utilisez «\u00a0Ajouter un appareil personnalisé\u00a0».'));
    filtrerCatalogue();
  }

  function majCatalogue() {
    el.etape.querySelectorAll('[data-action="basculer"]').forEach(function (b) {
      var n = compte(b.dataset.cle);
      b.setAttribute('aria-pressed', String(n > 0));
      b.querySelector('[data-nb]').textContent = n > 1 ? n + ' lignes' : '';
    });
    var perso = el.etape.querySelector('[data-perso]');
    if (perso) {
      var np = compte('perso');
      perso.setAttribute('aria-pressed', String(np > 0));
      perso.querySelector('[data-nb]').textContent = np ? pluriel(np, 'ajouté') : '';
    }
    rendreNav();
  }

  function filtrerCatalogue() {
    var q = F.normaliser(ui.recherche.trim());
    var visibles = 0;
    el.etape.querySelectorAll('.categorie').forEach(function (sec) {
      var cat = sec.dataset.categorie;
      var dansFiltre = ui.filtre === 'tous' || cat === ui.filtre || cat === 'autre';
      var n = 0;
      sec.querySelectorAll('[data-action="basculer"]').forEach(function (b) {
        var ok = dansFiltre && (!q || b.dataset.recherche.indexOf(q) >= 0);
        b.hidden = !ok;
        if (ok) n++;
      });
      if (cat === 'autre') { sec.hidden = false; return; }
      sec.hidden = n === 0;
      visibles += n;
    });
    var aucun = doc.getElementById('aucun-resultat');
    if (aucun) aucun.hidden = visibles > 0;
  }

  function basculerAppareil(cle) {
    var n = compte(cle);
    var appliquer = function () {
      effacerErreur();
      majCatalogue();
      sauvegarder();
    };
    if (n === 0) {
      etat.appareils.push(nouvelAppareil(cle));
      appliquer();
      return;
    }
    var retirer = function () {
      etat.appareils = etat.appareils.filter(function (a) { return a.cle !== cle; });
      appliquer();
    };
    if (n > 1) confirmer('Retirer les ' + n + ' lignes «\u00a0' + CAT.trouver(cle).nom + '\u00a0» de votre liste ?', 'Retirer', retirer);
    else retirer();
  }

  function ajouterPerso() {
    var a = nouvelAppareil('perso');
    etat.appareils.push(a);
    sauvegarder();
    effacerErreur();
    if (etat.etape === 2) {
      majCatalogue();
      toast('Appareil personnalisé ajouté : vous indiquerez son nom à l’étape suivante.');
    } else if (etat.etape === 3) {
      rerendreListe();
      var champ = el.etape.querySelector('[data-carte="' + a.id + '"] input[data-champ="nom"]');
      if (champ) { champ.focus({ preventScroll: true }); champ.scrollIntoView({ block: 'center', behavior: 'smooth' }); }
    }
  }

  // ======================================================================
  // Étape 3 — Utilisation
  // ======================================================================

  function resumePeriodes(d) {
    return 'Journée ' + plageJour(d) + ' (' + F.decimal(d.jour) + ' h) · Nuit ' + plageNuit(d) + ' (' + F.decimal(d.nuit) + ' h)';
  }

  function panneauPeriodes() {
    var d = C.dureesPeriodes(etat.periodes);
    return h('details', { class: 'panneau periodes', open: !d.valide },
      h('summary', null, ic('soleil'), 'Périodes jour et nuit',
        h('span', { class: 'periodes-resume', id: 'periodes-resume' }, d.valide ? resumePeriodes(d) : ''),
        h('span', { class: 'periodes-modifier', 'aria-hidden': 'true' }, 'Modifier')),
      h('p', { class: 'aide' }, 'Par défaut, la journée va de 06 h 00 à 18 h 00 et la nuit de 18 h 00 à 06 h 00. Adaptez ces horaires à votre situation si nécessaire.'),
      h('div', { class: 'periodes-champs' },
        h('div', { class: 'champ-form' },
          h('label', { for: 'debut-jour' }, 'Début de la journée'),
          h('input', { type: 'time', id: 'debut-jour', 'data-periode': 'debutJour', value: etat.periodes.debutJour, step: 900, 'aria-describedby': 'erreur-periodes' })),
        h('div', { class: 'champ-form' },
          h('label', { for: 'fin-jour' }, 'Fin de la journée (début de la nuit)'),
          h('input', { type: 'time', id: 'fin-jour', 'data-periode': 'finJour', value: etat.periodes.finJour, step: 900, 'aria-describedby': 'erreur-periodes' }))),
      h('p', { class: 'erreur', id: 'erreur-periodes', hidden: true }));
  }

  function champStepper(a, champ, libelle, clavier, pas) {
    var id = 'f' + a.id + '-' + champ;
    return h('div', { class: 'champ' },
      h('label', { for: id }, libelle),
      h('div', { class: 'stepper' },
        h('button', { type: 'button', class: 'stepper-btn', tabindex: '-1', 'data-action': 'pas', 'data-champ': champ, 'data-sens': '-1', 'aria-label': 'Diminuer : ' + libelle }, '−'),
        h('input', {
          type: 'text', id: id, inputmode: clavier, pattern: clavier === 'numeric' ? '[0-9]*' : null,
          autocomplete: 'off', enterkeyhint: 'next', 'data-champ': champ, value: F.saisie(a[champ]),
          'aria-describedby': id + '-aide ' + id + '-err'
        }),
        h('button', { type: 'button', class: 'stepper-btn', tabindex: '-1', 'data-action': 'pas', 'data-champ': champ, 'data-sens': '1', 'aria-label': 'Augmenter : ' + libelle }, '+')),
      h('p', { class: 'aide', id: id + '-aide', 'data-aide': champ }),
      h('p', { class: 'erreur', id: id + '-err', 'data-erreur': champ, hidden: true }));
  }

  function champSimple(a, champ, libelle, aide) {
    var id = 'f' + a.id + '-' + champ;
    return h('div', { class: 'champ avance-champ' },
      h('label', { for: id }, libelle),
      h('input', { type: 'text', id: id, inputmode: 'decimal', autocomplete: 'off', 'data-champ': champ, value: F.saisie(a[champ]), 'aria-describedby': id + '-aide ' + id + '-err' }),
      h('p', { class: 'aide', id: id + '-aide' }, aide),
      h('p', { class: 'erreur', id: id + '-err', 'data-erreur': champ, hidden: true }));
  }

  function radioMode(a, valeurMode, titre, description) {
    return h('label', { class: 'mode' },
      h('input', { type: 'radio', name: 'mode-' + a.id, value: valeurMode, checked: a.mode === valeurMode, 'data-champ': 'mode' }),
      h('span', null, h('strong', null, titre), h('small', null, description)));
  }

  function carteAppareil(a) {
    var m = CAT.trouver(a.cle), cat = CAT.categorie(a.categorie), p = 'f' + a.id + '-';
    var carte = styler(h('article', { class: 'app-carte', 'data-carte': a.id }), { '--couleur-cat': cat.couleur });
    var coefficient = a.mode === 'coefficient';

    carte.appendChild(h('div', { class: 'app-tete' },
      h('span', { class: 'app-icone' }, ic(m.icone)),
      h('div', { class: 'app-tete-texte' },
        h('label', { class: 'visuellement-cache', for: p + 'nom' }, 'Nom de l’appareil'),
        h('input', { type: 'text', class: 'app-nom', id: p + 'nom', 'data-champ': 'nom', value: a.nom, maxlength: 80, autocomplete: 'off',
          placeholder: a.perso ? 'Nom de l’appareil' : null, 'aria-describedby': p + 'nom-err' }),
        h('div', { class: 'app-cat' }, cat.nom),
        h('p', { class: 'erreur', id: p + 'nom-err', 'data-erreur': 'nom', hidden: true })),
      h('div', { class: 'app-actions' },
        h('button', { type: 'button', class: 'btn-icone', 'data-action': 'dupliquer' }, ic('dupliquer'), h('span', null, 'Dupliquer')),
        h('button', { type: 'button', class: 'btn-icone danger', 'data-action': 'supprimer' }, ic('corbeille'), h('span', null, 'Supprimer')))));

    carte.appendChild(h('div', { class: 'grille-champs' },
      champStepper(a, 'quantite', 'Quantité', 'numeric'),
      champStepper(a, 'puissance', 'Puissance unitaire (W)', 'decimal'),
      champStepper(a, 'heuresJour', coefficient ? 'Branchement le jour (h)' : 'Heures le jour', 'decimal'),
      champStepper(a, 'heuresNuit', coefficient ? 'Branchement la nuit (h)' : 'Heures la nuit', 'decimal')));

    carte.appendChild(h('p', { class: 'note-indicative', 'data-note-indicative': '', hidden: a.puissanceVerifiee },
      ic('alerte'), h('span', null, 'Puissance indicative à vérifier sur l’étiquette de votre appareil.')));

    if (a.btu) {
      carte.appendChild(h('p', { class: 'note-clim' },
        F.entier(a.btu) + ' BTU correspond à la puissance frigorifique (environ ' + F.nombre(a.btu * CAT.WATTS_PAR_BTU / 1000, 1) +
        ' kW de froid produit). Le calcul utilise la puissance électrique absorbée, en watts, indiquée sur l’étiquette : elle est nettement plus faible.'));
    } else if (a.climatiseur) {
      carte.appendChild(h('p', { class: 'note-clim' },
        'Indiquez la puissance électrique absorbée (en W, sur l’étiquette) et non la puissance frigorifique en BTU.'));
    }
    if (a.intermittent && a.mode === 'nominal') {
      carte.appendChild(h('p', { class: 'note-intermittent' },
        'Le moteur ou le compresseur de cet appareil ne tourne pas en permanence : indiquez les heures de fonctionnement réel, et non les heures de branchement. Vous pouvez aussi utiliser le mode avancé.'));
    }

    carte.appendChild(h('div', { class: 'app-options' },
      h('label', { class: 'case' },
        h('input', { type: 'checkbox', 'data-champ': 'puissanceVerifiee', checked: a.puissanceVerifiee }),
        h('span', null, 'J’ai relevé cette puissance sur l’étiquette de l’appareil')),
      h('label', { class: 'case' },
        h('input', { type: 'checkbox', 'data-champ': 'simultane', checked: a.simultane }),
        h('span', null, 'Peut fonctionner en même temps que d’autres appareils')),
      a.perso ? h('label', { class: 'case' },
        h('input', { type: 'checkbox', 'data-champ': 'moteur', checked: a.demarrage }),
        h('span', null, 'Cet appareil comporte un moteur ou un compresseur')) : null));

    carte.appendChild(h('div', { class: 'app-resultat' },
      h('span', { class: 'detail', 'data-detail': '' }), h('strong', { 'data-resultat': '' })));
    carte.appendChild(h('p', { class: 'avert', 'data-avert': '' }));

    carte.appendChild(h('details', { class: 'avance', open: a.mode !== 'nominal' },
      h('summary', null, 'Mode avancé : fonctionnement intermittent ou consommation mesurée'),
      h('div', { class: 'avance-corps' },
        h('p', { class: 'aide' }, 'Utile pour les réfrigérateurs, congélateurs, climatiseurs et moteurs. Un seul mode est utilisé à la fois et aucun coefficient n’est appliqué automatiquement.'),
        radioMode(a, 'nominal', 'Calcul standard', 'Puissance × heures de fonctionnement effectif.'),
        radioMode(a, 'coefficient', 'Coefficient de fonctionnement', 'Heures de branchement × part du temps pendant laquelle l’appareil tourne réellement.'),
        coefficient ? champSimple(a, 'coefficient', 'Coefficient de fonctionnement (%)', 'Exemple : 40 % si le compresseur tourne environ 4 minutes sur 10.') : null,
        radioMode(a, 'mesure', 'Consommation mesurée', 'Valeur relevée avec un wattmètre ou un compteur, ou sur l’étiquette énergie (kWh par an ÷ 365).'),
        a.mode === 'mesure' ? champSimple(a, 'kwhMesure', 'Consommation mesurée par appareil (kWh/jour)', 'Elle remplace le calcul puissance × durée. Les heures servent uniquement à répartir cette consommation entre le jour et la nuit.') : null)));

    carte.appendChild(h('details', { class: 'observations', open: !!a.observations },
      h('summary', null, 'Observations (facultatif)'),
      h('div', { class: 'champ' },
        h('label', { for: p + 'obs', class: 'visuellement-cache' }, 'Observations sur cet appareil'),
        h('textarea', { id: p + 'obs', 'data-champ': 'observations', maxlength: 300, rows: 3, value: a.observations,
          placeholder: 'Ex. utilisé surtout le week-end, modèle ancien, appareil indispensable pendant les coupures…' }))));
    return carte;
  }

  function rendreEtape3(corps) {
    corps.appendChild(zoneErreurs());
    corps.appendChild(panneauPeriodes());
    if (!etat.appareils.length) {
      corps.appendChild(h('div', { class: 'panneau' },
        alerte('info', 'info', 'Aucun appareil sélectionné.', ' Choisissez d’abord vos appareils dans le catalogue.'),
        h('div', { class: 'actions' }, boutonEtape(2, 'Choisir mes appareils', 'btn-principal'))));
      corps.lastChild.querySelector('.actions').style.marginTop = '14px';
      return;
    }
    corps.appendChild(alerte('info', 'info', 'Puissance indicative à vérifier sur l’étiquette de votre appareil.',
      'Les valeurs proposées sont des moyennes courantes, pas des caractéristiques certifiées. Ajustez-les si vous connaissez vos appareils : le résultat se met à jour immédiatement.'));
    var liste = h('div', { class: 'liste-appareils', id: 'liste-appareils' });
    etat.appareils.forEach(function (a) { liste.appendChild(carteAppareil(a)); });
    corps.appendChild(liste);
    corps.appendChild(h('div', { class: 'ajout-rapide' },
      boutonEtape(2, 'Ajouter des appareils du catalogue', 'btn-secondaire', 'plus'),
      h('button', { type: 'button', class: 'btn btn-secondaire', 'data-action': 'ajouter-perso' }, ic('plus'), 'Ajouter un appareil personnalisé')));
    majEtape3();
  }

  function rerendreListe() {
    var liste = doc.getElementById('liste-appareils');
    if (!liste || !etat.appareils.length) { rendreEtape(); rendreNav(); return; }
    D.vider(liste);
    etat.appareils.forEach(function (a) { liste.appendChild(carteAppareil(a)); });
    majEtape3();
  }

  function remplacerCarte(a, selecteurFocus) {
    var ancienne = el.etape.querySelector('[data-carte="' + a.id + '"]');
    if (!ancienne) return;
    var nouvelle = carteAppareil(a);
    ancienne.parentNode.replaceChild(nouvelle, ancienne);
    majEtape3();
    var cible = selecteurFocus && nouvelle.querySelector(selecteurFocus);
    if (cible) cible.focus({ preventScroll: true });
  }

  function aideHeures(v, max) {
    var n = P(v);
    var debut = (!isNaN(n) && n > 0 && n <= 24) ? '= ' + F.heures(n) + ' · ' : '';
    return debut + 'max. ' + F.decimal(max) + ' h';
  }

  function majEtape3() {
    var b = calculer(), d = b.durees;
    var resume = doc.getElementById('periodes-resume');
    if (resume) resume.textContent = d.valide ? resumePeriodes(d) : '';
    var errP = doc.getElementById('erreur-periodes');
    if (errP) { errP.textContent = d.valide ? '' : d.erreur; errP.hidden = d.valide; }
    ['debut-jour', 'fin-jour'].forEach(function (id) {
      var x = doc.getElementById(id);
      if (x) x.setAttribute('aria-invalid', String(!d.valide));
    });

    etat.appareils.forEach(function (a, i) {
      var l = b.lignes[i];
      var carte = el.etape.querySelector('[data-carte="' + a.id + '"]');
      if (!carte) return;
      var erreursVisibles = false;
      CHAMPS_APPAREIL.forEach(function (ch) {
        var visible = l.erreurs[ch] && (ui.tentative3 || ui.touches[a.id + ':' + ch]);
        var msg = visible ? l.erreurs[ch] : '';
        if (msg) erreursVisibles = true;
        var champ = carte.querySelector('input[data-champ="' + ch + '"]');
        var err = carte.querySelector('[data-erreur="' + ch + '"]');
        if (champ) champ.setAttribute('aria-invalid', msg ? 'true' : 'false');
        if (err) { err.textContent = msg; err.hidden = !msg; }
      });

      var aj = carte.querySelector('[data-aide="heuresJour"]');
      var an = carte.querySelector('[data-aide="heuresNuit"]');
      var ap = carte.querySelector('[data-aide="puissance"]');
      var aq = carte.querySelector('[data-aide="quantite"]');
      if (aj) aj.textContent = aideHeures(a.heuresJour, d.jour);
      if (an) an.textContent = aideHeures(a.heuresNuit, d.nuit);
      if (ap) ap.textContent = l.valide ? '= ' + F.kw(l.puissanceUnitaire) : '';
      if (aq) aq.textContent = l.valide && l.quantite > 1 ? 'Total : ' + F.watts(l.puissanceInstallee) : '';

      var detail = carte.querySelector('[data-detail]'), resultat = carte.querySelector('[data-resultat]');
      if (l.valide) {
        detail.textContent = 'Jour ' + F.kwh(l.ejour) + ' · Nuit ' + F.kwh(l.enuit) +
          (l.mode === 'coefficient' ? ' · coefficient ' + F.decimal(P(a.coefficient)) + ' %' : '') +
          (l.mode === 'mesure' ? ' · consommation mesurée' : '');
        resultat.textContent = F.kwh(l.etotal) + '/jour';
      } else {
        detail.textContent = 'Complétez les champs signalés pour calculer la consommation.';
        resultat.textContent = '';
      }
      carte.classList.toggle('invalide', erreursVisibles);
      var w = l.avertissements;
      carte.querySelector('[data-avert]').textContent = Object.keys(w).map(function (k) { return w[k]; }).join(' ');

      var nom = C.nomAppareil(a);
      carte.querySelector('[data-action="dupliquer"]').setAttribute('aria-label', 'Dupliquer : ' + nom);
      carte.querySelector('[data-action="supprimer"]').setAttribute('aria-label', 'Supprimer : ' + nom);
    });
    rendreNav(b);
  }

  function pas(bouton) {
    var carte = bouton.closest('[data-carte]');
    var a = carte && trouverAppareil(carte.dataset.carte);
    if (!a) return;
    var ch = bouton.dataset.champ, sens = Number(bouton.dataset.sens);
    var v = P(a[ch]);
    if (isNaN(v)) v = 0;
    var d = C.dureesPeriodes(etat.periodes);
    var increment, min, max;
    if (ch === 'quantite') { increment = 1; min = 1; max = C.LIMITES.quantiteMax; }
    else if (ch === 'puissance') {
      increment = (sens < 0 ? v <= 100 : v < 100) ? 5 : ((sens < 0 ? v <= 1000 : v < 1000) ? 10 : 50);
      min = 5; max = C.LIMITES.puissanceMax;
    } else { increment = 0.5; min = 0; max = ch === 'heuresJour' ? d.jour : d.nuit; }
    var nv = Math.round((v + sens * increment) * 100) / 100;
    nv = Math.min(max, Math.max(min, nv));
    a[ch] = nv;
    var champ = carte.querySelector('input[data-champ="' + ch + '"]');
    if (champ) champ.value = F.saisie(nv);
    ui.touches[a.id + ':' + ch] = true;
    majEtape3();
    sauvegarder();
  }

  function dupliquer(id) {
    var i = indexAppareil(id);
    if (i < 0) return;
    var copie = JSON.parse(JSON.stringify(etat.appareils[i]));
    copie.id = etat.prochainId++;
    copie.nom = (C.nomAppareil(copie) + ' (copie)').slice(0, 80);
    etat.appareils.splice(i + 1, 0, copie);
    sauvegarder();
    rerendreListe();
    var champ = el.etape.querySelector('[data-carte="' + copie.id + '"] input[data-champ="nom"]');
    if (champ) { champ.focus({ preventScroll: true }); champ.scrollIntoView({ block: 'center', behavior: 'smooth' }); }
    toast('Appareil dupliqué : vous pouvez modifier la copie.');
  }

  function supprimer(id) {
    var i = indexAppareil(id);
    if (i < 0) return;
    var nom = C.nomAppareil(etat.appareils[i]);
    confirmer('Supprimer «\u00a0' + nom + '\u00a0» de votre liste ?', 'Supprimer', function () { supprimerConfirme(id, nom); });
  }

  function supprimerConfirme(id, nom) {
    var i = indexAppareil(id);
    if (i < 0) return;
    etat.appareils.splice(i, 1);
    sauvegarder();
    rerendreListe();
    var suivant = etat.appareils[Math.min(i, etat.appareils.length - 1)];
    var cible = suivant ? el.etape.querySelector('[data-carte="' + suivant.id + '"] input[data-champ="nom"]') : doc.getElementById('titre-etape');
    if (cible) cible.focus({ preventScroll: true });
    toast('«\u00a0' + nom + '\u00a0» a été supprimé.');
  }

  // ======================================================================
  // Étape 4 — Résultats
  // ======================================================================

  function partiesKwh(n) {
    var t = F.kwh(n);
    return [t.replace(/ kWh$/, ''), 'kWh'];
  }

  function tuile(classe, icone, libelle, valeurTexte, unite, sous) {
    return h('div', { class: 'tuile' + (classe ? ' tuile-' + classe : '') },
      h('p', { class: 'tuile-label' }, icone ? ic(icone) : null, libelle),
      h('p', { class: 'tuile-valeur' }, valeurTexte, unite ? [' ', h('small', null, unite)] : null),
      sous ? h('p', { class: 'tuile-sous' }, sous) : null);
  }

  function donut(jour, nuit) {
    var total = jour + nuit, r = 52, c = 2 * Math.PI * r, fj = total > 0 ? jour / total : 0;
    var s = D.svg('svg', { viewBox: '0 0 140 140', class: 'donut', role: 'img',
      'aria-label': 'Répartition de la consommation : ' + F.pourcent(fj) + ' le jour et ' + F.pourcent(total > 0 ? 1 - fj : 0) + ' la nuit' });
    s.appendChild(D.svg('circle', { cx: 70, cy: 70, r: r, fill: 'none', stroke: '#EEF1F5', 'stroke-width': 20 }));
    if (total > 0) {
      if (fj > 0) s.appendChild(D.svg('circle', { cx: 70, cy: 70, r: r, fill: 'none', stroke: COULEUR_JOUR, 'stroke-width': 20,
        'stroke-dasharray': (fj * c) + ' ' + c, transform: 'rotate(-90 70 70)' }));
      if (fj < 1) s.appendChild(D.svg('circle', { cx: 70, cy: 70, r: r, fill: 'none', stroke: COULEUR_NUIT, 'stroke-width': 20,
        'stroke-dasharray': ((1 - fj) * c) + ' ' + c, 'stroke-dashoffset': -(fj * c), transform: 'rotate(-90 70 70)' }));
    }
    s.appendChild(D.svg('text', { x: 70, y: 70, 'text-anchor': 'middle', class: 'donut-centre' }, F.kwh(total)));
    s.appendChild(D.svg('text', { x: 70, y: 86, 'text-anchor': 'middle', class: 'donut-sous' }, 'par jour'));
    return s;
  }

  function ligneLegende(couleur, libelle, valeurTexte, part) {
    return h('li', null,
      styler(h('span', { class: 'legende-pastille' }), { background: couleur }),
      h('span', null, libelle),
      h('span', { class: 'legende-valeur' }, valeurTexte),
      h('span', { class: 'legende-pct' }, part));
  }

  function rendreBilanIncomplet(corps) {
    corps.appendChild(h('div', { class: 'panneau' },
      alerte('attention', 'alerte', 'Votre liste d’appareils est incomplète.',
        ' Complétez les informations de vos appareils pour obtenir votre bilan.'),
      h('div', { class: 'actions' }, boutonEtape(etat.appareils.length ? 3 : 2, etat.appareils.length ? 'Compléter mes appareils' : 'Choisir mes appareils', 'btn-principal'))));
    corps.lastChild.querySelector('.actions').style.marginTop = '14px';
  }

  function rendreEtape4(corps) {
    var b = calculer();
    if (!etat.appareils.length || b.nbInvalides || !b.durees.valide) { rendreBilanIncomplet(corps); return; }
    var d = b.durees;

    // Chiffres clés
    var principale = partiesKwh(b.etotal);
    var tuiles = h('section', { class: 'tuiles', 'aria-label': 'Chiffres clés de votre bilan' },
      tuile('principale', 'soleil', 'Consommation journalière totale', principale[0], 'kWh/jour',
        'Jour ' + F.kwh(b.ejour) + ' · Nuit ' + F.kwh(b.enuit)),
      tuile('jour', 'soleil', 'Consommation en journée', partiesKwh(b.ejour)[0], 'kWh', plageJour(d)),
      tuile('nuit', 'lune', 'Consommation nocturne', partiesKwh(b.enuit)[0], 'kWh', plageNuit(d)),
      tuile('', 'eclair', 'Puissance totale installée', F.entier(b.puissanceInstallee), 'W', '= ' + F.kw(b.puissanceInstallee)),
      tuile('', 'prise', 'Nombre total d’appareils', F.entier(b.nbAppareils), null, pluriel(b.nbLignes, 'ligne') + ' d’équipement'),
      tuile('', null, 'Consommation mensuelle indicative', partiesKwh(b.emois)[0], 'kWh', 'sur 30 jours'),
      tuile('', null, 'Consommation annuelle indicative', partiesKwh(b.eannee)[0], 'kWh', 'sur 365 jours'),
      b.puissanceSimultanee !== null
        ? tuile('', 'eclair', 'Puissance simultanée estimée', F.entier(b.puissanceSimultanee), 'W',
          F.kw(b.puissanceSimultanee) + ' · hors pointes de démarrage')
        : null);
    corps.appendChild(tuiles);

    corps.appendChild(h('details', { class: 'unites panneau' },
      h('summary', null, 'Comprendre les unités : W, kW et kWh'),
      h('ul', null,
        h('li', null, h('strong', null, 'Watt (W) : '), 'la puissance appelée par un appareil à un instant donné.'),
        h('li', null, h('strong', null, 'Kilowatt (kW) : '), '1 kW = 1 000 W.'),
        h('li', null, h('strong', null, 'Kilowattheure (kWh) : '), 'l’énergie consommée sur une durée. Un appareil de 1 000 W utilisé pendant 1 heure consomme 1 kWh.'),
        h('li', null, h('strong', null, 'Puissance installée : '), 'somme des puissances de tous vos appareils. Elle ne correspond pas forcément à ce qui fonctionne en même temps.'))));

    // Graphiques
    var graph = h('div', { class: 'graphiques' });
    graph.appendChild(h('section', { class: 'panneau', 'aria-labelledby': 'titre-jn' },
      h('h2', { class: 'sous-titre', id: 'titre-jn' }, ic('soleil'), 'Jour et nuit'),
      h('div', { class: 'jour-nuit' },
        donut(b.ejour, b.enuit),
        h('ul', { class: 'legende' },
          ligneLegende(COULEUR_JOUR, 'Journée (' + plageJour(d) + ')', F.kwh(b.ejour), F.pourcent(b.etotal ? b.ejour / b.etotal : 0)),
          ligneLegende(COULEUR_NUIT, 'Nuit (' + plageNuit(d) + ')', F.kwh(b.enuit), F.pourcent(b.etotal ? b.enuit / b.etotal : 0)))),
      h('p', { class: 'aide' }, 'La consommation de nuit est couverte par des batteries : c’est un élément clé du dimensionnement.')));

    var cats = Object.keys(b.parCategorie).filter(function (k) { return b.parCategorie[k] > 0; })
      .sort(function (x, y) { return b.parCategorie[y] - b.parCategorie[x]; });
    var barreCat = h('div', { class: 'repartition-barre', role: 'img',
      'aria-label': 'Répartition par catégorie : ' + cats.map(function (k) { return CAT.categorie(k).nom + ' ' + F.pourcent(b.parCategorie[k] / b.etotal); }).join(', ') });
    cats.forEach(function (k) {
      barreCat.appendChild(styler(h('span'), { width: (b.parCategorie[k] / b.etotal * 100) + '%', background: CAT.categorie(k).couleur }));
    });
    graph.appendChild(h('section', { class: 'panneau', 'aria-labelledby': 'titre-cat' },
      h('h2', { class: 'sous-titre', id: 'titre-cat' }, ic('engrenage'), 'Répartition par catégorie'),
      b.etotal > 0 ? barreCat : null,
      h('ul', { class: 'legende' }, cats.map(function (k) {
        return ligneLegende(CAT.categorie(k).couleur, CAT.categorie(k).nom, F.kwh(b.parCategorie[k]), F.pourcent(b.parCategorie[k] / b.etotal));
      }))));

    var top = b.classement.slice(0, 8), max = top.length ? top[0].etotal : 0;
    var liste = h('ol', { class: 'classement' });
    top.forEach(function (l) {
      var barre = styler(h('div', { class: 'barre-remplie' }), { background: CAT.categorie(l.categorie).couleur });
      liste.appendChild(h('li', null,
        h('div', { class: 'classement-ligne' },
          h('span', { class: 'classement-nom' }, (l.nom || 'Appareil sans nom') + (l.quantite > 1 ? ' × ' + l.quantite : '')),
          h('span', { class: 'classement-val' }, F.kwh(l.etotal), ' ', h('small', null, F.pourcent(l.etotal / b.etotal)))),
        h('div', { class: 'barre', 'aria-hidden': 'true' }, barre)));
      W.requestAnimationFrame(function () { barre.style.width = (max ? l.etotal / max * 100 : 0) + '%'; });
    });
    graph.appendChild(h('section', { class: 'panneau large', 'aria-labelledby': 'titre-top' },
      h('h2', { class: 'sous-titre', id: 'titre-top' }, ic('baisse'), 'Appareils les plus énergivores'),
      top.length ? liste : h('p', { class: 'aide' }, 'Aucun appareil ne consomme d’énergie avec les durées indiquées.'),
      b.classement.length > top.length ? h('p', { class: 'aide' }, '+ ' + pluriel(b.classement.length - top.length, 'autre appareil') + ' de plus faible consommation.') : null));
    corps.appendChild(graph);

    // Conseils
    var conseils = CONS.generer(b, etat.appareils, etat.projet);
    var icones = { attention: 'alerte', conseil: 'conseil', info: 'info' };
    corps.appendChild(h('section', { class: 'panneau', 'aria-labelledby': 'titre-conseils' },
      h('h2', { class: 'sous-titre', id: 'titre-conseils' }, ic('conseil'), 'Nos conseils'),
      conseils.length
        ? h('ul', { class: 'conseils' }, conseils.map(function (c) {
          return h('li', { class: 'conseil conseil-' + c.niveau }, ic(icones[c.niveau]),
            h('div', null, h('p', { class: 'conseil-titre' }, c.titre), h('p', null, c.texte)));
        }))
        : h('p', { class: 'aide' }, 'Aucun point particulier n’a été détecté dans vos données.')));

    // Hypothèses
    corps.appendChild(h('section', { class: 'panneau', 'aria-labelledby': 'titre-hyp' },
      h('h2', { class: 'sous-titre', id: 'titre-hyp' }, ic('info'), 'Hypothèses et informations à confirmer'),
      h('ul', { class: 'hypotheses' }, C.listerHypotheses(etat.appareils, b).map(function (t) { return h('li', null, t); }))));

    corps.appendChild(panneauAvertissement());

    corps.appendChild(h('div', { class: 'actions' },
      boutonEtape(3, 'Modifier mes appareils', 'btn-secondaire', 'retour'),
      h('button', { type: 'button', class: 'btn btn-secondaire', 'data-action': 'copier' }, ic('copier'), 'Copier le récapitulatif'),
      h('button', { type: 'button', class: 'btn btn-secondaire', 'data-action': 'imprimer' }, ic('imprimer'), 'Imprimer ou enregistrer en PDF')));
  }

  function panneauAvertissement() {
    return h('section', { class: 'panneau avertissement', 'aria-labelledby': 'titre-avert' },
      h('h2', { class: 'sous-titre', id: 'titre-avert' }, ic('alerte'), 'Avertissement technique'),
      AVERTISSEMENT.map(function (p) { return h('p', null, p); }));
  }

  // ======================================================================
  // Étape 5 — Transmission
  // ======================================================================

  function reseauPresent() { return etat.client.reseau === RESEAUX[0]; }

  function champClient(cle, libelle, o) {
    o = o || {};
    var id = 'client-' + cle;
    var decrit = [o.aide ? id + '-aide' : null, id + '-err'].filter(Boolean).join(' ');
    var saisie;
    if (o.options) {
      saisie = h('select', { id: id, 'data-client': cle, value: etat.client[cle], 'aria-required': o.requis ? 'true' : null, 'aria-describedby': decrit },
        h('option', { value: '' }, 'Choisir…'),
        o.options.map(function (v) { return h('option', { value: v }, v); }));
    } else if (o.zone) {
      saisie = h('textarea', { id: id, 'data-client': cle, value: etat.client[cle], maxlength: 1000, rows: 4, placeholder: o.placeholder || null, 'aria-describedby': decrit });
    } else {
      saisie = h('input', { type: o.type || 'text', id: id, 'data-client': cle, value: etat.client[cle], maxlength: 120,
        autocomplete: o.autocomplete || 'off', inputmode: o.inputmode || null, placeholder: o.placeholder || null,
        'aria-required': o.requis ? 'true' : null, 'aria-describedby': decrit });
    }
    return h('div', { class: 'champ-form' + (o.pleine ? ' pleine' : ''), 'data-zone': cle, hidden: !!o.cache },
      h('label', { for: id }, libelle, o.requis ? null : [' ', h('span', { class: 'facultatif' }, '(facultatif)')]),
      saisie,
      o.aide ? h('p', { class: 'aide', id: id + '-aide' }, o.aide) : null,
      h('p', { class: 'erreur', id: id + '-err', 'data-erreur-client': cle, hidden: true }));
  }

  function erreursClient() {
    var c = etat.client, e = {};
    if (!c.nom.trim()) e.nom = 'Indiquez votre nom et votre prénom.';
    if (!c.ile) e.ile = 'Choisissez votre île ou votre localisation.';
    else if (c.ile === 'Autre localisation' && !c.ileAutre.trim()) e.ileAutre = 'Précisez votre localisation.';
    if (c.telephone.trim() && !/^\+?[0-9][0-9 ().-]{5,19}$/.test(c.telephone.trim())) {
      e.telephone = 'Numéro invalide : utilisez uniquement des chiffres, des espaces et le signe «\u00a0+\u00a0».';
    }
    return e;
  }

  function majErreursClient() {
    var e = erreursClient();
    el.etape.querySelectorAll('[data-erreur-client]').forEach(function (p) {
      var cle = p.dataset.erreurClient;
      var msg = e[cle] && (ui.tentative5 || ui.touches['client:' + cle]) ? e[cle] : '';
      p.textContent = msg;
      p.hidden = !msg;
      var champ = doc.getElementById('client-' + cle);
      if (champ) champ.setAttribute('aria-invalid', msg ? 'true' : 'false');
    });
    return e;
  }

  function preparerMessage() {
    var b = calculer();
    return MSG.preparer({
      projet: { type: libelleType(), objectif: libelleObjectif() },
      client: etat.client,
      appareils: etat.appareils,
      bilan: b,
      hypotheses: C.listerHypotheses(etat.appareils, b)
    }, CFG.whatsapp, CFG.longueurMaxLien);
  }

  function rendreEtape5(corps) {
    var b = calculer();
    if (!etat.appareils.length || b.nbInvalides || !b.durees.valide) { rendreBilanIncomplet(corps); return; }
    corps.appendChild(zoneErreurs());

    corps.appendChild(h('form', { class: 'panneau', id: 'form-client', novalidate: true, 'aria-labelledby': 'titre-coord' },
      h('h2', { class: 'sous-titre', id: 'titre-coord' }, ic('maison'), 'Vos coordonnées'),
      h('div', { class: 'grille-form' },
        champClient('nom', 'Nom et prénom', { requis: true, autocomplete: 'name' }),
        champClient('entreprise', 'Nom de l’entreprise', { autocomplete: 'organization', aide: 'Si applicable.' }),
        champClient('telephone', 'Numéro de téléphone', { type: 'tel', autocomplete: 'tel', inputmode: 'tel', placeholder: '+269 …', aide: 'Si différent de votre numéro WhatsApp.' }),
        champClient('ile', 'Île ou localisation', { requis: true, options: ILES }),
        champClient('ileAutre', 'Précisez la localisation', { requis: true, cache: etat.client.ile !== 'Autre localisation' }),
        champClient('ville', 'Ville ou village', { autocomplete: 'address-level2' }),
        h('h3', { class: 'groupe-titre' }, 'Votre situation électrique'),
        champClient('batiment', 'Type de bâtiment', { options: BATIMENTS }),
        champClient('reseau', 'Présence du réseau électrique', { options: RESEAUX }),
        champClient('coupuresFrequence', 'Fréquence des coupures', { options: FREQUENCES, cache: !reseauPresent() }),
        champClient('coupuresDuree', 'Durée habituelle des coupures', { options: DUREES_COUPURE, cache: !reseauPresent() }),
        champClient('autonomie', 'Autonomie souhaitée', { options: AUTONOMIES }),
        champClient('complement', 'Informations complémentaires', { zone: true, pleine: true,
          placeholder: 'Ex. appareils prioritaires pendant les coupures, type de toiture, délai souhaité…' })),
      h('div', { class: 'confidentialite' }, ic('cadenas'),
        h('p', null, 'Vos informations restent sur cet appareil. Rien n’est transmis tant que vous n’ouvrez pas WhatsApp, et c’est vous qui appuyez sur «\u00a0Envoyer\u00a0».')),
      h('label', { class: 'case' },
        h('input', { type: 'checkbox', 'data-action': 'memoriser', checked: etat.memoriserCoordonnees }),
        h('span', null, 'Mémoriser mes coordonnées sur cet appareil pour une prochaine visite (facultatif)'))));
    var form = doc.getElementById('form-client');
    form.querySelector('.confidentialite').style.marginTop = '16px';
    form.querySelector('.sous-titre + .grille-form').style.marginTop = '4px';

    var prep = preparerMessage();
    corps.appendChild(h('section', { class: 'panneau envoi', 'aria-labelledby': 'titre-envoi' },
      h('h2', { class: 'sous-titre', id: 'titre-envoi' }, ic('whatsapp'), 'Votre message à SoifaSolaïR'),
      h('details', { class: 'apercu', open: true },
        h('summary', null, 'Aperçu du message WhatsApp'),
        h('pre', { class: 'message-apercu', id: 'message-apercu', tabindex: '0', 'aria-label': 'Aperçu du message' }, prep.message)),
      h('div', { id: 'note-format' }),
      h('a', { class: 'btn btn-whatsapp btn-bloc', id: 'lien-whatsapp', href: prep.lien, target: '_blank', rel: 'noopener noreferrer', 'data-action': 'whatsapp' },
        ic('whatsapp'), 'Envoyer à SoifaSolaïR sur WhatsApp'),
      h('p', { class: 'envoi-note', id: 'envoi-note', 'aria-live': 'polite' },
        'WhatsApp ou WhatsApp Web s’ouvre avec ce message pré-rempli, adressé au ' + CFG.whatsappAffiche +
        '. Vérifiez-le, puis appuyez vous-même sur «\u00a0Envoyer\u00a0» : rien n’est envoyé automatiquement.'),
      h('div', { class: 'actions' },
        h('button', { type: 'button', class: 'btn btn-secondaire', 'data-action': 'copier' }, ic('copier'), 'Copier le récapitulatif complet'),
        h('button', { type: 'button', class: 'btn btn-secondaire', 'data-action': 'imprimer' }, ic('imprimer'), 'Imprimer ou enregistrer en PDF'),
        h('button', { type: 'button', class: 'btn btn-danger', 'data-action': 'effacer-tout' }, ic('corbeille'), 'Effacer mes données de cet appareil'))));
    majEtape5(prep);
  }

  function majEtape5(prepare) {
    var prep = prepare || preparerMessage();
    var pre = doc.getElementById('message-apercu');
    if (pre) pre.textContent = prep.message;
    var lien = doc.getElementById('lien-whatsapp');
    if (lien) lien.href = prep.lien;
    var note = doc.getElementById('note-format');
    if (note) {
      D.vider(note);
      if (prep.format === 'compact') {
        note.appendChild(alerte('attention', 'info', 'Liste longue : message condensé.',
          ' Le message WhatsApp présente chaque appareil sur une ligne. Le détail complet peut être copié avec «\u00a0Copier le récapitulatif complet\u00a0».'));
      } else if (prep.format === 'minimal') {
        note.appendChild(alerte('attention', 'alerte', 'Liste trop longue pour un seul lien WhatsApp.',
          ' Le message contient votre projet et votre bilan. Après l’avoir envoyé, copiez le récapitulatif complet et collez-le dans un second message WhatsApp.'));
      }
    }
    majErreursClient();
    return prep;
  }

  function majConditionsClient() {
    var c = etat.client;
    if (!reseauPresent()) { c.coupuresFrequence = ''; c.coupuresDuree = ''; }
    if (c.ile !== 'Autre localisation') c.ileAutre = '';
    [['ileAutre', c.ile === 'Autre localisation'], ['coupuresFrequence', reseauPresent()], ['coupuresDuree', reseauPresent()]]
      .forEach(function (x) {
        var zone = el.etape.querySelector('[data-zone="' + x[0] + '"]');
        if (!zone) return;
        zone.hidden = !x[1];
        if (!x[1]) { var champ = zone.querySelector('input, select'); if (champ) champ.value = ''; }
      });
  }

  function clicWhatsApp(e) {
    ui.tentative5 = true;
    var erreurs = majErreursClient();
    var cles = Object.keys(erreurs);
    if (cles.length) {
      e.preventDefault();
      afficherErreur('Avant l’envoi, complétez : ' + cles.map(function (k) {
        return { nom: 'votre nom', ile: 'votre île', ileAutre: 'votre localisation', telephone: 'le numéro de téléphone' }[k];
      }).join(', ') + '.', doc.getElementById('client-' + cles[0]));
      return;
    }
    var prep = majEtape5();
    e.currentTarget.href = prep.lien; // lien toujours à jour au moment du clic
    sauvegarderMaintenant();
    var note = doc.getElementById('envoi-note');
    if (note) {
      note.textContent = 'WhatsApp a été ouvert dans un nouvel onglet ou dans l’application. Vérifiez le message puis appuyez sur «\u00a0Envoyer\u00a0» dans WhatsApp. ' +
        'Si rien ne s’est ouvert, copiez le récapitulatif et envoyez-le au ' + CFG.whatsappAffiche + '.';
    }
  }

  // ======================================================================
  // Copie, impression, réinitialisation
  // ======================================================================

  function copierSecours(texte) {
    var zone = h('textarea', { readonly: true, 'aria-hidden': 'true' });
    zone.value = texte;
    styler(zone, { position: 'fixed', top: '-1000px', left: '0', opacity: '0' });
    doc.body.appendChild(zone);
    zone.select();
    var ok = false;
    try { ok = doc.execCommand('copy'); } catch (err) { ok = false; }
    doc.body.removeChild(zone);
    return ok;
  }

  function copier(texte) {
    if (W.navigator.clipboard && W.isSecureContext) {
      return W.navigator.clipboard.writeText(texte).then(function () { return true; }, function () { return copierSecours(texte); });
    }
    return Promise.resolve(copierSecours(texte));
  }

  function copierRecapitulatif() {
    copier(preparerMessage().messageComplet).then(function (ok) {
      toast(ok ? 'Récapitulatif copié : vous pouvez le coller dans un message.'
        : 'Copie automatique indisponible : sélectionnez le texte de l’aperçu pour le copier.');
    });
  }

  function remplirImpression() {
    var z = el.impression;
    D.vider(z);
    var b = calculer(), d = b.durees, c = etat.client;
    var date = new Date().toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' });
    var logoOk = el.logo && !el.logo.hidden && el.logo.naturalWidth > 0;

    z.appendChild(h('div', { class: 'imp-entete' },
      h('div', null, h('p', { class: 'imp-titre' }, 'Mon bilan énergétique'), h('p', { class: 'imp-date' }, 'SOIFA SOLAR EXPERT · ' + date)),
      logoOk ? h('img', { src: el.logo.getAttribute('src'), alt: 'SoifaSolaïR' }) : h('span', { class: 'imp-marque' }, 'SoifaSolaïR')));

    var lignesProjet = [
      ['Nom', c.nom], ['Entreprise', c.entreprise], ['Téléphone', c.telephone],
      ['Localisation', [c.ville, c.ile === 'Autre localisation' ? c.ileAutre : c.ile].filter(function (x) { return x && x.trim(); }).join(', ')],
      ['Type de projet', libelleType()], ['Objectif', libelleObjectif()], ['Type de bâtiment', c.batiment],
      ['Réseau électrique', c.reseau], ['Fréquence des coupures', c.coupuresFrequence], ['Durée des coupures', c.coupuresDuree],
      ['Autonomie souhaitée', c.autonomie]
    ].filter(function (x) { return x[1] && String(x[1]).trim(); });
    if (lignesProjet.length) {
      z.appendChild(h('h2', null, 'Mon projet'));
      z.appendChild(h('table', null, h('tbody', null, lignesProjet.map(function (x) { return h('tr', null, h('th', null, x[0]), h('td', null, x[1])); }))));
    }

    if (etat.appareils.length) {
      z.appendChild(h('h2', null, 'Mes équipements'));
      z.appendChild(h('table', null,
        h('thead', null, h('tr', null, h('th', null, 'Appareil'), h('th', { class: 'n' }, 'Qté'), h('th', { class: 'n' }, 'Puissance unitaire'),
          h('th', { class: 'n' }, 'Jour'), h('th', { class: 'n' }, 'Nuit'), h('th', { class: 'n' }, 'kWh/jour'))),
        h('tbody', null, etat.appareils.map(function (a, i) {
          var l = b.lignes[i];
          var note = [a.puissanceVerifiee ? '' : 'puissance indicative',
            l.mode === 'coefficient' ? 'coefficient ' + F.decimal(P(a.coefficient)) + ' %' : '',
            l.mode === 'mesure' ? 'mesuré : ' + F.decimal(P(a.kwhMesure)) + ' kWh/j' : '',
            a.simultane ? 'simultané' : '', a.observations.trim()].filter(Boolean).join(' · ');
          return h('tr', null,
            h('td', null, C.nomAppareil(a), note ? h('div', { class: 'imp-date' }, note) : null),
            h('td', { class: 'n' }, F.saisie(a.quantite)),
            h('td', { class: 'n' }, l.valide ? F.watts(l.puissanceUnitaire) : '—'),
            h('td', { class: 'n' }, F.heures(P(a.heuresJour))),
            h('td', { class: 'n' }, F.heures(P(a.heuresNuit))),
            h('td', { class: 'n' }, l.valide ? F.kwh(l.etotal).replace(' kWh', '') : 'à compléter'));
        }))));

      z.appendChild(h('h2', null, 'Mon bilan énergétique'));
      var totaux = [
        ['Consommation totale', F.kwh(b.etotal) + '/jour'], ['Journée (' + plageJour(d) + ')', F.kwh(b.ejour)],
        ['Nuit (' + plageNuit(d) + ')', F.kwh(b.enuit)], ['Puissance installée', F.watts(b.puissanceInstallee)],
        ['Mensuelle indicative', F.kwh(b.emois)], ['Annuelle indicative', F.kwh(b.eannee)], ['Nombre d’appareils', String(b.nbAppareils)]
      ];
      if (b.puissanceSimultanee !== null) totaux.push(['Puissance simultanée', F.watts(b.puissanceSimultanee)]);
      z.appendChild(h('div', { class: 'imp-totaux' }, totaux.map(function (t) { return h('div', null, h('span', null, t[0]), h('b', null, t[1])); })));

      var conseils = CONS.generer(b, etat.appareils, etat.projet);
      if (conseils.length) {
        z.appendChild(h('h2', null, 'Conseils'));
        z.appendChild(h('ul', null, conseils.map(function (x) { return h('li', null, h('strong', null, x.titre + ' : '), x.texte); })));
      }
      z.appendChild(h('h2', null, 'Hypothèses et informations à confirmer'));
      z.appendChild(h('ul', null, C.listerHypotheses(etat.appareils, b).map(function (t) { return h('li', null, t); })));
    }
    if (c.complement.trim()) {
      z.appendChild(h('h2', null, 'Observations'));
      z.appendChild(h('p', null, c.complement.trim()));
    }
    z.appendChild(h('div', { class: 'imp-avert' }, h('strong', null, 'Avertissement technique. '), AVERTISSEMENT.join(' ')));
    z.appendChild(h('p', { class: 'imp-pied' }, CFG.entreprise + ' — ' + CFG.slogan + ' — WhatsApp : ' + CFG.whatsappAffiche));
  }

  function imprimer() {
    remplirImpression();
    W.print();
  }

  function recommencer() {
    confirmer('Effacer toute votre estimation et recommencer ? Les informations enregistrées sur cet appareil seront supprimées.',
      'Tout effacer', effacerTout);
  }

  function effacerTout() {
    clearTimeout(ui.minuteur);
    ST.effacer(CFG.cleStockage);
    etat = etatInitial();
    ui = uiInitial();
    rendre();
    focusTitre();
    toast('Estimation effacée de cet appareil.');
  }

  // ======================================================================
  // Événements
  // ======================================================================

  function idCarte(noeud) {
    var carte = noeud.closest('[data-carte]');
    return carte ? carte.dataset.carte : null;
  }

  function surClic(e) {
    var cible = e.target.closest('[data-action]');
    if (!cible || !el.etape.contains(cible)) return;
    switch (cible.dataset.action) {
      case 'reprendre':
        etat = ui.reprise;
        ui.reprise = null;
        rendre();
        focusTitre();
        toast('Estimation reprise.');
        break;
      case 'ignorer-reprise':
        ST.effacer(CFG.cleStockage);
        ui.reprise = null;
        rendre();
        focusTitre();
        break;
      case 'basculer': basculerAppareil(cible.dataset.cle); break;
      case 'ajouter-perso': ajouterPerso(); break;
      case 'filtre':
        ui.filtre = cible.dataset.cat;
        el.etape.querySelectorAll('[data-action="filtre"]').forEach(function (b) { b.setAttribute('aria-pressed', String(b === cible)); });
        filtrerCatalogue();
        break;
      case 'pas': pas(cible); break;
      case 'dupliquer': dupliquer(idCarte(cible)); break;
      case 'supprimer': supprimer(idCarte(cible)); break;
      case 'vers-etape': allerA(Number(cible.dataset.etape)); break;
      case 'copier': copierRecapitulatif(); break;
      case 'imprimer': imprimer(); break;
      case 'whatsapp': clicWhatsApp(e); break;
      case 'effacer-tout': recommencer(); break;
    }
  }

  function surSaisie(e) {
    var t = e.target;
    if (t.dataset.action === 'recherche') { ui.recherche = t.value; filtrerCatalogue(); return; }
    if (t.dataset.projet === 'typeAutre') { etat.projet.typeAutre = t.value.slice(0, 120); sauvegarder(); return; }
    if (t.dataset.periode) { etat.periodes[t.dataset.periode] = t.value; majEtape3(); sauvegarder(); return; }
    if (t.dataset.client) {
      etat.client[t.dataset.client] = t.value;
      if (t.tagName === 'SELECT') { ui.touches['client:' + t.dataset.client] = true; majConditionsClient(); }
      majEtape5();
      sauvegarder();
      return;
    }
    var carte = t.closest('[data-carte]');
    var ch = t.dataset.champ;
    if (carte && ch && (t.type === 'text' || t.tagName === 'TEXTAREA')) {
      var a = trouverAppareil(carte.dataset.carte);
      if (!a) return;
      a[ch] = t.value;
      majEtape3();
      sauvegarder();
    }
  }

  function surChangement(e) {
    var t = e.target;
    if (t.dataset.projet && t.type === 'radio') {
      etat.projet[t.dataset.projet] = t.value;
      if (t.dataset.projet === 'type') {
        var zone = doc.getElementById('zone-type-autre');
        if (zone) zone.hidden = t.value !== 'autre';
        if (t.value !== 'autre') etat.projet.typeAutre = '';
      }
      if (etat.projet.type && etat.projet.objectif) effacerErreur();
      sauvegarder();
      return;
    }
    if (t.dataset.action === 'memoriser') { etat.memoriserCoordonnees = t.checked; sauvegarder(); return; }
    if (t.dataset.client) { surSaisie(e); return; }

    var carte = t.closest('[data-carte]');
    var a = carte && trouverAppareil(carte.dataset.carte);
    if (!a) return;
    var ch = t.dataset.champ;
    if (ch === 'mode') {
      a.mode = t.value;
      sauvegarder();
      remplacerCarte(a, 'input[data-champ="mode"][value="' + t.value + '"]');
      return;
    }
    if (ch === 'puissanceVerifiee') {
      a.puissanceVerifiee = t.checked;
      carte.querySelector('[data-note-indicative]').hidden = t.checked;
    } else if (ch === 'simultane') {
      a.simultane = t.checked;
    } else if (ch === 'moteur') {
      a.demarrage = t.checked;
      a.intermittent = t.checked;
      sauvegarder();
      remplacerCarte(a, 'input[data-champ="moteur"]');
      return;
    } else {
      return;
    }
    majEtape3();
    sauvegarder();
  }

  function surSortieChamp(e) {
    var t = e.target;
    if (!t.dataset) return;
    if (t.dataset.client) {
      ui.touches['client:' + t.dataset.client] = true;
      majErreursClient();
      return;
    }
    var carte = t.closest && t.closest('[data-carte]');
    if (carte && t.dataset.champ && t.type === 'text') {
      ui.touches[carte.dataset.carte + ':' + t.dataset.champ] = true;
      majEtape3();
    }
  }

  function brancherEvenements() {
    el.etape.addEventListener('click', surClic);
    el.etape.addEventListener('input', surSaisie);
    el.etape.addEventListener('change', surChangement);
    el.etape.addEventListener('focusout', surSortieChamp);
    el.etape.addEventListener('submit', function (e) { e.preventDefault(); });
    el.prec.addEventListener('click', function () { allerA(etat.etape - 1); });
    el.suiv.addEventListener('click', function () { allerA(etat.etape + 1); });
    el.progression.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-etape]');
      if (b) allerA(Number(b.dataset.etape));
    });
    el.recommencer.addEventListener('click', recommencer);
    W.addEventListener('beforeprint', remplirImpression);
    W.addEventListener('pagehide', function () { if (ui.minuteur) sauvegarderMaintenant(); });
    doc.addEventListener('visibilitychange', function () { if (doc.visibilityState === 'hidden' && ui.minuteur) sauvegarderMaintenant(); });
  }

  function verifierLogo() {
    if (!el.logo) return;
    var echec = function () { el.logo.hidden = true; el.logoTexte.hidden = false; };
    if (el.logo.complete && el.logo.naturalWidth === 0) echec();
    else el.logo.addEventListener('error', echec);
  }

  function initialiser() {
    verifierLogo();
    var sauve = restaurer(ST.charger(CFG.cleStockage));
    if (sauve && (sauve.appareils.length || sauve.projet.type || sauve.projet.objectif)) ui.reprise = sauve;
    brancherEvenements();
    rendre();
  }

  // Accès réservé aux tests automatisés (lecture seule).
  S.estimation = {
    etat: function () { return JSON.parse(JSON.stringify(etat)); },
    calculer: calculer,
    message: preparerMessage
  };

  initialiser();
})(window, document);
