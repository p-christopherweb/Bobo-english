import json,random,sys
from playwright.sync_api import sync_playwright
base=sys.argv[1] if len(sys.argv)>1 else __import__('pathlib').Path(__file__).resolve().parent.parent.joinpath('index.html').as_uri()
MODES=['learn','find','yesno','bubbles','memory','race','spell','phrases','build']
TH=['animals','actions','colors','numbers','family','food','body','clothes','house','weather','school','feelings']
random.seed(5)
mk=lambda i,**o:{'id':i,'name':'K'+i,'age':o.pop('age',6),'av':'🦄','stars':o.pop('stars',5),'stickers':[],'words':{},'badges':[],'trophies':[],'chests':[],'cnt':{},'demo':{},'hist':[],'lvl':0,'coins':30,'streak':0,'days':1,'last':'','owned':[],'wear':{},'lvm':1,**o}
cases=[]
for n in range(40):
  best={}
  for t in random.sample(TH,random.randint(0,6)):
    for m in random.sample(MODES,random.randint(1,9)):best[t+'.'+m]=random.randint(1,3)
  miss={w:random.randint(0,3) for w in random.sample(['cat','dog','red','one','mom','apple','zzz','I am fine'],random.randint(0,4))}
  ex=[{'wi':i,'st':random.choice(['pass','fail','pending']),'score':random.choice([60,80,90,100]),'items':[]} for i in range(random.randint(0,12))]
  cases.append(mk(str(n),age=random.choice([4,5,6,7,8]),stars=random.choice([0,5,50,300,999]),best=best,miss=miss,exams=ex,lv=random.choice([1,1,2,3,5,6]),noMic=random.choice([0,1]),nr=random.choice([0,1]),test=1 if n%13==0 else 0))
for full in [6,8,9]:
  cases.append(mk('full%d'%full,best={'animals.'+m:3 for m in MODES[:full]},lv=1,age=7))
cases.append(mk('full_all',best={t+'.'+m:3 for t in TH for m in MODES},lv=1,age=8,stars=999))
bad=0
with sync_playwright() as p:
  b=p.chromium.launch(args=['--disable-webgl']);pg=b.new_page(viewport={'width':390,'height':844});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:160]))
  pg.route('**/fonts.*/**',lambda r:r.abort())
  pg.goto(base,wait_until='domcontentloaded')
  for k in cases:
    errs.clear();pg.evaluate("s=>{localStorage.clear();localStorage.setItem('bobo-english-v2',s)}",json.dumps({'kids':[k],'cur':k['id'],'pass':random.choice([None,80,90,100])}))
    pg.goto(base,wait_until='domcontentloaded');pg.wait_for_timeout(500)
    cards=pg.evaluate("document.querySelectorAll('.gcard').length");cont=pg.evaluate("(document.getElementById('cont')||{}).innerText||''").split('\n')[-1]
    ok=cards>0 and cont and not errs
    if ok:
      pg.click('#cont');pg.wait_for_timeout(1200)
      if errs:ok=False
    if not ok:bad+=1;print('ÉCHEC cas',k['id'],'cartes',cards,'continuer',cont,errs[:2])
  print(f'{len(cases)} profils variés testés, {len(cases)-bad} OK (accueil affiché + Continuer ouvert sans erreur)')
  b.close()
