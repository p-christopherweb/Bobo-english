# Bobo English — Sécurité et protection des enfants

> Constats techniques et mesures prévues. **Ce n'est pas un avis juridique** : la conformité (COPPA, Loi 25 du Québec, RGPD, politique Familles de Google Play, règles Apple) doit être validée par une personne qualifiée avant la vente.

## 1. Données traitées aujourd'hui

| Donnée | Où | Commentaire |
|---|---|---|
| Prénom, âge, avatar de l'enfant | localStorage ; Firestore si la synchro est activée | Le nom de famille n'est pas demandé |
| Progression, réponses aux examens | localStorage ; Firestore | Nécessaire au service |
| **Enregistrements de la voix de l'enfant** (examens) | IndexedDB ; **Firestore** (sous-collection audio) | Donnée sensible → à changer (§3) |
| Courriel et mot de passe du parent | Firebase Auth | Seulement si le parent active la synchro |
| Position et nom dans le jeu en ligne | Realtime Database, salle de la famille seulement | Messages prédéfinis seulement, aucune discussion libre |
| Clé ElevenLabs du parent | localStorage et fichier d'export | À retirer de l'édition commerciale (§2) |
| Audio du micro pour la reconnaissance vocale | Envoyé par Chrome à Google | À dire aux parents ; prévoir un mode local (§4) |

## 2. Clés et secrets
- ✅ Dans l'édition commerciale, `useEL()` est désactivé : **aucune clé ElevenLabs dans l'appli**. Les voix viennent de mp3 pré-générés (`tools/build_audio.py`).
- La clé ElevenLabs se met seulement en variable d'environnement sur le poste qui génère les voix. Ne jamais la commiter.
- La configuration web de Firebase (apiKey, projectId) est publique par conception. La protection vient des **règles** : il faut les versionner dans le dépôt et les tester.

## 3. Enregistrements vocaux des enfants
Mesures prévues pour l'édition commerciale :
- Garder l'enregistrement **sur l'appareil seulement** par défaut.
- Synchroniser seulement si le parent l'active, avec une explication claire.
- Effacer automatiquement après 90 jours ou après la correction.
- Ajouter un bouton « Effacer tous les enregistrements ».

## 4. Reconnaissance vocale
- Chrome envoie l'audio à Google pour le transcrire. Dans une WebView Android, cette fonction n'existe pas.
- Pour l'app native : utiliser Android `SpeechRecognizer` en privilégiant la reconnaissance **sur l'appareil** quand elle est disponible, et le mentionner dans la politique de confidentialité.
- Le repli « Je l'ai dit! » reste toujours offert, et le micro peut être désactivé par enfant.

## 5. Jeu en ligne
- Salles limitées au **compte du parent** (`rooms/{uid}`) : les enfants ne voient que leurs frères et sœurs.
- Aucune discussion libre : seulement 6 messages prédéfinis. La politique Familles interdit les applis de discussion anonyme qui visent les enfants.
- Pas de profil public et aucun partage hors de la famille.

## 6. Licences des ressources (à confirmer avant la vente)
| Ressource | Licence connue | Action |
|---|---|---|
| Kenney Space Kit, Alien UFO Pack, Cube Pets | CC0 | Garder les licences dans `LICENSES/` |
| Stylized Nature MegaKit | CC0 (Quaternius), à confirmer | Garder la licence |
| 8 personnages Meshy | **Dépend du forfait Meshy** au moment de la génération | Vérifier les conditions ; régénérer avec un forfait commercial si besoin |
| 6 chansons mp3 | Mélodies du domaine public ; **enregistrements de source inconnue** | Prouver les droits, ou remplacer par des versions libres ou maison |
| Voix ElevenLabs | Licence commerciale seulement avec un forfait payant | Régénérer avec un forfait commercial |
| Emojis | Polices de l'appareil | Ok dans l'app ; attention aux captures de la fiche Play |

## 7. Contrôle parental et achats
- ✅ Édition commerciale : contrôle parental avec des nombres écrits en lettres, nouvelle question après 3 erreurs.
- Les achats passent toujours par le contrôle parental, puis par la boîte de paiement de Google Play.
- Les liens externes (politique de confidentialité, gestion de l'abonnement) passent aussi par le contrôle parental.

## 8. À faire (P0)
- ⬜ Politique de confidentialité FR/EN
- ⬜ Formulaire « Sécurité des données » de Google Play
- ⬜ Questionnaire de public cible et politique Familles
- ⬜ Consentement parental vérifiable avant l'activation du cloud
- ⬜ Suppression du compte et des données : dans l'app **et** sur une page web (exigence Play pour les applis avec compte)
- ⬜ Désactiver `?dbg` et le profil test dans la version commerciale
- ⬜ three.js et polices locaux (pas d'appel à des tiers)
- ⬜ Règles Firebase dans le dépôt, avec des tests
- ⬜ Revue par un juriste
