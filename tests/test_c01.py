import json,sys,re
from playwright.sync_api import sync_playwright
base=sys.argv[1] if len(sys.argv)>1 else __import__('pathlib').Path(__file__).resolve().parent.parent.joinpath('index.html').as_uri()
mk=lambda i,n,**o:{'id':i,'name':n,'age':6,'av':'🦄','stars':5,'stickers':[],'best':{},'words':{},'badges':[],'trophies':[],'chests':[],'cnt':{},'demo':{},'hist':[],'lvl':0,'coins':27,'streak':0,'days':1,'last':'','owned':[],'wear':{},'lv':1,'lvm':1,**o}
AN={'cat':'🐱','dog':'🐶','bird':'🐦','fish':'🐟','horse':'🐴','cow':'🐮','pig':'🐷','lion':'🦁','frog':'🐸','rabbit':'🐰'}
def P(p,st,calm=False):
  b=p.chromium.launch();pg=b.new_page(viewport={'width':1100,'height':850});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:150]))
  pg.route('**/fonts.*/**',lambda r:r.abort())
  if calm:st=dict(st,calm=True)
  pg.add_init_script("window.SAID=[];speechSynthesis.speak=u=>{SAID.push(u.text);setTimeout(()=>{u.onstart&&u.onstart();u.onend&&u.onend()},10)}")
  # données de départ écrites une seule fois (pas de ré-injection à chaque chargement)
  pg.goto(base);pg.evaluate("s=>{localStorage.clear();localStorage.setItem('bobo-english-v2',s)}",json.dumps(st));pg.wait_for_timeout(300)
  pg.goto(base);pg.wait_for_timeout(900);return b,pg,errs
def KD(pg,i=0):return json.loads(pg.evaluate("localStorage['bobo-english-v2']"))['kids'][i]
def openMode(pg,m):
  if pg.query_selector('.kidb[data-id="a"]'):pg.click('.kidb[data-id="a"]');pg.wait_for_timeout(600)
  pg.click('.gcard[data-a="map"]');pg.wait_for_timeout(400);pg.query_selector_all('.lvl')[0].click();pg.wait_for_timeout(1400)
  pg.click(f'.gcard[data-m="{m}"]');pg.wait_for_timeout(1100)
  g=[x for x in pg.query_selector_all('.btn.green') if x.is_visible() and 'Got it' in x.inner_text()]
  if g:g[0].click();pg.wait_for_timeout(1500)
def playFind(pg,err=1,dbl_last=True):
  for q in range(12):
    pg.wait_for_timeout(500)
    if pg.query_selector('.end'):return
    opts=[o for o in pg.query_selector_all('button.ch') if o.is_visible()]
    if not opts:continue
    ask=pg.evaluate("(document.querySelector('.ask')||{}).innerText||''")+' '+' '.join(pg.evaluate("SAID")[-2:])
    tgt=[e for w,e in AN.items() if ('the '+w) in ask.lower()]
    if not tgt:continue
    right=[o for o in opts if tgt[-1] in o.inner_text()];wrong=[o for o in opts if tgt[-1] not in o.inner_text()]
    if q==0 and err:wrong[0].click();pg.wait_for_timeout(900)
    (right[0].dblclick() if dbl_last else right[0].click());pg.wait_for_timeout(1700)
def playSay(pg):
  for i in range(6):
    if pg.query_selector('.end'):return
    if i==1 and pg.query_selector('#skip'):pg.click('#skip')
    elif pg.query_selector('#mic'):pg.click('#mic')
    pg.wait_for_timeout(2200)
def waitEnd(pg):
  for _ in range(40):
    if pg.query_selector('.end'):return True
    pg.wait_for_timeout(100)
  return False
def run(p,label,game,exitf,calm=False,kids=None):
  st={'kids':kids or [mk('a','Zoe'),mk('b','Milo',coins=100,av='🐼')],'cur':'a','view3d':False,'lastW':'w0'}
  if game=='say':st['kids'][0]['noMic']=1
  b,pg,errs=P(p,st,calm)
  openMode(pg,'find' if game=='find' else 'phrases')
  c0=KD(pg)['coins'];s0=KD(pg)['stars']
  sel=EXITSEL.get(exitf.__name__)
  if sel:  # sortie déclenchée dans la page dès que le bilan apparaît (avant l'animation de 700 ms)
    pg.evaluate("""sel=>{const o=new MutationObserver(()=>{if(document.querySelector('.end')){o.disconnect();window.__endT=performance.now();setTimeout(()=>{if(sel==='RELOAD'){sessionStorage.__exitT=1;location.reload();return}const e=document.querySelector(sel);if(e){e.click();window.__exitT=performance.now()}},120)}});o.observe(document.body,{childList:true,subtree:true})}""",sel)
  (playFind(pg) if game=='find' else playSay(pg))
  waitEnd(pg) if not sel else pg.wait_for_timeout(400)
  if not sel: exitf(pg)
  if exitf.__name__=='switch':
    pg.wait_for_timeout(300)
    if pg.query_selector('.kidb[data-id="b"]'):pg.click('.kidb[data-id="b"]')
  dt=pg.evaluate("window.__exitT&&window.__endT?Math.round(window.__exitT-window.__endT):null")
  pg.wait_for_timeout(1500);live=KD(pg);other=KD(pg,1)['coins']
  pg.goto(base);pg.wait_for_timeout(900);k=KD(pg)
  print(f"{label:40s} sortie {dt} ms après le bilan | pièces {c0} → en mémoire {live['coins']} → après rechargement {k['coins']} | étoiles {s0}→{k['stars']} | Milo {other} | errs {errs}")
  b.close()
EXITSEL={'home':'#homeBtn','parents':'#parentBtn','switch':'#kidChip','reload_now':'RELOAD'}
def home(pg):
  pg.click('#homeBtn');print('  t0',KD(pg)['coins'],end=' ');pg.wait_for_timeout(100);print('t100',KD(pg)['coins'],end=' ');pg.wait_for_timeout(200);print('t300',KD(pg)['coins'],pg.evaluate('location.href')[-30:])
def reload_now(pg):pg.reload()
def parents(pg):pg.click('#parentBtn')
def switch(pg):
  pg.click('#kidChip');pg.wait_for_timeout(300)
  if pg.query_selector('.kidb[data-id="b"]'):pg.click('.kidb[data-id="b"]')
def stay(pg):pg.wait_for_timeout(4000)
def replay(pg):
  pg.wait_for_timeout(750);bt=[x for x in pg.query_selector_all('.end .btn') if x.is_visible()]
  bt[0].click()
def other_games(pg):
  pg.wait_for_timeout(750);bt=[x for x in pg.query_selector_all('.end .btn') if x.is_visible()]
  bt[-1].click()
with sync_playwright() as p:
  import sys as _s
  which=_s.argv[2] if len(_s.argv)>2 else 'all'
  T=[('Find it 1 erreur → Accueil immédiat','find',home,False),('Say the sentence pratique → Accueil','say',home,False),('Find it → rechargement immédiat','find',reload_now,False),('Find it → zone parents immédiate','find',parents,False),('Find it → changement de joueur','find',switch,False),('Find it → 1er bouton (Rejouer)','find',replay,False),('Find it → dernier bouton','find',other_games,False),('Find it → reste sur le bilan (contrôle)','find',stay,False),('Find it animation réduite → Accueil','find',home,True)]
  for i,(l,g,f,c) in enumerate(T):
    if which=='all' or str(i) in which.split(','):run(p,l,g,f,calm=c)
