"""Zone parents → difficulté : la phrase et son suffixe entre parenthèses dans les 6 langues, pour les états
Selon l'âge, Plus facile, Plus difficile (boutons ➖ / ➕ cliqués comme un parent), âges 3 à 12. Profils temporaires (fichier local)."""
import sys,json,re
from playwright.sync_api import sync_playwright
F=sys.argv[1];bad=0
FR=re.compile(r"selon|âge|montée|examens|plus facile|par toi|comme un enfant|Difficulté")
with sync_playwright() as p:
  b=p.chromium.launch()
  for L in ['es','pt','ar','zh','th','fr']:
    st={'lang':L,'cur':None,'kids':[{'id':'k%d'%a,'name':'Kid%d'%a,'age':a,'av':'🦊','stars':0,'best':{},'words':{},'stickers':[],'badges':[],'trophies':[],'chests':[],'cnt':{},'demo':{},'hist':[],'lvl':0,'coins':0} for a in (3,6,8,12)]}
    pg=b.new_page(viewport={'width':390,'height':844});pg.on('pageerror',lambda e:print('  ERREUR JS',e))
    pg.add_init_script("if(!sessionStorage.getItem('x')){sessionStorage.setItem('x',1);localStorage.setItem('bobo-english-v2',%s)}"%json.dumps(json.dumps(st)))
    pg.goto('file://'+F);pg.wait_for_timeout(1000)
    pg.click('#parentBtn');pg.wait_for_timeout(500)
    m=re.search(r'(\d+)\s*×\s*(\d+)',pg.inner_text('#panel'));pg.fill('#ga',str(int(m.group(1))*int(m.group(2))));pg.click('#go');pg.wait_for_timeout(900)
    def labs():
      pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)");pg.wait_for_timeout(250)
      return pg.evaluate("[...document.querySelectorAll('[data-lv=\\'0\\']')].map(b=>{let e=b.closest('.opts').previousElementSibling;while(e&&!e.classList.contains('lab'))e=e.previousElementSibling;return b.dataset.k+': '+(e?e.innerText:'?')})")
    out=[('âge',labs())]
    pg.evaluate("document.querySelector('[data-lv=\"-\"][data-k=\"k6\"]').click()");pg.wait_for_timeout(600);out.append(('➖',[x for x in labs() if x.startswith('k6')]))
    pg.evaluate("document.querySelector('[data-lv=\"0\"][data-k=\"k6\"]').click()");pg.wait_for_timeout(400)
    pg.evaluate("document.querySelector('[data-lv=\"+\"][data-k=\"k6\"]').click()");pg.wait_for_timeout(600);out.append(('➕',[x for x in labs() if x.startswith('k6')]))
    lv=json.loads(pg.evaluate("localStorage.getItem('bobo-english-v2')"))['kids'][1]['lvl']
    print(f'== {L} (Kid6 lvl final={lv})')
    for n,ls in out:
      for t in ls:
        e=(L!='fr' and FR.search(t)) or (L=='fr' and not re.search(r'\((selon son âge|plus facile|montée grâce aux examens ou par toi)\)$',t) and 'Difficulté' in t)
        if L=='ar' and n=='âge' and t.startswith('k6') and t[4:]!='الصعوبة: مناسبة لطفل عمره 6 سنوات (حسب عمره)':e=True
        bad+=bool(e);print('  ','ÉCHEC' if e else 'OK   ',n,'|',t)
    pg.screenshot(path=f'/tmp/i18n/val/difficulte-{L}.png');pg.close()
  b.close()
print('RÉSULTAT :','tout passe' if not bad else f'{bad} échec(s)');sys.exit(1 if bad else 0)
