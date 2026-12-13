# Tests automatisés (Playwright)

Prérequis : `pip install playwright && playwright install chromium`

| Fichier | Vérifie |
|---|---|
| `test_tadv.py` | Les aventures 3D des niveaux 2 à 6 ne plantent plus : WebGL normal, mode simple, appareil sans WebGL (message clair, retour au menu, aucun TypeError) |
| `test_tdev.py` | Le profil test n'apparaît ni dans le choix des joueurs ni dans le défi ; les outils techniques sont rangés (et cachés en édition commerciale) ; l'export ne contient pas la clé ElevenLabs ; le numéro de version est affiché |
| `test_tmast.py` | « Find it » avec une erreur corrigée : 3 étoiles gardées, mais titre « Bravo », pas « Parfait » ; « Je l'ai dit » = « Good practice », pas un faux « Excellent » |
| `test_tfree.py` | Édition commerciale : seul le monde 1 est gratuit ; l'édition famille est inchangée |

| `test_n01.py` | Défi en famille : le profil technique (créé en premier) ne reçoit ni tour ni score ; un vrai enfant nommé « Test » joue normalement |
| `test_n2.py` | Bilan d'histoire = gain réel (+2 ⭐ · +6 pièces, double-clic final compris) ; libellés d'objectifs ; bulle cohérente quand le micro est refusé ; solde de la maison = en-tête ; bouton « ne lit pas encore » |
| `test_390.py` | Émulation 390 px (Chromium, tactile) : aucun débordement horizontal, en-tête complet visible, cibles d'en-tête ≥ 44 px, sur 17 écrans |

| `test_r.py` | 3e audit : R01 (mission micro → mission de pratique sans micro ; 4 « Je l'ai dit » + 1 Skip ≠ micro ; mot reconnu / raté simulés), R02 (« Belle pratique! »), R03 (la consigne reste dans la bulle pendant les transitions), R04 (en-tête mis à jour) |
| `test_mem.py` | Memory : 2 paires ratées → « Bravo! » (3 ⭐) ; 0 ratée → « Parfait! » |
| `test_hov.py` | Non-lecteur : un survol volontaire lit « Yes / Oui » sans remplacer la question |

| `test_c01.py` | Bonus de fin : sortie 120-140 ms après le bilan (Accueil, parents, changement de joueur, rechargement, boutons de fin), animation réduite, et contrôle sans sortie. Vérifie les pièces **en mémoire et après rechargement** et que l'autre profil n'est pas crédité. Lancer avec `all` ou une liste d'indices (`0,1,3`). |

| `test_rewards.py` | Coffre du jour (double-clic, puis départ après 0,15 s), achat de la maison (double-clic sur Acheter), mission (double-clic sur Récupérer), export → modification → import, import d'un fichier invalide |
| `test_pass.py` | Seuil de passage (100 % par défaut, 90 % choisi par le parent → niveau 2 ouvert), bilan parents (pluriels, « À réviser ensuite »), bouton Réécouter dans Course et Memory |
| `test_widths.py <largeur>` | 18 écrans à 360 / 390 / 412 / 768 / 1280 px : débordements, cibles < 40 px, présence de Réécouter |
| `monkey.py <niveaux> <minutes> <graine> <largeur> <test\|new>` | Joueur aléatoire : clics, double-clics, retours, rechargements et changements de joueur sur tous les écrans accessibles ; liste les erreurs JavaScript avec l'écran en cause |

| `test_decisions.py` | Décisions de Chris (13 déc.) : 80 % ouvre le niveau suivant (70 % non), textes 💯 maîtrise ; « Continuer » (nouveau profil, autre joueur, mot à réviser en premier, niveau 2) ; chanson Pause / Reprendre (temps figé), pas de voix de Bobo pendant la chanson, arrêt à l'Accueil. Pour les MP3, mettre les fichiers .mp3 à côté de index.html. |
| `test_exam_review.py` | Une réponse jugée fausse par le parent dans un examen → mot ajouté aux révisions → proposé par « Continuer » |

| `test_stabilisation.py [trophy exam cont a11y race low]` | Audit du 14 déc. : trophée = 9 ⭐ dans chaque thème (Actions 0/3/6/9, ancien trophée conservé, trophée gagné en jouant), consigne et « Il manque » des examens, sortie de révision de Continuer + rotation, nom accessible des couleurs, course (0 erreur → Parfait, 1 erreur → Bravo, score faible → 2 ⭐) |
| `test_hubscan.py` | 44 profils variés (âges, étoiles, jeux faits, mots ratés, examens, niveaux, non-lecteur, sans micro, profil test) : l'accueil s'affiche et « Continuer » s'ouvre sans erreur. Reproduit le bug de la 13f (4 profils sur 44) |

Note sur les tests : ne pas ré-injecter les données de départ à chaque chargement avec `add_init_script` + `sessionStorage`. Chromium peut ne pas avoir encore enregistré `sessionStorage` au rechargement, ce qui réinjecte l'état initial et ressemble à une perte de progrès. `test_c01.py` écrit les données une seule fois.

Lancer : `python3 tests/test_tadv.py` (et ainsi de suite). Chaque script affiche ses résultats et la liste des erreurs JavaScript, qui doit être vide.
Limite : three.js vient d'un CDN. Sans internet, la 3D elle-même n'est pas testée, seulement le comportement de repli.
