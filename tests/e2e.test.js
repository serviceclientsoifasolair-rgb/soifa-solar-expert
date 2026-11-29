/*
 * SOIFA SOLAR EXPERT — tests de bout en bout dans un vrai navigateur (Chromium).
 *
 * Lancement :  node tests/e2e.test.js
 * Prérequis :  Playwright et Chromium (npm i -D playwright && npx playwright install chromium).
 * Optionnel :  axe-core (audit d'accessibilité). Chemin personnalisable : AXE_PATH=/chemin/axe.min.js
 * Captures :   CAPTURES=1 node tests/e2e.test.js  → docs/captures/
 *
 * Aucun message WhatsApp n'est envoyé : toute requête vers wa.me / whatsapp.com est bloquée.
 */
'use strict';
const path = require('path');
const fs = require('fs');
const assert = require('assert');
const { chromium, devices } = require('playwright');

const RACINE = path.join(__dirname, '..');
const URL_APP = 'file://' + path.join(RACINE, 'estimation.html');
const CAPTURES = process.env.CAPTURES === '1';
const DOSSIER_CAPTURES = path.join(RACINE, 'docs', 'captures');
const MOTS_INTERDITS = /(€|\bEUR\b|\bKMF\b|francs?\s+comoriens|\bprix\b|\btarifs?\b|\bdevis\b|\bmarges?\b|\bremises?\b|\bco[uû]ts?\b|\bfinancement)/i;

let axeSource = null;
try {
  const p = process.env.AXE_PATH || require.resolve('axe-core/axe.min.js');
  axeSource = fs.readFileSync(p, 'utf8');
} catch (e) { /* audit axe ignoré */ }

const resultats = [];
async function test(nom, fn) {
  const t0 = Date.now();
  try {
    await fn();
    resultats.push({ nom, ok: true, ms: Date.now() - t0 });
    console.log('  ✔ ' + nom);
  } catch (e) {
    resultats.push({ nom, ok: false, erreur: e.message });
    console.log('  ✘ ' + nom + '\n      ' + e.message.split('\n').join('\n      '));
  }
}

let navigateur;
async function nouvellePage(options) {
  const ctx = await navigateur.newContext(Object.assign({ reducedMotion: 'reduce', locale: 'fr-FR' }, options || devices['Pixel 5']));
  const bloquees = [];
  await ctx.route(/(wa\.me|whatsapp\.com)/, (route) => { bloquees.push(route.request().url()); route.abort(); });
  const page = await ctx.newPage();
  page.erreurs = [];
  page.bloquees = bloquees;
  page.on('pageerror', (e) => page.erreurs.push('Erreur JS : ' + e.message));
  page.on('console', (m) => { if (m.type() === 'error') page.erreurs.push('Console : ' + m.text()); });
  page.on('dialog', (d) => { page.erreurs.push('Boîte de dialogue native inattendue : ' + d.message()); d.dismiss(); });
  await page.goto(URL_APP);
  return page;
}

const etat = (p) => p.evaluate(() => window.SoifaExpert.estimation.etat());
const etapeCourante = async (p) => (await etat(p)).etape;
const suivant = (p) => p.click('#btn-suivant');

async function etape1(p, type = 'maison', objectif = 'secours') {
  await p.click(`label[for=choix-type-${type}]`);
  await p.click(`label[for=choix-objectif-${objectif}]`);
  await suivant(p);
}

async function carteId(p, cle, rang = 0) {
  const e = await etat(p);
  return e.appareils.filter((a) => a.cle === cle)[rang].id;
}

async function remplir(p, id, valeurs) {
  for (const [champ, v] of Object.entries(valeurs)) {
    const sel = `[data-carte="${id}"] input[data-champ="${champ}"]`;
    await p.fill(sel, String(v));
    await p.locator(sel).blur();
  }
}

async function valeurTuile(p, libelle) {
  return (await p.locator('.tuile', { has: p.locator('.tuile-label', { hasText: libelle }) }).locator('.tuile-valeur').innerText()).replace(/\s+/g, ' ').trim();
}

async function capture(p, nom, pleinePage) {
  if (!CAPTURES) return;
  fs.mkdirSync(DOSSIER_CAPTURES, { recursive: true });
  await p.evaluate(() => document.getElementById('toast').classList.remove('visible'));
  await p.waitForTimeout(350);
  await p.screenshot({ path: path.join(DOSSIER_CAPTURES, nom + '.png'), fullPage: !!pleinePage });
}

/** Scénario des tests 1 à 3 : appareil de 100 W (4 h / 2 h) + 3 ventilateurs de 60 W (5 h / 3 h). */
async function scenarioTests123(p) {
  await etape1(p);
  await p.click('[data-cle=ventilateur]');
  await p.click('[data-action=ajouter-perso]');
  await suivant(p);
  const perso = await carteId(p, 'perso');
  const ventilo = await carteId(p, 'ventilateur');
  await remplir(p, perso, { nom: 'Appareil test 100 W', quantite: 1, puissance: 100, heuresJour: 4, heuresNuit: 2 });
  await remplir(p, ventilo, { quantite: 3, puissance: 60, heuresJour: 5, heuresNuit: 3 });
  return { perso, ventilo };
}

(async () => {
  navigateur = await chromium.launch();
  console.log('\nSOIFA SOLAR EXPERT — tests de bout en bout (Chromium ' + navigateur.version() + ')\n');

  // ------------------------------------------------------------------
  console.log('TESTS 1 à 3 — calculs affichés dans l’interface');
  let pageScenario;
  await test('Test 1 : 100 W × (4 h jour + 2 h nuit) → 0,40 / 0,20 / 0,60 kWh (carte appareil)', async () => {
    const p = pageScenario = await nouvellePage();
    const { perso } = await scenarioTests123(p);
    const detail = await p.locator(`[data-carte="${perso}"] [data-detail]`).innerText();
    const total = await p.locator(`[data-carte="${perso}"] [data-resultat]`).innerText();
    assert.ok(detail.includes('Jour 0,40 kWh') && detail.includes('Nuit 0,20 kWh'), detail);
    assert.strictEqual(total, '0,60 kWh/jour');
  });
  await test('Test 2 : 3 × 60 W × (5 h + 3 h) → 0,90 / 0,54 / 1,44 kWh (carte appareil)', async () => {
    const p = pageScenario;
    const id = await carteId(p, 'ventilateur');
    const detail = await p.locator(`[data-carte="${id}"] [data-detail]`).innerText();
    assert.ok(detail.includes('Jour 0,90 kWh') && detail.includes('Nuit 0,54 kWh'), detail);
    assert.strictEqual(await p.locator(`[data-carte="${id}"] [data-resultat]`).innerText(), '1,44 kWh/jour');
    assert.ok((await p.locator('#nav-total').innerText()).includes('2,04 kWh/jour'));
  });
  await test('Test 3 : tableau de bord → 1,30 / 0,74 / 2,04 kWh, 280 W, 61,20 kWh par mois', async () => {
    const p = pageScenario;
    await suivant(p);
    assert.strictEqual(await etapeCourante(p), 4);
    assert.strictEqual(await valeurTuile(p, 'Consommation journalière totale'), '2,04 kWh/jour');
    assert.strictEqual(await valeurTuile(p, 'Consommation en journée'), '1,30 kWh');
    assert.strictEqual(await valeurTuile(p, 'Consommation nocturne'), '0,74 kWh');
    assert.strictEqual(await valeurTuile(p, 'Puissance totale installée'), '280 W');
    assert.strictEqual(await valeurTuile(p, 'Consommation mensuelle indicative'), '61,20 kWh');
    assert.strictEqual(await valeurTuile(p, 'Consommation annuelle indicative'), '744,60 kWh');
    assert.strictEqual(await valeurTuile(p, 'Nombre total d’appareils'), '4');
    assert.strictEqual(await p.locator('.tuile', { hasText: 'Puissance simultanée' }).count(), 0, 'puissance simultanée non affichée sans donnée');
  });

  console.log('\nTEST 4 — durée décimale');
  await test('1 000 W pendant 0,25 h (15 min) → 0,25 kWh, aide « = 15 min »', async () => {
    const p = await nouvellePage();
    await etape1(p);
    await p.click('[data-action=ajouter-perso]');
    await suivant(p);
    const id = await carteId(p, 'perso');
    await remplir(p, id, { nom: 'Bouilloire test', puissance: 1000, heuresJour: '0,25', heuresNuit: 0 });
    assert.strictEqual(await p.locator(`[data-carte="${id}"] [data-resultat]`).innerText(), '0,25 kWh/jour');
    assert.ok((await p.locator(`[data-carte="${id}"] [data-aide="heuresJour"]`).innerText()).includes('15 min'));
    await p.context().close();
  });

  console.log('\nTEST 5 — modes avancés, sans double comptage');
  await test('Coefficient 50 % sur 6 h + 4 h de branchement (150 W) → 0,75 kWh ; mesure 1,2 kWh → 1,20 kWh', async () => {
    const p = await nouvellePage();
    await etape1(p);
    await p.click('[data-cle=refrigerateur]');
    await suivant(p);
    const id = await carteId(p, 'refrigerateur');
    assert.strictEqual(await p.locator(`[data-carte="${id}"] [data-resultat]`).innerText(), '1,50 kWh/jour');
    await p.locator(`[data-carte="${id}"] .avance > summary`).click();
    await p.locator(`[data-carte="${id}"] input[data-champ=mode][value=coefficient]`).check();
    await remplir(p, id, { coefficient: 50 });
    assert.strictEqual(await p.locator(`[data-carte="${id}"] [data-resultat]`).innerText(), '0,75 kWh/jour');
    assert.ok((await p.locator(`[data-carte="${id}"] label[for="f${id}-heuresJour"]`).innerText()).includes('Branchement'));
    await p.locator(`[data-carte="${id}"] input[data-champ=mode][value=mesure]`).check();
    await remplir(p, id, { kwhMesure: '1,2' });
    assert.strictEqual(await p.locator(`[data-carte="${id}"] [data-resultat]`).innerText(), '1,20 kWh/jour');
    await suivant(p);
    const hyp = await p.locator('.hypotheses').innerText();
    assert.ok(hyp.includes('consommation mesurée de 1,2 kWh'), hyp);
    const message = (await p.evaluate(() => window.SoifaExpert.estimation.message().messageComplet));
    assert.ok(message.includes('Consommation mesurée : 1,2 kWh/jour par appareil'));
    await p.context().close();
  });

  console.log('\nTEST 6 — saisies invalides');
  await test('Quantité négative, puissance vide, durée > 12 h : erreurs affichées et passage bloqué', async () => {
    const p = await nouvellePage();
    await etape1(p);
    await p.click('[data-cle=television]');
    await suivant(p);
    const id = await carteId(p, 'television');
    await remplir(p, id, { quantite: '-2', puissance: '', heuresJour: '13', heuresNuit: 'abc' });
    await suivant(p);
    assert.strictEqual(await etapeCourante(p), 3, 'reste à l’étape 3');
    assert.ok(await p.locator('#zone-erreurs [role=alert]').isVisible());
    assert.ok((await p.locator(`[data-carte="${id}"] [aria-invalid=true]`).count()) >= 4);
    const erreurs = await p.locator(`[data-carte="${id}"] .erreur:not([hidden])`).allInnerTexts();
    assert.ok(erreurs.some((t) => t.includes('nombre entier')), erreurs.join(' | '));
    assert.ok(erreurs.some((t) => t.includes('Maximum 12 h')), erreurs.join(' | '));
    await remplir(p, id, { quantite: 1, puissance: 100, heuresJour: 3, heuresNuit: 3 });
    await suivant(p);
    assert.strictEqual(await etapeCourante(p), 4);
    await p.context().close();
  });
  await test('Étapes 1 et 2 obligatoires ; nom et île obligatoires avant WhatsApp', async () => {
    const p = await nouvellePage();
    await suivant(p);
    assert.strictEqual(await etapeCourante(p), 1);
    assert.ok((await p.locator('#zone-erreurs').innerText()).includes('type de projet'));
    await etape1(p);
    await suivant(p);
    assert.strictEqual(await etapeCourante(p), 2);
    assert.ok((await p.locator('#zone-erreurs').innerText()).includes('au moins un appareil'));
    await p.click('[data-cle=routeur]');
    await suivant(p); await suivant(p); await suivant(p);
    assert.strictEqual(await etapeCourante(p), 5);
    const popup = p.context().waitForEvent('page', { timeout: 1500 }).catch(() => null);
    await p.click('#lien-whatsapp');
    assert.strictEqual(await popup, null, 'WhatsApp ne doit pas s’ouvrir sans nom ni île');
    assert.strictEqual(await p.locator('#client-nom').getAttribute('aria-invalid'), 'true');
    await p.context().close();
  });
  await test('Duplication puis suppression d\u2019un appareil (confirmation intégrée)', async () => {
    const p = await nouvellePage();
    await etape1(p);
    await p.click('[data-cle=television]');
    await suivant(p);
    const id = await carteId(p, 'television');
    await p.click(`[data-carte="${id}"] [data-action=dupliquer]`);
    assert.strictEqual((await etat(p)).appareils.length, 2);
    assert.ok((await etat(p)).appareils[1].nom.includes('(copie)'));
    await p.click(`[data-carte="${id}"] [data-action=supprimer]`);
    await p.click('[data-confirmer=oui]');
    const e = await etat(p);
    assert.strictEqual(e.appareils.length, 1);
    assert.ok(e.appareils[0].nom.includes('(copie)'));
    assert.strictEqual(p.erreurs.length, 0, p.erreurs.join('\n'));
    await p.context().close();
  });
  await test('Périodes modifiées : 05:30–19:00 → maximum 13,5 h le jour et 10,5 h la nuit', async () => {
    const p = await nouvellePage();
    await etape1(p);
    await p.click('[data-cle=television]');
    await suivant(p);
    await p.locator('.periodes > summary').click();
    await p.fill('#debut-jour', '05:30');
    await p.fill('#fin-jour', '19:00');
    const id = await carteId(p, 'television');
    await remplir(p, id, { heuresJour: '13,5', heuresNuit: 11 });
    assert.ok((await p.locator(`[data-carte="${id}"] [data-erreur=heuresNuit]`).innerText()).includes('10,5'));
    assert.ok((await p.locator(`[data-carte="${id}"] [data-erreur=heuresJour]`).isHidden()));
    await p.context().close();
  });

  console.log('\nTEST 7 — sauvegarde et restauration');
  await test('Reprise après rechargement, coordonnées non mémorisées par défaut, effacement complet', async () => {
    const p = pageScenario;
    await suivant(p);
    await p.fill('#client-nom', 'Client Test');
    await p.selectOption('#client-ile', 'Mohéli');
    await p.waitForTimeout(400);
    await p.reload();
    assert.ok(await p.locator('[data-action=reprendre]').isVisible(), 'bandeau de reprise');
    await p.click('[data-action=reprendre]');
    let e = await etat(p);
    assert.strictEqual(e.etape, 5);
    assert.strictEqual(e.appareils.length, 2);
    assert.strictEqual(e.client.nom, '', 'le nom n’est pas conservé sans consentement');
    assert.strictEqual(e.client.ile, 'Mohéli');
    await p.fill('#client-nom', 'Client Test');
    await p.check('[data-action=memoriser]');
    await p.waitForTimeout(400);
    await p.reload();
    await p.click('[data-action=reprendre]');
    e = await etat(p);
    assert.strictEqual(e.client.nom, 'Client Test', 'nom conservé avec consentement');
    assert.ok((await p.locator('#message-apercu').innerText()).includes('Nom : Client Test'));
    await p.click('[data-action=effacer-tout]');
    assert.ok(await p.locator('.modale[role=alertdialog]').isVisible(), 'confirmation intégrée affichée');
    await p.click('[data-confirmer=non]');
    assert.strictEqual(await etapeCourante(p), 5, 'annulation : rien n\u2019est effacé');
    await p.click('[data-action=effacer-tout]');
    await p.click('[data-confirmer=oui]');
    const stocke = await p.evaluate(() => localStorage.getItem('soifa-solar-expert:bilan-energetique:v1'));
    assert.strictEqual(stocke, null, 'stockage effacé');
    assert.strictEqual(await etapeCourante(p), 1);
  });
  await test('Données sauvegardées corrompues ou malveillantes : ignorées sans erreur', async () => {
    const p = await nouvellePage();
    await p.evaluate(() => localStorage.setItem('soifa-solar-expert:bilan-energetique:v1', '{pas du json'));
    await p.reload();
    assert.strictEqual(await p.locator('[data-action=reprendre]').count(), 0);
    await p.evaluate(() => localStorage.setItem('soifa-solar-expert:bilan-energetique:v1', JSON.stringify({
      version: 1, etape: 99, projet: { type: 'maison', objectif: 'secours' },
      appareils: [{ cle: 'inconnu', nom: '<img src=x onerror="window.__xss=1">', quantite: 1, puissance: 50, heuresJour: 1, heuresNuit: 0 }]
    })));
    await p.reload();
    await p.click('[data-action=reprendre]');
    assert.strictEqual(await etapeCourante(p), 1, 'étape hors limites ramenée à 1');
    await suivant(p); await suivant(p);
    await p.waitForTimeout(200);
    assert.strictEqual(await p.evaluate(() => window.__xss), undefined, 'aucun code injecté exécuté');
    assert.strictEqual(await p.locator('#liste-appareils img').count(), 0, 'aucune balise injectée');
    assert.strictEqual(p.erreurs.length, 0, p.erreurs.join('\n'));
    await p.context().close();
  });

  console.log('\nTEST 8 — lien WhatsApp');
  await test('Numéro 33745016913, encodage des accents et sauts de ligne, ouverture sans envoi', async () => {
    const p = await nouvellePage();
    await scenarioTests123(p);
    await suivant(p); await suivant(p);
    await p.fill('#client-nom', 'Saïd Mze');
    await p.selectOption('#client-ile', 'Grande Comore');
    await p.fill('#client-ville', 'Moroni');
    await p.fill('#client-complement', 'Toiture en tôle.\nAccès facile & <b>sans</b> balise.');
    const href = await p.getAttribute('#lien-whatsapp', 'href');
    assert.ok(href.startsWith('https://wa.me/33745016913?text='), href.slice(0, 50));
    assert.ok(!/\s/.test(href), 'aucun espace ni saut de ligne non encodé');
    assert.ok(href.includes('%0A') && href.includes('Sa%C3%AFd'), 'sauts de ligne et accents encodés');
    const texte = decodeURIComponent(href.split('?text=')[1]);
    assert.strictEqual(texte, await p.locator('#message-apercu').innerText(), 'aperçu identique au message envoyé');
    ['Bonjour SoifaSolaïR,', 'Nom : Saïd Mze', 'Localisation : Moroni, Grande Comore', '1. Ventilateur', 'Quantité : 3',
      'Consommation journée (06:00–18:00) : 1,30 kWh', 'Consommation nuit (18:00–06:00) : 0,74 kWh',
      'Consommation totale : 2,04 kWh/jour', 'Consommation mensuelle indicative : 61,20 kWh', 'Puissance totale installée : 280 W',
      '*HYPOTHÈSES ET INFORMATIONS À CONFIRMER*', 'Toiture en tôle.\nAccès facile & <b>sans</b> balise.', 'Bilan réalisé avec SOIFA SOLAR EXPERT.']
      .forEach((x) => assert.ok(texte.includes(x), 'message : « ' + x + ' » absent'));
    const [popup] = await Promise.all([p.context().waitForEvent('page'), p.click('#lien-whatsapp')]);
    assert.ok(popup.url().startsWith('https://wa.me/33745016913') || p.bloquees.some((u) => u.startsWith('https://wa.me/33745016913')),
      'WhatsApp ouvert vers le bon numéro');
    assert.ok((await p.locator('#envoi-note').innerText()).includes('appuyez sur'), 'rappel : envoi manuel par le client');
    await p.context().close();
  });
  await test('Copie du récapitulatif dans le presse-papiers', async () => {
    const p = await nouvellePage(Object.assign({}, devices['Pixel 5'], { permissions: ['clipboard-read', 'clipboard-write'] }));
    await etape1(p);
    await p.click('[data-cle=television]');
    await suivant(p); await suivant(p);
    await p.click('[data-action=copier]');
    await p.waitForTimeout(200);
    assert.ok((await p.locator('#toast').innerText()).length > 0, 'message de confirmation');
    await p.context().close();
  });

  // ------------------------------------------------------------------
  console.log('\nTEST 9 — affichage 360, 390, 768 et 1440 px (+ captures)');
  // État de démonstration fictif, réutilisé pour toutes les tailles.
  const demo = await nouvellePage();
  await etape1(demo, 'maison', 'secours');
  for (const cle of ['refrigerateur', 'congelateur-coffre', 'ventilateur', 'clim-12000', 'television', 'routeur', 'ampoule-led', 'pompe-eau']) {
    await demo.click(`[data-cle="${cle}"]`);
  }
  await suivant(demo);
  await remplir(demo, await carteId(demo, 'ventilateur'), { quantite: 2 });
  await demo.check(`[data-carte="${await carteId(demo, 'refrigerateur')}"] input[data-champ=simultane]`);
  await demo.check(`[data-carte="${await carteId(demo, 'clim-12000')}"] input[data-champ=simultane]`);
  await demo.check(`[data-carte="${await carteId(demo, 'television')}"] input[data-champ=simultane]`);
  await suivant(demo); await suivant(demo);
  await demo.fill('#client-nom', 'Client Exemple');
  await demo.selectOption('#client-ile', 'Grande Comore');
  await demo.fill('#client-ville', 'Moroni');
  await demo.selectOption('#client-reseau', 'Oui, raccordé au réseau électrique');
  await demo.selectOption('#client-coupuresFrequence', 'Plusieurs fois par semaine');
  await demo.selectOption('#client-coupuresDuree', 'De 1 à 4 heures');
  await demo.selectOption('#client-autonomie', 'Une nuit complète');
  await demo.check('[data-action=memoriser]');
  await demo.waitForTimeout(400);
  const sauvegarde = await demo.evaluate(() => localStorage.getItem('soifa-solar-expert:bilan-energetique:v1'));
  await demo.context().close();

  const TAILLES = [
    { nom: '360', viewport: { width: 360, height: 780 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 },
    { nom: '390', viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 },
    { nom: '768', viewport: { width: 768, height: 1024 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1 },
    { nom: '1440', viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 }
  ];
  const violationsAxe = [];
  for (const t of TAILLES) {
    await test(`${t.nom} px : 5 étapes sans défilement horizontal ni erreur`, async () => {
      const p = await nouvellePage({ viewport: t.viewport, isMobile: !!t.isMobile, hasTouch: !!t.hasTouch, deviceScaleFactor: t.deviceScaleFactor });
      await p.evaluate((s) => localStorage.setItem('soifa-solar-expert:bilan-energetique:v1', s), sauvegarde);
      await p.reload();
      await p.click('[data-action=reprendre]');
      for (let n = 1; n <= 5; n++) {
        await p.click(`#progression button[data-etape="${n}"]`);
        assert.strictEqual(await etapeCourante(p), n);
        const largeur = await p.evaluate(() => document.documentElement.scrollWidth);
        assert.ok(largeur <= t.viewport.width, `étape ${n} : largeur ${largeur} > ${t.viewport.width}`);
        const petits = await p.evaluate(() => [...document.querySelectorAll('button, a.btn, .choix-corps, input[type=checkbox]')]
          .filter((x) => x.offsetParent && !x.closest('.case') && !x.closest('.carte-appareil-etat'))
          .map((x) => x.getBoundingClientRect()).filter((r) => r.width > 0 && (r.height < 40 || r.width < 40)).length);
        assert.strictEqual(petits, 0, `étape ${n} : ${petits} cible(s) tactile(s) < 40 px`);
        const texte = await p.locator('body').innerText();
        const m = texte.match(MOTS_INTERDITS);
        assert.ok(!m, `étape ${n} : mot interdit « ${m && m[0]} »`);
        if (t.nom === '390') await capture(p, `mobile-etape-${n}`);
        if (t.nom === '768' && (n === 2 || n === 4)) await capture(p, `tablette-etape-${n}`);
        if (t.nom === '1440' && (n === 3 || n === 4)) await capture(p, `ordinateur-etape-${n}`);
        if (t.nom === '390' && axeSource) {
          // L'outil d'audit s'injecte lui-même : ses éventuels messages CSP ne concernent pas l'application.
          assert.strictEqual(p.erreurs.length, 0, p.erreurs.join('\n'));
          p.on('console', () => {}); p.erreurs.length = 0; p.audit = true;
          await p.evaluate(axeSource);
          const r = await p.evaluate(() => window.axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21aa'] }));
          r.violations.forEach((v) => violationsAxe.push({ etape: n, id: v.id, impact: v.impact, nb: v.nodes.length, aide: v.help,
            cibles: v.nodes.map((x) => x.target.join(' ')).slice(0, 3) }));
          p.erreurs = p.erreurs.filter((x) => !/Content Security Policy/.test(x));
        }
      }
      if (t.nom === '390') {
        await p.click('#progression button[data-etape="4"]');
        await capture(p, 'mobile-etape-4-complete', true); // convertie ensuite en JPEG demi-résolution pour la documentation
      }
      assert.strictEqual(p.erreurs.length, 0, p.erreurs.join('\n'));
      await p.context().close();
    });
  }

  console.log('\nTEST 10 — impression, accessibilité, absence de prix');
  await test('Impression / PDF : bilan complet, interface masquée', async () => {
    const p = await nouvellePage({ viewport: { width: 1024, height: 900 } });
    await p.evaluate((s) => localStorage.setItem('soifa-solar-expert:bilan-energetique:v1', s), sauvegarde);
    await p.reload();
    await p.click('[data-action=reprendre]');
    await p.click('#progression button[data-etape="4"]');
    await p.evaluate(() => window.dispatchEvent(new Event('beforeprint')));
    await p.emulateMedia({ media: 'print' });
    assert.ok(await p.locator('#impression').isVisible(), 'zone d’impression visible');
    assert.ok(await p.locator('#etape').isHidden(), 'interface masquée à l’impression');
    const texte = await p.locator('#impression').innerText();
    ['Mon bilan énergétique', 'Mes équipements', 'Réfrigérateur', 'Consommation totale', 'Avertissement technique', 'Hypothèses'].forEach((x) =>
      assert.ok(texte.includes(x), 'impression : « ' + x + ' » absent'));
    assert.ok(!MOTS_INTERDITS.test(texte), 'aucun prix à l’impression');
    if (CAPTURES) await p.pdf({ path: path.join(DOSSIER_CAPTURES, 'exemple-bilan-imprime.pdf'), format: 'A4', printBackground: true });
    await p.context().close();
  });
  await test('Accessibilité : langue, libellés, noms des boutons, titres, navigation clavier', async () => {
    const p = await nouvellePage();
    assert.strictEqual(await p.getAttribute('html', 'lang'), 'fr');
    await etape1(p);
    await p.click('[data-cle=refrigerateur]');
    await suivant(p);
    const sansLibelle = await p.evaluate(() => [...document.querySelectorAll('input, select, textarea')].filter((x) => {
      if (x.type === 'hidden') return false;
      return !(x.labels && x.labels.length) && !x.getAttribute('aria-label') && !x.getAttribute('aria-labelledby');
    }).map((x) => x.id || x.name));
    assert.deepStrictEqual(sansLibelle, [], 'champs sans libellé');
    const sansNom = await p.evaluate(() => [...document.querySelectorAll('button, a')].filter((x) =>
      !(x.innerText.trim() || x.getAttribute('aria-label') || x.getAttribute('aria-labelledby'))).length);
    assert.strictEqual(sansNom, 0, 'boutons sans nom accessible');
    assert.strictEqual(await p.evaluate(() => document.activeElement.id), 'titre-etape', 'focus placé sur le titre de l’étape');
    const ids = await p.evaluate(() => { const v = [...document.querySelectorAll('[id]')].map((x) => x.id); return v.filter((x, i) => v.indexOf(x) !== i); });
    assert.deepStrictEqual(ids, [], 'identifiants dupliqués');
    await p.context().close();
  });
  await test('Audit axe-core (WCAG 2.1 A/AA) sur les 5 étapes à 390 px', async () => {
    if (!axeSource) { console.log('      (axe-core non installé : audit ignoré)'); return; }
    const graves = violationsAxe.filter((v) => v.impact === 'critical' || v.impact === 'serious');
    violationsAxe.forEach((v) => console.log(`      étape ${v.etape} – ${v.impact} – ${v.id} (${v.nb}) : ${v.aide} → ${v.cibles.join(', ')}`));
    assert.strictEqual(graves.length, 0, graves.length + ' violation(s) grave(s)');
  });
  await test('Logo officiel chargé sans modification (fichier identique à l’original)', async () => {
    const p = await nouvellePage();
    const dims = await p.evaluate(() => { const i = document.getElementById('logo'); return [i.naturalWidth, i.naturalHeight, i.hidden]; });
    assert.ok(dims[0] > 0 && !dims[2], 'logo affiché');
    assert.deepStrictEqual(dims.slice(0, 2), [2016, 448], 'dimensions d\u2019origine');
    const empreinte = require('crypto').createHash('sha256').update(fs.readFileSync(path.join(RACINE, 'assets/img/logo-soifasolair.png'))).digest('hex');
    assert.strictEqual(empreinte, '638fdbc55d66829c69cb9308413bb716e3458ea505c093e8c108d28d20e903c7', 'empreinte SHA-256 du fichier original');
    await p.context().close();
  });
  await test('Performance : poids total et temps de chargement local', async () => {
    const fichiers = ['estimation.html', 'assets/css/soifa.css', 'assets/css/estimation.css', 'assets/img/logo-soifasolair.png',
      ...fs.readdirSync(path.join(RACINE, 'assets/js/commun')).map((f) => 'assets/js/commun/' + f),
      ...fs.readdirSync(path.join(RACINE, 'assets/js/estimation')).map((f) => 'assets/js/estimation/' + f), 'assets/js/config.js'];
    const octets = fichiers.reduce((s, f) => s + fs.statSync(path.join(RACINE, f)).size, 0);
    const p = await nouvellePage();
    const t = await p.evaluate(() => { const n = performance.getEntriesByType('navigation')[0]; return Math.round(n.domContentLoadedEventEnd); });
    console.log(`      ${fichiers.length} fichiers, ${(octets / 1024).toFixed(0)} Ko au total (non compressés), DOMContentLoaded en ${t} ms`);
    assert.ok(octets < 600 * 1024, 'poids total < 600 Ko (dont logo original ≈ 291 Ko)');
    await p.context().close();
  });

  await navigateur.close();
  const ok = resultats.filter((r) => r.ok).length;
  console.log(`\n${ok} test(s) réussi(s), ${resultats.length - ok} échec(s).`);
  fs.writeFileSync(path.join(__dirname, 'resultats-e2e.json'), JSON.stringify({ date: new Date().toISOString(), resultats, violationsAxe }, null, 2));
  process.exit(ok === resultats.length ? 0 : 1);
})().catch((e) => { console.error(e); process.exit(1); });
