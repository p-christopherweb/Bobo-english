import re,json
exec(open('extract.py').read().split("L=lits(js)")[0])
L=lits(js)
ACC=re.compile(r"[éèêàâçùôîûëïœÉÈÀÇÊÎÔ«»’]")
FRW=set("le la les des de du un une ton ta tes tu toi pour avec est et sur dans pas plus au aux ce cette il elle nous vous qui que mon ma mes son sa ses par je bravo encore trouve touche dis écoute joue choisis bien très oui non ici mais aussi tout tous fais va viens salut ou".split())
ENW=set("the is a an i you my it to and of what where this that are with your for in on at can do does like have has he she we they his her let's go get see look find say good great yes no".split())
words=lambda t:re.findall(r"[a-zà-ÿœ']+",t.lower())
pieces=[]
for kind,v in L:
  v=v.replace("\\'","'").replace('\\"','"').replace('\\n',' ')
  for seg in (re.split(r'<[^>]*>',v) if '<' in v else [v]):
    seg=re.sub(r'\s+',' ',seg).strip()
    if seg and not re.fullmatch(r'[\W\d\x00_]+',seg): pieces.append(seg)
# chaînes concaténées : 'a'+x+'b'
SL=r"'((?:[^'\\\n]|\\.)*)'"
for m in re.finditer(SL+r"\s*\+\s*([^'+;\n]{1,60}?)\s*\+\s*"+SL+r"(?:\s*\+\s*([^'+;\n]{1,60}?)\s*\+\s*"+SL+")?",js):
  a,b=m.group(1),m.group(3);c=m.group(5)
  k=a+'\x00'+b+(('\x00'+c) if c is not None else '')
  k=re.sub(r'\s+',' ',k.replace("\\'","'")).strip()
  if '<' not in k: pieces.append(k)
  else:
    for seg in re.split(r'<[^>]*>',k):
      seg=seg.strip()
      if seg and '\x00' in seg: pieces.append(seg)
for m in re.finditer(SL+r"\s*\+\s*(?:LV|n|N|k\.name|esc\(k\.name\)|lv|i\+1|num|v)\b(?!\s*\+)",js):
  pieces.append(m.group(1).replace("\\'","'").strip()+' \x00' if m.group(1).endswith(' ') else m.group(1).replace("\\'","'").strip()+'\x00')
# vocabulaires
strongF=[p for p in pieces if ACC.search(p) or sum(w in FRW for w in words(p))>=2]
FRV=set(w for p in strongF for w in words(p))
ENstr=re.findall(r'\ben:\s*\'((?:[^\'\\]|\\.)*)\'',js)+re.findall(r'\bsay\(\s*[\'"]((?:[^\'"\\]|\\.)*)[\'"]',js)+re.findall(r'\bef\(\s*[\'"]((?:[^\'"\\]|\\.)*)[\'"]',js)
for m in re.finditer(r"\bT\('[^']*','[^']*','([^']*)','[^']*',`([^`]*)`",js):
  ENstr.append(m.group(1));ENstr+= [r.split(';')[0] for r in m.group(2).split('|')]
ENV=set(w for p in ENstr for w in words(p))
BOTH=FRV&ENV
CODE=re.compile(r"^#|https?:|[{};=]|/[A-Za-z]|\.(js|png|mp3|glb)|^[a-z0-9_:.\-]+$|^[A-Za-z]+[0-9]|vec[234]|^[a-z]+[A-Z]")
def isfr(p):
  q=p.replace('\x00','{}')
  if CODE.search(q.replace('{}','')) and not ACC.search(q):return False
  ws=[w for w in words(p.replace('\x00',' ')) if len(w)>1 or w in ('à','a','y')]
  if not ws:return False
  if not any((w in FRV and w not in ENV and len(w)>2) or ACC.search(w) or w in FRW for w in ws):return False
  f=sum(1 for w in ws if w in FRV and w not in ENV)+2*len(ACC.findall(p))+sum(1 for w in ws if w in FRW)
  e=sum(1 for w in ws if w in ENV and w not in FRV)+sum(1 for w in ws if w in ENW)
  return f>e
ks={}
for p in pieces:
  if isfr(p): ks.setdefault(p.replace('\x00','{}'),1)
# gloses / T / ef / fr:
for m in re.finditer(r"\bT\('[^']*','([^']*)','[^']*','[^']*',`([^`]*)`",js):
  ks.setdefault(m.group(1),1)
  for r in m.group(2).split('|'):
    q=r.split(';')
    if len(q)>=3 and q[2].strip(): ks.setdefault(q[2].strip(),1)
for m in re.finditer(r"\bfr:'((?:[^'\\]|\\.)*)'",js): ks.setdefault(m.group(1).replace("\\'","'"),1)
# HTML statique + attributs
body=re.sub(r'<style.*?</style>','',pre,flags=re.S)
for seg in re.split(r'<[^>]*>',body):
  t=re.sub(r'\s+',' ',seg).strip()
  if t and isfr(t): ks.setdefault(t,1)
for m in re.finditer(r'(?:placeholder|title|aria-label|alt)="([^"$]{2,})"',s):
  if isfr(m.group(1)): ks.setdefault(m.group(1).strip(),1)
ks={k:1 for k in ks if not re.search(r';.*\|',k)}
old=[x['k'] for x in json.load(open('keys.json'))]
new=[k for k in ks if k not in set(old)]
print('total v3',len(ks),'nouveaux',len(new),'anciens absents',len([k for k in old if k not in ks]))
json.dump(new,open('keys_new.json','w'),ensure_ascii=False,indent=0)
