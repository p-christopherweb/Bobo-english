import json,sys,re
from playwright.sync_api import sync_playwright
base=sys.argv[1] if len(sys.argv)>1 else __import__('pathlib').Path(__file__).resolve().parent.parent.joinpath('index.html').as_uri()
mk=lambda i,n,**o:{'id':i,'name':n,'age':6,'av':'🦄','stars':10,'stickers':[],'best':{},'words':{},'badges':[],'trophies':[],'chests':[],'cnt':{},'demo':{},'hist':[],'lvl':0,'coins':20,'streak':0,'days':1,'last':'','owned':[],'wear':{},'lv':1,'lvm':1,**o}
FAKE_SR="""window.__SRQ=[];class FR{constructor(){this.lang=''}start(){const r=window.__SRQ.shift();setTimeout(()=>{if(r==='deny'){this.onerror&&this.onerror({error:'not-allowed'})}else if(r){this.onresult&&this.onresult({resultIndex:0,results:[Object.assign([{transcript:r,confidence:.9}],{isFinal:true,length:1})]})}this.onend&&this.onend()},300)}abort(){this.onend&&this.onend()}stop(){this.onend&&this.onend()}};window.SpeechRecognition=FR;window.webkitSpeechRecognition=FR;"""
def P(p,st,fake=False):
  b=p.chromium.launch();pg=b.new_page(viewport={'width':1100,'height':850});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:150]))
  pg.route('**/fonts.*/**',lambda r:r.abort())
  if fake:pg.add_init_script(FAKE_SR)
  pg.add_init_script("window.SAID=[];speechSynthesis.speak=u=>{SAID.push(u.text);setTimeout(()=>{u.onstart&&u.onstart();u.onend&&u.onend()},10)}")
  pg.goto(base);pg.evaluate("s=>{localStorage.clear();localStorage.setItem('bobo-english-v2',s)}",json.dumps(st));pg.wait_for_timeout(300)
  pg.goto(base);pg.wait_for_timeout(900);return b,pg,errs
K=lambda pg:json.loads(pg.evaluate("localStorage['bobo-english-v2']"))['kids'][0]
def mis(pg):
  k=K(pg);return [(m['id'],m['p']) for m in (k.get('mis') or {}).get('list',[])]
def openMode(pg,m):
  pg.click('.gcard[data-a="map"]');pg.wait_for_timeout(400);pg.query_selector_all('.lvl')[0].click();pg.wait_for_timeout(1400)
  pg.click(f'.gcard[data-m="{m}"]');pg.wait_for_timeout(1100)
  g=[x for x in pg.query_selector_all('.btn.green') if x.is_visible() and 'Got it' in x.inner_text()]
  if g:g[0].click();pg.wait_for_timeout(1500)
with sync_playwright() as p:
  # --- R01 : mission micro tirée avec micro actif, puis micro désactivé → devient une mission de pratique, progrès gardé
  b,pg,errs=P(p,{'kids':[mk('a','Luna')],'cur':'a','view3d':False,'lastW':'w0'})
  st=json.loads(pg.evaluate("localStorage['bobo-english-v2']"));k=st['kids'][0];k['mis']['list'][0]={'id':'say5','p':0};k['noMic']=1
  pg.evaluate("s=>localStorage.setItem('bobo-english-v2',s)",json.dumps(st));pg.goto(base);pg.wait_for_timeout(900)
  print('R01 missions (micro désactivé) :',mis(pg),'| texte:',pg.evaluate("[...document.querySelectorAll('.mis,.mission,li')].map(x=>x.innerText).filter(t=>/voix haute|micro/i.test(t)).slice(0,2)"))
  openMode(pg,'phrases')
  for i in range(5):
    if i==1: pg.click('#skip') if pg.query_selector('#skip') else None
    else:
      m=pg.query_selector('#mic')
      if not m:break
      (m.dblclick() if i==2 else m.click())
    pg.wait_for_timeout(2200)
  pg.wait_for_timeout(1500)
  print('R01 fin Say the sentence :',pg.evaluate("(document.querySelector('.end h2')||{}).innerText||'(pas fini)'").replace('\n',' '))
  kk=K(pg);print('R01 après 4 « Je l’ai dit » + 1 Skip :',mis(pg),'| dits au micro:',len(kk.get('said',{})),'| log du jour:',list(kk.get('log',{}).values())[-1:])
  print('errs',errs);b.close()
  # --- R01b : micro actif, phrase reconnue (simulation déterministe) → mission micro avance ; phrase ratée → non
  b,pg,errs=P(p,{'kids':[mk('a','Luna',age=7)],'cur':'a','view3d':False,'lastW':'w0'},fake=True)
  st=json.loads(pg.evaluate("localStorage['bobo-english-v2']"));k=st['kids'][0];k['mis']['list'][0]={'id':'say5','p':0}
  pg.evaluate("s=>localStorage.setItem('bobo-english-v2',s)",json.dumps(st));pg.goto(base);pg.wait_for_timeout(900)
  openMode(pg,'learn')
  word=pg.evaluate("(document.querySelector('.word,.big .w,h2')||{}).innerText||''")
  ask=' '.join(pg.evaluate("SAID")[-3:]);w=[x for x in ['cat','dog','bird','fish','horse','cow','pig','lion','frog','rabbit'] if x in ask.lower()]
  pg.evaluate("w=>{window.__SRQ.push('banana');}",None);pg.click('#mic');pg.wait_for_timeout(2500)
  print('R01b après un mot raté (banana) :',mis(pg))
  pg.evaluate("w=>{window.__SRQ.push(w)}",w[-1] if w else 'cat');pg.click('#mic');pg.wait_for_timeout(2500)
  print('R01b après le bon mot (',w[-1] if w else '?',') :',mis(pg),'| dits correctement:',K(pg).get('said'))
  print('errs',errs);b.close()
  # --- R02 : Listen & repeat, 6 « Je l’ai dit », micro désactivé
  b,pg,errs=P(p,{'kids':[mk('a','Luna',noMic=1)],'cur':'a','view3d':False,'lastW':'w0'})
  openMode(pg,'learn')
  for i in range(10):
    if pg.query_selector('.end'):break
    m=pg.query_selector('#mic')
    if m:m.click()
    pg.wait_for_timeout(1800)
  pg.wait_for_timeout(1200)
  print('R02 titre final :',pg.evaluate("(document.querySelector('.end h2')||{}).innerText||'(pas fini)'").replace('\n',' '),'| étoiles',len(pg.query_selector_all('.bigstars .on')),'| parfait compté:',K(pg).get('perfect',0))
  print('errs',errs);b.close()
  # --- R03 : non-lecteur, souris laissée sur « Non » pendant la transition
  b,pg,errs=P(p,{'kids':[mk('a','Luna',nr=1)],'cur':'a','view3d':False,'lastW':'w0'})
  openMode(pg,'yesno')
  res=[]
  for q in range(4):
    ask=pg.evaluate("(document.querySelector('.ask')||{}).innerText||''")
    bx=pg.query_selector('#no').bounding_box();pg.mouse.move(bx['x']+bx['width']/2,bx['y']+bx['height']/2);pg.mouse.down();pg.mouse.up();pg.wait_for_timeout(2600)
    res.append((pg.evaluate("(document.querySelector('.ask')||{}).innerText||''")[:25],pg.inner_text('#bubble')[:30]))
  print('R03 (pointeur resté sur Non) question → bulle :',res)
  pg.wait_for_timeout(1600);pg.mouse.move(10,10,steps=4);pg.wait_for_timeout(300);bx=pg.query_selector('#yes').bounding_box();pg.mouse.move(bx['x']+5,bx['y']+5,steps=8);pg.wait_for_timeout(1200)
  print('R03 survol volontaire de Oui → bulle :',pg.inner_text('#bubble')[:30],'| SAID last:',pg.evaluate("SAID.slice(-1)"))
  print('errs',errs);b.close()
  # --- Memory : 2 paires ratées puis tout trouvé
  b,pg,errs=P(p,{'kids':[mk('a','Luna')],'cur':'a','view3d':False,'lastW':'w0'})
  openMode(pg,'memory')
  cards=pg.query_selector_all('.mcard,.memc,[data-mi]')
  print('cartes memory:',len(cards),pg.evaluate("[...document.querySelectorAll('button')].filter(x=>x.offsetParent).slice(0,3).map(x=>x.outerHTML.slice(0,90))"))
  b.close()
  # --- R04 : avatar
  b,pg,errs=P(p,{'kids':[mk('a','Luna'),mk('b','Milo',av='🐼')],'cur':'a'})
  pg.click('#parentBtn');pg.wait_for_timeout(400);q=pg.evaluate("document.querySelector('.lead').innerText");m=re.findall(r'\d+',q);pg.fill('#ga',str(int(m[0])*int(m[1])));pg.click('#go');pg.wait_for_timeout(700)
  ed=pg.query_selector('[data-e="a"]')
  if ed and not ed.is_visible():pg.evaluate("document.querySelectorAll('details.pk2').forEach(d=>d.open=true)")
  print('bouton modifier:',bool(ed))
  if ed:
    ed.click();pg.wait_for_timeout(500);pg.click('#avs .opt[data-v="🦖"]') if pg.query_selector('#avs .opt[data-v="🦖"]') else pg.query_selector_all('#avs .opt')[5].click();pg.click('#sv');pg.wait_for_timeout(600)
    print('R04 en-tête après enregistrement:',pg.inner_text('#kidChip')[:12].replace('\n',' '),'| profil:',K(pg)['av'],'| Milo:',json.loads(pg.evaluate("localStorage['bobo-english-v2']"))['kids'][1]['av'])
  print('errs',errs);b.close()
