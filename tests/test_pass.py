import json,sys,re
from playwright.sync_api import sync_playwright
base=sys.argv[1] if len(sys.argv)>1 else __import__('pathlib').Path(__file__).resolve().parent.parent.joinpath('index.html').as_uri()
exec(open(__import__('os').path.join(__import__('os').path.dirname(__file__),'test_rewards.py')).read().split('R=[]')[0].split("base=sys.argv")[0])
exec("def _x():pass")
mk=lambda i,n,**o:{'id':i,'name':n,'age':6,'av':'🦄','stars':20,'stickers':[],'best':{},'words':{},'badges':[],'trophies':[],'chests':[],'cnt':{},'demo':{},'hist':[],'lvl':0,'coins':200,'streak':0,'days':1,'last':'','owned':[],'wear':{},'lv':1,'lvm':1,**o}
src=open(__import__('os').path.join(__import__('os').path.dirname(__file__),'test_rewards.py')).read();exec(src[src.index('def P('):src.index('R=[]')])
from datetime import date
ex=[{'wi':i,'st':'pass','score':90,'items':[]} for i in range(12)]
log={date.today().isoformat():{'s':600,'ok':7,'ko':1,'pr':1}}
with sync_playwright() as p:
  b,pg,errs=P(p,{'kids':[mk('a','Zoe',exams=ex,miss={'cat':2,'dog':0},log=log)],'cur':'a'})
  pg.click('.lvt[data-lv="2"]');pg.wait_for_timeout(500)
  print('Seuil 100 % → niveau 2 :',pg.evaluate("(document.querySelector('.toast b')||{}).innerText||'ouvert'"))
  gate(pg);pg.evaluate("document.querySelectorAll('details.pk2').forEach(d=>d.open=true)")
  rep=pg.evaluate("document.querySelector('.rtx').innerText");print('Bilan parents:\n'+rep)
  pg.click('[data-pass="90"]');pg.wait_for_timeout(400);print('S.pass =',json.loads(pg.evaluate("localStorage['bobo-english-v2']")).get('pass'))
  pg.click('#bk');pg.wait_for_timeout(600);pg.click('.lvt[data-lv="2"]');pg.wait_for_timeout(700)
  print('Seuil 90 % → niveau 2 :',pg.evaluate("(document.querySelector('.lvt.on,.lvt[aria-pressed=true]')||{}).innerText||''"),'| toast:',pg.evaluate("(document.querySelector('.toast b')||{}).innerText||'(aucun)'"),'| lv=',json.loads(pg.evaluate("localStorage['bobo-english-v2']"))['kids'][0]['lv'])
  # Course et Memory : bouton Réécouter
  for m in ['race','memory']:
    pg.goto(base,wait_until='domcontentloaded');pg.wait_for_timeout(700);pg.click('.lvt[data-lv="1"]');pg.wait_for_timeout(300)
    pg.click('.gcard[data-a="map"]');pg.wait_for_timeout(400);pg.query_selector_all('.lvl')[0].click();pg.wait_for_timeout(1300);pg.click(f'.gcard[data-m="{m}"]');pg.wait_for_timeout(1200)
    g=[x for x in pg.query_selector_all('.btn.green') if x.is_visible() and 'Got it' in x.inner_text()]
    g and g[0].click();pg.wait_for_timeout(1500)
    print(m,'Réécouter visible:',bool(pg.query_selector('#again')) and pg.is_visible('#again'))
  print('errs',errs);b.close()
