# Bobo English — Matrice de tests (version 2026.12.13c)

Légende : ✅ réussi (preuve disponible) · ❌ échec · ⬜ **non testé** · 🤖 automatisé (Playwright/Chromium headless) · 👤 manuel

> Les tests 🤖 se font dans un Chromium sans écran, avec une voix système et un micro **simulés**. Ils ne remplacent ni un téléphone réel, ni le tactile, ni le son entendu, ni la voix d'un enfant.

| # | Cas | Bureau 1100 px 🤖 | Émulation 390 px 🤖 | Android réel 👤 | iPhone/iPad 👤 |
|---|---|---|---|---|---|
| 1 | Aucun débordement, en-tête complet (Album, Accueil, ⚙️) | ✅ | ✅ (17 écrans) | ⬜ | ⬜ |
| 2 | Rotation portrait ↔ paysage | — | ⬜ | ⬜ | ⬜ |
| 3 | Clics rapides / double-clic : gains uniques (histoire, mission, maison) | ✅ | — | ⬜ | ⬜ |
| 4 | Micro refusé (simulé) : message de pratique, pas de « I am listening » | ✅ | — | ⬜ | ⬜ |
| 5 | Micro accordé, mot reconnu (simulé) : « dit correctement » +1, mission micro +1 | ✅ | — | ⬜ | ⬜ |
| 6 | Micro accordé, mot raté (simulé) : aucune mission micro créditée | ✅ | — | ⬜ | ⬜ |
| 7 | Voix d'un vrai enfant reconnue | ⬜ | ⬜ | ⬜ | ⬜ |
| 8 | Son entendu au 1er geste (voix système / ElevenLabs) | ⬜ | ⬜ | ⬜ | ⬜ |
| 9 | Coupure / reprise (appel, autre app, écran verrouillé) | ⬜ | ⬜ | ⬜ | ⬜ |
| 10 | Appareil sans 3D : message clair + activités 2D (niveaux 2 à 6) | ✅ (WebGL désactivé) | — | ⬜ | ⬜ |
| 11 | Vraie 3D : rendu, collisions, fluidité | ⬜ (pas de three.js hors ligne ici) | ⬜ | ⬜ | ⬜ |
| 12 | Non-lecteur : la consigne reste dans la bulle ; le survol lit le bouton | ✅ souris | — | ⬜ tactile (appui long) | ⬜ |
| 13 | Export : la clé n'est pas dans le fichier (clé factice) | ✅ | — | ⬜ | ⬜ |
| 14 | Import d'une sauvegarde | ⬜ | ⬜ | ⬜ | ⬜ |
| 15 | Synchro multiappareil | ⬜ (aucun compte de test créé) | ⬜ | ⬜ | ⬜ |
| 16 | Pause après la durée limite | ⬜ | ⬜ | ⬜ | ⬜ |
| 17 | Installation PWA / hors ligne | ⬜ | ⬜ | ⬜ | ⬜ |

Pour chaque test manuel, noter : appareil, navigateur et version, taille d'écran, résultat, capture.
