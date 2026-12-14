import json,sys,random,re
from playwright.sync_api import sync_playwright
FILE=sys.argv[1]; LANG=sys.argv[2]; STEPS=int(sys.argv[3]) if len(sys.argv)>3 else 250; OUT=sys.argv[4] if len(sys.argv)>4 else '/tmp/i18n/crawl/seen.json'
base='file://'+FILE
mk=lambda i,n,**o:{'id':i,'name':n,'age':6,'av':'🦄','stars':5,'stickers':[],'best':{},'words':{},'badges':[],'trophies':[],'chests':[],'cnt':{},'demo':{},'hist':[],'lvl':0,'coins':300,'streak':0,'days':1,'last':'','owned':[],'wear':{},'lv':1,'lvm':1,'chest':'2099-01-01',**o}
COLLECT=r"""()=>{const out=[];const w=document.createTreeWalker(document.body,4);let n;while(n=w.nextNode()){const p=n.parentElement;if(!p||p.closest('script,style,[data-noi18n]'))continue;const t=n.data.trim();if(!t)continue;const r=p.getBoundingClientRect();if(!(r.width||r.height))continue;const cs=getComputedStyle(p);if(cs.visibility==='hidden'||cs.display==='none')continue;out.push(t)}
 document.querySelectorAll('[placeholder],[title],[aria-label]').forEach(e=>['placeholder','title','aria-label'].forEach(a=>{const v=e.getAttribute(a);if(v)out.push(v)}));return out}"""
seen={};spoken={}
profiles=[{'kids':[mk('a','Zoé')],'cur':'a'},{'kids':[mk('a','Zoé',lv=2,stars=200,vil=1,lvu={'2':1})],'cur':'a'},
  {'kids':[mk('a','Zoé',lv=3,stars=400,lvu={'2':1,'3':1}),mk('b','Léo',av='🐼',age=8)],'cur':'a','unlockAll':True},
  {'kids':[mk('a','Zoé',lv=5,stars=900,lvu={'2':1,'3':1,'4':1,'5':1,'6':1}),mk('b','Léo',av='🐼',age=5)],'cur':'a','unlockAll':True,'view3d':False}]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--disable-webgl'])
  for pi,st in enumerate(profiles):
   for seed in range(2):
    st=dict(st);st['lang']=LANG
    c=b.new_context(viewport={'width':412,'height':900});pg=c.new_page();errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
    pg.add_init_script("""window.__SP=[];const _s=speechSynthesis.speak.bind(speechSynthesis);speechSynthesis.speak=u=>{__SP.push([u.lang,u.text]);setTimeout(()=>{u.onstart&&u.onstart({});u.onend&&u.onend({})},20)};window.alert=()=>{};window.confirm=()=>false;window.prompt=()=>null;""")
    pg.goto(base);pg.evaluate("s=>{localStorage.clear();localStorage.setItem('bobo-english-v2',s)}",json.dumps(st));pg.goto(base);pg.wait_for_timeout(1200)
    rnd=random.Random(pi*10+seed)
    for step in range(STEPS):
      try:
        for t in pg.evaluate(COLLECT): seen[t]=seen.get(t,0)+1
        for l,t in pg.evaluate("__SP.splice(0)"): spoken[l+'|'+t]=1
        # parent gate
        if pg.query_selector('#ga') and pg.is_visible('#ga'):
          m=re.search(r'(\d+) × (\d+)',pg.inner_text('#panel'));
          if m: pg.fill('#ga',str(int(m.group(1))*int(m.group(2))));pg.click('#go');pg.wait_for_timeout(500);continue
        cands=pg.evaluate("""()=>[...document.querySelectorAll('button,.gcard,a[href],summary,select,.tileb,[data-a],[data-id]')].filter(e=>{const r=e.getBoundingClientRect();return r.width>4&&r.height>4&&r.top<innerHeight&&r.bottom>0&&!e.disabled&&!/Supprimer|Effacer|Réinitialiser|Delete|Déconnecter|Exporter|Importer|reset/i.test(e.innerText||'')&&!(e.matches('a[href]')&&!/^#/.test(e.getAttribute('href')))&&e.id!=='lgsel'&&e.id!=='lgsel2'}).map((e,i)=>{e.dataset.ci=i;return i})""")
        if not cands: pg.evaluate("document.querySelector('#homeBtn')&&document.querySelector('#homeBtn').click()");continue
        if rnd.random()<0.06: pg.evaluate("document.querySelector('#homeBtn')&&document.querySelector('#homeBtn').click()")
        elif rnd.random()<0.05: pg.evaluate("document.querySelector('#parentBtn')&&document.querySelector('#parentBtn').click()")
        else:
          i=rnd.choice(cands);pg.evaluate(f"(()=>{{const e=document.querySelector('[data-ci=\"{i}\"]');if(!e)return;if(e.tagName==='SELECT'){{if(e.options.length>1){{e.selectedIndex=(e.selectedIndex+1)%e.options.length;e.dispatchEvent(new Event('change',{{bubbles:true}}))}}}}else e.click()}})()")
        pg.wait_for_timeout(rnd.choice([150,350,700]))
      except Exception as e:
        try: pg.goto(base);pg.wait_for_timeout(800)
        except: pass
    print('profil',pi,'seed',seed,'textes',len(seen),'paroles',len(spoken),'erreurs',errs[:3],flush=True)
    c.close()
  b.close()
json.dump({'seen':seen,'spoken':list(spoken)},open(OUT,'w'),ensure_ascii=False)
