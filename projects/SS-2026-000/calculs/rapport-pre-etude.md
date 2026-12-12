# Pré-étude SS-2026-000 — DOCUMENT INTERNE

Statut : PRÉ-ÉTUDE — calculs reproductibles, à contre-expertiser. Plans de principe uniquement.

## Bilan énergétique

| Scénario | Énergie/jour (kWh) | Diurne (kWh) | Nocturne (kWh) |
|---|---:|---:|---:|
| modere | 8,99 | 4,14 | 4,85 |
| normal | 11,26 | 5,42 | 5,83 |
| intensif | 13,52 | 6,70 | 6,82 |

- Pointe simultanée probable : **1,58 kW / 1,83 kVA** (vers 20 h)
- Pointe avec un démarrage moteur (Climatiseur 12 000 BTU/h) : 4,13 kVA (ESTIMÉ)
- Enveloppe maximale (tout en marche) : 2,46 kW

## Variantes

| Variante | PV | Batterie (nominale / utile AC) | Onduleur | Production moy. / défav. | Conforme |
|---|---|---|---|---|---|
| A — économique fiable | 10 × MODULE-SYNTH-550 = 5,50 kWc | 2 × = 10,24 / 6,66 kWh | OND-HYB-SYNTH-6K | 20,62 / 14,44 kWh | OUI |
| B — équilibrée | 10 × MODULE-SYNTH-550 = 5,50 kWc | 3 × = 15,36 / 9,99 kWh | OND-HYB-SYNTH-8K | 20,62 / 14,44 kWh | OUI |

## Contrôles par variante

### A — économique fiable
- OK — Voc à froid ≤ tension DC max : 255,99 / limite 500,00
- OK — Vmp à chaud ≥ MPPT min : 177,45 / limite 120,00
- OK — Vmp à froid ≤ MPPT max : 216,62 / limite 450,00
- OK — Vmp à chaud ≥ tension de démarrage : 177,45 / limite 150,00
- OK — Imp ≤ courant d'entrée max : 13,13 / limite 18,00
- OK — Isc corrigé ≤ Isc max admissible : 14,30 / limite 22,00
- OK — P nominale ≥ pointe probable (kW) : 1,90 / limite 6,00
- OK — S nominale ≥ pointe probable (kVA) : 2,20 / limite 6,00
- OK — Surcharge ≥ démarrage (kVA) : 4,13 / limite 12,00
- OK — Puissance PV ≤ maximum admissible (kWc) : 5,50 / limite 8,00
- OK — Courant DC à tension minimale 140,98 A ≤ admissible BMS 180,00 A

### B — équilibrée
- OK — Voc à froid ≤ tension DC max : 255,99 / limite 500,00
- OK — Vmp à chaud ≥ MPPT min : 177,45 / limite 120,00
- OK — Vmp à froid ≤ MPPT max : 216,62 / limite 450,00
- OK — Vmp à chaud ≥ tension de démarrage : 177,45 / limite 150,00
- OK — Imp ≤ courant d'entrée max : 13,13 / limite 18,00
- OK — Isc corrigé ≤ Isc max admissible : 14,30 / limite 22,00
- OK — P nominale ≥ pointe probable (kW) : 1,90 / limite 8,00
- OK — S nominale ≥ pointe probable (kVA) : 2,20 / limite 8,00
- OK — Surcharge ≥ démarrage (kVA) : 4,13 / limite 16,00
- OK — Puissance PV ≤ maximum admissible (kWc) : 5,50 / limite 10,40
- OK — Courant DC à tension minimale 187,97 A ≤ admissible BMS 270,00 A

## Alertes

- Facteur de démarrage absent (À VÉRIFIER par fiche ou pince à mesure d'appel) : Pompe de surface
