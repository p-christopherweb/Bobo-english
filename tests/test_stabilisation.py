import json,sys,re,time
from playwright.sync_api import sync_playwright
base=sys.argv[1] if len(sys.argv)>1 and sys.argv[1].startswith(('file:','http')) else __import__('pathlib').Path(__file__).resolve().parent.parent.joinpath('index.html').as_uri()
PART=[a for a in sys.argv[1:] if not a.startswith(('file:','http'))] or ['trophy','exam','cont','a11y','race']
mk=lambda i,n,**o:{'id':i,'name':n,'age':6,'av':'🦄','stars':5,'stickers':[],'best':{},'words':{},'badges':[],'trophies':[],'chests':[],'cnt':{},'demo':{'race':1,'find':1},'hist':[],'lvl':0,'coins':30,'streak':0,'days':1,'last':'','owned':[],'wear':{},'lv':1,'lvm':1,'chest':'2099-01-01',**o}
AN={'cat':'🐱','dog':'🐶','bird':'🐦','fish':'🐟','horse':'🐴','cow':'🐮','pig':'🐷','lion':'🦁','frog':'🐸','rabbit':'🐰'}
def P(p,st):
  b=p.chromium.launch(args=['--disable-webgl']);pg=b.new_page(viewport={'width':1100,'height':900});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:150]+' || '+(e.stack or '')[:600]))
  pg.route('**/fonts.*/**',lambda r:r.abort())
  pg.add_init_script("window.SAID=[];speechSynthesis.speak=u=>{SAID.push(u.text);setTimeout(()=>{u.onstart&&u.onstart();u.onend&&u.onend()},10)}")
  pg.goto(base,wait_until='domcontentloaded');pg.evaluate("s=>{localStorage.clear();localStorage.setItem('bobo-english-v2',s)}",json.dumps(st));pg.wait_for_timeout(300)
  pg.goto(base,wait_until='domcontentloaded');pg.wait_for_timeout(900);return b,pg,errs
KD=lambda pg:json.loads(pg.evaluate("localStorage['bobo-english-v2']"))['kids'][0]
def openTheme(pg,i,m):
  pg.click('.gcard[data-a="map"]');pg.wait_for_timeout(400);pg.query_selector_all('.lvl')[i].click();pg.wait_for_timeout(1300)
  pg.click(f'.gcard[data-m="{m}"]');pg.wait_for_timeout(1300)
  g=[x for x in pg.query_selector_all('.btn.green') if x.is_visible() and 'Got it' in x.inner_text()]
  if g:g[0].click();pg.wait_for_timeout(1500)
def target(pg):
  txts=[pg.evaluate("(document.querySelector('#q')||document.querySelector('.ask')||{}).innerText||''")]+pg.evaluate("SAID")[-1:]
  for txt in txts:
    t=[e for w,e in AN.items() if re.search(r'\b'+w+r'\b',txt.lower())]
    if t:return t[0]
  return None
with sync_playwright() as p:
  if 'trophy' in PART:
    for a in [0,3,6,9]:
      best={f'animals.{m}':3 for m in ['learn','find','yesno','bubbles','memory','race','spell','phrases']}
      ms=['learn','find','yesno'];
      for j in range(a//3):best['actions.'+ms[j]]=3
      b,pg,errs=P(p,{'kids':[mk('a','Zoe',best=best)],'cur':'a'})
      # une partie terminée déclenche checkTrophies : on joue Find it Animaux (déjà 3 ⭐) rapidement via un examen de la fonction award… plus simple : ouvrir l'album
      pg.click('#albumBtn');pg.wait_for_timeout(500)
      for t in pg.query_selector_all('.tabs button, .atab, [data-tab]'):
        if 'roph' in t.inner_text():t.click();pg.wait_for_timeout(300)
      jung=pg.evaluate("[...document.querySelectorAll('.bg')].map(x=>x.innerText.replace(/\\n/g,' ')).find(t=>/jungle/i.test(t))")
      print(f'F02 Animaux 24/24, Actions {a}/24 → album : {jung}');b.close()
    # trophée gagné avant la nouvelle règle : conservé
    b,pg,errs=P(p,{'kids':[mk('a','Zoe',best={'animals.learn':3,'animals.find':3,'animals.yesno':3,'animals.race':3,'animals.memory':3,'animals.spell':3},trophies=['jungle'])],'cur':'a'})
    pg.click('#albumBtn');pg.wait_for_timeout(500)
    print('F02 ancien trophée (Actions 0) :',pg.evaluate("[...document.querySelectorAll('.bg')].map(x=>x.innerText.replace(/\\n/g,' ')).find(t=>/jungle/i.test(t))"),'| trophées:',KD(pg)['trophies'],'| errs',errs);b.close()
    # le trophée arrive exactement quand Actions atteint 9 (partie réelle)
    best={f'animals.{m}':3 for m in ['learn','find','yesno','bubbles','memory','race','spell','phrases']};best.update({'actions.yesno':3,'actions.find':3})
    b,pg,errs=P(p,{'kids':[mk('a','Zoe',best=best,noMic=1)],'cur':'a','view3d':False,'lastW':'w0'})
    openTheme(pg,1,'learn');print('   thème ouvert :',str(pg.evaluate("(document.querySelector('#panel h2, .ask')||{}).innerText"))[:40]);pg.wait_for_timeout(500)
    print('F02 avant partie : trophées',KD(pg)['trophies'],'| Actions =6')
    for i in range(12):
      if pg.query_selector('.end'):break
      m=pg.query_selector('#mic')
      if m:m.click()
      pg.wait_for_timeout(1800)
    pg.wait_for_timeout(1500);print('F02 après Listen & repeat Actions (sans micro → Belle pratique, 3 ⭐ → Actions 6→9) : trophées',KD(pg)['trophies'],'| barre:',pg.evaluate("(document.querySelector('.end')||{}).innerText||''").split('Trophée')[-1][:120].replace('\n',' '),'| errs',errs);b.close()
  if 'exam' in PART:
    best={f'animals.{m}':3 for m in ['learn','find','yesno','bubbles','memory','race','spell','phrases']}
    b,pg,errs=P(p,{'kids':[mk('a','Zoe',best=best)],'cur':'a'})
    pg.click('.gcard[data-a="exam"]');pg.wait_for_timeout(600)
    print('F03 consigne :',pg.evaluate("document.querySelector('.lead').innerText.split('\\n')[0]"))
    print('F03 jungle (Animaux seulement) :',pg.evaluate("document.querySelector('.exrow').innerText.replace(/\\n/g,' ')"))
    pg.click('[data-gt]');pg.wait_for_timeout(700);print('F03 bouton → écran :',pg.evaluate("(document.querySelector('#panel h2')||{}).innerText").replace('\n',' '))
    pg.goto(base,wait_until='domcontentloaded');pg.wait_for_timeout(600)
    st=json.loads(pg.evaluate("localStorage['bobo-english-v2']"));st['kids'][0]['best']['actions.learn']=1
    pg.evaluate("s=>localStorage.setItem('bobo-english-v2',s)",json.dumps(st));pg.goto(base,wait_until='domcontentloaded');pg.wait_for_timeout(700)
    pg.click('.gcard[data-a="exam"]');pg.wait_for_timeout(600);print('F03 jungle (+1 jeu Actions) :',pg.evaluate("document.querySelector('.exrow').innerText.replace(/\\n/g,' ')"),'| errs',errs);b.close()
  if 'cont' in PART:
    b,pg,errs=P(p,{'kids':[mk('a','Zoe',miss={'bird':1,'cow':1})],'cur':'a'})
    for r in range(4):
      lab=pg.inner_text('#cont').split('\n')[-1];print(f'Continuer #{r+1} :',lab,'| miss',KD(pg).get('miss'))
      pg.click('#cont');pg.wait_for_timeout(1500)
      g=[x for x in pg.query_selector_all('.btn.green') if x.is_visible() and 'Got it' in x.inner_text()];g and g[0].click();pg.wait_for_timeout(1300)
      first=pg.evaluate("(document.querySelector('.ask')||{}).innerText||''")
      print('   1re question :',first)
      for q in range(12):
        if pg.query_selector('.end'):break
        opts=[o for o in pg.query_selector_all('button.ch') if o.is_visible()]
        t=target(pg)
        if opts and t:
          r_=[o for o in opts if t in o.inner_text()]
          (r_[0] if r_ else opts[0]).click()
        elif pg.query_selector('#mic'):pg.click('#mic')
        pg.wait_for_timeout(1700)
      pg.click('#homeBtn');pg.wait_for_timeout(800)
    print('   errs',errs);b.close()
  if 'a11y' in PART:
    b,pg,errs=P(p,{'kids':[mk('a','Zoe',stars=999)],'cur':'a','view3d':False,'lastW':'w0','unlockAll':True})
    pg.click('.gcard[data-a="map"]');pg.wait_for_timeout(400)
    names=pg.evaluate("[...document.querySelectorAll('.lvl')].map(x=>x.innerText.replace(/\\n/g,' '))");ci=[i for i,n in enumerate(names) if 'ouleur' in n or 'Color' in n]
    pg.query_selector_all('.lvl')[ci[0]].click();pg.wait_for_timeout(1200);pg.click('.gcard[data-m="find"]');pg.wait_for_timeout(1300)
    g=[x for x in pg.query_selector_all('.btn.green') if x.is_visible() and 'Got it' in x.inner_text()];g and g[0].click();pg.wait_for_timeout(1300)
    snap=pg.accessibility.snapshot() if hasattr(pg,'accessibility') else None
    labs=pg.evaluate("[...document.querySelectorAll('button.ch')].map(b=>b.querySelector('[aria-label]')?.getAttribute('aria-label')||'(sans nom)')")
    print('A11y boutons couleur :',labs)
    pg.keyboard.press('Tab');pg.keyboard.press('Tab');print('   focus clavier sur :',pg.evaluate("document.activeElement.className+' '+(document.activeElement.innerText||'').slice(0,20)"),'| errs',errs);b.close()
  if 'race' in PART or 'low' in PART:
    for label,err,slow in ([('score faible',0,1)] if 'low' in PART else [('0 erreur, score élevé',0,0),('1 erreur, score élevé',1,0),('score faible',0,1)]):
      b,pg,errs=P(p,{'kids':[mk('a','Zoe',age=8)],'cur':'a','view3d':False,'lastW':'w0'})
      openTheme(pg,0,'race');t0=time.time();made=0;n=0
      while time.time()-t0<70 and not pg.query_selector('.end'):
        opts=[o for o in pg.query_selector_all('#ch button.ch') if o.is_visible() and not o.is_disabled()]
        t=target(pg)
        if opts and t:
          r_=[o for o in opts if t in o.inner_text()];w_=[o for o in opts if t not in o.inner_text()]
          try:
            if err and made<err and n==3 and w_:w_[0].click(timeout=800,force=True);made+=1;pg.wait_for_timeout(200)
            if r_:r_[0].click(timeout=800,force=True);n+=1
          except Exception:pass
        pg.wait_for_timeout(11000 if slow else 350)
      pg.wait_for_timeout(2500);k=KD(pg)
      print(f'Course {label:22s} → titre {pg.evaluate("(document.querySelector(\'.end h2\')||{}).innerText||\'(pas fini)\'").replace(chr(10)," ")} | étoiles {len(pg.query_selector_all(".bigstars .on"))} | {pg.evaluate("(document.querySelector(\'.end .lead\')||{}).innerText||\'\'").replace(chr(10)," ")[:90]} | parfait compté {k.get("perfect",0)} | record {k.get("race")} | errs {errs}')
      b.close()
