# SOIFASOLAÏR AI CREATIVE STUDIO V3.0 — rapport d'intégration (30/11/2026)

Branche de travail : `ccr-1e6057de-dl82ly` (rien dans `main`, site Internet non modifié).
Machine Cloud : 4 processeurs, 15 Go de RAM, **pas de GPU**, Python 3.13, Node 22, ffmpeg 6.1.
Restauration en nouvelle session : `bash studio/setup_studio.sh` puis `python3 studio/tests/run_tests.py`.

## 1. Réseau : ce qui est accessible ici
| Accessible | Bloqué |
|---|---|
| PyPI (pip), npm, raw.githubusercontent.com, storage.googleapis.com (modèles MediaPipe) | Hugging Face, téléchargements GitHub (releases), API GitHub hors de ce dépôt, openaipublic (Whisper), dl.fbaipublicfiles (Demucs), remotion.dev et CDN |

Conséquence : tout outil dont les modèles viennent de Hugging Face ou de GitHub Releases ne peut pas fonctionner ici (rembg, SAM2, Real-ESRGAN, Whisper, faster-whisper, Piper, Kokoro, Coqui, Demucs, AudioCraft, ComfyUI, Diffusers). La plupart demandent en plus un GPU.

## 2. Outils réellement opérationnels (testés)
| Outil | Rôle | Test |
|---|---|---|
| **Blender 5.3 (bpy) + Cycles CPU + OpenImageDenoise** | Rendu 3D réaliste : studio, sol miroir, éclairage, profondeur de champ, **vraies photos produits en scène** | Plan produit 5 s en 720p (≈ 10 s/image) |
| Moteur PIL/numpy du studio | Motion design, cartes, graphiques, sous-titres incrustés | Vidéos « Deux maisons » (3 min) et « Karim & Amina » (1 min) |
| Remotion 4.0.290 + Chromium local | Modèles React configurables (intro de marque 9:16, 16:9, 1:1) | Rendu 5 s en 11 s |
| OpenCV 5.1 | Détourage GrabCut, traitements | Détourage photo test |
| MediaPipe 1.2.3 (modèles Google) | Silhouette de personne, détection de visages, pose | Pipeline exécuté ; **à valider sur une vraie vidéo de présentateur** |
| ffmpeg (vidstab, afftdn, loudnorm, sidechain) | Stabilisation, débruitage, mixage, normalisation | Mix -16,2 LUFS / -2 dBTP |
| moviepy 2.2, pydub, scipy | Montage et audio en Python | Import et usage testés |
| Speko (API) — voix Cartesia | Voix off officielle | 31 phrases générées aujourd'hui |

Résultat de la suite de tests `tests/run_tests.py` : **6 / 6 OK** (QC, SRT/VTT, multiformat, photo → vidéo, VFX, Remotion).

## 3. Compétences installées (`.claude/skills/`, 21 Skills)
`studio-soifasolair` (chef d'orchestre) · direction-artistique · production-publicitaire · scenarisation · storyboard · motion-design · remotion · montage-video · effets-vfx · animation-3d · animation-technique-solaire · traitement-images · detourage-intelligent · production-audio · voix-off · sous-titrage · marketing-digital · identite-visuelle · controle-qualite · export-multiplateforme · optimisation-couts.
Chaque SKILL.md contient : quand l'utiliser, commandes réelles, exemples, règles de marque et de sécurité, vérifications.

## 4. Commandes disponibles
```
bash studio/setup_studio.sh                                   # restaurer l'environnement
python3 studio/tests/run_tests.py                             # tests réels
cd studio && python3 -m soifa_studio.qc VIDEO.mp4 --format 9x16        # contrôle qualité
cd studio && python3 -m soifa_studio.export MASTER.mp4 base 16x9 1x1 4x5  # déclinaisons
cd studio && python3 -m soifa_studio.photo2video PHOTO OUT.mp4 --titre "…" --ligne "…"
cd studio && python3 -m soifa_studio.vfx texte|visages|stab IN.mp4 OUT.mp4 ["TEXTE"]
cd studio/blender3d && PHOTO=… python3 scenes.py photo DOSSIER --n 150 --frames 1-150 --samples 16 --res 720x1280
cd studio/blender3d && python3 habiller.py DOSSIER OUT.mp4 "Titre" "Sous-ligne"
cd studio/remotion && node render.mjs IntroMarque-9x16 out/intro.mp4 '{"annonce":"…"}'
```

## 5. Démonstrations produites (`studio/demos/`)
- `blender_produit_kit.mp4` : vraie photo du kit dans un studio 3D réaliste (sol miroir, contre-jours, travelling).
- `blender_hero_test_*.png` : armoire 3D procédurale (test de matières et d'éclairage).
- `remotion_intro_9x16.mp4`, `remotion_intro_1x1.mp4` : intro de marque configurable.
- `karim_amina_16x9.mp4`, `_1x1.mp4`, `_4x5.mp4` : déclinaisons ; `karim_amina.srt/.vtt` : sous-titres.
- `photo2video_demo.mp4`, `vfx_*_test.mp4` : tests techniques.

## 6. Outils nécessitant un GPU ou une API
- **GPU** (non disponible) : SAM2, Real-ESRGAN, ComfyUI, Diffusers, AudioCraft, Demucs (lent sur CPU), Blender EEVEE (Cycles CPU utilisé à la place).
- **API payantes** (accord préalable obligatoire) : Speko (voix et transcription), générateurs vidéo IA des connecteurs (ElevenLabs, Adobe, Canva, Picsart…).

## 7. Limites techniques
- Rendu 3D sur CPU : ≈ 10 s par image en 720p pour un plan photo produit, ≈ 17 s en 540p pour une scène 3D complète → réserver le 3D aux plans « héros » de 4 à 8 s.
- Pas de vrai 360° d'un produit sans photos sous plusieurs angles ; une photo plate n'autorise qu'un mouvement de caméra limité.
- Rushes reçus en 432×768 : à montrer en fenêtre, pas en plein écran.
- `/plugin` indisponible : les Skills Remotion officiels sont remplacés par `studio/remotion/` et le Skill `remotion`.
- Soifa Kids Studio : non démarré dans cette session (à traiter séparément, ressources à isoler).

## 8. Coûts
Rendu, musique, montage, 3D, VFX : gratuits (local). Seule dépense de la session : la synthèse vocale Speko (31 phrases).

## 9. Points à valider par la direction
1. **Catalogue v19** : la gamme indique « Kit hybride 11 kVA – 30 kWh » (SFS-05B-05), alors que la vidéo « Deux maisons, trois kits » parle de **11 kVA – 20 kWh** (selon votre demande). Laquelle est juste ?
2. Plusieurs photos produits portent des mentions non validées (garanties 5 ou 10 ans, « durée de vie 22 ans », « remplacement gratuit », « 8000 cycles », « conception gratuite ») : je ne les utilise pas tant qu'elles ne sont pas validées par écrit. Détail : `kit_studio_video/media/INVENTAIRE.md`.
3. Les photos produits originales du catalogue (dossier `03_Images_produits_par_collection/`) ne sont pas dans le zip : les envoyer permettrait des rendus nets de chaque produit.

## 10. Améliorations futures
Modèles Remotion supplémentaires (comparaison de 3 kits, carte de prix, fin S'abonner) ; scène Blender « commerce équipé » et « maison jour/nuit » ; Soifa Kids Studio ; transcription automatique via Speko après accord sur le coût.
