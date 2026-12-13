import json
from playwright.sync_api import sync_playwright
K={'id':'kA','name':'Léo','age':8,'av':'🐻','stars':9999,'stickers':[],'best':{},'words':{},'badges':[],'trophies':[],'chests':[],'cnt':{},'demo':{},'hist':[],'lvl':0,'coins':20,'streak':0,'days':1,'last':'','owned':[],'wear':{},'lv':1,'lvm':1}
base=''+__import__('pathlib').Path(__file__).resolve().parent.parent.joinpath('index.html').as_uri()+''
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1000,'height':800});errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/fonts.*/**',lambda r:r.abort())
    pg.add_init_script("speechSynthesis.speak=u=>{setTimeout(()=>{u.onstart&&u.onstart();u.onend&&u.onend()},10)};localStorage.setItem('bobo-english-v2',%s);window.S3=1"%json.dumps(json.dumps({'kids':[K],'cur':'kA','unlockAll':False,'view3d':False,'lastW':'x'})))
    for ed in ['commercial','family']:
      res=[]
      for idx in [0,1,4,6,10]:
        pg.goto(base+'?edition='+ed);pg.wait_for_timeout(700)
        pg.evaluate("document.querySelector('.gcard[data-a=\"map\"]')?document.querySelector('.gcard[data-a=\"map\"]').click():0");pg.wait_for_timeout(400)
        btns=pg.query_selector_all('.lvl')
        if idx>=len(btns):res.append((idx,'n/a'));continue
        btns[idx].click();pg.wait_for_timeout(2200)
        res.append((idx,pg.evaluate("(document.querySelector('.bubble,#say,.speech')||{}).innerText||''")[:40],pg.evaluate("document.querySelector('h2')&&document.querySelector('h2').innerText")))
      print(ed,res)
    print('errs',errs);b.close()
