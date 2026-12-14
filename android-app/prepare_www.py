#!/usr/bin/env python3
"""Construit android-app/www/ (contenu de l'app Android) à partir de la version web actuelle (index.html à la racine).

Ce que fait la version Android, sans toucher au jeu :
- tout est livré dans l'app : jeu, chansons, modèles 3D, three.js et la police Baloo 2 (aucun CDN) ;
- pas de service worker ni de manifeste (inutiles dans l'app) ;
- édition famille, gratuite, tout inclus : aucun abonnement, aucune pub, aucun paiement ;
- pas de synchronisation en ligne, pas de duel en ligne, pas de clé ElevenLabs : les données restent sur l'appareil ;
- pont natif (capbridge.js) : voix et micro Android, bouton Retour, mise en arrière-plan.
Usage : python3 prepare_www.py <dossier_lib>   (dossier_lib contient three.mjs, gltf.mjs et baloo/)
"""
import os, shutil, sys, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WWW = os.path.join(HERE, 'www')
LIB = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'lib')

def rep(s, a, b, n=1):
    c = s.count(a)
    if c != n:
        sys.exit(f'prepare_www: {c} occurrence(s) au lieu de {n} pour : {a[:90]}')
    return s.replace(a, b)

def main():
    if os.path.exists(WWW):
        shutil.rmtree(WWW)
    os.makedirs(WWW)
    for f in os.listdir(ROOT):
        p = os.path.join(ROOT, f)
        if f.endswith('.mp3') or f.startswith('icon-'):
            shutil.copy2(p, WWW)
    for d in ('modeles', 'skins', 'audio'):
        if os.path.isdir(os.path.join(ROOT, d)):
            shutil.copytree(os.path.join(ROOT, d), os.path.join(WWW, d))
    shutil.copytree(LIB, os.path.join(WWW, 'lib'))
    shutil.copy2(os.path.join(HERE, 'web-extra', 'capbridge.js'), WWW)

    s = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    # le dictionnaire des langues contient les textes français : on le met de côté pendant les remplacements
    dict_block = ''
    if '<script>window.BOBO_I18N=' in s:
        a = s.index('<script>window.BOBO_I18N='); b = s.index('</script>', a) + len('</script>')
        dict_block = s[a:b]; s = s[:a] + '<!--BOBO_I18N-->' + s[b:]
    # 1) pas de manifeste ni de service worker dans l'app
    s = re.sub(r'<link rel="manifest"[^>]*>\n?', '', s)
    s = re.sub(r'<script>if\("serviceWorker"[^\n]*</script>\n?', '', s)
    # 2) police livrée avec l'app (plus d'appel à Google Fonts)
    s = re.sub(r'<link rel="preconnect" href="https://fonts\.(googleapis|gstatic)\.com"[^>]*>\n?', '', s)
    s = re.sub(r'<link href="https://fonts\.googleapis\.com/css2[^"]*" rel="stylesheet">', '<link rel="stylesheet" href="lib/baloo/baloo.css">', s)
    if 'fonts.googleapis.com' in s:
        sys.exit('prepare_www: un lien Google Fonts reste dans la page')
    # 3) three.js livré avec l'app
    s = rep(s, "import(T3URL+'+esm')", "import('./lib/three.mjs')")
    s = rep(s, "import(T3URL+'examples/jsm/loaders/GLTFLoader.js/+esm')", "import('./lib/gltf.mjs')")
    if 'T3URL+' in s:
        sys.exit('prepare_www: un autre chargement de three.js par CDN reste à remplacer')
    # 4) version Android : pas de compte, pas de synchro, pas d'ElevenLabs
    # la synchro ne démarre jamais (aucune connexion possible) et le réseau multijoueur reste coupé
    s = rep(s, '\nsyInit();\n', '\nif(!window.BOBO_PLAY)syInit();\n')
    s = rep(s, 'const netOK=()=>!!(RTDB_URL&&SY.user);', 'const netOK=()=>!window.BOBO_PLAY&&!!(RTDB_URL&&SY.user);')
    s = rep(s, 'const useEL=()=>S.el&&', 'const useEL=()=>!window.BOBO_PLAY&&S.el&&')
    # le petit indicateur de volume ouvrirait le micro en même temps que la reconnaissance d'Android : désactivé dans l'app
    s = rep(s, 'function micVol(on){', 'function micVol(on){if(window.BOBO_PLAY&&window.Capacitor)return;')
    # accès en lecture pour le pont natif (écran courant) et pour les tests sur émulateur
    s = rep(s, "\nif(/[?&]dbg\\b/.test(location.search))window.BD=",
            "\nif(window.BOBO_PLAY)window.BOBO_APP={get view(){return view},get S(){return S},persist,APPV,loadThree,loadGLTF,recAudio,useEL,stopListen:()=>{try{listen.stop&&listen.stop()}catch(e){}}};"
            "\nif(/[?&]dbg\\b/.test(location.search))window.BD=")
    # messages du micro adaptés à Android (la version web parle du navigateur et de Windows)
    a = s.index("<br>'+({NotAllowedError:'Le micro est <b>bloqué</b>.")
    b = s.index("(Confidentialité → Microphone).')", a) + len("(Confidentialité → Microphone).')")
    s = s[:a] + ("<br>'+(window.BOBO_PLAY?({NotAllowedError:'Le micro est <b>refusé</b>. Paramètres d’Android → Applications → Bobo English → Autorisations → Micro → <b>Autoriser</b>.',"
                 "NotFoundError:'Aucun micro trouvé sur cet appareil.',NotReadableError:'Le micro est occupé : ferme les autres applis qui l’utilisent (appel, enregistreur), puis réessaie.'}[n]"
                 "||'Vérifie l’autorisation du micro : Paramètres d’Android → Applications → Bobo English → Autorisations.'):") + s[a+len("<br>'+"):b] + ")" + s[b:]
    s = rep(s, r'''Le micro n'est pas disponible : ouvre Bobo avec son raccourci et accepte le micro.''',
            r'''Le micro n'est pas disponible"+(window.BOBO_PLAY?" : un parent peut l'autoriser dans Paramètres d'Android → Applications → Bobo English → Autorisations.":" : ouvre Bobo avec son raccourci et accepte le micro.")+"''')
    # 5) masquer ce qui n'existe pas dans l'app (synchro, duel en ligne, réglages techniques)
    css = ('<style>html.play #syc,html.play #onl,html.play details.tech{display:none!important}'
           'html.play body{-webkit-user-select:none;user-select:none}</style>')
    head_end = s.index('</head>')
    s = s[:head_end] + css + s[head_end:]
    # 6) indicateur de version Android + pont natif, AVANT le script du jeu
    boot = ('<script>window.BOBO_PLAY=1;document.documentElement.classList.add("play");</script>'
            '<script src="capbridge.js"></script>')
    first_script = s.index('<script>', head_end)
    s = s[:first_script] + boot + s[first_script:]
    s = rep(s, "${COMMERCIAL?'édition commerciale':'édition famille — gratuite, tout est inclus, aucun achat'}",
            "${COMMERCIAL?'édition commerciale':(window.BOBO_PLAY?'app Android · ':'')+'édition famille — gratuite, tout est inclus, aucun achat'}${window.BOBO_PLAY?' · <a href=\"confidentialite.html\">Politique de confidentialité</a>':''}")
    if dict_block:
        s = s.replace('<!--BOBO_I18N-->', dict_block, 1)
    open(os.path.join(WWW, 'index.html'), 'w', encoding='utf-8').write(s)
    shutil.copy2(os.path.join(HERE, 'web-extra', 'confidentialite.html'), WWW)
    print('www prêt :', WWW)

if __name__ == '__main__':
    main()
