import json,re,sys
d=json.load(open(sys.argv[1]))
FA=re.compile(r"[èêçùûôîœëïÈÊÇÔ]|(?<![\w])à(?![\w])")
FW=set("le les des du est et pour avec dans pas plus au aux ce cette il elle nous vous qui ton tes tu mon mes ses je sur ou aucun aucune rien jeu jeux joueur niveau niveaux limite musique voix examen examens corriger instant profil créer selon âge recommandé ans mots partie pièces étoiles bravo encore trouve écoute choisis oui non ici mais aussi tout tous fais va dis répète joue touche clique".split())
out=[]
for t,n in d['seen'].items():
  if re.match(r'^\d\d:\d\d\.\d',t):continue
  ws=re.findall(r"[a-zà-ÿœ']+",t.lower())
  if FA.search(t) or sum(w in FW for w in ws)>=1 and not re.search(r'[¿¡ñ]',t):
    out.append((n,t))
out.sort(key=lambda x:-x[0])
print('vus',len(d['seen']),'restes',len(out))
for n,t in out[:int(sys.argv[2]) if len(sys.argv)>2 else 150]:print(n,repr(t[:160]))
sp=[x for x in d['spoken'] if not x.startswith('en')]
print('paroles non-en',len(sp));[print(repr(x[:160])) for x in sp]
