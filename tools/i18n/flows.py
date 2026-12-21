#!/usr/bin/env python3
"""Parcours de validation d'une langue (profil temporaire de 6 ans), pilotés comme un enfant puis un parent.
Usage : python3 flows.py <index.html absolu> <langue> <largeur> <dossier sortie>
Résultat : <sortie>/<langue>-<largeur>.json (étapes, textes vus, ratés du dictionnaire, paroles, erreurs) + captures."""
import json, sys, re, os, time
from playwright.sync_api import sync_playwright
FILE, LANG, W, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
os.makedirs(OUT, exist_ok=True)
base = 'file://' + FILE
H = 844 if W < 600 else 900
R = {'lang': LANG, 'w': W, 'steps': [], 'errors': [], 'spoken': [], 'miss': [], 'seen': [], 'overflow': []}
def step(name, ok, info=''):
    R['steps'].append({'step': name, 'ok': bool(ok), 'info': str(info)[:300]}); print(('✔' if ok else '✘'), name, str(info)[:160], flush=True)
COLLECT = r"""()=>{const out=[];const w=document.createTreeWalker(document.body,4);let n;while(n=w.nextNode()){const p=n.parentElement;if(!p||p.closest('script,style'))continue;const t=n.data.trim();if(!t)continue;const r=p.getBoundingClientRect();if(!(r.width||r.height))continue;out.push(t)}
 document.querySelectorAll('[placeholder],[title],[aria-label],img[alt]').forEach(e=>['placeholder','title','aria-label','alt'].forEach(a=>{const v=e.getAttribute(a);if(v)out.push('@'+v)}));return out}"""
OVER = r"""()=>{const w=innerWidth;return [...document.querySelectorAll('button,.btn,a,input,select')].filter(e=>{if(!e.offsetParent)return false;const r=e.getBoundingClientRect();if(!(r.width>0))return false;let p=e.parentElement;while(p&&p!==document.body){const s=getComputedStyle(p);if(/(auto|scroll|hidden)/.test(s.overflowX))return false;p=p.parentElement}return r.right>w+1||r.left<-1}).map(e=>(e.id||e.className||e.tagName)+':'+(e.innerText||'').slice(0,20).replace(/\n/g,' '))}"""
with sync_playwright() as p:
    b = p.chromium.launch(args=['--disable-webgl'])
    c = b.new_context(viewport={'width': W, 'height': H}, has_touch=W < 600, accept_downloads=True)
    pg = c.new_page()
    pg.on('pageerror', lambda e: R['errors'].append(str(e)[:300]))
    pg.add_init_script("""window.BT_MISS=new Set();window.__SP=[];
      speechSynthesis.speak=u=>{__SP.push([u.lang,u.text]);setTimeout(()=>{u.onstart&&u.onstart({});u.onend&&u.onend({})},15)};
      window.__MIC=[];if(navigator.mediaDevices){const g=navigator.mediaDevices.getUserMedia;navigator.mediaDevices.getUserMedia=(...a)=>{__MIC.push('gUM');return g&&g.apply(navigator.mediaDevices,a)}};window.SpeechRecognition=function(){__MIC.push('SR');throw new Error('x')};window.webkitSpeechRecognition=window.SpeechRecognition;window.confirm=()=>true;""")
    # profil existant d'une famille (doit rester intact) + langue choisie
    fam = {'id': 'fam1', 'name': 'Famille', 'age': 8, 'av': '🦊', 'stars': 12, 'stickers': [], 'best': {}, 'words': {}, 'badges': [], 'trophies': [], 'chests': [], 'cnt': {}, 'demo': {}, 'hist': [], 'lvl': 0, 'coins': 7}
    pg.goto(base); pg.evaluate("s=>{localStorage.clear();localStorage.setItem('bobo-english-v2',s)}", json.dumps({'lang': LANG, 'kids': [fam], 'cur': None}))
    pg.goto(base); pg.wait_for_timeout(1200)
    def seen():
        try:
            for t in pg.evaluate(COLLECT): R['seen'].append(t)
            for l, t in pg.evaluate("__SP.splice(0)"): R['spoken'].append(l + '|' + t)
            o = pg.evaluate(OVER)
            if o: R['overflow'].append({'view': pg.evaluate("location.hash")+str(len(R['steps'])), 'items': o[:6]})
        except Exception as e: pass
    def shot(n): seen(); pg.screenshot(path=f'{OUT}/{LANG}-{W}-{n}.png')
    def vis(sel):
        e = pg.query_selector(sel); return e if (e and e.is_visible()) else None
    def click(sel, wait=700):
        e = vis(sel)
        if not e: return False
        e.click(); pg.wait_for_timeout(wait); seen(); return True
    def gotit():
        for x in pg.query_selector_all('.btn.green'):
            if x.is_visible() and 'Got it' in x.inner_text(): x.click(); pg.wait_for_timeout(900); return
    def home(): pg.evaluate("document.querySelector('#homeBtn')&&document.querySelector('#homeBtn').click()"); pg.wait_for_timeout(900); seen()
    def gate():
        if not vis('#ga'): return
        m = re.search(r'(\d+)\s*×\s*(\d+)', pg.inner_text('#panel')); pg.fill('#ga', str(int(m.group(1)) * int(m.group(2)))); pg.click('#go'); pg.wait_for_timeout(1000); seen()
    def parent(): pg.click('#parentBtn'); pg.wait_for_timeout(600); gate()

    # 1. Qui joue ? et création du profil temporaire de 6 ans
    shot('01-quijoue')
    step('Qui joue ? : langue choisie', pg.evaluate("document.querySelector('#lgsel').value") == LANG, pg.inner_text('#panel')[:80])
    click('#addKid'); pg.fill('#nm', 'Test'); click('#ages [data-a="6"]', 200); click('#avs .opt', 200); click('#sv', 1400)
    k = pg.evaluate("JSON.parse(localStorage.getItem('bobo-english-v2')).kids.map(k=>[k.id,k.name,k.age])")
    tid = [x for x in k if x[1] == 'Test']
    step('Profil temporaire créé (6 ans)', tid and tid[0][2] == 6, k)
    tid = tid[0][0] if tid else None
    # sans micro (réglage parents)
    parent(); pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
    ok = not pg.query_selector('[data-nomic],#mtb,#me'); pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
    step('Zone parents : aucun réglage ni test du micro', ok)
    click('#bk', 900)
    if not vis('#cont'):
        pg.evaluate(f"document.querySelector('.kidb[data-id=\"{tid}\"]')&&document.querySelector('.kidb[data-id=\"{tid}\"]').click()"); pg.wait_for_timeout(1200)
    shot('02-accueil')
    step('Accueil : bouton Continuer', bool(vis('#cont')), pg.inner_text('#cont') if vis('#cont') else '')

    # 2. Écoute et répète sans micro, jusqu'au résultat
    click('#cont', 1500); gotit(); pg.wait_for_timeout(800); shot('03-repete')
    done = False
    for i in range(40):
        if vis('#e_re'): done = True; break
        if not click('#mic', 1100): pg.wait_for_timeout(700)
    shot('04-fin-repete')
    step('Écoute et répète terminé sans micro', done, pg.inner_text('.end') if vis('.end') else '')

    # 3. Trouve-le avec une erreur volontaire
    click('#e_om', 1000)
    ok = click('.gcard[data-m="find"]', 1700); gotit(); pg.wait_for_timeout(800)
    erreur = False; done = False
    for i in range(40):
        if vis('#e_re'): done = True; break
        chs = [x for x in pg.query_selector_all('.ch') if x.is_visible() and not x.is_disabled()]
        if chs:
            if not erreur:
                # mauvaise réponse : l'image qui n'est pas la bonne (on lit la cible dans l'état du jeu impossible : on essaie et on regarde)
                before = pg.evaluate("document.querySelectorAll('.ch.bad,.ch.wrong,.ch.no').length")
                chs[-1].click(); pg.wait_for_timeout(900); seen()
                after = pg.evaluate("document.querySelectorAll('.ch.bad,.ch.wrong,.ch.no').length")
                if after > before: erreur = True
            else:
                chs[0].click(); pg.wait_for_timeout(900); seen()
        else: pg.wait_for_timeout(600)
    shot('05-fin-trouve')
    step('Trouve-le terminé avec une erreur volontaire', done and erreur, f'erreur faite={erreur}')

    # 4. Memory jusqu'au résultat
    click('#e_om', 1000); ok = click('.gcard[data-m="memory"]', 1700); gotit(); pg.wait_for_timeout(900); shot('06-memory')
    done = False
    for rnd in range(60):
        if vis('#e_re'): done = True; break
        faces = pg.evaluate("[...document.querySelectorAll('.mc')].map((c,i)=>({i,done:c.classList.contains('ok')||c.classList.contains('done')||c.classList.contains('match'),h:(c.querySelector('.mfr')||c).innerHTML}))")
        todo = [f for f in faces if not f['done']]
        if not todo: pg.wait_for_timeout(800); continue
        grp = {}
        for f in todo: grp.setdefault(f['h'], []).append(f['i'])
        pair = next((v for v in grp.values() if len(v) >= 2), None)
        if pair:
            pg.click(f'.mc[data-i="{pair[0]}"]'); pg.wait_for_timeout(350); pg.click(f'.mc[data-i="{pair[1]}"]'); pg.wait_for_timeout(1300)
        else:
            # cartes mot / image : on essaie deux par deux
            i0 = todo[0]['i']
            for f in todo[1:]:
                pg.click(f'.mc[data-i="{i0}"]'); pg.wait_for_timeout(300); pg.click(f'.mc[data-i="{f["i"]}"]'); pg.wait_for_timeout(1500)
                if vis('#e_re'): break
                now = pg.evaluate(f"(()=>{{const c=document.querySelector('.mc[data-i=\"{i0}\"]');return c.classList.contains('ok')||c.classList.contains('done')||c.classList.contains('match')}})()")
                if now: break
        seen()
    shot('07-fin-memory')
    step('Memory jusqu’au résultat', done, pg.evaluate("document.querySelector('.mc')?document.querySelector('.mc').getAttribute('aria-label'):''"))

    # 5. Chanson : pause puis reprise
    home(); click('.gcard[data-a="songs"]', 900); click('.tileb[data-i]', 3500)
    t1 = pg.inner_text('#kpz') if vis('#kpz') else ''
    click('#kpz', 800); t2 = pg.inner_text('#kpz') if vis('#kpz') else ''; shot('08-chanson-pause')
    click('#kpz', 800); t3 = pg.inner_text('#kpz') if vis('#kpz') else ''
    step('Chanson : pause puis reprise', '⏸' in t1 and 'Resume' in t2 and '⏸' in t3, f'{t1!r} → {t2!r} → {t3!r}')
    click('#bk', 900)

    # 6. Histoire jusqu'à la fin
    home(); click('.gcard[data-a="stories"]', 900); click('.tileb[data-i]', 1500); shot('09-histoire')
    fin = False
    for i in range(14):
        if vis('#fin'): click('#fin', 1500); fin = True; break
        btns = [x for x in pg.query_selector_all('#panel .chs [data-i]') if x.is_visible()]
        if not btns: pg.wait_for_timeout(800); continue
        btns[0].click(); pg.wait_for_timeout(1300); seen()
    shot('10-histoire-fin')
    step('Histoire lue jusqu’à la fin', fin, pg.inner_text('#panel')[:120])

    # 7. Boutique, maison (catégories et inventaire), album
    home(); ok1 = click('.gcard[data-a="shop"]', 1000) or click('#shopBtn', 1000); shot('11-boutique')
    home(); ok2 = click('.gcard[data-a="house"]', 1400)
    tabs = pg.evaluate("[...document.querySelectorAll('.tab')].map(t=>t.innerText.replace(/\\n/g,' '))")
    shot('12-maison')
    if vis('.tab'): pg.query_selector_all('.tab')[0].click(); pg.wait_for_timeout(600); seen()
    alt = pg.evaluate("(document.querySelector('svg[role=img]')||{getAttribute:()=>''}).getAttribute('aria-label')")
    step('Boutique et maison ouvertes', ok1 and ok2, f'onglets={tabs[:8]} | image={alt}')
    home(); ok3 = click('#albumBtn', 1200); shot('13-album')
    cards = pg.evaluate("[...document.querySelectorAll('.wcard.off')].slice(0,1).map(c=>c.getAttribute('aria-label'))")
    step('Album ouvert', ok3, f'carte masquée : {cards}')

    # 8. Examen complet puis correction parentale (les jeux requis sont marqués joués dans la sauvegarde pour aller vite)
    pg.evaluate(f"""(()=>{{const s=JSON.parse(localStorage.getItem('bobo-english-v2'));const k=s.kids.find(x=>x.id==='{tid}');
       ['animals','colors','numbers','food','body','clothes','sports','family','school','house','weather','feelings','actions','phrases'].forEach(t=>k.best[t+'.learn']=Math.max(1,k.best[t+'.learn']||0));localStorage.setItem('bobo-english-v2',JSON.stringify(s))}})()""")
    pg.goto(base); pg.wait_for_timeout(1300)
    if not vis('#cont'): pg.evaluate(f"document.querySelector('.kidb[data-id=\"{tid}\"]').click()"); pg.wait_for_timeout(1200)
    click('.gcard[data-a="exam"]', 1200); shot('14-examens')
    started = click('.exrow [data-x]', 1500)
    answered = 0
    for i in range(40):
        if not pg.evaluate("view") if False else False: break
        txt = pg.inner_text('#panel')
        if vis('input.inp') or vis('#wr'):
            el = vis('input.inp') or vis('#wr'); el.fill('cat'); answered += 1
            (click('#ok', 900) or click('.btn.green', 900)); continue
        chs = [x for x in pg.query_selector_all('#panel .ch') if x.is_visible() and not x.is_disabled()]
        if chs: chs[0].click(); answered += 1; pg.wait_for_timeout(700); seen(); click('#ok', 700); continue
        if vis('#ok'): click('#ok', 800); continue
        if vis('#mic'): click('#mic', 900); continue
        break
    shot('15-examen-fin')
    st = pg.evaluate(f"(JSON.parse(localStorage.getItem('bobo-english-v2')).kids.find(x=>x.id==='{tid}').exams||[]).map(e=>e.st)")
    step('Examen complet envoyé au parent', started and 'pending' in st, f'réponses={answered} états={st}')
    parent(); pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); shot('16-parents-correction')
    gs = pg.evaluate("[...document.querySelectorAll('[data-g]')].map(e=>e.dataset.g)")
    for g in gs:
        if g.endswith('|1'): pg.click(f'[data-g="{g}"]'); pg.wait_for_timeout(120)
    click('[data-fin]', 1200)
    st = pg.evaluate(f"(JSON.parse(localStorage.getItem('bobo-english-v2')).kids.find(x=>x.id==='{tid}').exams||[]).map(e=>[e.st,e.score])")
    step('Correction parentale terminée', any(x[0] != 'pending' for x in st), st)

    # 9. Sauvegarde et statistiques parentales
    pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); shot('17-parents-stats')
    try:
        with pg.expect_download(timeout=5000) as dl: pg.click('#bkx')
        d = dl.value; ok = d.suggested_filename.endswith('.json')
    except Exception as e: ok = False; d = None
    msg = pg.inner_text('#bkm') if vis('#bkm') else ''
    step('Sauvegarde exportée', ok, (d.suggested_filename if d else '') + ' | ' + msg)
    stats = pg.evaluate(f"(document.querySelector('details[data-k=\"{tid}\"]')||{{innerText:''}}).innerText.slice(0,400)")
    step('Statistiques parentales affichées', bool(stats.strip()), stats.replace('\n', ' | ')[:300])

    # 10. Suppression du seul profil de test
    pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
    click(f'[data-d="{tid}"]', 500); click(f'[data-d="{tid}"]', 900)
    left = pg.evaluate("JSON.parse(localStorage.getItem('bobo-english-v2')).kids.map(k=>k.name)")
    step('Profil Test supprimé, profil Famille conservé', 'Test' not in left and 'Famille' in left, left)
    mic = pg.evaluate('window.__MIC'); step('Aucun accès au micro pendant tout le parcours', not mic, mic)
    R['miss'] = pg.evaluate("[...(window.BT_MISS||[])]")
    seen()
    b.close()
R['seen'] = sorted(set(R['seen']))
json.dump(R, open(f'{OUT}/{LANG}-{W}.json', 'w'), ensure_ascii=False, indent=1)
print('ÉTAPES', sum(s['ok'] for s in R['steps']), '/', len(R['steps']), '| erreurs JS', len(R['errors']), '| ratés', len(R['miss']), '| débordements', len(R['overflow']))
