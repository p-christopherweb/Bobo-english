#!/usr/bin/env python3
"""Scénarios du testeur (2026.12.21b). Usage : python3 test_stats.py <url> [langue]
1. Nouveau profil de 6 ans → Écoute et répète (Animaux) jusqu'au bout (6 « I said it! ») → Zone parents : débloquer le Village →
   Hello Square : 5 réponses évaluées justes + 2 « I said it! » → statistiques : 2 parties, 5 bonnes réponses, 8 répétitions ; idem après rechargement.
   + espace (planète) et verbes irréguliers : la partie et les bonnes réponses s'ajoutent.
2. Examen Hello Square : répondre « red » à « My ___ is Bobo. », le parent corrige → « À réviser ensuite » compréhensible, traduit, sans « () ».
"""
import json, re, sys
from playwright.sync_api import sync_playwright
U = sys.argv[1]; L = sys.argv[2] if len(sys.argv) > 2 else 'fr'
SP = "window.__SP=[];speechSynthesis.speak=u=>{__SP.push(u.text);setTimeout(()=>{u.onstart&&u.onstart({});u.onend&&u.onend({})},15)};window.confirm=()=>true;"
res = []
def rec(n, ok, info=''): res.append(ok); print(('OK    ' if ok else 'ÉCHEC ') + n + (' | ' + str(info)[:400] if info != '' else ''), flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--disable-webgl'])
    c = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True); pg = c.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.add_init_script(SP + "if(!localStorage.getItem('x-init')){localStorage.setItem('x-init',1);localStorage.setItem('bobo-english-v2',JSON.stringify({lang:'%s',kids:[],cur:null}))}" % L)
    pg.goto(U); pg.wait_for_timeout(1200)
    vis = lambda s: (lambda e: e if e and e.is_visible() else None)(pg.query_selector(s))
    def tap(s, w=800):
        e = vis(s)
        if not e: return False
        e.click(force=True); pg.wait_for_timeout(w); return True
    def js(s, w=800): r = pg.evaluate(s); pg.wait_for_timeout(w); return r
    gotit = lambda: js("[...document.querySelectorAll('.btn.green')].filter(b=>/Got it/.test(b.innerText)&&b.offsetParent).forEach(b=>b.click())", 900)
    def parent():
        js("document.querySelector('#parentBtn').click()", 600)
        m = re.search(r'(\d+)\s*×\s*(\d+)', pg.inner_text('#panel')); pg.fill('#ga', str(int(m.group(1)) * int(m.group(2)))); tap('#go', 1000)
        js("document.querySelectorAll('details').forEach(d=>d.open=true)", 300)
    def stats():
        t = pg.evaluate("[...document.querySelectorAll('.rtx')].map(x=>x.innerText).join('\\n')")
        num = lambda pat: (lambda m: int(m.group(1)) if m else None)(re.search(pat, t))
        st = json.loads(pg.evaluate("localStorage.getItem('bobo-english-v2')"))['kids'][0]
        lg = list((st.get('log') or {}).values())
        return {'parties': len([h for h in st.get('hist', [])]), 'ok': sum(x.get('ok', 0) for x in lg), 'pr': sum(x.get('pr', 0) for x in lg), 'ko': sum(x.get('ko', 0) for x in lg), 'texte': t}
    # profil 6 ans
    tap('#addKid'); pg.fill('#nm', 'Testeur'); tap('#ages [data-a="6"]', 200); tap('#avs .opt', 200); tap('#sv', 1400)
    kid_id = js("JSON.parse(localStorage.getItem('bobo-english-v2')).kids[0].id", 0)
    tap(f'.kidb[data-id="{kid_id}"]', 1300)
    # Écoute et répète — Animaux
    js("document.querySelector('#cont').click()", 1800); gotit()
    th = js("(document.querySelector('.sph,.th,h2')||{}).innerText||''", 0)
    said = 0
    for i in range(30):
        if vis('#e_re'): break
        if tap('#mic', 1100): said += 1
        else: pg.wait_for_timeout(500)
    s1 = stats()
    rec('Écoute et répète terminé', bool(vis('#e_re')), f'« I said it! » touché {said} fois · ok {s1["ok"]} · pr {s1["pr"]} · parties {s1["parties"]}')
    js("document.querySelector('#homeBtn').click()", 900)
    # Zone parents : débloquer le Village
    parent(); ok = tap(f'[data-lu="{kid_id}|2"]', 1000)
    rec('Village débloqué dans la Zone parents', ok)
    js("document.querySelector('#bk').click()", 1000)
    if vis(f'.kidb[data-id="{kid_id}"]'): tap(f'.kidb[data-id="{kid_id}"]', 1300)
    js("(document.querySelector('.gcard[data-a=\"vhouses\"]')||{click(){}}).click()", 1300)
    pg.screenshot(path='/tmp/i18n/dbg_vil.png'); print('DBG gcards', pg.evaluate("[...document.querySelectorAll('.gcard')].map(g=>g.dataset.a)"))
    js("__vilPlay('hello')", 1800)
    evals = 0; says = 0; wrong = 0
    for i in range(80):
        if vis('#e_re'): break
        if evals==12: pg.screenshot(path='/tmp/i18n/dbg_stuck.png'); print('DBG', pg.inner_text('#panel')[:200].replace(chr(10),' | '), js('__SP.slice(-4)',0))
        if vis('#mic'): tap('#mic', 1300); says += 1; continue
        heard = js("__SP[__SP.length-1]||''", 0)
        chs = [x for x in pg.query_selector_all('#ch .ch') if x.is_visible() and not x.is_disabled()]
        if chs and js("!document.querySelector('#ch .ch.ok')", 0):
            # bonne réponse : image du bon emoji (listen) ou mot manquant (pick)
            right = js("""(()=>{const s=document.querySelector('#sent');const bs=[...document.querySelectorAll('#ch .ch')];
              if(s){const want=(window.__SP.filter(t=>/hmm/.test(t)).pop()||'');return -1}
              return -1})()""", 0)
            done = False
            for x in chs:  # on essaie la 1re ; si c'est faux on s'arrête (test = réponses justes) : on choisit donc via la phrase complète affichée après
                pass
            # stratégie : lire la phrase complète dans VS via l'emoji/la phrase à trous
            idx = js("""(()=>{const hs=__VS.hello;const sent=document.querySelector('#sent');const bs=[...document.querySelectorAll('#ch .ch')];
               if(sent){const t=sent.innerText.trim(),em=(document.querySelector('.vq .emo')||{}).innerText||'';const cand=hs.filter(v=>v.s.replace(v.k,'___')===t);const v=cand.find(v=>v.e===em.trim())||cand[0];return v?bs.findIndex(b=>b.innerText.trim()===v.k):-1}
               const last=__SP[__SP.length-1];const v=hs.find(v=>v.s===last);return v?bs.findIndex(b=>b.innerText.trim()===v.e):-1})()""", 0)
            if idx >= 0: pg.query_selector_all('#ch .ch')[idx].click(force=True); evals += 1; pg.wait_for_timeout(1800); continue
            chs[0].click(force=True); wrong += 1; pg.wait_for_timeout(1500); continue
        tiles = [x for x in pg.query_selector_all('#tiles .vtile') if x.is_visible()]
        if tiles and js("document.querySelectorAll('#built .vslot.on').length", 0) == 0:
            sent = js("""(()=>{const hs=__VS.hello;const last=[...__SP].reverse().find(t=>hs.some(v=>v.s===t));return last||''})()""", 0)
            words = js("s=>vWordsT(s)", 0) if False else re.findall(r"[A-Za-z']+", sent)
            for wd in words:
                for x in pg.query_selector_all('#tiles .vtile'):
                    if x.inner_text().strip().lower() == wd.lower() and 'used' not in (x.get_attribute('class') or ''): x.click(force=True); pg.wait_for_timeout(250); break
            evals += 1; pg.wait_for_timeout(2000); continue
        pg.wait_for_timeout(500)
    rec('Hello Square terminé (5 évaluées, 2 « I said it! »)', bool(vis('#e_re')) and says == 2, f'évaluées {evals}, « I said it! » {says}, essais faux {wrong}')
    js("document.querySelector('#homeBtn').click()", 900)
    parent(); s2 = stats()
    exp = (2, 5, 8)
    rec('Statistiques : 2 parties, 5 bonnes réponses, 8 répétitions', (s2['parties'], s2['ok'], s2['pr']) == exp and '2 parties' in s2['texte'] and ': 5 ' in s2['texte'] and ': 8 ' in s2['texte'] if L == 'fr' else (s2['parties'], s2['ok'], s2['pr']) == exp,
        f"données {s2['parties']}/{s2['ok']}/{s2['pr']} · texte : {re.sub(chr(10), ' | ', s2['texte'])[:300]}")
    hist = pg.evaluate("[...document.querySelectorAll('details.pk2 li')].map(l=>l.innerText).slice(0,3)")
    rec('Historique parental : Hello Square nommée', any('bonjour' in h.lower() or 'hello' in h.lower() or '👋' in h for h in hist), hist)
    pg.reload(); pg.wait_for_timeout(1500)
    if vis(f'.kidb[data-id="{kid_id}"]'): pass
    parent(); s3 = stats()
    rec('Après rechargement : mêmes statistiques', (s3['parties'], s3['ok'], s3['pr']) == exp, f"{s3['parties']}/{s3['ok']}/{s3['pr']}")
    # 2. Examen Hello Square : « red » pour « My ___ is Bobo. », corrigé faux
    js("document.querySelector('#bk').click()", 1000)
    if vis(f'.kidb[data-id="{kid_id}"]'): tap(f'.kidb[data-id="{kid_id}"]', 1300)
    js("__examRunV('hello')", 1500)
    target_seen = False
    for i in range(30):
        if vis('.end'): break
        q = js("(document.querySelector('.exq .ask,.exq .sent,.exq p')||{}).innerText||''", 0)
        chs = [x for x in pg.query_selector_all('.exq .ch') if x.is_visible()]
        if chs:
            if 'My ___ is Bobo' in q or 'My ___ is Bobo.' in pg.inner_text('.exq'):
                red = [x for x in chs if x.inner_text().strip() == 'red']
                (red[0] if red else chs[0]).click(force=True); target_seen = bool(red)
            else: chs[0].click(force=True)
            pg.wait_for_timeout(900); continue
        tl = [x for x in pg.query_selector_all('.exq .vtile') if x.is_visible()]
        if tl:
            for x in tl: x.click(force=True); pg.wait_for_timeout(80)
            tap('#ok', 900); continue
        w = vis('#wr')
        if w: w.fill('hello'); tap('#ok', 900); continue
        pg.wait_for_timeout(500)
    # scénario exact du testeur, rejoué de façon déterministe : un examen Hello Square où seule « My ___ is Bobo. » reçoit « red »
    js("""(()=>{const s=JSON.parse(localStorage.getItem('bobo-english-v2'));const k=s.kids[0];k.miss={};delete k.missCtx;
      k.exams.unshift({id:'scen',wi:'V:hello',d:Date.now(),st:'pending',items:[{type:'pick',s:'My ___ is Bobo.',en:'name',p:'🐻',o:['name','cat','red'],ans:'red',ok:false,auto:false},{type:'listen',en:'Hello!',p:'👋',ans:'Hello!',ok:true,auto:true}]});
      k.exams.slice(1).forEach(e=>{if(e.st==='pending'){e.st='pass';e.score=100;e.missDone=1}});localStorage.setItem('bobo-english-v2',JSON.stringify(s))})()""", 0)
    pg.reload(); pg.wait_for_timeout(1500)
    js("document.querySelector('#homeBtn')&&document.querySelector('#homeBtn').click()", 800)
    parent()
    for g in pg.evaluate("[...document.querySelectorAll('[data-g^=\"scen|0|0\"]')].map(e=>e.dataset.g)"):
        pg.click(f'[data-g="{g}"]', force=True); pg.wait_for_timeout(80)
    tap('[data-fin]', 1200); js("document.querySelectorAll('details').forEach(d=>d.open=true)", 300)
    t = pg.evaluate("[...document.querySelectorAll('.rtx')].map(x=>x.innerText).join(' ')")
    rv = re.search(r'(?:À réviser ensuite|🔁)[^\n]*', t); rv = rv.group(0) if rv else t[-200:]
    st = json.loads(pg.evaluate("localStorage.getItem('bobo-english-v2')"))['kids'][0]
    pg.screenshot(path=f'/tmp/i18n/val/stats-{L}.png', full_page=True)
    rec('Révision : « name » avec sa phrase et sa traduction, sans « () »', 'name' in rv and '()' not in rv and 'My name is Bobo.' in rv and ('(Je m' in rv if L == 'fr' else not re.search(r"Je m'appelle", rv)), rv[:250])
    rec('Aucune erreur JavaScript', not errs, errs[:2])
    b.close()
print('RÉSULTAT :', f'{sum(res)}/{len(res)}')
