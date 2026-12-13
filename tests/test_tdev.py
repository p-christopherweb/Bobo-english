import json
from playwright.sync_api import sync_playwright
mk=lambda i,n,t=False:{'id':i,'name':n,'age':7,'av':'🐻','stars':40,'stickers':[],'best':{},'words':{},'badges':[],'trophies':[],'chests':[],'cnt':{},'demo':{},'hist':[],'lvl':0,'coins':20,'streak':0,'days':1,'last':'','owned':[],'wear':{},'lv':1,'lvm':1,**({'test':1} if t else {})}
base=''+__import__('pathlib').Path(__file__).resolve().parent.parent.joinpath('index.html').as_uri()+''
with sync_playwright() as p:
  b=p.chromium.launch();errs=[]
  for ed in ['family','commercial']:
    pg=b.new_page(viewport={'width':1100,'height':900},accept_downloads=True);pg.on('pageerror',lambda e:errs.append(str(e)[:150]))
    pg.route('**/fonts.*/**',lambda r:r.abort())
    st={'kids':[mk('a','Léo'),mk('b','Mia'),mk('t','Test',True)],'cur':None,'el':{'key':'SECRET123','ve':'v1'}}
    pg.add_init_script("speechSynthesis.speak=u=>{setTimeout(()=>{u.onstart&&u.onstart();u.onend&&u.onend()},10)};if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('bobo-english-v2',%s)}"%json.dumps(json.dumps(st)))
    pg.goto(base+'?edition='+ed);pg.wait_for_timeout(900)
    # profile picker
    pg.evaluate("localStorage.setItem('x',1)")
    pg.click('#who') if pg.query_selector('#who') else None
    # go to profiles via switching: call through header avatar?
    print(ed,'picker names:',pg.evaluate("[...document.querySelectorAll('.kidb b')].map(x=>x.innerText)"))
    pg.click('.kidb[data-id="a"]');pg.wait_for_timeout(500)
    pg.click('.gcard[data-a="duel"]') if pg.query_selector('.gcard[data-a="duel"]') else None;pg.wait_for_timeout(400)
    print(ed,'duel names:',pg.evaluate("[...document.querySelectorAll('.kidb b')].map(x=>x.innerText)"))
    pg.goto(base+'?edition='+ed);pg.wait_for_timeout(800)
    pg.click('#parentBtn');pg.wait_for_timeout(500)
    q=pg.evaluate("(document.querySelector('.lead b')||document.querySelector('.lead')||{}).innerText||''")
    nums={'zéro':0,'un':1,'deux':2,'trois':3,'quatre':4,'cinq':5,'six':6,'sept':7,'huit':8,'neuf':9,'dix':10,'onze':11,'douze':12,'treize':13,'quatorze':14,'quinze':15,'seize':16,'dix-sept':17,'dix-huit':18,'dix-neuf':19,'vingt':20,'vingt et un':21,'vingt-deux':22,'vingt-trois':23,'vingt-quatre':24,'vingt-cinq':25,'vingt-six':26,'vingt-sept':27,'vingt-huit':28,'vingt-neuf':29,'trente':30}
    if ' plus ' in q:
      a,c=q.split(' plus ');ans=nums[a]+nums[c]
    else:
      import re;m=re.findall(r'\d+',q);ans=int(m[0])*int(m[1])
    print(ed,'gate q:',q)
    pg.fill('#ga',str(ans));pg.click('#go');pg.wait_for_timeout(600)
    print(ed,'version:',pg.evaluate("[...document.querySelectorAll('p')].find(x=>x.innerText.startsWith('Version'))?.innerText"))
    print(ed,'tech hidden:',pg.evaluate("document.querySelector('details.tech')?.hidden"),'EL hidden:',pg.evaluate("document.querySelector('#ek').closest('div[hidden]')!=null"),'tst inside tech:',pg.evaluate("!!document.querySelector('details.tech #tst')"))
    with pg.expect_download() as d: pg.click('#bkx')
    txt=open(d.value.path()).read();print(ed,'export has key:', 'SECRET123' in txt)
    if ed=='family':
      pg.evaluate("document.querySelector('details.tech').open=true");pg.check('#bkk')
      with pg.expect_download() as d: pg.click('#bkx')
      print(ed,'export with checkbox has key:','SECRET123' in open(d.value.path()).read())
    pg.screenshot(path=f'/tmp/par_{ed}.png',full_page=True)
    pg.close()
  print('errs',errs);b.close()
