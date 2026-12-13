import json,sys,re,os
from playwright.sync_api import sync_playwright
base=sys.argv[1] if len(sys.argv)>1 else __import__('pathlib').Path(__file__).resolve().parent.parent.joinpath('index.html').as_uri()
mk=lambda i,n,**o:{'id':i,'name':n,'age':6,'av':'🦄','stars':20,'stickers':[],'best':{},'words':{},'badges':[],'trophies':[],'chests':[],'cnt':{},'demo':{},'hist':[],'lvl':0,'coins':200,'streak':0,'days':1,'last':'','owned':[],'wear':{},'lv':1,'lvm':1,**o}
def P(p,st):
  b=p.chromium.launch(args=['--disable-webgl']);pg=b.new_page(viewport={'width':1100,'height':900},accept_downloads=True);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:150]))
  pg.on('dialog',lambda d:d.accept())
  pg.route('**/fonts.*/**',lambda r:r.abort())
  pg.add_init_script("speechSynthesis.speak=u=>{setTimeout(()=>{u.onstart&&u.onstart();u.onend&&u.onend()},10)}")
  pg.goto(base,wait_until='domcontentloaded');pg.evaluate("s=>{localStorage.clear();localStorage.setItem('bobo-english-v2',s)}",json.dumps(st));pg.wait_for_timeout(300)
  pg.goto(base,wait_until='domcontentloaded');pg.wait_for_timeout(900);return b,pg,errs
KD=lambda pg,i=0:json.loads(pg.evaluate("localStorage['bobo-english-v2']"))['kids'][i]
def gate(pg):
  pg.click('#parentBtn');pg.wait_for_timeout(400);q=pg.evaluate("document.querySelector('.lead').innerText");m=re.findall(r'\d+',q);pg.fill('#ga',str(int(m[0])*int(m[1])));pg.click('#go');pg.wait_for_timeout(700)
R=[]
with sync_playwright() as p:
  # 1) coffre du jour : clic puis Accueil immédiat + rechargement
  b,pg,errs=P(p,{'kids':[mk('a','Zoe'),mk('b','Milo',coins=100)],'cur':'a'})
  k0=KD(pg);pg.evaluate("setTimeout(()=>{},0)")
  if pg.query_selector('#chest'):
    pg.dblclick('#chest',force=True);pg.wait_for_timeout(150);pg.click('#albumBtn');pg.wait_for_timeout(1500);pg.goto(base,wait_until='domcontentloaded');pg.wait_for_timeout(800)
    k1=KD(pg);R.append(('Coffre : double-clic puis départ après 0,15 s',f"étoiles {k0['stars']}→{k1['stars']}, pièces {k0['coins']}→{k1['coins']}, coffre={k1.get('chest')}, Milo {KD(pg,1)['coins']}",errs[:]))
  else:R.append(('Coffre','pas de coffre affiché',errs[:]))
  b.close()
  # 2) achat maison : double-clic sur « Acheter »
  b,pg,errs=P(p,{'kids':[mk('a','Zoe')],'cur':'a'})
  pg.click('.gcard[data-a="house"]');pg.wait_for_timeout(1200)
  c0=KD(pg)['coins']
  for t in pg.query_selector_all('#htabs .tab'):
    if 'Sièges' in t.inner_text():t.click();pg.wait_for_timeout(300)
  card=[c for c in pg.query_selector_all('#hshop .hcard') if 'Pouf' in c.inner_text()]
  if card:
    card[0].click();pg.wait_for_timeout(600);price=int(re.sub(r'\D','',[c for c in pg.query_selector_all('#hshop .hcard') if 'Pouf' in c.inner_text()][0].query_selector('small:last-child').inner_text()) or 0)
    if pg.query_selector('#hbok'):pg.dblclick('#hbok',force=True);pg.wait_for_timeout(800)
    c1=KD(pg)['coins'];R.append(('Achat maison (pouf, 25 pièces) : double-clic sur Acheter',f"prix {price}, pièces {c0}→{c1} (débit {c0-c1}), exemplaires possédés {KD(pg)['home']['own'].count('beanbag')}",errs[:]))
  b.close()
  # 3) mission du jour : double-clic sur « Récupérer »
  b,pg,errs=P(p,{'kids':[mk('a','Zoe')],'cur':'a'})
  st=json.loads(pg.evaluate("localStorage['bobo-english-v2']"));k=st['kids'][0]
  if k.get('mis'):
    m0=k['mis']['list'][0];m0['p']=99;m0['done']=1
    pg.evaluate("s=>localStorage.setItem('bobo-english-v2',s)",json.dumps(st));pg.goto(base,wait_until='domcontentloaded');pg.wait_for_timeout(900)
    c0=KD(pg)['coins'];g=pg.query_selector('.mrow .go')
    if g:g.dblclick(force=True);pg.wait_for_timeout(200);pg.click('#albumBtn');pg.wait_for_timeout(1200);pg.goto(base,wait_until='domcontentloaded');pg.wait_for_timeout(800)
    R.append(('Mission : double-clic Récupérer puis départ',f"pièces {c0}→{KD(pg)['coins']} (attendu +15 une fois)",errs[:]))
  b.close()
  # 4) export puis import sur des données de test
  b,pg,errs=P(p,{'kids':[mk('a','Zoe',coins=321),mk('b','Milo',coins=50)],'cur':'a','el':{'key':'FAKE-KEY-123','ve':'v'}})
  gate(pg)
  with pg.expect_download() as d:pg.click('#bkx')
  path=d.value.path();txt=open(path).read();exp=json.loads(txt)
  # on modifie l'état, puis on importe
  st=json.loads(pg.evaluate("localStorage['bobo-english-v2']"));st['kids'][0]['coins']=1;st['kids']=st['kids'][:1]
  pg.evaluate("s=>localStorage.setItem('bobo-english-v2',s)",json.dumps(st));pg.goto(base,wait_until='domcontentloaded');pg.wait_for_timeout(800);gate(pg)
  pg.set_input_files('#bki',path);pg.wait_for_timeout(2500)
  after=json.loads(pg.evaluate("localStorage['bobo-english-v2']"))
  R.append(('Export → modification → import',f"clé dans le fichier: {'FAKE-KEY-123' in txt} | après import: {[(k['name'],k['coins']) for k in after['kids']]} | clé locale gardée: {after.get('el',{}).get('key')=='FAKE-KEY-123'}",errs[:]))
  # 5) import d'un fichier invalide
  bad='/tmp/t3/bad.json';open(bad,'w').write('{"hello":1}');gate(pg) if not pg.query_selector('#bki') else None
  pg.set_input_files('#bki',bad);pg.wait_for_timeout(800);R.append(('Import fichier invalide',pg.inner_text('#bkm'),errs[:]))
  b.close()
for r in R:print(' | '.join(map(str,r)))
