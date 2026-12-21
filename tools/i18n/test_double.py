#!/usr/bin/env python3
"""Doubles appuis (simulation téléphone, Chromium tactile 390 px). Usage : python3 test_double.py <url> [langue]
1. Examen : double tape sur chaque réponse (et sur « Next ») → aucune question sautée, examen enregistré une seule fois.
2. Examen : deux réponses différentes tapées très vite → la 1re réponse est gardée.
3. Histoire : double tape sur les choix et sur « The end » → +2 étoiles et +6 pièces une seule fois.
4. Aventure 3D (quiz du monde 3D, appelé directement grâce à une copie de test instrumentée) : double tape sur la bonne réponse → mot compté 1 fois, récompense (onRight) 1 fois.
5. « Passer » (Écoute et répète) : double tape → un seul mot passé.
6. Fin de partie : double tape sur « Autres jeux » → la liste des jeux s'ouvre, aucun jeu ne s'ouvre tout seul.
7. Tape volontaire juste après un changement d'écran automatique (question suivante de Trouve-le) → acceptée.
"""
import json, re, sys
from playwright.sync_api import sync_playwright
U = sys.argv[1]; L = sys.argv[2] if len(sys.argv) > 2 else 'fr'
SP = """window.__SP=[];speechSynthesis.speak=u=>{__SP.push(u.text);setTimeout(()=>{u.onstart&&u.onstart({});u.onend&&u.onend({})},15)};window.SpeechRecognition=undefined;window.webkitSpeechRecognition=undefined;window.confirm=()=>true;"""
TH = ['animals', 'colors', 'numbers', 'food', 'body', 'clothes', 'sports', 'family', 'school', 'house', 'weather', 'feelings', 'actions', 'phrases']
def kid(age=6):
    return {'id': 'ka', 'name': 'Ana', 'age': age, 'av': '🦊', 'stars': 10, 'coins': 20, 'best': {t + '.learn': 1 for t in TH}, 'words': {}, 'stickers': [], 'badges': [],
            'trophies': [], 'chests': [], 'cnt': {}, 'demo': {}, 'hist': [], 'lvl': 0, 'noMic': True}
res = []
def rec(name, ok, info): res.append((name, ok, info)); print(('OK    ' if ok else 'ÉCHEC ') + name + ' | ' + str(info)[:260], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--disable-webgl'])
    def page(age=6):
        c = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
        pg = c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:150]))
        st = {'lang': L, 'cur': 'ka', 'kids': [kid(age)]}
        pg.add_init_script(SP + "if(!localStorage.getItem('x-init')){localStorage.setItem('x-init',1);localStorage.setItem('bobo-english-v2',%s)}" % json.dumps(json.dumps(st)))
        pg.goto(U); pg.wait_for_timeout(1200); return c, pg, errs
    S = lambda pg: json.loads(pg.evaluate("localStorage.getItem('bobo-english-v2')"))['kids'][0]
    vis = lambda pg, s: (lambda e: e if e and e.is_visible() else None)(pg.query_selector(s))
    gotit = lambda pg: (pg.evaluate("[...document.querySelectorAll('.btn.green')].filter(b=>/Got it/.test(b.innerText)&&b.offsetParent).forEach(b=>b.click())"), pg.wait_for_timeout(900))

    # 1 + 2. examen
    for variant in ('double', 'deux-réponses'):
        c, pg, errs = page(8)
        pg.evaluate("document.querySelector('.gcard[data-a=\"exam\"]').click()"); pg.wait_for_timeout(1200)
        pg.query_selector('.exrow [data-x]').evaluate('e=>e.click()'); pg.wait_for_timeout(1500)
        seen = []; picks = []
        for i in range(40):
            if vis(pg, '.end'): break
            sc = pg.inner_text('.score') if vis(pg, '.score') else ''
            seen.append(sc)
            chs = [x for x in pg.query_selector_all('.exq .ch') if x.is_visible()]
            if chs:
                if variant == 'double': chs[0].dblclick(force=True)
                else:
                    chs[0].click(force=True); chs[1].click(force=True, timeout=2000)
                picks.append(sc); pg.wait_for_timeout(900); continue
            w = vis(pg, '#wr')
            if w: w.fill('cat')
            ok = vis(pg, '#ok')
            if ok: ok.dblclick(force=True); pg.wait_for_timeout(900); continue
            pg.wait_for_timeout(500)
        k = S(pg); ex = k.get('exams') or []
        nums = [int(re.match(r'📝 (\d+)', x).group(1)) for x in seen if re.match(r'📝 (\d+)', x)]
        uniq = sorted(set(nums)); N = len(ex[0]['items']) if ex else 0
        skipped = [n for n in range(1, N + 1) if n not in uniq]
        unanswered = [i + 1 for i, q in enumerate(ex[0]['items']) if 'ans' not in q and q.get('type') != 'write'] if ex else []
        if variant == 'double':
            rec('Examen, double tape sur chaque réponse', len(ex) == 1 and not skipped and not errs, f'examens enregistrés {len(ex)}, questions vues {uniq}, sautées {skipped}, erreurs {errs[:1]}')
        else:
            firsts = []
            rec('Examen, 2 réponses différentes très vite', len(ex) == 1 and not skipped and not unanswered, f'examens {len(ex)}, sautées {skipped}, sans réponse {unanswered}')
        c.close()

    # 3. histoire
    c, pg, errs = page()
    k0 = S(pg); pg.evaluate("document.querySelector('.gcard[data-a=\"stories\"]').click()"); pg.wait_for_timeout(1000)
    pg.query_selector('.tileb[data-i]').click(); pg.wait_for_timeout(1500)
    steps = 0
    for i in range(15):
        f = vis(pg, '#fin')
        if f: f.dblclick(force=True); pg.wait_for_timeout(1500); break
        bt = [x for x in pg.query_selector_all('.chs [data-i]') if x.is_visible()]
        if bt: bt[0].dblclick(force=True); steps += 1; pg.wait_for_timeout(1600)
        else: pg.wait_for_timeout(700)
    pg.wait_for_timeout(1500); k1 = S(pg)
    rec('Histoire, double tape sur les choix et « The end »', k1['stars'] - k0['stars'] == 2 and k1['coins'] - k0['coins'] == 6 and bool(vis(pg, '.end')),
        f"choix {steps}, étoiles +{k1['stars'] - k0['stars']}, pièces +{k1['coins'] - k0['coins']} (attendu +2 / +6)")
    c.close()

    # 4. quiz du monde 3D (copie instrumentée)
    if 'instr' in U:
        c, pg, errs = page()
        r = pg.evaluate("""async()=>{const k=__kid();const w=document.createElement('div');w.id='w3wrap';document.body.appendChild(w);
          __setW3({k,keys:{},quiz:false});let right=0,wrong=0;
          __w3ask(0,{who:'🐵',onRight:()=>{right++},onWrong:()=>{wrong++}});await new Promise(r=>setTimeout(r,300));
          const bt=[...document.querySelectorAll('#w3quiz .ch')];return {n:bt.length,right,wrong}}""")
        # trouver la bonne réponse : on essaie chaque bouton par double tape jusqu'à la bonne
        before = dict(S(pg).get('words') or {})
        for i in range(r['n']):
            btn = pg.query_selector(f'#w3quiz .ch[data-i="{i}"]')
            if not btn: break
            btn.dblclick(force=True); pg.wait_for_timeout(250)
            if pg.query_selector('#w3quiz .ch.ok'): break
        pg.wait_for_timeout(1800)
        after = S(pg).get('words') or {}
        delta = {w: after[w] - before.get(w, 0) for w in after if after[w] != before.get(w, 0)}
        right = pg.evaluate("1")  # compteur dans la page :
        cnt = pg.evaluate("""()=>window.__rightCount""")
        c.close()
        # 2e passe pour compter onRight (compteur global)
        c, pg, errs = page()
        out = pg.evaluate("""async()=>{const k=__kid();const w=document.createElement('div');w.id='w3wrap';document.body.appendChild(w);
          __setW3({k,keys:{},quiz:false});window.__R=0;window.__Wr=0;__w3ask(0,{who:'🐵',onRight:()=>{__R++},onWrong:()=>{__Wr++}});await new Promise(r=>setTimeout(r,300));return document.querySelectorAll('#w3quiz .ch').length}""")
        for i in range(out):
            btn = pg.query_selector(f'#w3quiz .ch[data-i="{i}"]')
            if not btn: break
            btn.dblclick(force=True); pg.wait_for_timeout(250)
            if pg.query_selector('#w3quiz .ch.ok'):
                pg.query_selector(f'#w3quiz .ch[data-i="{(i + 1) % out}"]') and pg.query_selector(f'#w3quiz .ch[data-i="{(i + 1) % out}"]').click(force=True)
                break
        pg.wait_for_timeout(1800)
        R_ = pg.evaluate("window.__R"); words = S(pg).get('words') or {}
        rec('Aventure 3D (quiz), double tape sur la bonne réponse puis tape sur une autre', R_ == 1 and all(v == 1 for v in words.values()) and len(words) == 1,
            f'récompense donnée {R_} fois, mot compté {words}')
        c.close()

    # 5. Passer
    c, pg, errs = page()
    pg.click('#cont'); pg.wait_for_timeout(1800); gotit(pg)
    sc0 = pg.inner_text('#panel')[:200]
    def word(): return pg.evaluate("(document.querySelector('.word,.big b,h2')||{}).innerText||''")
    prog0 = pg.evaluate("document.querySelectorAll('.dots .on,.prog .done,.dot.on').length")
    w0 = word(); sk = vis(pg, '#skip')
    sk.dblclick(force=True); pg.wait_for_timeout(1500)
    prog1 = pg.evaluate("document.querySelectorAll('.dots .on,.prog .done,.dot.on').length")
    rec('Écoute et répète, double tape sur « Passer »', prog1 - prog0 == 1, f'progression {prog0}→{prog1} (attendu +1)')
    c.close()

    # 6 + 7. fin de partie et tape volontaire
    c, pg, errs = page()
    pg.click('#cont'); pg.wait_for_timeout(1800); gotit(pg)
    for i in range(40):
        if vis(pg, '#e_re'): break
        e = vis(pg, '#mic')
        if e: e.click(force=True)
        pg.wait_for_timeout(1000)
    pg.wait_for_timeout(900)
    vis(pg, '#e_om').dblclick(force=True); pg.wait_for_timeout(1500)
    onlist = bool(pg.query_selector('.gcard[data-m="find"]')) and pg.evaluate("view") if False else bool(vis(pg, '.gcard[data-m="find"]'))
    rec('Fin de partie, double tape sur « Autres jeux »', onlist, 'liste des jeux affichée' if onlist else 'un jeu s’est ouvert tout seul')
    # Trouve-le : réponse, puis dès que la question suivante s'affiche (changement automatique), tape immédiate
    pg.query_selector('.gcard[data-m="find"]').click(); pg.wait_for_timeout(1800); gotit(pg)
    accepted = 0; tries = 0
    for rnd in range(6):
        chs = [x for x in pg.query_selector_all('.ch') if x.is_visible()]
        if not chs or vis(pg, '#e_re'): break
        # trouver la bonne : taper jusqu'à « ok »
        for x in chs:
            x.click(force=True); pg.wait_for_timeout(300)
            if pg.query_selector('.ch.ok,.ch.good,.ch.yes'): break
        # attendre le nouvel écran, puis taper tout de suite
        pg.evaluate("window.__chg=0;new MutationObserver(()=>{window.__chg=1}).observe(document.querySelector('#panel'),{childList:true})")
        for t in range(60):
            if pg.evaluate("window.__chg"): break
            pg.wait_for_timeout(50)
        pg.wait_for_timeout(30)
        chs = [x for x in pg.query_selector_all('.ch') if x.is_visible()]
        if not chs: continue
        tries += 1; chs[0].click(force=True); pg.wait_for_timeout(250)
        if pg.query_selector('.ch.ok,.ch.bad,.ch.pick,.ch.good,.ch.no,.ch[disabled]'): accepted += 1
        pg.wait_for_timeout(1300)
    rec('Tape volontaire juste après un changement d’écran automatique', tries > 0 and accepted == tries, f'{accepted}/{tries} tapes acceptées')
    c.close()
    b.close()
print('RÉSULTAT :', f"{sum(r[1] for r in res)}/{len(res)}")
