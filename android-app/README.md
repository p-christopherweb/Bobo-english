# Bobo English — app Android

L'app Android est construite automatiquement à partir de `index.html` (la version web, à la racine du dépôt).
Le jeu n'est pas copié à la main : `prepare_www.py` en fait une copie adaptée à Android à chaque construction.

## Construire

GitHub → Actions → « Android (Bobo English) » → Run workflow (ou pousser sur la branche `android`).

Résultat, sur la branche `android-builds` :
- `build/BoboEnglish-test-debug.apk` : à installer sur un téléphone pour tester ;
- `build/BoboEnglish-unsigned.aab` : à signer avec la clé d'importation, puis à téléverser dans Play Console ;
- `emulateur/` : résultats du test sur émulateur (texte, captures, journal Android).

## Signer l'AAB (hors du dépôt)

```
jarsigner -sigalg SHA256withRSA -digestalg SHA-256 -keystore bobo-upload.jks BoboEnglish-unsigned.aab bobo-upload
```

La clé `bobo-upload.jks` et son mot de passe ne vont **jamais** dans ce dépôt (`.gitignore` les exclut).

## Fichiers

| Fichier | Rôle |
| --- | --- |
| `prepare_www.py` | Copie le jeu dans `www/` : three.js, police et modèles locaux, pas de synchro ni de compte, messages micro Android |
| `build_lib.sh` | Prépare three.js 0.160, GLTFLoader et la police Baloo 2 en local |
| `web-extra/capbridge.js` | Pont Android : voix et micro natifs, bouton Retour, arrière-plan, sauvegarde doublée |
| `web-extra/confidentialite.html` | Politique de confidentialité incluse dans l'app |
| `patch_android.py` | API 36, version, permissions (micro seulement, pas d'Internet), icônes |
| `ci/smoke.mjs` | Test de la vraie app sur émulateur |
| `res/` | Icônes et écran de démarrage |
