# Bobo English — Monétisation

## Modèle : Freemium, sans carte bancaire pour commencer

| | Gratuit (pour toujours) | Premium |
|---|---|---|
| Prix | 0 $ — aucune carte, aucun essai qui se change en abonnement | 9,99 $/mois ou 99,99 $/année |
| Île | Monde 1 seulement (tous ses mini-jeux et son examen) | Les 12 mondes |
| Niveaux | Aucun (le niveau 2 demande 100 % aux 12 examens de l'île) | Les 6 niveaux complets (village, rivière, ville, espace, royaume) |
| Aventure 3D | Île 3D, trésors du jour | Toutes les aventures 3D |
| Chansons | Toutes | Toutes |
| Personnages | Bobo et ceux gagnés dans la partie gratuite | Tous |
| Suivi parent | De base | Détaillé |
| Publicité | Aucune | Aucune |

Les limites sont dans `FREE` (fichier `index.html`, bloc « ÉDITION COMMERCIALE ») : `worlds:1`, `houses:{}` (décision de Chris, 13 déc. 2026). On peut les ajuster sans toucher au reste du code.

## Prix et revenus nets (estimations, avant taxes)

- Mensuel : 9,99 $. Annuel : 99,99 $, soit environ 8,33 $/mois et une **économie de 19,89 $ (≈ 16,6 %)** par rapport à 12 mois à 9,99 $ (119,88 $).
- La page affiche toujours **le montant total facturé** (« 99,99 $ facturés une fois par année »), jamais un faux prix mensuel.
- Commission Google Play sur les abonnements : **15 %** dans la plupart des pays. Les règles sont différentes dans l'Espace économique européen pour les nouvelles installations depuis le 30 juin 2026 : à revérifier avant le lancement.
  - Net d'environ **8,49 $** par mois pour un abonnement mensuel, avant taxes et remboursements.
- Google Play affiche les prix dans la devise locale de chaque pays (à configurer dans la console).

| Abonnés mensuels | Revenu brut | Environ net après 15 % |
|---|---|---|
| 100 | 999 $ | 849 $ |
| 500 | 4 995 $ | 4 246 $ |
| 1 000 | 9 990 $ | 8 492 $ |
| 5 000 | 49 950 $ | 42 458 $ |
| 10 000 | 99 900 $ | 84 915 $ |

Ce sont des simulations, pas des prévisions. Il faut aussi retirer RevenueCat (1 % au-delà de 2 500 $ de revenus mensuels suivis), les taxes et les coûts techniques.

## Parcours de conversion

Installation → jeu gratuit tout de suite → plaisir → l'enfant touche un contenu ⭐ → écran « Demande à un adulte » (aucune pression) → contrôle parental → page Premium pour le parent.

Règles :
- Jamais de paiement obligatoire avant d'avoir joué.
- Jamais de compte à rebours, de fausse urgence ou de message culpabilisant pour l'enfant.
- Tout achat passe par le contrôle parental, puis par la boîte de paiement de Google Play.
- Pas de loot boxes payantes ; les trésors et coffres restent gratuits et ne se vendent pas.

## Mise en œuvre technique

- `EDITION` : `family` (par défaut) ou `commercial`. En `family`, tout reste débloqué, comme aujourd'hui pour les enfants de Chris.
- `isPremium()` vaut vrai si l'édition est `family`, sinon il faut un droit Premium vérifié.
- Les droits viennent de la boutique par `window.BoboBilling.getEntitlement()`, branché plus tard sur RevenueCat (vérification côté serveur des reçus Google Play).
- Le cache local (`bobo-ent`) ne sert qu'au mode hors ligne et **expire après 7 jours maximum**. Ce n'est jamais une preuve d'abonnement.
- `BoboBilling.purchase(id)` et `restore()` ouvrent les écrans de Google Play.
- Les annulations, remboursements et expirations sont gérés par RevenueCat et Google Play ; l'appli revérifie au démarrage.

## À décider par Chris
- ✅ Partie gratuite : 1 monde (décidé le 13 déc. 2026).
- Offrir un **essai gratuit sans carte** ? Ce n'est pas possible tel quel dans Google Play, qui exige un moyen de paiement pour un essai d'abonnement. La version gratuite permanente joue ce rôle.
- Un abonnement « famille » pour plusieurs enfants est déjà inclus : un abonnement couvre tous les profils de l'appareil et du compte.
