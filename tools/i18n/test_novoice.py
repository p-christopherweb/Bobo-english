"""Voix absente : on reproduit la liste réelle des voix du PC de Chris (Windows : en-CA ×2, fr-FR, fr-CA ×3 ; aucune voix es/pt/ar/zh/th).
Vérifie : le bouton ▶ Tester de la langue de départ demande bien cette langue, l'explication s'affiche, l'anglais garde sa voix anglaise, les jeux restent utilisables."""
import sys,json,re
from playwright.sync_api import sync_playwright
F=sys.argv[1]
MOCK="""(()=>{const V=[['en-CA','Microsoft Richard - English (Canada)'],['en-CA','Microsoft Linda - English (Canada)'],['fr-FR','Microsoft Hortense - French (France)'],['fr-CA','Microsoft Caroline - French (Canada)'],['fr-CA','Microsoft Claude - French (Canada)'],['fr-CA','Microsoft Nathalie - French (Canada)']].map(([lang,name])=>({lang,name,localService:true,voiceURI:name,default:false}));
 speechSynthesis.getVoices=()=>V;Object.defineProperty(SpeechSynthesisUtterance.prototype,'voice',{set(v){this._v=v},get(){return this._v||null},configurable:true});window.__SP=[];speechSynthesis.speak=u=>{__SP.push([u.lang,u.voice?u.voice.name:'(aucune)',u.text]);setTimeout(()=>{u.onstart&&u.onstart({});u.onend&&u.onend({})},20)};
 window.SpeechRecognition=undefined;window.webkitSpeechRecognition=undefined})()"""
ok=True
with sync_playwright() as p:
  b=p.chromium.launch()
  for L in sys.argv[2].split(',') if len(sys.argv)>2 else ['es','pt','ar','zh','th','fr']:
    st={'lang':L,'cur':'k1','kids':[{'id':'k1','name':'Zoé','age':6,'av':'🦊','stars':0,'best':{},'words':{},'noMic':True,'stickers':[],'badges':[],'trophies':[],'chests':[],'cnt':{},'demo':{},'hist':[],'lvl':0,'coins':0}]}
    pg=b.new_page(viewport={'width':390,'height':844})
    pg.add_init_script("if(!sessionStorage.getItem('x')){sessionStorage.setItem('x',1);localStorage.setItem('bobo-english-v2',%s)};"%json.dumps(json.dumps(st))+MOCK)
    pg.goto('file://'+F);pg.wait_for_timeout(1200)
    if pg.query_selector('.kidb[data-id="k1"]'):pg.click('.kidb[data-id="k1"]');pg.wait_for_timeout(900)
    pg.click('#parentBtn');pg.wait_for_timeout(500)
    m=re.search(r'(\d+)\s*×\s*(\d+)',pg.inner_text('#panel'));pg.fill('#ga',str(int(m.group(1))*int(m.group(2))));pg.click('#go');pg.wait_for_timeout(900)
    pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)");pg.evaluate("__SP.length=0")
    pg.evaluate("document.querySelector('#tf').click()");pg.wait_for_timeout(1500)
    sp_tf=pg.evaluate("__SP.splice(0)")
    toast=pg.evaluate("(document.body.innerText.match(/🔇[\\s\\S]{0,140}/)||[''])[0].replace(/\\n/g,' ')")
    pg.evaluate("document.querySelector('#te').click()");pg.wait_for_timeout(1500)
    sp_te=pg.evaluate("__SP.splice(0)")
    pg.screenshot(path=f'/tmp/i18n/val/novoice-{L}.png')
    # jeu utilisable sans voix : écoute et répète jusqu'au bout
    pg.evaluate("document.querySelector('#bk').click()");pg.wait_for_timeout(1000)
    pg.click('#cont');pg.wait_for_timeout(1800)
    pg.evaluate("[...document.querySelectorAll('.btn.green')].filter(b=>/Got it/.test(b.innerText)).forEach(b=>b.click())");pg.wait_for_timeout(900)
    done=False
    for i in range(90):
      if pg.query_selector('#e_re'):done=True;break
      if i==89:pg.screenshot(path=f'/tmp/i18n/val/novoice-jeu-{L}.png')
      e=pg.query_selector('#mic')
      if e and e.is_visible():e.click()
      pg.wait_for_timeout(900)
    good = (L=='fr' and sp_tf and sp_tf[0][0].startswith('fr') and sp_tf[0][1]!='(aucune)' and not toast) or (L!='fr' and not sp_tf and 'No hay voz' in toast if L=='es' else L!='fr' and not sp_tf and toast!='')
    good = good and sp_te and sp_te[0][0].startswith('en') and 'English' in sp_te[0][1] and done
    ok&=bool(good)
    print(('OK   ' if good else 'ÉCHEC'),L,'| ▶ Tester langue :',sp_tf[:1] or 'rien dit','| message :',toast[:110] or '(aucun)','| ▶ Tester anglais :',sp_te[:1],'| jeu terminé :',done)
    pg.close()
sys.exit(0 if ok else 1)
