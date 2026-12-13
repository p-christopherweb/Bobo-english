import json,sys,re
from playwright.sync_api import sync_playwright
base=sys.argv[1] if len(sys.argv)>1 else __import__('pathlib').Path(__file__).resolve().parent.parent.joinpath('index.html').as_uri()
mk=lambda i,n,**o:{'id':i,'name':n,'age':7,'av':'🐼','stars':10,'stickers':[],'best':{},'words':{},'badges':[],'trophies':[],'chests':[],'cnt':{},'demo':{},'hist':[],'lvl':0,'coins':67,'streak':0,'days':1,'last':'','owned':[],'wear':{},'lv':1,'lvm':1,**o}
def P(p,st,ctx_args={}):
  b=p.chromium.launch();pg=b.new_page(viewport={'width':1100,'height':850},**ctx_args);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:150]))
  pg.route('**/fonts.*/**',lambda r:r.abort())
  pg.add_init_script("speechSynthesis.speak=u=>{setTimeout(()=>{u.onstart&&u.onstart();u.onend&&u.onend()},10)};if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('bobo-english-v2',%s)}"%json.dumps(json.dumps(st)))
  pg.goto(base);pg.wait_for_timeout(900);return b,pg,errs
ST=lambda pg:json.loads(pg.evaluate("localStorage['bobo-english-v2']"))['kids'][0]
with sync_playwright() as p:
  # N03 histoire : bilan = gain réel
  b,pg,errs=P(p,{'kids':[mk('a','Milo')],'cur':'a'})
  pg.click('.gcard[data-a="stories"]');pg.wait_for_timeout(500);pg.query_selector_all('.tileb')[0].click();pg.wait_for_timeout(900)
  for _ in range(12):
    if pg.query_selector('#fin'):break
    bts=pg.query_selector_all('.chs .btn');bts[_%len(bts)].click();pg.wait_for_timeout(1800)
  print('fin atteint:',bool(pg.query_selector('#fin')),pg.evaluate("(document.querySelector('.stxt')||{}).innerText"))
  k0=ST(pg);pg.dblclick('#fin');pg.wait_for_timeout(2500);k1=ST(pg)
  print('N03 bilan:',pg.evaluate("document.querySelector('.end .lead').innerText"),'| pastilles:',pg.evaluate("[...document.querySelectorAll('.loot .lootc b')].map(x=>x.innerText)"),'| grandes étoiles:',len(pg.query_selector_all('.bigstars .on')))
  print('N03 gain réel (double-clic): étoiles',k1['stars']-k0['stars'],'pièces',k1['coins']-k0['coins'])
  print('errs',errs);b.close()
  # N04 libellés
  b,pg,errs=P(p,{'kids':[mk('a','Milo')],'cur':'a','view3d':False,'lastW':'w0'})
  pg.evaluate("document.querySelector('.gcard[data-a=\"map\"]')?.click()");pg.wait_for_timeout(400);pg.query_selector_all('.lvl')[0].click();pg.wait_for_timeout(1500)
  print('N04 menu:',pg.evaluate("[...document.querySelectorAll('small')].map(x=>x.innerText).find(t=>/compléter/.test(t))"))
  b.close()
  # N05 micro refusé
  b=p.chromium.launch();pg=b.new_page(viewport={'width':1100,'height':850});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:150]))
  pg.add_init_script("class FR{constructor(){this.lang=''}start(){setTimeout(()=>{this.onerror&&this.onerror({error:'not-allowed'});this.onend&&this.onend()},300)}abort(){}stop(){}};window.SpeechRecognition=FR;window.webkitSpeechRecognition=FR;navigator.mediaDevices&&(navigator.mediaDevices.getUserMedia=()=>Promise.reject(Object.assign(new Error('denied'),{name:'NotAllowedError'})))")
  pg.add_init_script("speechSynthesis.speak=u=>{setTimeout(()=>{u.onstart&&u.onstart();u.onend&&u.onend()},10)};if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('bobo-english-v2',%s)}"%json.dumps(json.dumps({'kids':[mk('a','Milo')],'cur':'a','view3d':False,'lastW':'w0'})))
  pg.route('**/fonts.*/**',lambda r:r.abort());pg.goto(base);pg.wait_for_timeout(900)
  pg.evaluate("document.querySelector('.gcard[data-a=\"map\"]')?.click()");pg.wait_for_timeout(400);pg.query_selector_all('.lvl')[0].click();pg.wait_for_timeout(1500)
  pg.click('.gcard[data-m="learn"]');pg.wait_for_timeout(1200)
  g=[x for x in pg.query_selector_all('.btn.green') if x.is_visible() and 'Got it' in x.inner_text()]
  if g:g[0].click();pg.wait_for_timeout(1500)
  print('N05 bouton avant:',pg.inner_text('#mic').replace('\n',' '))
  pg.click('#mic');pg.wait_for_timeout(5000)
  print('N05 après refus → bouton:',pg.inner_text('#mic').replace('\n',' '),'| bulle:',pg.inner_text('#bubble'),'| aide:',pg.evaluate("(document.querySelector('#heard')||{}).innerText"))
  print('errs',errs);b.close()
  # N02 maison : en-tête et solde maison identiques après un gain
  b,pg,errs=P(p,{'kids':[mk('a','Milo',coins=57)],'cur':'a'})
  pg.click('.gcard[data-a="house"]');pg.wait_for_timeout(1500)
  q=pg.evaluate("(document.querySelector('.hquest,#hq,.quest')||{}).innerText||''")
  print('N02 maison avant: entête',pg.inner_text('#coins'),'maison',pg.inner_text('#hcoins'),'| quête:',q[:60].replace('\n',' '))
  for tr in range(6):
    pg.click('#hq');pg.wait_for_timeout(700)
    for el in pg.query_selector_all('g.hobj'):
      try: el.click(timeout=800,force=True);pg.wait_for_timeout(2200)
      except Exception as e: pass
      if pg.inner_text('#coins')!='57':break
    if pg.inner_text('#coins')!='57':break
  print('N02 maison après: entête',pg.inner_text('#coins'),'maison',pg.inner_text('#hcoins'))
  print('errs',errs);b.close()
  # B08 lecteur : bouton par enfant
  b,pg,errs=P(p,{'kids':[mk('a','Milo')],'cur':'a'})
  pg.click('#parentBtn');pg.wait_for_timeout(400);q=pg.evaluate("document.querySelector('.lead').innerText");m=re.findall(r'\d+',q);pg.fill('#ga',str(int(m[0])*int(m[1])));pg.click('#go');pg.wait_for_timeout(600)
  pg.evaluate("document.querySelector('details.pk2').open=true")
  print('B08 avant:',pg.inner_text('[data-nr]'));pg.click('[data-nr]');pg.wait_for_timeout(500);pg.evaluate("document.querySelector('details.pk2').open=true");print('B08 après:',pg.inner_text('[data-nr]'),'| nr=',ST(pg).get('nr'))
  print('version:',pg.evaluate("[...document.querySelectorAll('p')].find(x=>x.innerText.startsWith('Version'))?.innerText"))
  print('errs',errs);b.close()
