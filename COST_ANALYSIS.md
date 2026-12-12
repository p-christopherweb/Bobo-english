# Bobo English — Analyse des coûts (estimations à mesurer)

## Coûts de départ
| Poste | Coût | Quand |
|---|---|---|
| Compte Google Play Console | 25 USD, une fois | Avant le test interne |
| ElevenLabs, forfait avec licence commerciale, 1 mois | environ 6 à 22 USD | Pour générer toutes les voix une seule fois |
| Nom de domaine (site + politique de confidentialité) | environ 15 USD/an | Avant la fiche Play |
| Compte Apple Developer | 99 USD/an | Phase 2 (iOS) seulement |
| Avis juridique (vie privée des enfants) | variable | Recommandé avant le lancement |

## Voix
- `tools/build_audio.py` repère environ **16 000 caractères** de phrases fixes, soit environ **1,60 USD** à 0,10 USD par 1 000 caractères.
- Avec les encouragements et les phrases construites à la volée, viser **moins de 50 000 caractères**, soit moins de 5 USD au total.
- **Après la génération, chaque partie jouée ne coûte plus rien** : les mp3 sont livrés avec l'appli.

## Coûts mensuels de fonctionnement
| Service | Gratuit jusqu'à… | Au-delà |
|---|---|---|
| Firebase Auth / Firestore / Realtime DB | Forfait gratuit Spark (quotas quotidiens) | Forfait Blaze à l'usage : quelques sous par utilisateur actif |
| RevenueCat | 2 500 USD de revenus mensuels suivis | 1 % des revenus suivis |
| Google Play | — | 15 % sur les abonnements (règles différentes dans l'EEE) |
| Hébergement du site | GitHub Pages gratuit | — |

## Coût variable par abonné Premium (cible : moins de 1 USD/mois)
| Élément | Estimation |
|---|---|
| IA en temps réel | **0 $** (voix pré-générées, aucun appel API pendant le jeu) |
| Firebase (synchro, jeu en ligne familial) | environ 0,01 à 0,05 $ |
| RevenueCat (au-delà du seuil) | environ 0,10 $ (1 % de 9,99 $) |
| **Total hors commission** | **environ 0,05 à 0,15 $ par mois** |

La commission de la boutique (environ 1,50 $ sur 9,99 $) et les taxes ne sont pas des coûts techniques, mais elles réduisent le revenu net (voir MONETIZATION.md).

## Garde-fous à mettre en place
- Alerte de budget dans la console Google Cloud et Firebase (par exemple 10 $/mois).
- Aucune fonction d'IA en temps réel sans quota par utilisateur, plafond mensuel et cache.
- Jeu en ligne : envois limités à 150 ms pendant le mouvement et 4 s à l'arrêt (déjà en place).
