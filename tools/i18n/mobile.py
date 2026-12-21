#!/usr/bin/env python3
"""Validation mobile simulée (Chromium en mode téléphone : écran tactile, user agent mobile).
Usage : python3 mobile.py index.html <langue> <largeur> <dossier>
Partie A : écrans visités, débordements horizontaux, boutons trop petits ou hors écran, bouton retour de chaque écran.
Partie B : changement de joueur (2 profils) et progression conservée après rechargement.
Partie C : doubles clics / doubles tapes sur les réponses (Trouve-le, Écoute et répète, Memory, fin de partie, histoire)
           comparés à une partie identique en simple clic (hasard fixé) : récompenses identiques attendues."""
import json, re, sys, os
from playwright.sync_api import sync_playwright
F, L, W, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
H = {360: 780, 390: 844, 412: 915}.get(W, 844)
os.makedirs(OUT, exist_ok=True)
R = {'lang': L, 'w': W, 'A': [], 'B': [], 'C': [], 'errors': []}
SEED = """(()=>{let s=12345;Math.random=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648}})();"""
SPEAK = """window.__SP=[];speechSynthesis.speak=u=>{__SP.push([u.lang,u.text]);setTimeout(()=>{u.onstart&&u.onstart({});u.onend&&u.onend({})},15)};
window.SpeechRecognition=undefined;window.webkitSpeechRecognition=undefined;window.confirm=()=>true;"""
def kid(i, name, age, stars, coins):
    return {'id': i, 'name': name, 'age': age, 'av': '🦊', 'stars': stars, 'coins': coins, 'best': {}, 'words': {}, 'stickers': [], 'badges': [],
            'trophies': [], 'chests': [], 'cnt': {}, 'demo': {}, 'hist': [], 'lvl': 0, 'noMic': True}
BASE = {'lang': L, 'cur': None, 'kids': [kid('ka', 'Ana', 6, 10, 20), kid('kb', 'Ben', 8, 30, 50)]}
OVER = r"""()=>{const w=innerWidth,out=[],small=[];
 for(const e of document.querySelectorAll('button,.btn,a[href],input,select,.gcard,.tileb,.kidb,.ch,.mc,.opt')){
  if(!e.offsetParent)continue;const r=e.getBoundingClientRect();if(!(r.width>0&&r.height>0))continue;
  let p=e.parentElement,scr=false;while(p&&p!==document.body){const s=getComputedStyle(p);if(/(auto|scroll|hidden)/.test(s.overflowX)&&p.scrollWidth>p.clientWidth+1){scr=true;break}p=p.parentElement}
  const name=(e.id?'#'+e.id:e.className.toString().split(' ')[0])+':'+(e.innerText||e.getAttribute('aria-label')||'').trim().slice(0,18).replace(/\n/g,' ');
  if(!scr&&(r.right>w+1||r.left<-1))out.push(name);
  if(!e.closest('[hidden]')&&(r.height<30||r.width<30)&&!e.classList.contains('mini')&&e.tagName!=='A')small.push(name+' '+Math.round(r.width)+'×'+Math.round(r.height))}
 const doc=document.documentElement.scrollWidth>w+1?['PAGE '+document.documentElement.scrollWidth]:[];
 return {out:doc.concat(out),small}}"""

def mkpage(b, st, seed=False, once=True):
    c = b.new_context(viewport={'width': W, 'height': H}, is_mobile=True, has_touch=True, device_scale_factor=2)
    pg = c.new_page(); pg.on('pageerror', lambda e: R['errors'].append(str(e)[:200]))
    init = (SEED if seed else '') + SPEAK
    init += "window.__LS0=localStorage.getItem('bobo-english-v2');window.__FLAG=localStorage.getItem('x-test-init');"
    init += "if(!localStorage.getItem('x-test-init')){localStorage.setItem('x-test-init',1);localStorage.setItem('bobo-english-v2',%s)}" % json.dumps(json.dumps(st))
    pg.add_init_script(init); pg.goto(F if F.startswith('http') else 'file://' + F); pg.wait_for_timeout(1100)
    return c, pg
def vis(pg, sel):
    e = pg.query_selector(sel); return e if (e and e.is_visible()) else None
def tap(pg, sel, wait=700):
    e = vis(pg, sel)
    if not e: return False
    e.tap(); pg.wait_for_timeout(wait); return True
def jsclick(pg, sel, wait=700):
    ok = pg.evaluate("s=>{const e=document.querySelector(s);if(!e)return false;e.click();return true}", sel); pg.wait_for_timeout(wait); return ok
def gotit(pg):
    pg.evaluate("[...document.querySelectorAll('.btn.green')].filter(b=>/Got it/.test(b.innerText)&&b.offsetParent).forEach(b=>b.click())"); pg.wait_for_timeout(900)
def state(pg): return json.loads(pg.evaluate("localStorage.getItem('bobo-english-v2')"))
def gate(pg):
    m = re.search(r'(\d+)\s*×\s*(\d+)', pg.inner_text('#panel')); pg.fill('#ga', str(int(m.group(1)) * int(m.group(2)))); tap(pg, '#go', 1000)
def check(pg, name):
    o = pg.evaluate(OVER); pg.screenshot(path=f'{OUT}/{L}-{W}-{name}.png')
    R['A'].append({'screen': name, 'over': o['out'][:6], 'small': o['small'][:6]}); return o
def athome(pg): return bool(vis(pg, '#cont'))

PARTS=os.environ.get('PARTS','ABC')
with sync_playwright() as p:
    b = p.chromium.launch(args=['--disable-webgl'])
    def partA():
        # ---------- A : écrans, débordements, retours ----------
        c, pg = mkpage(b, BASE)
        check(pg, 'quijoue'); tap(pg, '.kidb[data-id="ka"]', 1300); check(pg, 'accueil')
        screens = [('songs', '.gcard[data-a="songs"]', '.tileb[data-i]'), ('stories', '.gcard[data-a="stories"]', '.tileb[data-i]'),
                   ('house', '.gcard[data-a="house"]', None), ('shop', '.gcard[data-a="shop"]', None), ('map', '.gcard[data-a="map"]', None),
                   ('exam', '.gcard[data-a="exam"]', None), ('album', '#albumBtn', None)]
        for name, sel, sub in screens:
            if not jsclick(pg, sel, 1300): R['A'].append({'screen': name, 'absent': True}); continue
            check(pg, name)
            if sub and vis(pg, sub):
                pg.query_selector(sub).tap(); pg.wait_for_timeout(1600); check(pg, name + '-ouvert')
                back = vis(pg, '#bk'); lab = back.inner_text().replace('\n', ' / ') if back else '(pas de retour)'
                if back: back.tap(); pg.wait_for_timeout(1000)
                R['A'].append({'screen': name + '-ouvert', 'retour': lab, 'revenu_liste': bool(vis(pg, sub))})
            back = vis(pg, '#bk'); lab = back.inner_text().replace('\n', ' / ') if back else '#homeBtn'
            (back.tap() if back else jsclick(pg, '#homeBtn', 0)); pg.wait_for_timeout(1100)
            if not athome(pg): jsclick(pg, '#homeBtn', 1000)
            R['A'].append({'screen': name, 'retour': lab, 'revenu_accueil': athome(pg)})
        # jeu + liste des jeux + retour
        tap(pg, '#cont', 1800); gotit(pg); check(pg, 'jeu')
        lab = vis(pg, '#bk').inner_text().replace('\n', ' / '); tap(pg, '#bk', 1200); check(pg, 'jeux')
        lab2 = vis(pg, '#bk').inner_text().replace('\n', ' / ') if vis(pg, '#bk') else '?'; tap(pg, '#bk', 1200)
        R['A'].append({'screen': 'jeu→jeux→', 'retour': lab + ' puis ' + lab2, 'revenu_accueil': athome(pg) or bool(vis(pg, '.wmap,.map'))})
        if not athome(pg): jsclick(pg, '#homeBtn', 1000)
        jsclick(pg, '#parentBtn', 600); gate(pg); pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); pg.wait_for_timeout(300); check(pg, 'parents')
        lab = vis(pg, '#bk').inner_text().replace('\n', ' / ') if vis(pg, '#bk') else '?'; tap(pg, '#bk', 1000)
        R['A'].append({'screen': 'parents', 'retour': lab, 'revenu': bool(vis(pg, '#cont') or vis(pg, '.kidb'))})
        c.close()

    def partB():
        # ---------- B : changement de joueur + rechargement ----------
        c, pg = mkpage(b, BASE)
        tap(pg, '.kidb[data-id="ka"]', 1300)
        hdr1 = pg.inner_text('#kidChip') if vis(pg, '#kidChip') else ''
        tap(pg, '#cont', 1800); gotit(pg)
        for i in range(40):
            if vis(pg, '#e_re'): break
            if not tap(pg, '#mic', 1000): pg.wait_for_timeout(600)
        finished = bool(vis(pg, '#e_re'))
        s1 = state(pg); a1 = next(k for k in s1['kids'] if k['id'] == 'ka'); b1 = next(k for k in s1['kids'] if k['id'] == 'kb')
        jsclick(pg, '#homeBtn', 900)
        tap(pg, '#kidChip', 1000); okq = bool(vis(pg, '.kidb[data-id="kb"]'))
        tap(pg, '.kidb[data-id="kb"]', 1300); hdr2 = pg.inner_text('#kidChip') if vis(pg, '#kidChip') else ''
        s2 = state(pg)
        print('AVANT RECHARGEMENT : cur',state(pg).get('cur'),'Ana',next(k for k in state(pg)['kids'] if k['id']=='ka').get('stars'));pg.wait_for_timeout(int(os.environ.get('RW','0'))); pg.reload(); pg.wait_for_timeout(1500)
        pg.screenshot(path=f'{OUT}/{L}-{W}-apres-rechargement.png')
        pre=json.loads(pg.evaluate('window.__LS0')) if pg.evaluate('window.__LS0') else None
        print('AU CHARGEMENT : flag',pg.evaluate('window.__FLAG'),'cur',pre and pre.get('cur'),'Ana étoiles',pre and pre['kids'][0].get('stars'))
        s3 = state(pg); R['Bdbg']={'s2cur':s2.get('cur'),'s3cur':s3.get('cur'),'a1':{k:a1.get(k) for k in ('stars','coins','xp')},'a3':{k:None for k in ()}}
        a3 = next(k for k in s3['kids'] if k['id'] == 'ka'); b3 = next(k for k in s3['kids'] if k['id'] == 'kb')
        hdr3 = pg.inner_text('#kidChip') if vis(pg, '#kidChip') else '(Qui joue ?)'
        keys = ['stars', 'coins', 'xp', 'best', 'words']
        R['Bdbg']['a3']={k:a3.get(k) for k in ('stars','coins','xp')};R['Bdbg']['diff']={k:(a1.get(k),a3.get(k)) for k in keys if a1.get(k)!=a3.get(k)};print('DBG',R['Bdbg'])
        R['B'] = [
            {'test': 'Partie d’Ana terminée', 'ok': finished, 'info': f"étoiles 10→{a1.get('stars')} pièces 20→{a1.get('coins')}"},
            {'test': 'Ben non touché par la partie d’Ana', 'ok': b1.get('stars') == 30 and b1.get('coins') == 50 and not b1.get('best'), 'info': f"Ben étoiles {b1.get('stars')} pièces {b1.get('coins')}"},
            {'test': 'Changer de joueur (puce en haut → Qui joue → Ben)', 'ok': okq and s2.get('cur') == 'kb' and 'Ben' in hdr2, 'info': f'{hdr1!r} → {hdr2!r}'},
            {'test': 'Après rechargement : progression d’Ana identique', 'ok': all(a1.get(k) == a3.get(k) for k in keys), 'info': {k: (a1.get(k) if k in ('stars', 'coins', 'xp') else len(a1.get(k) or {})) for k in keys}},
            {'test': 'Après rechargement : Ben toujours le joueur actif et intact', 'ok': s3.get('cur') == 'kb' and b3.get('stars') == 30 and b3.get('coins') == 50, 'info': hdr3},
        ]
        c.close()

    def partC():
        # ---------- C : doubles clics ----------
        def run(mode):
            st = json.loads(json.dumps(BASE)); st['cur'] = 'ka'
            c, pg = mkpage(b, st, seed=True)
            if vis(pg, '.kidb[data-id="ka"]'): tap(pg, '.kidb[data-id="ka"]', 1300)
            def hit(sel_el):
                try:
                    if mode == 'simple': sel_el.click(force=True, timeout=3000); return
                    if mode == 'dbl': sel_el.dblclick(force=True, timeout=3000); return
                    if mode == 'triple': sel_el.click(click_count=3, delay=0, force=True, timeout=3000); return
                except Exception as ex: log.append(('clic raté', str(ex)[:60])); return
                if True: sel_el.evaluate("e=>{e.click();e.click();e.click()}")   # tape répétée très rapide
            log = []
            # Écoute et répète (✋ I said it!)
            tap(pg, '#cont', 1800); gotit(pg)
            for i in range(40):
                if vis(pg, '#e_re'): break
                e = vis(pg, '#mic')
                if e: hit(e); pg.wait_for_timeout(1100)
                else: pg.wait_for_timeout(600)
            log.append(('répète', bool(vis(pg, '#e_re'))))
            # bouton de fin : Autres jeux
            e = vis(pg, '#e_om')
            if e: hit(e); pg.wait_for_timeout(1300)
            # Trouve-le : cliquer les images dans l'ordre (même ordre grâce au hasard fixé)
            jsclick(pg, '.gcard[data-m="find"]', 1800); gotit(pg)
            for i in range(60):
                if vis(pg, '#e_re'): break
                chs = [x for x in pg.query_selector_all('.ch') if x.is_visible() and not x.is_disabled() and 'bad' not in (x.get_attribute('class') or '')]
                if chs: hit(chs[0]); pg.wait_for_timeout(1000)
                else: pg.wait_for_timeout(500)
            log.append(('trouve', bool(vis(pg, '#e_re'))))
            e = vis(pg, '#e_om')
            if e: hit(e); pg.wait_for_timeout(1300)
            # Memory : retourner les cartes deux par deux dans l'ordre
            jsclick(pg, '.gcard[data-m="memory"]', 1800); gotit(pg)
            n = len(pg.query_selector_all('.mc'))
            for rnd in range(30):
                if vis(pg, '#e_re'): break
                pairs = pg.evaluate("""(()=>{const g={};[...document.querySelectorAll('.mc')].forEach((c,i)=>{if(/(^| )done( |$)/.test(c.className))return;const p=c.querySelector('.pic,.wbg');const k=p?p.innerHTML:c.innerText;(g[k]=g[k]||[]).push(i)});return Object.values(g).filter(v=>v.length>=2)})()""")
                if not pairs: pg.wait_for_timeout(600); continue
                i0, i1 = pairs[0][:2]
                hit(pg.query_selector(f'.mc[data-i="{i0}"]')); pg.wait_for_timeout(300); hit(pg.query_selector(f'.mc[data-i="{i1}"]')); pg.wait_for_timeout(1300)
            log.append(('memory', bool(vis(pg, '#e_re'))))
            e = vis(pg, '#e_nx') or vis(pg, '#e_om')
            if e: hit(e); pg.wait_for_timeout(1500)
            pg.wait_for_timeout(1200)
            k = next(x for x in state(pg)['kids'] if x['id'] == 'ka')
            summ = {'stars': k.get('stars'), 'coins': k.get('coins'), 'xp': k.get('xp'), 'best': k.get('best'), 'cnt': k.get('cnt'),
                    'chests': len(k.get('chests') or []), 'stickers': len(k.get('stickers') or []), 'badges': len(k.get('badges') or []), 'words': len(k.get('words') or {}), 'maxw': max((k.get('words') or {'-': 0}).values())}
            pg.screenshot(path=f'{OUT}/{L}-{W}-double-{mode}.png'); c.close()
            return log, summ
        base_log, base = run('simple')
        for mode in ('dbl', 'triple'):
            lg, sm = run(mode)
            diff = {k: (base[k], sm[k]) for k in base if base[k] != sm[k]}
            crit = {k: diff[k] for k in ('stars', 'coins', 'chests', 'stickers') if k in diff}
            R['C'].append({'mode': mode, 'parcours': lg, 'ref': base_log, 'ok': not crit and lg == base_log and sm['maxw'] <= 3, 'maxw': sm['maxw'], 'diff': diff, 'ref_valeurs': {k: base[k] for k in ('stars', 'coins', 'xp')}})
    if 'A' in PARTS: partA()
    if 'B' in PARTS: partB()
    if 'C' in PARTS: partC()
    b.close()
json.dump(R, open(f'{OUT}/mobile-{L}-{W}.json', 'w'), ensure_ascii=False, indent=1)
bad = [a for a in R['A'] if a.get('over') or a.get('absent') or a.get('revenu_accueil') is False or a.get('revenu') is False or a.get('revenu_liste') is False]
print(f"{L} {W}px | A écrans {len([a for a in R['A'] if 'over' in a])}, problèmes {len(bad)} | B {sum(x['ok'] for x in R['B'])}/{len(R['B'])} | C {sum(x['ok'] for x in R['C'])}/{len(R['C'])} | erreurs JS {len(R['errors'])}")
for a in bad: print('   A', a)
for x in R['B']:
    if not x['ok']: print('   B ✘', x)
for x in R['C']:
    if not x['ok']: print('   C ✘', x)
for e in R['errors'][:3]: print('   JS', e)
