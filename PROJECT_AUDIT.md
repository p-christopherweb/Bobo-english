# Bobo English — Audit du projet (12 décembre 2026)

> Audit fait sur le dépôt `p-christopherweb/Bobo-english` (branche `main`, version `bobo-v61`) et le fichier maître.
> Rien n'a été publié ni dépensé. Les modifications commerciales sont sur la branche `commercial`.

## 1. État réel du projet

Bobo English est aujourd'hui une **application familiale qui marche bien** : 3 enfants l'utilisent tous les jours sur PC, laptop et cellulaire.
Le produit éducatif est avancé. L'**infrastructure commerciale n'existe pas encore** : pas d'app Android native, pas d'abonnement, pas de politique de confidentialité, pas de tests automatisés.

### Technologie

| Élément | Ce qui est utilisé |
|---|---|
| Appli | **Un seul fichier HTML** (~600 Ko de JavaScript, ~4 300 lignes), sans framework ni étape de build |
| Distribution | PWA sur GitHub Pages (`sw.js`, `manifest.webmanifest`), raccourci Edge sur PC, artefact Claude |
| 3D | three.js chargé depuis un **CDN** ; modèles GLB (Kenney Space Kit, Stylized Nature MegaKit, cube pets, 8 personnages Meshy) |
| Voix | ElevenLabs appelé **depuis l'appareil avec la clé du parent**, cache IndexedDB ; repli sur la voix de l'appareil |
| Micro | Web Speech API (Chrome/Edge) pour la reconnaissance ; MediaRecorder pour les examens |
| Comptes / synchro | Firebase en REST : Auth courriel/mot de passe, Firestore (progression + enregistrements d'examens), Realtime Database (jeu en ligne) |
| Données locales | `localStorage` (`bobo-english-v2`) + IndexedDB (audio) |

## 2. Fonctionnalités terminées

- **6 niveaux** : île (12 mondes, 44 thèmes de mots), village des phrases, rivière des descriptions, ville des actions, espace (6 planètes de grammaire), royaume des histoires.
- **Mini-jeux** : apprendre, trouver, oui/non, bulles, mémoire, course, épeler, répète la phrase, écouter et choisir, compléter, **construire la phrase**, comète qui parle, verbes irréguliers par séries.
- **Aventures 3D** pour chaque niveau : déplacement, portes, cadeaux/cristaux avec quiz, animaux qui parlent, décor propre à chaque monde.
- **Progression** : étoiles, pièces, XP 0–1000, autocollants, album, boutique, 8 personnages 3D (skins), maison et vaisseau à décorer, missions du jour, trésors.
- **Examens** par monde, maison et planète, corrigés par le parent ; règle des 100 % pour passer au niveau suivant ; la difficulté monte à 90 % et plus.
- **Espace parents** protégé par une question : profils, examens à corriger, réglages de voix et de micro, test du micro, journal du son, déblocage manuel des niveaux.
- **Synchronisation** PC ↔ cellulaire, y compris les enregistrements d'examens.
- **Jeu en ligne familial** : île/village/etc. partagés, messages rapides prédéfinis seulement, duel en ligne.
- **Aucune publicité, aucun traceur publicitaire.**

## 3. Fonctionnalités manquantes pour une version commerciale

| Priorité | Manque |
|---|---|
| P0 | App Android native (Capacitor ou TWA) |
| P0 | Achats intégrés Google Play + vérification serveur des droits Premium (RevenueCat) |
| P0 | Voix pré-générées livrées avec l'app (aucune clé API côté client) |
| P0 | Reconnaissance vocale native sous Android : **la Web Speech API ne fonctionne pas dans une WebView Android** |
| P0 | Politique de confidentialité, formulaire « Sécurité des données » Play, consentement parental, suppression du compte et des données dans l'app |
| P0 | Audit des licences : modèles Meshy, enregistrements des chansons mp3, voix ElevenLabs générées sur un forfait gratuit |
| P0 | three.js, polices et ressources livrés dans l'app (pas de CDN) |
| P1 | Premier lancement guidé (profil → première activité réussie en moins d'une minute) |
| P1 | Tableau de bord parental : temps de jeu, mots maîtrisés, difficultés, recommandations, limite de temps |
| P1 | Répétition espacée des mots appris |
| P1 | Rapports de plantage et statistiques respectueuses de la vie privée |
| P1 | Optimisation pour Android d'entrée de gamme (ombres, textures, poids des modèles 3D) |
| P1 | Fiche Play Store : icône, captures, vidéo, textes FR/EN |
| P2 | Version iOS, autres langues, outil d'administration du contenu |

## 4. Problèmes techniques et risques

1. **Fichier monolithique** : moteur, contenu, traductions et interface sont mélangés. C'est risqué pour la maintenance et ça bloque « Bobo French / Math ». → Sortir progressivement le contenu en modules JSON (ROADMAP P1).
2. **Aucun test automatisé dans le dépôt** : les tests Playwright ont été faits à part. → Ajouter `tests/` et une CI GitHub Actions.
3. **Clé ElevenLabs dans l'appareil** et dans le fichier d'export. C'est acceptable pour la famille, **interdit pour la version commerciale**. → Corrigé dans l'édition commerciale (voir PROGRESS.md).
4. **Reconnaissance vocale** : elle dépend de Chrome, envoie l'audio aux serveurs de Google et n'existe pas en WebView. → Plugin natif (Android `SpeechRecognizer`, avec reconnaissance hors ligne si possible).
5. **Enregistrements vocaux d'enfants envoyés dans Firestore** (correction des examens). C'est une donnée sensible. → En commercial : stockage local par défaut, synchro seulement avec consentement explicite, effacement automatique.
6. **Poids** : skins 38 Mo, `bobo-assets.js` 16 Mo, chansons 12 Mo. → Compression (Draco/meshopt, textures 512 px), téléchargement à la demande.
7. **Performance 3D** sur téléphones bon marché : ombres 2048 px, beaucoup d'objets. → Mode « graphismes simples » automatique selon l'appareil.
8. **Dépendances réseau** : three.js et Google Fonts viennent d'un CDN. Ça ne marche pas hors ligne et ça appelle des tiers.
9. **Outils de débogage** (`?dbg`, profil test qui débloque tout) : à désactiver dans la version commerciale.
10. **Règles Firebase** : elles sont dans la console, pas dans le dépôt. → Les versionner (`firestore.rules`, `database.rules.json`) et les relire.

## 5. Risques commerciaux

- **Concurrence forte et financée** (Lingokids, Duolingo ABC, Studycat, Buddy.ai…). Notre différence (gratuit sans carte, plus un vrai jeu 3D) est réelle, mais le volume de contenu reste plus petit.
- **Licences des ressources** : à confirmer avant la vente (voir SECURITY.md §6).
- **Marque « Bobo »** : à vérifier dans les registres (OPIC Canada, USPTO, EUIPO) avant d'investir dans le marketing.
- **Conformité enfants** (COPPA, Loi 25, RGPD, politique Familles de Google Play) : il faut une **validation par un juriste**. Ce document ne constitue pas un avis juridique.
- **Équipe d'une personne** : support, mises à jour et revues de la boutique prennent du temps.
- **Revue Google Play** des apps pour enfants : plus stricte (catégorie Familles, publicités, données, contrôle parental).

## 6. Coûts prévisibles (détail dans COST_ANALYSIS.md)

- Démarrage : compte Google Play 25 USD (une fois), forfait ElevenLabs payant **un mois** pour générer les voix avec licence commerciale (environ 6 à 22 USD), nom de domaine environ 15 USD/an.
- Fonctionnement : Firebase gratuit au début ; RevenueCat gratuit sous 2 500 USD de revenus mensuels suivis, puis 1 % ; commission Google Play de 15 % sur les abonnements (règles différentes dans l'EEE).
- Coût variable visé : **moins de 0,10 USD par abonné par mois** sans IA en temps réel. C'est une estimation à mesurer.

## 7. Pourcentage de préparation au lancement : **≈ 35 %**

Calculé sur 23 critères vérifiables (✅ = 1, 🟡 = 0,5) :

| # | Critère | État |
|---|---|---|
| 1 | Activités principales qui marchent sur 6 niveaux | ✅ |
| 2 | Progression et récompenses | ✅ |
| 3 | Espace parents et examens | ✅ |
| 4 | Sauvegarde locale et synchro | ✅ |
| 5 | Aucune publicité ni traceur | ✅ |
| 6 | Jeu en ligne limité à la famille, messages prédéfinis seulement | ✅ |
| 7 | Contrôle parental renforcé (édition commerciale) | ✅ |
| 8 | Contenu gratuit et Premium défini et appliqué | 🟡 (logique faite, à valider) |
| 9 | Page d'abonnement claire | 🟡 (interface faite, sans paiement réel) |
| 10 | Voix sans clé côté client | 🟡 (script prêt, voix pas encore générées) |
| 11 | App Android native | ❌ |
| 12 | Achats Google Play et droits vérifiés côté serveur | ❌ |
| 13 | Reconnaissance vocale native | ❌ |
| 14 | Ressources hors ligne (pas de CDN) | ❌ |
| 15 | Politique de confidentialité et consentement parental | ❌ |
| 16 | Suppression du compte et des données dans l'app | ❌ |
| 17 | Licences des ressources vérifiées | ❌ |
| 18 | Rapports de plantage et statistiques respectueuses | ❌ |
| 19 | Tests automatisés et CI | ❌ |
| 20 | Tests sur Android d'entrée de gamme | ❌ |
| 21 | Fiche Play Store complète | ❌ |
| 22 | Test fermé : 12 testeurs pendant 14 jours | ❌ |
| 23 | Premier lancement guidé | ❌ |

7 critères terminés + 3 à moitié = **8,5 sur 23 ≈ 37 %**, arrondi à environ 35 %.

## 8. Calendrier réaliste (temps partiel, à partir du 12 décembre 2026)

| Semaines | Étape |
|---|---|
| 1–2 | P0 dans l'appli : Premium, voix pré-générées, ressources hors ligne, suppression des données, consentement, désactivation du débogage |
| 3–4 | Emballage Android (Capacitor), plugin micro natif, RevenueCat et produits Play, test interne |
| 4 | Politique de confidentialité, Sécurité des données, questionnaire Familles, fiche Play |
| 5–6 | **Test fermé obligatoire** (12 testeurs pendant 14 jours de suite pour un compte personnel récent), corrections |
| 7–8 | Demande d'accès à la production, revue Google, publication progressive |

**Cible réaliste : fin février à début mars 2027**, s'il n'y a pas de refus de la boutique. Prévoir 2 à 4 semaines de plus en cas de refus ou de revue Familles longue.

## 9. Plan d'exécution

Le détail par priorité est dans **ROADMAP.md**, la liste de publication dans **RELEASE_CHECKLIST.md** et l'avancement dans **PROGRESS.md**.
