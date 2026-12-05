# Calepinage toiture — Kit 20 kVA (PI NUK26N220828) — pré-étude du 05/12/2026

32 panneaux NUUKO NKM630N-132BDR12 (2 382 × 1 134 × 30 mm, 33,5 kg, 630 W) = 20,16 kWc · 2 onduleurs Growatt SPE 10000ES (2 MPPT chacun) · 4 chaînes de 8.
Hypothèses : pose à plat, joints de 20 mm entre panneaux et entre rangées, marge 500 mm recommandée (300 mm minimum), passage d'entretien de 600 mm au milieu (remplace un joint de 20 mm), 2 rails par rangée de la longueur de la rangée. Calcul : `calcul.py` → `resultats.json`.

| # | Disposition | Champ occupé (m) | Toiture minimale, marges 0,5 m (m · m²) | Toiture minimale, marges 0,3 m (m · m²) | Rails (m) | Chaînes |
|---|---|---|---|---|---|---|
| 1 | Portrait 4 rangées × 8 | 9,212 × 9,588 | 10,212 × 10,588 · 108,1 | 9,812 × 10,188 · 100,0 | 73,7 | 1 chaîne = 1 rangée |
| 2 | Portrait 8 rangées × 4 | 4,596 × 19,196 | 5,596 × 20,196 · 113,0 | 5,196 × 19,796 · 102,9 | 73,5 | 1 chaîne = 2 rangées de 4 |
| 3 | Portrait 2 rangées × 16 | 18,444 × 4,784 | 19,444 × 5,784 · 112,5 | 19,044 × 5,384 · 102,5 | 73,8 | 2 chaînes par rangée |
| 4 | Paysage 8 rangées × 4 | 9,588 × 9,212 | 10,588 × 10,212 · 108,1 | 10,188 × 9,812 · 100,0 | 153,4 | 1 chaîne = 2 rangées de 4 |
| 5 | Paysage 4 rangées × 8 | 19,196 × 4,596 | 20,196 × 5,596 · 113,0 | 19,796 × 5,196 · 102,9 | 153,6 | 1 chaîne = 1 rangée |

(Champ occupé = longueur d'une rangée × profondeur de toutes les rangées, sans passage.)

## Toiture de 15 m × 10 m (marges restantes de chaque côté)
| # | Rangées parallèles au côté de 15 m | Rangées parallèles au côté de 10 m |
|---|---|---|
| 1 | Non (0,206 m < 0,30 m dans le sens 10 m) | **Oui** : 0,394 m (sens 10 m) · 2,706 m (sens 15 m) ; **passage 600 mm possible** (il reste 2,416 m) |
| 2 | Non (le champ fait 19,2 m) | Non |
| 3 | Non (18,4 m > 15 m) | Non |
| 4 | **Oui** : 2,706 m (sens 15 m) · 0,394 m (sens 10 m) ; passage impossible (il resterait 0,104 m) | Non (0,206 m) |
| 5 | Non (19,2 m > 15 m) | Non |

**Aucune disposition à rangées identiques ne respecte la marge recommandée de 500 mm partout sur 15 × 10 m** : le côté de 10 m ne laisse que 0,394 m de chaque côté (au-dessus du minimum de 0,300 m). Pour 500 mm partout, il faut au moins 10,212 × 10,588 m (dispositions 1 ou 4).

## Recommandation : disposition 1 — portrait, 4 rangées de 8, rangées parallèles au côté de 10 m
- Une rangée = une chaîne de 8 (câblage le plus simple) : rangées 1-2 → onduleur 1 (MPPT 1 et 2), rangées 3-4 → onduleur 2.
- Passage d'entretien de 600 mm entre la 2e et la 3e rangée, qui sépare aussi les deux onduleurs.
- Moitié moins de rails qu'en paysage : 73,7 m (contre 153,4 m).
- Marges : 0,394 m le long des côtés de 15 m (minimum respecté), 2,416 m aux deux extrémités avec le passage.
Plan : `plan_recommande_disposition1.png`. Variante sans passage : disposition 4 (`plan_variante_disposition4.png`).

## À vérifier avant l'installation (non calculé ici)
- Tensions des chaînes de 8 en série (Voc à froid, Vmp) par rapport à la plage MPPT et à la tension maximale des Growatt SPE 10000ES : à contrôler avec les deux fiches techniques.
- Rails : longueur nette, sans débords, éclisses ni chutes ; prévoir les fixations selon la charpente, l'exposition au vent et les instructions du fabricant.
- Charge sur la toiture (32 × 33,5 kg = 1 072 kg, plus les rails), ombrages, orientation, obstacles et règles locales de distance aux rives.

## Mise à jour — toiture confirmée de 13 m × 10,50 m (local 12 × 10 m, une pente vers la largeur, débord de 0,50 m aux pignons)
Calcul : `calcul_13x10_5.py` → `resultats_13x10_5.json` ; plan : `plan_13x10_5_recommande.png`. Mêmes règles qu'au-dessus (joints de 20 mm, marges 0,5 / 0,3 m, passage de 600 mm). Cotes mesurées dans le plan du toit (rampant).
- **Disposition recommandée (grand côté du panneau dans le sens des 13 m, rangées de 8 le long du côté de 10,50 m, donc dans la pente)** : champ 9,212 m × 9,588 m. Marges de 0,644 m de chaque côté dans le sens des 10,50 m et de 1,706 m dans le sens des 13 m. **La marge de 500 mm est respectée partout.** Le passage de 600 mm est possible entre les rangées 2 et 3 (il reste 1,416 m aux extrémités). Rails : 73,7 m nets.
- Variante « grand côté dans la pente » (8 rangées de 4, rangées le long des 13 m) : la marge de 500 mm est respectée (1,706 m / 0,644 m), mais le passage est impossible et il faut 153,4 m de rails.
- Les autres dispositions (rangées de 16, ou 8 rangées de 4 avec le grand côté dans le sens des 13 m) dépassent la toiture.
Vocabulaire commun avec Design Pro : « grand côté sens longueur » / « grand côté dans la pente ».

## Harmonisation avec Design Pro (consignes du PDG, soir du 05/12/2026)
0,02 m entre panneaux d'une même chaîne · **0,10 m entre deux chaînes** (« petit espace », valeur à confirmer par le PDG) · 0,60 m de passage entre les chaînes 2 et 3 · rails dépassant de 0,10 m à chaque bout.
Disposition recommandée sur 13 × 10,50 m : champ 9,212 m (sens 10,50 m) × 10,328 m (sens 13 m) ; marges de 0,644 m et de 1,336 m de chaque côté → **la marge de 500 mm est respectée partout**. Rails : 8 × 9,412 m = **75,3 m**.
