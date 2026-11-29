/*
 * SOIFA SOLAR EXPERT — construction sûre du DOM et icônes SVG.
 *
 * Sécurité : h() crée les éléments avec createElement / textContent.
 * Les textes saisis par le client ne sont jamais interprétés comme du HTML,
 * ce qui protège l'affichage contre les injections HTML ou JavaScript.
 * Seules les icônes (constantes internes ci-dessous) utilisent innerHTML.
 */
(function (racine) {
  'use strict';
  var S = racine.SoifaExpert = racine.SoifaExpert || {};
  var SVGNS = 'http://www.w3.org/2000/svg';
  var BOOLEENS = { checked: 1, disabled: 1, selected: 1, open: 1, hidden: 1, required: 1, readOnly: 1 };

  function ajouter(el, enfant) {
    if (enfant === null || enfant === undefined || enfant === false) return;
    if (Array.isArray(enfant)) {
      for (var i = 0; i < enfant.length; i++) ajouter(el, enfant[i]);
      return;
    }
    if (typeof enfant === 'string' || typeof enfant === 'number') {
      el.appendChild(document.createTextNode(String(enfant)));
    } else {
      el.appendChild(enfant);
    }
  }

  /**
   * h('button', { class: 'btn', onclick: fn, 'aria-label': '…' }, 'Texte', autreNoeud)
   */
  function h(tag, attrs) {
    var el = document.createElement(tag);
    var valeurDifferee = null;
    if (attrs) {
      Object.keys(attrs).forEach(function (k) {
        var v = attrs[k];
        if (v === null || v === undefined || v === false) return;
        if (k === 'class') el.className = v;
        else if (k === 'text') el.textContent = v;
        else if (k === 'value') {
          if (tag === 'select') valeurDifferee = String(v);
          else el.value = String(v);
        } else if (k === 'dataset') Object.keys(v).forEach(function (d) { el.dataset[d] = v[d]; });
        else if (k.slice(0, 2) === 'on' && typeof v === 'function') el.addEventListener(k.slice(2), v);
        else if (BOOLEENS[k]) el[k] = true;
        else el.setAttribute(k, v === true ? '' : String(v));
      });
    }
    for (var i = 2; i < arguments.length; i++) ajouter(el, arguments[i]);
    if (valeurDifferee !== null) el.value = valeurDifferee;
    return el;
  }

  function svg(tag, attrs) {
    var el = document.createElementNS(SVGNS, tag);
    if (attrs) Object.keys(attrs).forEach(function (k) { el.setAttribute(k, String(attrs[k])); });
    for (var i = 2; i < arguments.length; i++) {
      var c = arguments[i];
      if (c === null || c === undefined || c === false) continue;
      if (typeof c === 'string') el.appendChild(document.createTextNode(c));
      else el.appendChild(c);
    }
    return el;
  }

  function vider(el) {
    while (el.firstChild) el.removeChild(el.firstChild);
    return el;
  }

  // Icônes au trait (24 × 24), couleur héritée (currentColor).
  var ICONES = {
    // Types de projet
    maison: '<path d="M3 11l9-8 9 8"/><path d="M5 9.5V21h14V9.5"/><path d="M10 21v-6h4v6"/>',
    boutique: '<path d="M3 9l2-5h14l2 5"/><path d="M3 9h18v1.5a3 3 0 0 1-6 0 3 3 0 0 1-6 0 3 3 0 0 1-6 0z"/><path d="M5 13.5V21h14v-7.5"/><path d="M10 21v-4h4v4"/>',
    restaurant: '<path d="M7 2v20"/><path d="M4 2v6a3 3 0 0 0 6 0V2"/><path d="M17 22V2c-2.5 1-4 3.5-4 7v5h4"/>',
    poisson: '<path d="M3 12s3.5-6 10-6c4 0 6.5 3 8 6-1.5 3-4 6-8 6-6.5 0-10-6-10-6z"/><path d="M3 12L1 8.5M3 12l-2 3.5"/><path d="M16.5 10.5h.01"/>',
    outil: '<path d="M14.5 6.5a4 4 0 0 0 5 5l-9 9a2.1 2.1 0 0 1-3-3z"/><path d="M14.5 6.5l3-3a4 4 0 0 1 2 5"/>',
    bureau: '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V4h8v3"/><path d="M3 12.5h18"/>',
    plante: '<path d="M12 21V10"/><path d="M12 10C12 6 9 3 4 3c0 5 3 8 8 7z"/><path d="M12 13c0-3 3-6 8-6 0 4-3 7-8 6z"/><path d="M7 21h10"/>',
    ecole: '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c3 2.7 9 2.7 12 0v-5"/><path d="M22 9v6"/>',
    autre: '<circle cx="12" cy="12" r="9"/><path d="M8 12h.01M12 12h.01M16 12h.01"/>',
    // Objectifs
    soleil: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    lune: '<path d="M20 14.5A8 8 0 0 1 9.5 4 8 8 0 1 0 20 14.5z"/>',
    baisse: '<path d="M3 7l6 6 4-4 8 8"/><path d="M21 11v6h-6"/>',
    eclair: '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
    plus: '<path d="M12 5v14M5 12h14"/>',
    question: '<circle cx="12" cy="12" r="9"/><path d="M9.5 9a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .8-1 1.5v.7"/><path d="M12 17h.01"/>',
    // Appareils
    frigo: '<rect x="6" y="2" width="12" height="20" rx="2"/><path d="M6 10h12"/><path d="M9 5v2M9 13v3"/>',
    flocon: '<path d="M12 2v20M3.3 7l17.4 10M3.3 17l17.4-10"/><path d="M9.5 3.5L12 5l2.5-1.5M9.5 20.5L12 19l2.5 1.5"/>',
    vitrine: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 12h18"/><path d="M7 8h4M7 16h4"/>',
    ventilateur: '<circle cx="12" cy="10" r="1.6"/><path d="M12 8.4C11 5 12 2.5 14.5 3s1.5 4-1.6 6"/><path d="M13.4 10.8c3.3.6 5 2.6 3.8 4.6s-3.8.3-4.6-3.1"/><path d="M10.5 10.6c-2.6 2.1-5.2 2.3-5.9.2s2.6-3.4 5.8-1.6"/><path d="M12 11.6V20M8 21h8"/>',
    clim: '<rect x="2" y="4" width="20" height="9" rx="2"/><path d="M6 9.5h12"/><path d="M7 16.5v2.5M12 16.5v4M17 16.5v2.5"/>',
    ampoule: '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.1 1 1.8V16h5v-.3c0-.7.4-1.3 1-1.8A6 6 0 0 0 12 3z"/>',
    projecteur: '<rect x="3" y="6" width="12" height="9" rx="1.5"/><path d="M15 8.5l5-2.5v9l-5-2.5"/><path d="M9 15v5M6 20h6"/>',
    tv: '<rect x="2" y="4" width="20" height="13" rx="2"/><path d="M8 21h8M12 17v4"/>',
    portable: '<rect x="4" y="5" width="16" height="11" rx="1.5"/><path d="M2 19h20"/>',
    ordinateur: '<rect x="2" y="4" width="13" height="10" rx="1.5"/><path d="M6 18h5M8.5 14v4"/><rect x="17" y="4" width="5" height="16" rx="1"/>',
    wifi: '<path d="M2 9a15 15 0 0 1 20 0M5 12.5a10 10 0 0 1 14 0M8.5 16a5 5 0 0 1 7 0"/><path d="M12 19.5h.01"/>',
    camera: '<rect x="2" y="6" width="13" height="8" rx="2"/><path d="M15 9l5-2v6l-5-2"/><path d="M6 14l-1 6h6"/>',
    manette: '<rect x="2" y="7" width="20" height="11" rx="5"/><path d="M7 10.5v4M5 12.5h4"/><path d="M15.5 11.5h.01M17.5 13.5h.01"/>',
    telephone: '<rect x="7" y="2" width="10" height="20" rx="2"/><path d="M11 18h2"/>',
    imprimante: '<path d="M6 9V3h12v6"/><rect x="3" y="9" width="18" height="8" rx="2"/><rect x="6" y="14" width="12" height="7"/>',
    microondes: '<rect x="2" y="5" width="20" height="14" rx="2"/><rect x="5" y="8" width="10" height="8" rx="1"/><path d="M18 9v.01M18 13v.01"/>',
    bouilloire: '<path d="M6 8h10l1 12H5z"/><path d="M8 8V6a3 3 0 0 1 6 0v2"/><path d="M16.4 11H18a2 2 0 0 1 0 4h-1.3"/>',
    cafe: '<path d="M4 8h12v6a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5z"/><path d="M16 10h2a2 2 0 0 1 0 4h-2"/><path d="M8 2v3M12 2v3"/>',
    blender: '<path d="M7 3h10l-2 11H9z"/><path d="M8 14h8l1 7H7z"/><path d="M12 17.5h.01"/>',
    plaque: '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="8" cy="12" r="3"/><circle cx="16.5" cy="12" r="2"/>',
    four: '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 8h18"/><rect x="6" y="11" width="12" height="7" rx="1"/><path d="M7 5.5h.01M10 5.5h.01"/>',
    lavelinge: '<rect x="4" y="2" width="16" height="20" rx="2"/><circle cx="12" cy="13" r="5"/><path d="M7.5 5.5h2M15.5 5.5h.01"/>',
    fer: '<path d="M3 18h17l-1.4-5A6 6 0 0 0 12.8 9H8"/><path d="M3 18l2.2-6H14"/><path d="M8 9V6h8"/>',
    goutte: '<path d="M12 2.5S5.5 10 5.5 14.5a6.5 6.5 0 0 0 13 0C18.5 10 12 2.5 12 2.5z"/>',
    engrenage: '<circle cx="12" cy="12" r="3.2"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9L7 7M17 17l2.1 2.1M4.9 19.1L7 17M17 7l2.1-2.1"/>',
    prise: '<path d="M9 2v5M15 2v5"/><path d="M6 7h12v4a6 6 0 0 1-12 0z"/><path d="M12 17v5"/>',
    // Interface
    copier: '<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M16 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h3"/>',
    imprimer: '<path d="M6 9V3h12v6"/><rect x="3" y="9" width="18" height="8" rx="2"/><rect x="6" y="14" width="12" height="7"/>',
    corbeille: '<path d="M3 6h18"/><path d="M8 6V4h8v2"/><path d="M6 6l1 15h10l1-15"/><path d="M10 11v6M14 11v6"/>',
    dupliquer: '<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M16 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h3"/><path d="M14.5 12v5M12 14.5h5"/>',
    retour: '<path d="M15 18l-6-6 6-6"/>',
    suivant: '<path d="M9 18l6-6-6-6"/>',
    coche: '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    recommencer: '<path d="M3 12a9 9 0 1 0 3-6.7"/><path d="M3 4v5h5"/>',
    loupe: '<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/>',
    info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5"/><path d="M12 7.5h.01"/>',
    alerte: '<path d="M12 3l10 18H2z"/><path d="M12 10v4.5"/><path d="M12 17.5h.01"/>',
    conseil: '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.1 1 1.8V16h5v-.3c0-.7.4-1.3 1-1.8A6 6 0 0 0 12 3z"/>',
    cadenas: '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    whatsapp: '<path class="plein" d="M17.47 14.38c-.3-.15-1.75-.86-2.02-.96-.27-.1-.47-.15-.67.15-.2.3-.77.96-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.38-1.47-.88-.79-1.47-1.76-1.65-2.05-.17-.3-.02-.46.13-.6.13-.14.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.02-.52-.08-.15-.67-1.6-.92-2.2-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48s1.07 2.88 1.21 3.08c.15.2 2.1 3.2 5.08 4.48.71.31 1.26.49 1.7.63.71.22 1.36.19 1.87.12.57-.09 1.75-.72 2-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35zM12.05 21.5h-.01a9.4 9.4 0 0 1-4.8-1.31l-.34-.2-3.56.93.95-3.47-.22-.36a9.4 9.4 0 0 1-1.44-5.01c0-5.2 4.23-9.43 9.44-9.43a9.4 9.4 0 0 1 9.43 9.44c0 5.2-4.24 9.42-9.45 9.42zm8.03-17.46A11.27 11.27 0 0 0 12.05.72C5.8.72.7 5.8.7 12.06c0 2 .52 3.95 1.52 5.67L.6 23.28l5.68-1.49a11.32 11.32 0 0 0 5.42 1.38h.01c6.25 0 11.34-5.09 11.34-11.34 0-3.03-1.18-5.88-3.32-8.02z"/>'
  };

  function icone(nom, classe) {
    var el = document.createElementNS(SVGNS, 'svg');
    el.setAttribute('viewBox', '0 0 24 24');
    el.setAttribute('aria-hidden', 'true');
    el.setAttribute('focusable', 'false');
    el.setAttribute('class', 'ic' + (classe ? ' ' + classe : ''));
    el.innerHTML = ICONES[nom] || ICONES.prise; // constantes internes uniquement
    return el;
  }

  S.dom = { h: h, svg: svg, vider: vider, icone: icone, ICONES: ICONES };
})(typeof self !== 'undefined' ? self : this);
