import json,sys
from playwright.sync_api import sync_playwright
base=sys.argv[1] if len(sys.argv)>1 else __import__('pathlib').Path(__file__).resolve().parent.parent.joinpath('index.html').as_uri()
mk=lambda i,n,av,t=False:{'id':i,'name':n,'age':7,'av':av,'stars':40,'stickers':[],'best':{},'words':{},'badges':[],'trophies':[],'chests':[],'cnt':{},'demo':{},'hist':[],'lvl':0,'coins':57,'streak':0,'days':1,'last':'','owned':[],'wear':{},'lv':1,'lvm':1,**({'test':1} if t else {})}
with sync_playwright() as p:
  b=p.chromium.launch();errs=[]
  pg=b.new_page(viewport={'width':1100,'height':850});pg.on('pageerror',lambda e:errs.append(str(e)[:150]))
  pg.route('**/fonts.*/**',lambda r:r.abort())
  # profil technique créé EN PREMIER (comme dans l'audit) + un vrai enfant nommé « Test » pour vérifier qu'on ne filtre pas sur le nom
  st={'kids':[mk('t','Test','🧪',True),mk('a','Test','🐻'),mk('b','Milo','🐼')],'cur':'b'}
  pg.add_init_script("speechSynthesis.speak=u=>{setTimeout(()=>{u.onstart&&u.onstart();u.onend&&u.onend()},10)};if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('bobo-english-v2',%s)}"%json.dumps(json.dumps(st)))
  pg.goto(base);pg.wait_for_timeout(900)
  pg.click('.gcard[data-a="duel"]');pg.wait_for_timeout(500)
  print('cartes:',pg.evaluate("[...document.querySelectorAll('.kidb')].map(x=>x.querySelector('.av').innerText+x.querySelector('b').innerText+(x.classList.contains('sel')?'*':''))"))
  pg.click('#go');pg.wait_for_timeout(1200)
  seen=set()
  for t in range(6):
    board=pg.evaluate("[...document.querySelectorAll('.board .pl')].map(x=>x.querySelector('span').innerText+x.querySelector('b').innerText)")
    ask=pg.evaluate("(document.querySelector('.ask')||{}).innerText||''");seen.add(ask.split(' ')[0])
    if t==0:print('tableau:',board)
    ch=pg.query_selector_all('button.ch')
    if not ch:break
    ch[0].click();pg.wait_for_timeout(1600)
  print('avatars qui ont eu un tour:',seen)
  print('errs',errs);b.close()
