import re,json,sys
s=open('/tmp/i18n/real2.html',encoding='utf-8').read()
a=s.index('<script>window.BOBO_I18N='); b=s.index('</script>',a)
dictblk=s[a:b]
m=re.search(r'window\.BOBO_I18N=(\{.*\});?\s*$',dictblk[len('<script>'):],re.S)
I18N=json.loads(m.group(1)) if m else {}
frkeys=set(I18N.keys()) if isinstance(I18N,dict) else set()
if 'keys' in I18N: frkeys=set(I18N['keys'])
# main code only : scripts after dictionary, skip runtime (BT)
code=s[b:]
d=json.load(open('/tmp/data.json'))
vocab=set(d['FRW'].keys())
for th in d['THEMES']:
    for it in th['items']: vocab.add(it['en'])
ENRE=re.compile(r"^[A-Za-z0-9 ,.!?'’\-:;…&%]+$")
def en_ok(t):
    t=t.strip()
    if not t or not re.search('[A-Za-z]{2}',t) or not ENRE.match(t): return False
    if ' ' not in t: return t.lower() in vocab or t.rstrip('!?.') in vocab or t.endswith('!')
    if re.search(r'\b(px|rem|em|ms|vh|vw|rgba|var|div|span|none|solid|auto|flex|absolute|inherit)\b',t): return False
    if re.search(r'^[a-z]+:[a-z]',t): return False
    return t[0].isupper() or t[0].isdigit() or t.lower()==t and len(t.split())<=4
out=set()
for rx in [r"'((?:[^'\\\n]|\\.)*)'", r'"((?:[^"\\\n]|\\.)*)"', r"`([^`$\n]*)`"]:
  for mm in re.finditer(rx,code):
    t=mm.group(1).replace("\\'","'")
    if en_ok(t): out.add(t.strip())
  # deuxième passe décalée d'un caractère après chaque guillemet ouvrant pour rattraper les désalignements
  q=rx[0] if rx[0]!='r' else rx[1]

lit=len(out)
# jeux de données
FR={'fr','f','tip','src','t'}
SKIP={'alt','c','c1','c2','id','roof','wall','e','i','p','icon','npc','mp3','pl','cat','act','ev','art','m','file','img','th','mu'}
def walk(v,key=''):
    if isinstance(v,dict):
        for k,x in v.items():
            if k in FR or k in SKIP: continue
            walk(x,k)
    elif isinstance(v,list):
        for x in v: walk(x,key)
    elif isinstance(v,str):
        t=v.strip()
        if t and ENRE.match(t) and re.search('[A-Za-z]{2}',t): out.add(t)
for k in ['VS','SPR','SVB','SAD','IRR','STORIES','SENT','GOOD','THEMES','CMDS','PETSND','MODE_EN','LVDEF','VHOUSES','KHOUSES','RHOUSES','CHOUSES','TNS','PLANETS','WORLDS']:
    walk(d.get(k))
# histoires : texte anglais sous 't' dans les nœuds (pas le titre)
def stories(v):
    if isinstance(v,dict):
        if 't' in v and 'f' in v and isinstance(v['t'],str): out.add(v['t'].strip())
        for x in v.values(): stories(x)
    elif isinstance(v,list):
        for x in v: stories(x)
stories(d['STORIES'])
# phrases à trous complétées
for k in ['SPR','SVB','SAD']:
    for q in d[k]:
        out.add(q['s'].replace('___',q['a']).replace(' (me too!)','').strip())
for grp in d['IRR']:
    for v in grp: out.add(v[3].replace('___',v[1]))
for x in list(out):
    if '___' in x: out.add(x.replace('___','hmm').replace(' (me too!)','')); out.discard(x)
for L in d['VS'].values():
    for v in L:
        if v.get('k') and v['k'] in v['s']: out.add(v['s'].replace(v['k'],'hmm',1))
for n in range(1,7): out.add(f'Level {n}!')
for n in range(1,11): out.add(f'Surprise! {n} stars for you!')
out.add('hmm!')
print('littéraux',lit,'total',len(out),'caractères',sum(map(len,out)))
json.dump(sorted(out),open('/tmp/voix/liste.json','w'),ensure_ascii=False,indent=0)

# ---- filtre : chaque mot doit être un mot anglais connu du jeu ----
tok=lambda t:[w for w in re.findall(r"[A-Za-z']+",t)]
TS=set(w.lower() for w in vocab)
def addsent(t):
    for w in tok(t): TS.add(w.lower().strip("'"))
for k in ['VS','SENT','GOOD','CMDS','MODE_EN','PETSND']:
    json.dumps(d[k])
def deep(v):
    if isinstance(v,dict):
        for kk,x in v.items():
            if kk in ('s','k','a','o','en','hi','t') : deep2(x)
            else: deep(x)
    elif isinstance(v,list):
        for x in v: deep(x)
def deep2(x):
    if isinstance(x,str): addsent(x)
    elif isinstance(x,(list,dict)):
        for y in (x if isinstance(x,list) else x.values()): deep2(y)
for k in ['VS','SPR','SVB','SAD','STORIES','THEMES','VHOUSES','KHOUSES','RHOUSES','CHOUSES','LVDEF','WORLDS','PLANETS','MIS']: deep(d[k])
for k in ['SENT']:
    for L in d[k].values():
        for x in L: addsent(x[0])
for x in d['GOOD']+[c[0] for c in d['CMDS']]+list(d['MODE_EN'].values())+[v[1] for v in d['PETSND'].values()]: addsent(x)
for g in d['IRR']:
    for v in g: [addsent(x) for x in v[:4]]
for r in d['TNS']: [addsent(x) for x in r[:4]]
COMMON="""a an the and or but if so to of in on at by for with from up down out over under is am are was were be been being have has had do does did done can could will would should may might must not no yes i you he she it we they me him her us them my your his its our their this that these those there here what who where when why how which one two three four five six seven eight nine ten all some any many much more most very too also just now then again only well good great nice best new old big small little let's let lets go come see look find pick try tap touch press get got make made play time day today tomorrow yesterday night morning next first last right left wrong ok okay oh wow hooray yay hello hi bye goodbye thank thanks please sorry welcome back home game level house world star stars coin coins point points gift sticker mission missions win won lose lost answer answers question test tests every need needs open opens close done finish finished ready start again listen say said repeat word words sentence sentences picture pictures sound sounds letter letters number numbers color colors you're it's i'm don't can't isn't aren't didn't that's what's let's here's there's we're they're he's she.s evening light lights off blinking walls wall full put something away explore dig panel control turn tv sand pile treasure cool master supreme skate alone english questions question""".split()
TS|=set(COMMON)|{'hmm'}
FRSTOP=set('je le la les est et une un pour avec des du tu mon sur dans pas oui non bonjour merci au aux mes tes il elle ils elles nous vous de ou moi toi choisis aller qui que quoi mais très suis sont ce cette sa ses leur fait faire meuh trouve écoute dis va vais'.split())
ok=set()
rej=[]
for t in out:
    ws=[w.lower().strip("'") for w in tok(t)]
    parts=set(re.split(r"[^a-zàâçéèêëîïôûùüÿœ]+",t.lower()))
    if parts&FRSTOP or '’' in t or re.search(r"\b[cjlCJL]'[a-zé]",t): rej.append((t,['fr'])); continue
    bad=[w for w in ws if w and w not in TS and not (w[0:1].isalpha() and t[t.lower().find(w)].isupper())]
    sent=re.match(r"^[A-Z0-9].*[.!?…]$",t) and len(ws)>=2 and len(bad)/max(1,len(ws))<=.34
    if bad and not sent: rej.append((t,bad))
    else: ok.add(t)
print('gardés',len(ok),'caractères',sum(map(len,ok)),'rejetés',len(rej))
json.dump(sorted(ok),open('/tmp/voix/liste.json','w'),ensure_ascii=False,indent=0)
json.dump(rej,open('/tmp/voix/rejets.json','w'),ensure_ascii=False,indent=0)
