import json,sys,re
from playwright.sync_api import sync_playwright
base=__import__('pathlib').Path(__file__).resolve().parent.parent.joinpath('index.html').as_uri();WW=int(sys.argv[1]) if len(sys.argv)>1 else 390
mk=lambda i,n,**o:{'id':i,'name':n,'age':6,'av':'🐼','stars':30,'stickers':[],'best':{},'words':{},'badges':[],'trophies':[],'chests':[],'cnt':{},'demo':{},'hist':[],'lvl':0,'coins':67,'streak':0,'days':1,'last':'','owned':[],'wear':{},'lv':1,'lvm':1,**o}
JS="""(()=>{const W=innerWidth,out=[],small=[];document.querySelectorAll('button,.gcard,.kidb,.tileb,input,select').forEach(e=>{if(!e.offsetParent)return;const r=e.getBoundingClientRect();if(r.width<1)return;if(r.right>W+2||r.left<-2)out.push((e.id||e.className||e.tagName).toString().slice(0,25)+':'+Math.round(r.left)+'..'+Math.round(r.right));if((r.width<40||r.height<40)&&!e.closest('.ptab'))small.push((e.id||e.className||e.innerText||e.tagName).toString().slice(0,18)+' '+Math.round(r.width)+'x'+Math.round(r.height))});return {sw:document.scrollingElement.scrollWidth,W,out:out.slice(0,6),small:small.slice(0,8),nsmall:small.length}})()"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--disable-webgl']);ctx=b.new_context(viewport={'width':WW,'height':844 if WW<700 else (1024 if WW<1000 else 900)},device_scale_factor=1,is_mobile=WW<1000,has_touch=WW<1000)
  pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:150]));pg.route('**/fonts.*/**',lambda r:r.abort())
  pg.add_init_script("speechSynthesis.speak=u=>{setTimeout(()=>{u.onstart&&u.onstart();u.onend&&u.onend()},10)};if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('bobo-english-v2',%s)}"%json.dumps(json.dumps({'kids':[mk('a','Milo'),mk('b','Léa')],'cur':None,'view3d':False,'lastW':'w0'})))
  pg.goto(base);pg.wait_for_timeout(900)
  def home():
    pg.goto(base);pg.wait_for_timeout(900)
    if pg.query_selector('.kidb[data-id="a"]'):pg.click('.kidb[data-id="a"]');pg.wait_for_timeout(800)
  def chk(name):
    r=pg.evaluate(JS);pg.screenshot(path=f'/tmp/w{WW}_{name}.png');ag=pg.evaluate("!!document.querySelector('#again,#ag')");print(f'{name:10s} réécouter={ag!s:5s} largeur page {r["sw"]}/{r["W"]} | hors écran: {r["out"]} | petites cibles ({r["nsmall"]}): {r["small"]}')
  chk('profils')
  pg.click('#addKid');pg.wait_for_timeout(500);chk('creation');pg.go_back() if False else None
  pg.goto(base);pg.wait_for_timeout(700);pg.click('.kidb[data-id="a"]');pg.wait_for_timeout(800);chk('accueil')
  pg.click('.gcard[data-a="map"]');pg.wait_for_timeout(600);chk('carte')
  pg.query_selector_all('.lvl')[0].click();pg.wait_for_timeout(1500);chk('jeux')
  for m in ['learn','find','yesno','bubbles','memory','race','spell','phrases','build']:
    pg.click('#bk') if False else None
    home()
    if not pg.query_selector('.gcard[data-a="map"]'):
      print(m,'— accueil inattendu:',pg.evaluate("(document.querySelector('h1,h2')||{}).innerText"),pg.evaluate("[...document.querySelectorAll('button')].filter(x=>x.offsetParent).map(x=>x.innerText.slice(0,20)).slice(0,8)"));pg.screenshot(path='/tmp/w{WW}_inatt.png');continue
    pg.click('.gcard[data-a="map"]');pg.wait_for_timeout(500);pg.query_selector_all('.lvl')[0].click();pg.wait_for_timeout(1300)
    c=pg.query_selector(f'.gcard[data-m="{m}"]')
    if not c: print(m,'absent');continue
    c.click();pg.wait_for_timeout(1000)
    g=[x for x in pg.query_selector_all('.btn.green') if x.is_visible() and 'Got it' in x.inner_text()]
    if g:g[0].click();pg.wait_for_timeout(1300)
    chk(m)
  home();pg.click('.gcard[data-a="house"]');pg.wait_for_timeout(1500);chk('maison')
  home();pg.click('.gcard[data-a="stories"]');pg.wait_for_timeout(600);chk('histoires')
  home();pg.click('.gcard[data-a="duel"]');pg.wait_for_timeout(600);chk('defi')
  home();pg.click('#parentBtn');pg.wait_for_timeout(400);q=pg.evaluate("document.querySelector('.lead').innerText");m=re.findall(r'\d+',q);pg.fill('#ga',str(int(m[0])*int(m[1])));pg.click('#go');pg.wait_for_timeout(700);chk('parents')
  print('errs',errs);b.close()
