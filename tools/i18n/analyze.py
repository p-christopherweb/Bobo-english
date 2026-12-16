#!/usr/bin/env python3
"""Cherche le français resté à l'écran ou dit par la mauvaise voix dans les résultats de flows.py.
Usage : python3 analyze.py val/*.json"""
import json,sys,re
K=[k['k'] for k in json.load(open(__import__('os').path.join(__import__('os').path.dirname(__file__),'keys.json')))]
KS=set(K)
FRW=re.compile(r"(?<![A-Za-zÀ-ÿ])(le|la|les|des|du|une|tu|ton|ta|tes|joue|jouer|pièces?|étoiles?|avec|pour|est|sur|dans|Relire|aujourd|mots?|réponses?|enfant|parents?|niveau|examen|histoire|partie|bravo|encore|Il|Elle|à|é[a-z]+|[a-z]+é|[a-z]*è[a-z]*|ç[a-z]*|[a-z]*ç[a-z]*|[a-z]*ê[a-z]*|[a-z]*û[a-z]*|[a-z]*ô[a-z]*)(?![A-Za-zÀ-ÿ])",re.I)
tot=0
for f in sys.argv[1:]:
  R=json.load(open(f));lang=R['lang']
  if lang=='fr':continue
  bad=[]
  for t in R['seen']:
    t0=t[1:] if t.startswith('@') else t
    if t0 in KS: bad.append(('CLÉ',t));continue
    if lang in('es','pt') :
      # é, ç, è existent aussi en es/pt : on garde seulement des mots typiquement français
      m=re.search(r"(?<![\wÀ-ÿ])(le|les|des|du|une|ton|tes|joue|pièces?|étoiles?|avec|pour|est|sur|dans|Relire|aujourd’hui|mots?|réponses?|enfants?|niveau|histoire|partie|encore|très|être|à|où|ça|écoute|voix)(?![\wÀ-ÿ])",t0)
    else:
      m=FRW.search(t0)
    if m and not re.fullmatch(r"[A-Za-z !?'.,:-]+",t0): bad.append(('FR?',t))
  sp=[x for x in R['spoken'] if not x.startswith('en') and not x.startswith(R.get('tts','')[:2] or lang)]
  frs=[x for x in R['spoken'] if x.split('|')[0].startswith('fr')]
  print(f"== {f} : étapes {sum(s['ok'] for s in R['steps'])}/{len(R['steps'])}, erreurs JS {len(R['errors'])}, débordements {len(R['overflow'])}, voix fr {len(frs)}")
  for s in R['steps']:
    if not s['ok']:print('   ✘',s['step'],s['info'][:150])
  for b in sorted(set(bad)):print('  ',b[0],repr(b[1][:140]))
  for x in sorted(set(frs))[:15]:print('   VOIX-FR',repr(x[:120]))
  for e in R['errors'][:5]:print('   JS',e[:200])
  for o in R['overflow'][:3]:print('   DÉBORDE',o)
  langs=sorted(set(x.split('|')[0] for x in R['spoken']));print('   voix utilisées :',langs)
