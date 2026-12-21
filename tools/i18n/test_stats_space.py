"""Espace : planète (choix), lune des verbes irréguliers, comète qui parle → 1 partie chacune, bonnes réponses et répétitions comptées une fois ; quiz 3D : bonne réponse comptée."""
import json,sys,re
from playwright.sync_api import sync_playwright
U=sys.argv[1]
SP="window.__SP=[];speechSynthesis.speak=u=>{__SP.push(u.text);setTimeout(()=>{u.onend&&u.onend({})},15)};"
k={'id':'ka','name':'Ana','age':7,'av':'🦊','stars':10,'coins':20,'best':{},'words':{},'lv':5,'lvl2':1,'irr':3,'hist':[],'log':{},'stickers':[],'badges':[],'trophies':[],'chests':[],'cnt':{},'demo':{},'lvl':0}
ok=True
with sync_playwright() as p:
  b=p.chromium.launch();pg=b.new_page(viewport={'width':390,'height':844});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:150]))
  pg.add_init_script(SP+"if(!localStorage.getItem('x')){localStorage.setItem('x',1);localStorage.setItem('bobo-english-v2',%s)}"%json.dumps(json.dumps({'lang':'fr','cur':'ka','kids':[k]})))
  pg.goto(U);pg.wait_for_timeout(1200)
  def st():
    s=json.loads(pg.evaluate("localStorage.getItem('bobo-english-v2')"))['kids'][0];lg=list((s.get('log') or {}).values())
    return len(s.get('hist',[])),sum(x.get('ok',0) for x in lg),sum(x.get('ko',0) for x in lg),sum(x.get('pr',0) for x in lg)
  def play(launch,name):
    global ok
    h0,o0,k0,p0=st();pg.evaluate(launch);pg.wait_for_timeout(1800)
    pg.evaluate("[...document.querySelectorAll('.btn.green')].filter(b=>/Got it/.test(b.innerText)).forEach(b=>b.click())");pg.wait_for_timeout(800)
    right=0;wrong=0;said=0
    for i in range(80):
      if pg.query_selector('#e_re'):break
      m=pg.query_selector('#mic')
      if m and m.is_visible():
        _,_,_,pa=st();m.click(force=True);pg.wait_for_timeout(1200);said+=1 if st()[3]-pa==1 else 999;continue
      nx=[x for x in pg.query_selector_all('#panel .btn') if x.is_visible() and re.search(r'Next|Start|Go!|Quiz',x.inner_text())]
      if nx and not pg.query_selector('#panel .ch'):nx[0].click(force=True);pg.wait_for_timeout(900);continue
      chs=[x for x in pg.query_selector_all('#panel .ch') if x.is_visible() and not x.is_disabled() and 'ok' not in (x.get_attribute('class') or '')]
      if chs:
        _,oa,ka,pa=st();chs[0].click(force=True);pg.wait_for_timeout(1600);_,ob,kb,pb=st()
        if (ob-oa)+(kb-ka)==1: right+=ob-oa; wrong+=kb-ka
        else: print('   clic compté', (ob-oa),(kb-ka)); wrong+=999
        continue
      pg.wait_for_timeout(500)
    pg.wait_for_timeout(800)
    h1,o1,k1,p1=st()
    good=pg.query_selector('#e_re') and h1-h0==1 and o1-o0==right and p1-p0==said and k1-k0==wrong
    ok&=bool(good)
    print(('OK   ' if good else 'ÉCHEC'),name,f'| partie +{h1-h0} · bonnes +{o1-o0} (touchées {right}) · erreurs +{k1-k0} (faites {wrong}) · répétitions +{p1-p0} (« I said it! » {said})')
  play("__spacePlay('verb')","Planète des verbes")
  play("__irrPlay()","Lune des verbes irréguliers")
  play("__sayPlay()","Comète qui parle")
  # quiz 3D
  h0,o0,_,_=st()
  pg.evaluate("""async()=>{const w=document.createElement('div');w.id='w3wrap';document.body.appendChild(w);__setW3({k:__kid(),keys:{},quiz:false});__w3ask(0,{who:'🐵',onRight:()=>{},onWrong:()=>{}})}""");pg.wait_for_timeout(400)
  n=pg.evaluate("document.querySelectorAll('#w3quiz .ch').length")
  for i in range(n):
    pg.query_selector(f'#w3quiz .ch[data-i="{i}"]').dblclick(force=True);pg.wait_for_timeout(250)
    if pg.query_selector('#w3quiz .ch.ok'):break
  pg.wait_for_timeout(1500);h1,o1,_,_=st();g=(o1-o0==1 and h1==h0);ok&=g
  print(('OK   ' if g else 'ÉCHEC'),f'Quiz du monde 3D (double tape sur la bonne) | bonnes +{o1-o0} (attendu +1), parties +{h1-h0} (attendu 0)')
  print('erreurs JS',errs[:2]);b.close()
print('RÉSULTAT :','tout passe' if ok else 'échec')
