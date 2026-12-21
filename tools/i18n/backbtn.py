import sys,json
from playwright.sync_api import sync_playwright
F=sys.argv[1];out=[]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--disable-webgl'])
  for L in ['fr','es','pt','ar','zh','th']:
    k={'id':'k1','name':'Zoé','age':6,'av':'🦊','stars':5,'best':{t+'.learn':1 for t in ['animals','colors','numbers','food','body','clothes','sports','family','school','house','weather','feelings','actions','phrases']},'words':{},'noMic':True}
    st={'lang':L,'cur':'k1','kids':[k]}
    pg=b.new_page(viewport={'width':390,'height':844})
    pg.add_init_script("if(!sessionStorage.getItem('x')){sessionStorage.setItem('x',1);localStorage.setItem('bobo-english-v2',%s)}"%json.dumps(json.dumps(st)))
    pg.goto('file://'+F);pg.wait_for_timeout(1000)
    if pg.query_selector('.kidb[data-id="k1"]'):pg.click('.kidb[data-id="k1"]');pg.wait_for_timeout(1000)
    shots=[]
    def grab(n):
      e=pg.query_selector('#bk')
      if e and e.is_visible():
        r=e.bounding_box();txt=e.inner_text().replace('\n',' / ');shots.append((n,txt,r['x']+r['width']<=390));e.screenshot(path=f'/tmp/i18n/val/bk-{L}-{n}.png')
    pg.click('#cont');pg.wait_for_timeout(1800)
    pg.evaluate("[...document.querySelectorAll('.btn.green')].filter(b=>/Got it/.test(b.innerText)).forEach(b=>b.click())");pg.wait_for_timeout(900);grab('jeu')
    pg.evaluate("document.querySelector('#bk')&&document.querySelector('#bk').click()");pg.wait_for_timeout(1200);grab('modes')
    pg.evaluate("document.querySelector('#homeBtn').click()");pg.wait_for_timeout(1000)
    pg.click('.gcard[data-a="exam"]');pg.wait_for_timeout(1000)
    x=pg.query_selector('.exrow [data-x]')
    if x: x.evaluate('e=>e.click()');pg.wait_for_timeout(1500);grab('examen')
    pg.goto('file://'+F);pg.wait_for_timeout(1000)
    if pg.query_selector('.kidb[data-id="k1"]'):pg.click('.kidb[data-id="k1"]');pg.wait_for_timeout(1000)
    pg.click('.gcard[data-a="songs"]');pg.wait_for_timeout(800);pg.click('.tileb[data-i]');pg.wait_for_timeout(1200);grab('chanson')
    out.append((L,shots));print(L,shots,flush=True);pg.close()
