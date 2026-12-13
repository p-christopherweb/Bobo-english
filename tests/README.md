# Tests automatisés (Playwright)

Prérequis : `pip install playwright && playwright install chromium`

| Fichier | Vérifie |
|---|---|
| `test_tadv.py` | Les aventures 3D des niveaux 2 à 6 ne plantent plus : WebGL normal, mode simple, appareil sans WebGL (message clair, retour au menu, aucun TypeError) |
| `test_tdev.py` | Le profil test n'apparaît ni dans le choix des joueurs ni dans le défi ; les outils techniques sont rangés (et cachés en édition commerciale) ; l'export ne contient pas la clé ElevenLabs ; le numéro de version est affiché |
| `test_tmast.py` | « Find it » avec une erreur corrigée : 3 étoiles gardées, mais titre « Bravo », pas « Parfait » ; « Je l'ai dit » = « Good practice », pas un faux « Excellent » |
| `test_tfree.py` | Édition commerciale : seul le monde 1 est gratuit ; l'édition famille est inchangée |

Lancer : `python3 tests/test_tadv.py` (et ainsi de suite). Chaque script affiche ses résultats et la liste des erreurs JavaScript, qui doit être vide.
Limite : three.js vient d'un CDN. Sans internet, la 3D elle-même n'est pas testée, seulement le comportement de repli.
