import json,sys,re
from playwright.sync_api import sync_playwright
base=sys.argv[1] if len(sys.argv)>1 else __import__('pathlib').Path(__file__).resolve().parent.parent.joinpath('index.html').as_uri()
mk=lambda i,n,**o:{'id':i,'name':n,'age':6,'av':'🦄','stars':5,'stickers':[],'best':{},'words':{},'badges':[],'trophies':[],'chests':[],'cnt':{},'demo':{},'hist':[],'lvl':0,'coins':30,'streak':0,'days':1,'last':'','owned':[],'wear':{},'lv':1,'lvm':1,'chest':'2099-01-01',**o}
def P(p,st):
  b=p.chromium.launch(args=['--disable-webgl','--autoplay-policy=no-user-gesture-required']);pg=b.new_page(viewport={'width':1100,'height':900});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:150]))
  pg.route('**/fonts.*/**',lambda r:r.abort())
  pg.add_init_script("window.SAID=[];speechSynthesis.speak=u=>{SAID.push(u.text);setTimeout(()=>{u.onstart&&u.onstart();u.onend&&u.onend()},10)};window.__AUD=[];const _P=HTMLMediaElement.prototype.play;HTMLMediaElement.prototype.play=function(){window.__AUD.push(this);return _P.call(this)};window.__AC=[];const _AC=window.AudioContext;window.AudioContext=function(...a){const c=new _AC(...a);window.__AC.push(c);return c};window.AudioContext.prototype=_AC.prototype;window.webkitAudioContext=window.AudioContext")
  pg.goto(base,wait_until='domcontentloaded');pg.evaluate("s=>{localStorage.clear();localStorage.setItem('bobo-english-v2',s)}",json.dumps(st));pg.wait_for_timeout(300)
  pg.goto(base,wait_until='domcontentloaded');pg.wait_for_timeout(900);return b,pg,errs
KD=lambda pg:json.loads(pg.evaluate("localStorage['bobo-english-v2']"))
H2=lambda pg:pg.evaluate("(document.querySelector('#panel h2, .end h2, h1')||{}).innerText||''").replace('\n',' ')[:50]
with sync_playwright() as p:
  # --- 1) seuil 80 % par défaut
  ex=[{'wi':i,'st':'pass','score':80 if i else 100,'items':[]} for i in range(12)]
  b,pg,errs=P(p,{'kids':[mk('a','Zoe',exams=ex)],'cur':'a'})
  pg.click('.lvt[data-lv="2"]');pg.wait_for_timeout(700)
  print('1) 80 % à tous les examens → niveau 2 :',('ouvert' if KD(pg)['kids'][0]['lv']==2 else 'fermé'),'| toast:',pg.evaluate("(document.querySelector('.toast b')||{}).innerText||'(aucun)'"))
  pg.click('.lvt[data-lv="1"]');pg.wait_for_timeout(500);pg.click('.gcard[data-a="exam"]');pg.wait_for_timeout(600)
  print('   examens :',pg.evaluate("document.querySelector('.lead b').innerText"),'|',pg.evaluate("[...document.querySelectorAll('.exlist .exr,.exlist > *')].slice(0,2).map(x=>x.innerText.replace(/\\n/g,' ').slice(0,90))"))
  print('   errs',errs);b.close()
  ex2=[{'wi':i,'st':'pass','score':70,'items':[]} for i in range(12)]
  b,pg,errs=P(p,{'kids':[mk('a','Zoe',exams=ex2)],'cur':'a'})
  pg.click('.lvt[data-lv="2"]');pg.wait_for_timeout(600);print('   70 % partout → niveau 2 :',pg.evaluate("(document.querySelector('.toast b')||{}).innerText||'ouvert'"));b.close()
  # --- 2) Continuer
  b,pg,errs=P(p,{'kids':[mk('a','Zoe'),mk('b','Milo',av='🐼')],'cur':'a'})
  print('2) nouveau profil :',pg.inner_text('#cont').replace('\n',' | '))
  pg.click('#cont');pg.wait_for_timeout(1500)
  g=[x for x in pg.query_selector_all('.btn.green') if x.is_visible() and 'Got it' in x.inner_text()]
  print('   après clic → intro du jeu' if g else '   après clic →',H2(pg));g and g[0].click();pg.wait_for_timeout(1200)
  print('   jeu ouvert :',pg.evaluate("!!document.querySelector('#mic')") and 'Écoute et répète (#mic présent)')
  pg.click('#homeBtn');pg.wait_for_timeout(500);pg.click('#kidChip');pg.wait_for_timeout(300);pg.click('.kidb[data-id="b"]');pg.wait_for_timeout(600)
  print('   joueur Milo :',pg.inner_text('#cont').replace('\n',' | '))
  print('   errs',errs);b.close()
  b,pg,errs=P(p,{'kids':[mk('a','Zoe',miss={'dog':2,'cat':0},best={'animals.learn':3})],'cur':'a'})
  print('   avec un mot raté :',pg.inner_text('#cont').replace('\n',' | '));pg.click('#cont');pg.wait_for_timeout(1300)
  g=[x for x in pg.query_selector_all('.btn.green') if x.is_visible() and 'Got it' in x.inner_text()];g and g[0].click();pg.wait_for_timeout(1300)
  print('   → jeu :',pg.evaluate("(document.querySelector('.ask')||{}).innerText||''")[:40],'| choix',len(pg.query_selector_all('button.ch')),'| errs',errs);b.close()
  ex=[{'wi':i,'st':'pass','score':90,'items':[]} for i in range(12)]
  b,pg,errs=P(p,{'kids':[mk('a','Zoe',exams=ex,lv=2)],'cur':'a'})
  print('   niveau 2 :',pg.inner_text('#cont').replace('\n',' | '));pg.click('#cont');pg.wait_for_timeout(900);print('   →',H2(pg),'| errs',errs);b.close()
  # --- 3) chansons : Pause / Reprendre, sortie = arrêt, pas de voix de Bobo
  b,pg,errs=P(p,{'kids':[mk('a','Zoe',nr=1)],'cur':'a'})
  pg.click('.gcard[data-a="songs"]');pg.wait_for_timeout(600);pg.query_selector_all('.tileb[data-i]')[0].click();pg.wait_for_timeout(4500)
  st=lambda:pg.evaluate("({mp3:window.__AUD.filter(a=>!a.paused).length,ctx:window.__AC.map(c=>c.state).join(',')})")
  print('3) chanson lancée :',st(),'| bouton:',pg.inner_text('#kpz').replace('\n',' '))
  pg.evaluate("SAID.length=0");pg.click('#kpz');pg.wait_for_timeout(800);t1=pg.evaluate("window.__AUD.map(a=>a.currentTime)");pg.wait_for_timeout(1000);t2=pg.evaluate("window.__AUD.map(a=>a.currentTime)")
  print('   après Pause :',st(),'| temps figé:',t1==t2,'| bouton:',pg.inner_text('#kpz').replace('\n',' '))
  bx=pg.query_selector('#kag').bounding_box();pg.mouse.move(bx['x']+5,bx['y']+5,steps=6);pg.wait_for_timeout(900)
  print('   survol d’un bouton (mode non-lecteur) pendant la chanson → voix de Bobo :',pg.evaluate("SAID"))
  pg.click('#kpz');pg.wait_for_timeout(1000);print('   après Reprendre :',st(),'| bouton:',pg.inner_text('#kpz').replace('\n',' '))
  pg.click('#homeBtn');pg.wait_for_timeout(700);print('   après Accueil :',st(),'| écran:',H2(pg))
  print('   errs',errs);b.close()
