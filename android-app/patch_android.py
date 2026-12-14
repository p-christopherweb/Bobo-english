#!/usr/bin/env python3
"""Ajuste le projet Android généré par `npx cap add android` :
- cible et compile avec l'API 36 (Android 16), exigence Google Play depuis le 31 août 2026 ;
- numéro de version (versionName = version du jeu, versionCode = numéro de build) ;
- permissions minimales : micro seulement (RECORD_AUDIO). INTERNET est retiré : tout est livré dans l'app ;
- icônes et écran de démarrage de Bobo.
Usage : python3 patch_android.py <versionName> <versionCode>
"""
import os, re, shutil, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
AND = os.path.join(HERE, 'android')
vname, vcode = sys.argv[1], int(sys.argv[2])

def edit(path, fn):
    s = open(path, encoding='utf-8').read(); t = fn(s)
    open(path, 'w', encoding='utf-8').write(t)

# 1) SDK 36
def sdk(s):
    s = re.sub(r'compileSdkVersion\s*=\s*\d+', 'compileSdkVersion = 36', s)
    s = re.sub(r'targetSdkVersion\s*=\s*\d+', 'targetSdkVersion = 36', s)
    if 'compileSdkVersion = 36' not in s or 'targetSdkVersion = 36' not in s:
        sys.exit('variables.gradle : SDK introuvable')
    return s
edit(os.path.join(AND, 'variables.gradle'), sdk)

# 2) version
def ver(s):
    s = re.sub(r'versionCode\s+\d+', f'versionCode {vcode}', s)
    s = re.sub(r'versionName\s+"[^"]*"', f'versionName "{vname}"', s)
    return s
edit(os.path.join(AND, 'app', 'build.gradle'), ver)

# 3) permissions
man = os.path.join(AND, 'app', 'src', 'main', 'AndroidManifest.xml')
def perms(s):
    if 'xmlns:tools' not in s:
        s = s.replace('<manifest ', '<manifest xmlns:tools="http://schemas.android.com/tools" ', 1)
    s = re.sub(r'\s*<uses-permission android:name="android.permission.INTERNET"\s*/>', '', s)
    extra = ('\n    <uses-permission android:name="android.permission.INTERNET" tools:node="remove" />'
             '\n    <uses-permission android:name="android.permission.RECORD_AUDIO" />'
             # nécessaire pour que la vue web obtienne le micro (enregistrement des examens) ; permission normale, sans demande
             '\n    <uses-permission android:name="android.permission.MODIFY_AUDIO_SETTINGS" />'
             '\n    <uses-permission android:name="com.google.android.gms.permission.AD_ID" tools:node="remove" />'
             '\n    <queries>'
             '\n        <intent><action android:name="android.speech.RecognitionService" /></intent>'
             '\n        <intent><action android:name="android.intent.action.TTS_SERVICE" /></intent>'
             '\n    </queries>\n')
    s = s.replace('</manifest>', extra + '</manifest>')
    # le Retour d'Android passe par le jeu ; l'app garde l'écran allumé pendant le jeu (géré par le WebView)
    return s
edit(man, perms)

# 4) icônes et écran de démarrage
res = os.path.join(AND, 'app', 'src', 'main', 'res')
for d in glob.glob(os.path.join(res, 'drawable-*')):
    for f in glob.glob(os.path.join(d, 'splash.png')):
        os.remove(f)
src = os.path.join(HERE, 'res')
for root, _, files in os.walk(src):
    rel = os.path.relpath(root, src)
    os.makedirs(os.path.join(res, rel), exist_ok=True)
    for f in files:
        shutil.copy2(os.path.join(root, f), os.path.join(res, rel, f))
# les icônes "foreground" vectorielles du modèle Capacitor ne doivent pas masquer les nôtres
for f in glob.glob(os.path.join(res, 'drawable*', 'ic_launcher_foreground.xml')) + glob.glob(os.path.join(res, 'drawable*', 'ic_launcher_background.xml')):
    os.remove(f)
print('Android ajusté :', vname, vcode)
