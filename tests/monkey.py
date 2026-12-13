import json,sys,random,time
from playwright.sync_api import sync_playwright
base=__import__('pathlib').Path(__file__).resolve().parent.parent.joinpath('index.html').as_uri()
LEVELS=[int(x) for x in sys.argv[1].split(',')]; MINUTES=float(sys.argv[2]); SEED=int(sys.argv[3]); W=int(sys.argv[4]) if len(sys.argv)>4 else 1100
KIND=sys.argv[5] if len(sys.argv)>5 else 'test'
random.seed(SEED);DBG=len(sys.argv)>6;T0=time.time()
mk=lambda i,n,**o:{'id':i,'name':n,'age':6,'av':'🦄','stars':5,'stickers':[],'best':{},'words':{},'badges':[],'trophies':[],'chests':[],'cnt':{},'demo':{},'hist':[],'lvl':0,'coins':30,'streak':0,'days':1,'last':'','owned':[],'wear':{},'lv':1,'lvm':1,**o}
FAKE_SR="""class FR{constructor(){this.lang=''}start(){const r=Math.random();setTimeout(()=>{if(r<.3){this.onerror&&this.onerror({error:'not-allowed'})}else if(r<.6){this.onresult&&this.onresult({resultIndex:0,results:[Object.assign([{transcript:'cat',confidence:.9}],{isFinal:true,length:1})]})}this.onend&&this.onend()},250)}abort(){this.onend&&this.onend()}stop(){this.onend&&this.onend()}};window.SpeechRecognition=FR;window.webkitSpeechRecognition=FR;"""
SKIP='#parentBtn,#albumBtn,#kidChip,#bkx,#bki,#addKid,.lvt,#pz'
errs=[];log=[];ctx={'where':''}
with sync_playwright() as p:
  b=p.chromium.launch(args=['--disable-webgl','--disable-3d-apis']);pg=b.new_page(viewport={'width':W,'height':900 if W>700 else 844},is_mobile=W<700,has_touch=W<700)
  pg.set_default_timeout(3000)
  pg.on('pageerror',lambda e:errs.append((ctx['where'],str(e)[:200])))
  pg.on('console',lambda m:(m.type=='error' and 'net::' not in m.text and 'Failed to load resource' not in m.text) and errs.append((ctx['where'],'console:'+m.text[:200])))
  pg.on('dialog',lambda d:d.dismiss())
  pg.route('**/fonts.*/**',lambda r:r.abort())
  pg.add_init_script(FAKE_SR+"speechSynthesis.speak=u=>{setTimeout(()=>{u.onstart&&u.onstart();u.onend&&u.onend()},30)}")
  kids=[mk('t','Test',test=1,stars=999,coins=99999,lv=6,lvu={'2':1,'3':1,'4':1,'5':1,'6':1},vil=1,lvl2=1) if KIND=='test' else mk('t','Zoe'),mk('b','Milo',av='🐼',age=8)]
  st={'kids':kids,'cur':'t','unlockAll':KIND=='test','view3d':False,'lastW':'w0'}
  pg.goto(base,wait_until='domcontentloaded');pg.evaluate("s=>{localStorage.clear();localStorage.setItem('bobo-english-v2',s)}",json.dumps(st));pg.goto(base,wait_until='domcontentloaded');pg.wait_for_timeout(800)
  DBG and print('setup ok',flush=True)
  t_end=time.time()+MINUTES*60;rounds=0;clicks=0;screens=set()
  def home():
    h=pg.query_selector('#homeBtn')
    if h and h.is_visible():h.click(timeout=2000,force=True)
    else:pg.goto(base,wait_until='domcontentloaded')
    pg.wait_for_timeout(350)
    if pg.query_selector('.kidb[data-id="t"]'):pg.click('.kidb[data-id="t"]',timeout=2000,force=True);pg.wait_for_timeout(400)
  while time.time()<t_end:
    rounds+=1;L=random.choice(LEVELS)
    try:
      DBG and print('home…',flush=True);home();DBG and print('home ok',flush=True)
      lv=pg.query_selector(f'.lvt[data-lv="{L}"]')
      if lv and lv.is_visible():lv.click(timeout=2000,force=True);pg.wait_for_timeout(350)
      for step in range(random.randint(15,45)):
        cand=pg.query_selector_all('main button:visible, #panel button:visible, .gcard:visible, .tileb:visible, .lvl:visible, .mc:visible, g.hobj, .opt:visible')
        cand=[c for c in cand if not c.evaluate("(e,s)=>e.matches(s)||!!e.closest('header')",SKIP)]
        if not cand:pg.wait_for_timeout(300);continue
        c=random.choice(cand)
        lab=(c.get_attribute('data-a') or c.get_attribute('data-m') or c.get_attribute('id') or (c.inner_text() or '')[:18]).replace('\n',' ')
        h2=pg.evaluate("(document.querySelector('#panel h2, main h2')||{}).innerText||''")[:30].replace('\n',' ')
        ctx['where']=f'L{L} «{h2}» → {lab}';screens.add(h2)
        if DBG:print(round(time.time()-T0,1),ctx['where'],flush=True)
        r=random.random()
        try:
          if r<.08:c.dblclick(timeout=1500,force=True)
          else:c.click(timeout=1500,force=True)
        except Exception:pass
        clicks+=1
        pg.wait_for_timeout(random.choice([60,150,300,600,900]))
        r=random.random()
        if r<.02:ctx['where']+=' [reload]';pg.reload(wait_until='domcontentloaded');pg.wait_for_timeout(700)
        elif r<.04:
          ctx['where']+=' [switch]';ch=pg.query_selector('#kidChip')
          if ch and ch.is_visible():
            ch.click(timeout=2000,force=True);pg.wait_for_timeout(300)
            k=pg.query_selector('.kidb[data-id="b"]') or pg.query_selector('.kidb[data-id="t"]')
            if k:k.click(timeout=2000,force=True);pg.wait_for_timeout(300)
            k=pg.query_selector('#kidChip');k and k.click(timeout=2000,force=True);pg.wait_for_timeout(200);k=pg.query_selector('.kidb[data-id="t"]');k and k.click(timeout=2000,force=True);pg.wait_for_timeout(300)
          break
        elif r<.07:break
    except Exception as e:
      log.append(str(e)[:120])
  # état final
  out={'levels':LEVELS,'W':W,'rounds':rounds,'clicks':clicks,'screens':len(screens),'errs':errs[:40],'nerr':len(errs),'harness':log[:5]}
  st=json.loads(pg.evaluate("localStorage['bobo-english-v2']"))
  out['final']={k['name']:{'coins':k['coins'],'stars':k['stars'],'xp':k.get('xp'),'words':len(k.get('words',{}))} for k in st['kids']}
  print(json.dumps(out,ensure_ascii=False,indent=0))
  b.close()
