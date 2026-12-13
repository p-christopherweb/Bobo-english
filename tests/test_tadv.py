import json,sys
from playwright.sync_api import sync_playwright
K={'id':'kA','name':'Léo','age':8,'av':'🐻','stars':400,'stickers':[],'best':{},'words':{},'badges':[],'trophies':[],'chests':[],'cnt':{},'demo':{},'hist':[],'lvl':0,'coins':20,'streak':0,'days':1,'last':'','owned':[],'wear':{},'lv':1,'lvm':1,'test':True}
base=''+__import__('pathlib').Path(__file__).resolve().parent.parent.joinpath('index.html').as_uri()+''
def run(args,gfx,label):
  with sync_playwright() as p:
    b=p.chromium.launch(args=args);pg=b.new_page(viewport={'width':1348,'height':926});errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)[:160]))
    pg.route('**/fonts.*/**',lambda r:r.abort())
    st={'kids':[K],'cur':'kA','unlockAll':True}
    if gfx:st['gfx']=gfx
    pg.add_init_script("speechSynthesis.speak=u=>{setTimeout(()=>{u.onstart&&u.onstart();u.onend&&u.onend()},10)};if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('bobo-english-v2',%s)}"%json.dumps(json.dumps(st)))
    pg.goto(base);pg.wait_for_timeout(1200)
    print(label,'HAS3D',pg.evaluate("!!document.createElement('canvas').getContext('webgl')"))
    for L in [2,3,4,5,6]:
      pg.click(f'.lvt[data-lv="{L}"]');pg.wait_for_timeout(500)
      c=pg.query_selector('.gcard[data-a="vadv"]') or pg.query_selector('.gcard[data-a="sadv"]') or pg.query_selector('.gcard[data-a="spaceadv"]')
      if not c:
        print(' L',L,'cards',[x.get_attribute('data-a') for x in pg.query_selector_all('.gcard')][:6]);continue
      c.click();pg.wait_for_timeout(4000 if not gfx else 800)
      print(' L',L,'h2:',pg.evaluate("(document.querySelector('h2')||{}).innerText||''")[:40],'w3mode:',pg.evaluate("document.documentElement.classList.contains('w3mode')"),'toast:',pg.evaluate("(document.querySelector('.gfxo')||{}).innerText||''")[:60].replace('\n',' '),'canvas:',pg.evaluate("!!document.querySelector('canvas')"))
      if label.endswith('simple') and L==2:
        bt=pg.query_selector('#gfxo-on')
        if bt: bt.click();pg.wait_for_timeout(4000);print('   after activer: w3mode',pg.evaluate("document.documentElement.classList.contains('w3mode')"),'gfx',pg.evaluate("JSON.parse(localStorage['bobo-english-v2']).gfx"))
      pg.goto(base);pg.wait_for_timeout(900)
    print(' errors',errs);b.close()
run([], None,'webgl-normal')
run([], 'simple','webgl-simple')
run(['--disable-webgl','--disable-3d-apis'], None,'nowebgl')
