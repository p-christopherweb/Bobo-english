# Bobo English — Liste de publication Google Play

## Compte et application
- [ ] 👤 Choisir le type de compte Play Console :
  - **Personnel** : 25 USD, mais **test fermé obligatoire** de 12 testeurs inscrits pendant 14 jours de suite avant la production.
  - **Organisation** : exempté de ce test, mais demande un numéro D-U-N-S et une vérification de l'entreprise, ce qui peut prendre plus longtemps.
- [ ] 👤 Vérifier son identité dans la Play Console
- [ ] Nom du paquet (par exemple `com.boboenglish.app`) — définitif une fois publié
- [ ] Clé de signature (Play App Signing) sauvegardée en lieu sûr

## Version Android
- [ ] Build Capacitor de l'édition commerciale (`window.BOBO_EDITION='commercial'`)
- [ ] three.js, polices et voix mp3 livrés dans l'app
- [ ] Plugin micro natif, permission expliquée avant la demande
- [ ] RevenueCat branché sur `window.BoboBilling`, produits `premium_monthly` et `premium_annual`
- [ ] Débogage désactivé (`?dbg`, profil test, déblocage total)
- [ ] Cible API Android exigée par Play au moment de l'envoi
- [ ] Taille de l'AAB vérifiée (modèles 3D compressés, ou Play Asset Delivery)
- [ ] Tests sur au moins 3 appareils réels, dont un Android d'entrée de gamme

## Politiques
- [ ] Politique de confidentialité FR/EN en ligne, avec le lien dans la fiche et dans l'app
- [ ] Formulaire « Sécurité des données » rempli honnêtement
- [ ] Public cible : 5-8 ans → exigences de la politique **Familles**
- [ ] Aucune publicité, aucun SDK publicitaire, aucun traceur publicitaire
- [ ] Suppression du compte : dans l'app et sur une page web
- [ ] Classification du contenu (questionnaire IARC)
- [ ] Déclaration des abonnements : prix, renouvellement, annulation clairement expliqués

## Fiche Play Store
- [ ] Icône 512 × 512
- [ ] Image de présentation 1024 × 500
- [ ] Au moins 4 captures téléphone, plus tablette si possible
- [ ] Vidéo de présentation (facultative mais recommandée)
- [ ] Description courte et description complète, FR et EN
- [ ] Aucun faux avis, chiffre ou témoignage

## Tests
- [ ] Test interne : l'équipe et la famille
- [ ] **Test fermé : 12 testeurs inscrits pendant 14 jours de suite** (compte personnel), sans changer la version en plein test
- [ ] Corriger les problèmes trouvés
- [ ] Demander l'accès à la production (questionnaire sur le test)
- [ ] Publication progressive (10 % → 50 % → 100 %)

## Après le lancement
- [ ] Surveiller les plantages et les avis chaque semaine
- [ ] Alerte de budget Firebase et Google Cloud
- [ ] Mettre à jour PROGRESS.md
