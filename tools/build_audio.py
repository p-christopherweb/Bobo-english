#!/usr/bin/env python3
"""Pré-génère les voix de Bobo English en fichiers mp3 (une seule fois, côté administration).

Pourquoi : dans l'édition commerciale, aucune clé ElevenLabs ne doit se trouver dans l'appli.
On génère toutes les phrases à l'avance, on livre les mp3 avec l'appli, et chaque partie jouée
ne coûte plus rien en API.

Utilisation :
  python3 tools/build_audio.py              # simulation : compte les phrases et estime le coût
  ELEVENLABS_API_KEY=... VOICE_EN=... [VOICE_FR=...] python3 tools/build_audio.py --generate

Sortie : audio/manifest.json  ({"en|Hello!": "a1b2c3d4.mp3", ...}) + audio/*.mp3
Les phrases construites à la volée (nombres, prénoms...) ne sont pas toutes couvertes :
l'appli retombe alors sur la voix de l'appareil. Ne jamais commiter la clé API.
"""
import hashlib, json, os, re, sys, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'index.html')
OUT = os.path.join(ROOT, 'audio')
PRICE_PER_1K = 0.10  # USD, Multilingual v2, à revérifier sur elevenlabs.io/pricing avant de lancer

def strings(src):
    q = r"'((?:[^'\\]|\\.)*)'"
    en, fr = set(), set()
    for pat in [r"\bs:" + q, r"\ben:" + q, r"\bt:" + q, r"say\(" + q, r"ef\(" + q]:
        en.update(re.findall(pat, src))
    fr.update(re.findall(r"ef\('(?:[^'\\]|\\.)*',\s*" + q, src))
    fr.update(re.findall(r"\bf:" + q, src))
    clean = lambda S: {x.replace("\\'", "'").strip() for x in S if x.strip() and '${' not in x and len(x) < 400}
    return sorted(clean(en)), sorted(clean(fr))

def fname(lang, text):
    return hashlib.sha1((lang + '|' + text).encode()).hexdigest()[:12] + '.mp3'

def tts(text, voice, key):
    req = urllib.request.Request('https://api.elevenlabs.io/v1/text-to-speech/' + voice, method='POST',
        data=json.dumps({'text': text, 'model_id': 'eleven_multilingual_v2',
                         'voice_settings': {'stability': .5, 'similarity_boost': .75}}).encode(),
        headers={'xi-api-key': key, 'Content-Type': 'application/json', 'Accept': 'audio/mpeg'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()

def main():
    src = open(SRC, encoding='utf-8').read()
    en, fr = strings(src)
    chars = sum(map(len, en)) + sum(map(len, fr))
    print(f'Phrases anglaises : {len(en)} · françaises : {len(fr)} · caractères : {chars}')
    print(f'Coût estimé (une seule fois) : ~{chars / 1000 * PRICE_PER_1K:.2f} USD au tarif de {PRICE_PER_1K} $/1000 car.')
    if '--generate' not in sys.argv:
        print('Simulation seulement. Ajoute --generate pour créer les fichiers (consomme des crédits ElevenLabs).')
        return
    key, ve, vf = os.environ.get('ELEVENLABS_API_KEY'), os.environ.get('VOICE_EN'), os.environ.get('VOICE_FR')
    if not key or not ve:
        sys.exit('Il manque ELEVENLABS_API_KEY ou VOICE_EN.')
    os.makedirs(OUT, exist_ok=True)
    man_path = os.path.join(OUT, 'manifest.json')
    man = json.load(open(man_path)) if os.path.exists(man_path) else {}
    jobs = [('en', t, ve) for t in en] + [('fr', t, vf or ve) for t in fr]
    for i, (lang, text, voice) in enumerate(jobs):
        k, f = lang + '|' + text, fname(lang, text)
        if man.get(k) == f and os.path.exists(os.path.join(OUT, f)):
            continue
        try:
            open(os.path.join(OUT, f), 'wb').write(tts(text, voice, key))
            man[k] = f
        except Exception as e:
            print('ÉCHEC', lang, text[:50], e)
            time.sleep(2)
        if i % 25 == 0:
            json.dump(man, open(man_path, 'w'), ensure_ascii=False, indent=0)
            print(f'{i + 1}/{len(jobs)}')
    json.dump(man, open(man_path, 'w'), ensure_ascii=False, indent=0)
    print('Terminé :', len(man), 'fichiers dans', OUT)

if __name__ == '__main__':
    main()
