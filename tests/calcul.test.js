/*
 * SOIFA SOLAR EXPERT — tests du moteur de calcul, des conseils et du message.
 * Lancement : node tests/calcul.test.js   (aucune dépendance)
 */
'use strict';
const assert = require('assert');
const F = require('../assets/js/commun/format.js');
const C = require('../assets/js/estimation/calcul.js');
const CONS = require('../assets/js/estimation/conseils.js');
const M = require('../assets/js/estimation/message.js');
const CAT = require('../assets/js/estimation/catalogue.js');

let reussis = 0, echecs = 0;
function test(nom, fn) {
  try { fn(); reussis++; console.log('  ✔ ' + nom); }
  catch (e) { echecs++; console.log('  ✘ ' + nom + '\n      ' + e.message); }
}
const proche = (a, b, msg) => assert.ok(Math.abs(a - b) < 1e-9, (msg || '') + ' attendu ' + b + ', obtenu ' + a);

let n = 0;
function app(props) {
  return Object.assign({ id: ++n, nom: 'Appareil', categorie: 'autre', quantite: 1, puissance: 100,
    heuresJour: 0, heuresNuit: 0, mode: 'nominal', coefficient: 50, kwhMesure: '', simultane: false }, props);
}
const D = C.dureesPeriodes(C.PERIODES_DEFAUT);

console.log('\nTEST 1 — 1 appareil de 100 W, 4 h jour, 2 h nuit');
const t1 = app({ nom: 'Test 1', puissance: 100, heuresJour: 4, heuresNuit: 2 });
test('Jour 0,40 kWh, nuit 0,20 kWh, total 0,60 kWh', () => {
  const r = C.calculerAppareil(t1, D);
  proche(r.ejour, 0.4, 'jour'); proche(r.enuit, 0.2, 'nuit'); proche(r.etotal, 0.6, 'total');
  assert.strictEqual(F.kwh(r.ejour), '0,40 kWh');
  assert.strictEqual(F.kwh(r.enuit), '0,20 kWh');
  assert.strictEqual(F.kwh(r.etotal), '0,60 kWh');
});

console.log('\nTEST 2 — 3 ventilateurs de 60 W, 5 h jour, 3 h nuit');
const t2 = app({ nom: 'Ventilateur', categorie: 'confort', quantite: 3, puissance: 60, heuresJour: 5, heuresNuit: 3 });
test('Jour 0,90 kWh, nuit 0,54 kWh, total 1,44 kWh', () => {
  const r = C.calculerAppareil(t2, D);
  proche(r.ejour, 0.9); proche(r.enuit, 0.54); proche(r.etotal, 1.44);
  assert.strictEqual(F.kwh(r.etotal), '1,44 kWh');
  assert.strictEqual(r.puissanceInstallee, 180);
});

console.log('\nTEST 3 — addition des tests 1 et 2');
test('Jour 1,30 / nuit 0,74 / total 2,04 kWh, 280 W, 61,20 kWh par mois', () => {
  const b = C.calculerBilan([t1, t2], C.PERIODES_DEFAUT);
  proche(b.ejour, 1.3); proche(b.enuit, 0.74); proche(b.etotal, 2.04);
  assert.strictEqual(b.puissanceInstallee, 280);
  proche(b.emois, 61.2); proche(b.eannee, 2.04 * 365);
  assert.strictEqual(F.kwh(b.ejour), '1,30 kWh');
  assert.strictEqual(F.kwh(b.enuit), '0,74 kWh');
  assert.strictEqual(F.kwh(b.etotal), '2,04 kWh');
  assert.strictEqual(F.kwh(b.emois), '61,20 kWh');
  assert.strictEqual(F.watts(b.puissanceInstallee), '280 W');
  assert.strictEqual(F.kw(b.puissanceInstallee), '0,28 kW');
  assert.strictEqual(b.nbAppareils, 4);
});

console.log('\nTEST 4 — 1 000 W pendant 15 minutes');
test('0,25 h → 0,25 kWh (saisie « 0,25 » avec virgule)', () => {
  const r = C.calculerAppareil(app({ puissance: 1000, heuresJour: '0,25', heuresNuit: '0' }), D);
  proche(r.etotal, 0.25);
  assert.strictEqual(F.kwh(r.etotal), '0,25 kWh');
});
test('Durées décimales lisibles : 0,25 h = 15 min, 0,5 h = 30 min, 1,5 h = 1 h 30', () => {
  assert.strictEqual(F.heures(0.25), '15 min');
  assert.strictEqual(F.heures(0.5), '30 min');
  assert.strictEqual(F.heures(1.5), '1 h 30');
  assert.strictEqual(F.heures(6), '6 h');
});

console.log('\nTEST 5 — coefficients et absence de double comptage');
test('Coefficient 50 % sur 10 h de branchement = 5 h effectives', () => {
  const a = app({ puissance: 200, heuresJour: 6, heuresNuit: 4, mode: 'coefficient', coefficient: 50 });
  const r = C.calculerAppareil(a, D);
  proche(r.ejour, 200 * 6 * 0.5 / 1000); proche(r.enuit, 200 * 4 * 0.5 / 1000); proche(r.etotal, 1.0);
  proche(r.heuresEffectivesJour + r.heuresEffectivesNuit, 5);
});
test('Le coefficient n’est pas appliqué en mode nominal (même si un coefficient est mémorisé)', () => {
  const r = C.calculerAppareil(app({ puissance: 200, heuresJour: 6, heuresNuit: 4, mode: 'nominal', coefficient: 50 }), D);
  proche(r.etotal, 2.0);
});
test('Mode mesuré : la mesure remplace puissance × durée (pas d’addition)', () => {
  const a = app({ puissance: 150, heuresJour: 12, heuresNuit: 12, mode: 'mesure', kwhMesure: '1,2', quantite: 2, coefficient: 30 });
  const r = C.calculerAppareil(a, D);
  proche(r.etotal, 2.4); proche(r.ejour, 1.2); proche(r.enuit, 1.2);
});
test('Mode mesuré sans heures : répartition au prorata des périodes', () => {
  const r = C.calculerAppareil(app({ puissance: 150, mode: 'mesure', kwhMesure: 2.4 }), C.dureesPeriodes({ debutJour: '06:00', finJour: '20:00' }));
  proche(r.etotal, 2.4); proche(r.ejour, 2.4 * 14 / 24); assert.ok(r.repartitionParDefaut);
});
test('Hypothèses affichées pour coefficient et mesure', () => {
  const liste = [
    app({ nom: 'Climatiseur salon', puissance: 1000, heuresJour: 4, heuresNuit: 4, mode: 'coefficient', coefficient: 60, btu: 12000 }),
    app({ nom: 'Congélateur', puissance: 150, mode: 'mesure', kwhMesure: 1.1, puissanceVerifiee: true })
  ];
  const H = C.listerHypotheses(liste, C.calculerBilan(liste)).join('\n');
  assert.ok(/Climatiseur salon : coefficient de fonctionnement de 60 %/.test(H), H);
  assert.ok(/8 h de branchement.*4 h 48 de fonctionnement effectif/.test(H), H);
  assert.ok(/Congélateur : consommation mesurée de 1,1 kWh/.test(H), H);
  assert.ok(/BTU/.test(H));
  assert.ok(/Puissances indicatives .*: Climatiseur salon\./.test(H), H);
});

console.log('\nTEST 6 — saisies invalides');
const erreurs = (p) => C.validerAppareil(app(p), D).erreurs;
test('Champs vides', () => {
  const e = erreurs({ nom: ' ', quantite: '', puissance: '', heuresJour: '', heuresNuit: '' });
  ['nom', 'quantite', 'puissance', 'heuresJour', 'heuresNuit'].forEach(k => assert.ok(e[k], 'erreur attendue : ' + k));
});
test('Nombres négatifs', () => {
  const e = erreurs({ quantite: -1, puissance: -50, heuresJour: -2, heuresNuit: '-0,5' });
  ['quantite', 'puissance', 'heuresJour', 'heuresNuit'].forEach(k => assert.ok(e[k], k));
});
test('Quantités invalides (0, décimale, texte, > 999)', () => {
  [0, 1.5, '2,5', 'abc', 1000].forEach(q => assert.ok(erreurs({ quantite: q }).quantite, 'quantité ' + q));
  assert.ok(!erreurs({ quantite: '12' }).quantite);
});
test('Durées supérieures aux périodes (12 h par défaut)', () => {
  assert.ok(erreurs({ heuresJour: 12.5 }).heuresJour);
  assert.ok(erreurs({ heuresNuit: 13 }).heuresNuit);
  assert.ok(!erreurs({ heuresJour: 12, heuresNuit: 12 }).heuresJour);
});
test('Périodes modifiées : journée 05:30–19:00 = 13,5 h, nuit 10,5 h', () => {
  const d = C.dureesPeriodes({ debutJour: '05:30', finJour: '19:00' });
  proche(d.jour, 13.5); proche(d.nuit, 10.5);
  const e = C.validerAppareil(app({ heuresJour: 13.5, heuresNuit: 11 }), d).erreurs;
  assert.ok(!e.heuresJour); assert.ok(e.heuresNuit);
});
test('Périodes invalides détectées', () => {
  assert.ok(!C.dureesPeriodes({ debutJour: '06:00', finJour: '06:00' }).valide);
  assert.ok(!C.dureesPeriodes({ debutJour: '25:00', finJour: '18:00' }).valide);
});
test('Coefficient hors limites et mesure invalide', () => {
  assert.ok(erreurs({ mode: 'coefficient', coefficient: 0 }).coefficient);
  assert.ok(erreurs({ mode: 'coefficient', coefficient: 120 }).coefficient);
  assert.ok(erreurs({ mode: 'mesure', kwhMesure: '' }).kwhMesure);
  assert.ok(erreurs({ mode: 'mesure', kwhMesure: -1 }).kwhMesure);
});
test('Un appareil invalide n’est pas compté dans le bilan', () => {
  const b = C.calculerBilan([t1, app({ quantite: -3, puissance: 5000, heuresJour: 5 })]);
  proche(b.etotal, 0.6); assert.strictEqual(b.nbInvalides, 1);
});

console.log('\nPuissance simultanée');
test('Non affichée sans donnée, calculée sur les appareils cochés', () => {
  assert.strictEqual(C.calculerBilan([t1, t2]).puissanceSimultanee, null);
  const b = C.calculerBilan([Object.assign({}, t1, { simultane: true }), t2]);
  assert.strictEqual(b.puissanceSimultanee, 100);
  assert.strictEqual(b.puissanceInstallee, 280);
});

console.log('\nCatalogue');
test('Chaque appareil a une puissance > 0 et des durées par défaut valides', () => {
  CAT.APPAREILS.forEach(a => {
    assert.ok(a.puissance > 0, a.cle);
    assert.ok(a.jour >= 0 && a.jour <= 12 && a.nuit >= 0 && a.nuit <= 12, a.cle);
    assert.ok(CAT.CATEGORIES.some(c => c.cle === a.categorie), a.cle);
  });
  assert.strictEqual(new Set(CAT.APPAREILS.map(a => a.cle)).size, CAT.APPAREILS.length);
});

console.log('\nConseils');
test('Consommation nocturne, climatisation, démarrage : uniquement si justifiés', () => {
  const liste = [
    app({ nom: 'Climatiseur', btu: 12000, puissance: 1100, heuresJour: 0, heuresNuit: 6, demarrage: true }),
    app({ nom: 'Ampoule', puissance: 10, quantite: 6, heuresNuit: 5 })
  ];
  const titres = CONS.generer(C.calculerBilan(liste), liste, { objectif: 'secours' }).map(c => c.titre);
  assert.ok(titres.includes('Consommation nocturne importante'));
  assert.ok(titres.includes('Forte utilisation de la climatisation'));
  assert.ok(titres.includes('Appareils à fort courant de démarrage'));
  assert.ok(titres.includes('Installation de secours'));
  const jour = [app({ nom: 'Ordinateur', puissance: 60, heuresJour: 8, puissanceVerifiee: true })];
  const t = CONS.generer(C.calculerBilan(jour), jour, {}).map(c => c.titre);
  assert.ok(!t.includes('Consommation nocturne importante'));
  assert.ok(!t.includes('Appareils à fort courant de démarrage'));
  assert.ok(!t.includes('Données techniques à confirmer'));
});

console.log('\nTEST 8 — message et lien WhatsApp');
const donnees = (appareils, client) => {
  const b = C.calculerBilan(appareils);
  return { projet: { type: 'Maison ou appartement', objectif: 'Secours en cas de coupure électrique' },
    client: Object.assign({ nom: 'Saïd Ahmed', ile: 'Grande Comore', ville: 'Moroni', complement: 'Ligne 1\nLigne 2 & <b>test</b>' }, client),
    appareils, bilan: b, hypotheses: C.listerHypotheses(appareils, b) };
};
test('Numéro 33745016913, accents et sauts de ligne encodés', () => {
  const r = M.preparer(donnees([t1, t2]), '33745016913', 4000);
  assert.ok(r.lien.startsWith('https://wa.me/33745016913?text='));
  const texte = decodeURIComponent(r.lien.split('?text=')[1]);
  assert.strictEqual(texte, r.message);
  assert.ok(!/[\s]/.test(r.lien), 'le lien ne contient aucun espace ni saut de ligne brut');
  assert.ok(r.lien.includes('%0A'), 'sauts de ligne encodés');
  assert.ok(r.lien.includes(encodeURIComponent('Saïd')), 'accents encodés');
  assert.ok(texte.includes('Bonjour SoifaSolaïR,'));
  assert.ok(texte.includes('Localisation : Moroni, Grande Comore'));
  assert.ok(texte.includes('Consommation totale : 2,04 kWh/jour'));
  assert.ok(texte.includes('Consommation mensuelle indicative : 61,20 kWh'));
  assert.ok(texte.includes('Puissance totale installée : 280 W'));
  assert.ok(texte.includes('Ligne 1\nLigne 2 & <b>test</b>'), 'texte libre conservé tel quel (texte brut)');
  assert.ok(texte.trim().endsWith('Bilan réalisé avec SOIFA SOLAR EXPERT.'));
  assert.strictEqual(r.format, 'complet');
});
test('Message long : bascule en format compact puis minimal', () => {
  const beaucoup = Array.from({ length: 60 }, (_, i) => app({ nom: 'Appareil numéro ' + i, puissance: 50, heuresJour: 2, observations: 'Observation détaillée pour cet appareil' }));
  const r = M.preparer(donnees(beaucoup), '33745016913', 4000);
  assert.notStrictEqual(r.format, 'complet');
  assert.ok(r.lien.length <= 4000 || r.format === 'minimal');
  assert.ok(r.messageComplet.length > r.message.length);
});

console.log('\nTEST 10 (partiel) — absence de prix dans le code métier');
test('Aucun prix, tarif, devise ou montant dans les modules', () => {
  const fs = require('fs'), path = require('path');
  const dossier = path.join(__dirname, '..', 'assets', 'js');
  const fichiers = [];
  (function parcourir(d) { fs.readdirSync(d).forEach(f => { const p = path.join(d, f); fs.statSync(p).isDirectory() ? parcourir(p) : fichiers.push(p); }); })(dossier);
  fichiers.push(path.join(__dirname, '..', 'estimation.html'), path.join(__dirname, '..', 'index.html'));
  const interdit = /(€|\bEUR\b|\bKMF\b|\bFC\b|francs?\s+comoriens|\bprix\b|\btarifs?\b|\bdevis\b|\bmarges?\b|\bremises?\b|\bco[uû]ts?\b|\bfinancement)/i;
  fichiers.forEach(f => {
    const contenu = fs.readFileSync(f, 'utf8');
    const m = contenu.match(interdit);
    assert.ok(!m, path.basename(f) + ' contient « ' + (m && m[0]) + ' »');
  });
});

console.log('\n' + reussis + ' test(s) réussi(s), ' + echecs + ' échec(s).');
process.exit(echecs ? 1 : 0);
