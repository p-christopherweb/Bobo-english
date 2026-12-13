import json
from playwright.sync_api import sync_playwright
K={'id':'kA','name':'Léo','age':8,'av':'🐻','stars':40,'stickers':[],'best':{},'words':{},'badges':[],'trophies':[],'chests':[],'cnt':{},'demo':{},'hist':[],'lvl':0,'coins':20,'streak':0,'days':1,'last':'','owned':[],'wear':{},'lv':1,'lvm':1}
base=''+__import__('pathlib').Path(__file__).resolve().parent.parent.joinpath('index.html').as_uri()+''
def page(p,kid,extra={}):
  b=p.chromium.launch();pg=b.new_page(viewport={'width':1100,'height':850});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:150]))
  pg.route('**/fonts.*/**',lambda r:r.abort())
  st={'kids':[kid],'cur':'kA','view3d':False,'lastW':'w0',**extra}
  pg.add_init_script("speechSynthesis.speak=u=>{window.SAID=(window.SAID||[]);SAID.push(u.text);setTimeout(()=>{u.onstart&&u.onstart();u.onend&&u.onend()},10)};if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('bobo-english-v2',%s)}"%json.dumps(json.dumps(st)))
  pg.goto(base);pg.wait_for_timeout(900);return b,pg,errs
def openMode(pg,m):
  pg.evaluate("document.querySelector('.gcard[data-a=\"map\"]')?.click()");pg.wait_for_timeout(400)
  pg.query_selector_all('.lvl')[0].click();pg.wait_for_timeout(1500)
  pg.click(f'.gcard[data-m="{m}"]');pg.wait_for_timeout(1200)
  g=[x for x in pg.query_selector_all('.btn.green') if x.is_visible() and 'Got it' in x.inner_text()]
  if g: g[0].click();pg.wait_for_timeout(1800)
with sync_playwright() as p:
  # Find it avec 1 erreur
  b,pg,errs=page(p,dict(K))
  openMode(pg,'find')
  AN={'cat':'🐱','dog':'🐶','bird':'🐦','fish':'🐟','horse':'🐴','cow':'🐮','pig':'🐷','lion':'🦁','frog':'🐸','rabbit':'🐰'}
  made=0
  for q in range(10):
    pg.wait_for_timeout(600)
    if pg.query_selector('.end'):break
    opts=[o for o in pg.query_selector_all('button.ch') if o.is_visible()]
    if not opts: continue
    ask=pg.evaluate("(document.querySelector('.ask')||{}).innerText||''")+' '+' '.join(pg.evaluate("window.SAID||[]")[-2:])
    tgt=[e for w,e in AN.items() if ('the '+w) in ask.lower()]
    if not tgt: print('no target',ask);break
    right=[o for o in opts if tgt[-1] in o.inner_text()]
    wrong=[o for o in opts if tgt[-1] not in o.inner_text()]
    if q==0: wrong[0].click();made+=1;pg.wait_for_timeout(900)
    right[0].click();pg.wait_for_timeout(1800)
  pg.wait_for_timeout(1500)
  print('find errors made',made,'| end title:',pg.evaluate("(document.querySelector('.end h2')||{}).innerText||''").replace('\n',' '),'| stars on',len(pg.query_selector_all('.bigstars .on')))
  print('said end:',[t for t in pg.evaluate("window.SAID||[]") if 'superstar' in t or 'Great job! You did it' in t])
  print('errs',errs);b.close()
  # Listen & repeat sans micro
  k2=dict(K);k2['noMic']=1
  b,pg,errs=page(p,k2)
  openMode(pg,'learn')
  pg.evaluate("window.SAID=[]")
  m=pg.query_selector('#mic');print('mic label:',m and m.inner_text().replace('\n',' '))
  if m: m.click();pg.wait_for_timeout(1500)
  print('said after Je l ai dit:',pg.evaluate("window.SAID"))
  print('errs',errs);b.close()
