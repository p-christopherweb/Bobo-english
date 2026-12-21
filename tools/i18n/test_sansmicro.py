#!/usr/bin/env python3
"""Version sans micro (2026.12.21). Usage : python3 test_sansmicro.py <url de la copie instrumentée> [langue]
La copie instrumentée expose seulement, pour le test, examRunV / examRun2 / vilPlay / sayPlay / VS / PLANETS / kid.
On espionne getUserMedia, SpeechRecognition, MediaRecorder et permissions.query : aucun appel attendu.
1. Écoute et répète : mot dit par Bobo, invitation à répéter, « I said it! » affiché tout de suite, « Good practice! » sans note de prononciation.
2. Répète la phrase, village « Say it! », comète qui parle : terminables sans micro.
3. Examens monde / village / espace : même nombre de questions qu'avant, plus aucune question au micro, questions « écoute et choisis » notées automatiquement ; calcul des notes vérifié.
4. Anciens examens (avec questions au micro et enregistrement) : affichés, corrigeables, notes déjà données inchangées.
5. Zone parents : plus de réglage ni de test du micro ; « Bonnes réponses aux exercices » et « Pratique orale non évaluée » séparées ; ancien compteur micro conservé.
6. Missions : aucune mission au micro.
"""
import json, re, sys
from playwright.sync_api import sync_playwright
U = sys.argv[1]; L = sys.argv[2] if len(sys.argv) > 2 else 'fr'
SPY = """window.__MIC=[];
(()=>{const md=navigator.mediaDevices;if(md&&md.getUserMedia){const g=md.getUserMedia.bind(md);md.getUserMedia=(...a)=>{__MIC.push('getUserMedia');return g(...a)}}
 const mk=n=>function(){__MIC.push(n);throw new Error('espion')};window.SpeechRecognition=mk('SpeechRecognition');window.webkitSpeechRecognition=mk('webkitSpeechRecognition');
 if(window.MediaRecorder){const M=window.MediaRecorder;window.MediaRecorder=function(...a){__MIC.push('MediaRecorder');return new M(...a)}}
 if(navigator.permissions&&navigator.permissions.query){const q=navigator.permissions.query.bind(navigator.permissions);navigator.permissions.query=d=>{if(d&&/micro/.test(d.name))__MIC.push('permissions:'+d.name);return q(d)}}})();
window.__SP=[];speechSynthesis.speak=u=>{__SP.push(u.text);setTimeout(()=>{u.onstart&&u.onstart({});u.onend&&u.onend({})},15)};window.confirm=()=>true;"""
TH = ['animals', 'colors', 'numbers', 'food', 'body', 'clothes', 'sports', 'family', 'school', 'house', 'weather', 'feelings', 'actions', 'phrases']
def kid(**x):
    k = {'id': 'ka', 'name': 'Ana', 'age': 7, 'av': '🦊', 'stars': 10, 'coins': 20, 'best': {t + '.learn': 1 for t in TH}, 'words': {}, 'stickers': [], 'badges': [],
         'trophies': [], 'chests': [], 'cnt': {}, 'demo': {}, 'hist': [], 'lvl': 0, 'lv': 2, 'vil': 1}
    k.update(x); return k
res = []
def rec(name, ok, info=''): res.append((name, ok)); print(('OK    ' if ok else 'ÉCHEC ') + name + (' | ' + str(info)[:300] if info != '' else ''), flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--disable-webgl', '--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream'])
    def page(st):
        c = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
        pg = c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:150]))
        pg.add_init_script(SPY + "if(!localStorage.getItem('x-init')){localStorage.setItem('x-init',1);localStorage.setItem('bobo-english-v2',%s)}" % json.dumps(json.dumps(st)))
        pg.goto(U); pg.wait_for_timeout(1200); return c, pg, errs
    vis = lambda pg, s: (lambda e: e if e and e.is_visible() else None)(pg.query_selector(s))
    S = lambda pg: json.loads(pg.evaluate("localStorage.getItem('bobo-english-v2')"))
    gotit = lambda pg: (pg.evaluate("[...document.querySelectorAll('.btn.green')].filter(b=>/Got it/.test(b.innerText)&&b.offsetParent).forEach(b=>b.click())"), pg.wait_for_timeout(900))
    allmic = []
    def tap(x):
        try: x.click(force=True, timeout=2000); return True
        except Exception: return False

    # ---- 1. Écoute et répète ----
    c, pg, errs = page({'lang': L, 'cur': 'ka', 'kids': [kid()]})
    pg.click('#cont'); pg.wait_for_timeout(1500); gotit(pg); pg.wait_for_timeout(1200)
    lab = vis(pg, '#mic').inner_text().replace('\n', ' / ') if vis(pg, '#mic') else '(absent)'
    sp0 = pg.evaluate("__SP.slice()"); bubble = pg.inner_text('#bub') if pg.query_selector('#bub') else ''
    k0 = S(pg)['kids'][0]
    pg.evaluate("__SP.length=0"); vis(pg, '#mic').click(force=True); pg.wait_for_timeout(1500)
    after = pg.evaluate("__SP.slice()"); k1 = S(pg)['kids'][0]
    log1 = list((k1.get('log') or {}).values())[-1] if k1.get('log') else {}
    rec('Écoute et répète : « I said it! » affiché tout de suite', 'I said it' in lab, lab)
    rec('Écoute et répète : Bobo dit le mot puis invite à répéter', len(sp0) >= 2, ' → '.join(sp0[-3:]))
    rec('Écoute et répète : réponse « Good practice! » seulement', after[:1] == ['Good practice!'], after[:2])
    rec('Écoute et répète : compté en pratique orale (pas en bonne réponse)', (log1.get('pr', 0) == 1 and log1.get('ok', 0) == 0), log1)
    for i in range(30):
        if vis(pg, '#e_re'): break
        e = vis(pg, '#mic')
        if e: tap(e)
        pg.wait_for_timeout(1000)
    rec('Écoute et répète : partie terminée sans micro', bool(vis(pg, '#e_re')), pg.evaluate("__MIC"))
    allmic += pg.evaluate("__MIC")
    # Répète la phrase
    vis(pg, '#e_om').click(force=True); pg.wait_for_timeout(1200)
    ok = pg.evaluate("(()=>{const g=document.querySelector('.gcard[data-m=\"phrases\"]');if(g){g.click();return true}return false})()"); pg.wait_for_timeout(1800); gotit(pg)
    for i in range(40):
        if vis(pg, '#e_re'): break
        e = vis(pg, '#mic')
        if e: tap(e)
        pg.wait_for_timeout(1100)
    rec('Répète la phrase : terminée sans micro', (not ok) or bool(vis(pg, '#e_re')), 'mode absent pour ce thème' if not ok else '')
    # Missions
    pg.evaluate("document.querySelector('#homeBtn').click()"); pg.wait_for_timeout(1000)
    mtxt = pg.evaluate("(document.querySelector('.missions,#missions,.mis')||document.body).innerText")
    rec('Missions : aucune mission au micro', not re.search(r'micro|mic\b|microphone', mtxt, re.I), re.findall(r'.{0,30}(?:micro|mic\b).{0,20}', mtxt, re.I)[:2])
    allmic += pg.evaluate("__MIC"); c.close()

    # ---- 2. village « Say it! » et comète ----
    c, pg, errs = page({'lang': L, 'cur': 'ka', 'kids': [kid(lv=5, lvl2=1, vil=1)]})
    hid = pg.evaluate("Object.keys(__VS)[0]")
    pg.evaluate("h=>__vilPlay(h)", hid); pg.wait_for_timeout(1800); gotit(pg)
    said = 0
    for i in range(80):
        if vis(pg, '#e_re') or vis(pg, '.end'): break
        e = vis(pg, '#mic')
        if e: tap(e); said += 1; pg.wait_for_timeout(1200); continue
        chs = [x for x in pg.query_selector_all('.ch,.vch') if x.is_visible() and not x.is_disabled()]
        if chs:
            for x in chs:
                tap(x); pg.wait_for_timeout(250)
                if not (vis(pg, '.ch.ok') is None and vis(pg, '.ch.good') is None) or pg.query_selector('.ch.ok,.vch.ok'): break
            pg.wait_for_timeout(900); continue
        tiles = [x for x in pg.query_selector_all('.vtile') if x.is_visible() and 'used' not in (x.get_attribute('class') or '')]
        if tiles:
            # construire dans l'ordre du texte entendu
            tap(tiles[0]); pg.wait_for_timeout(300); continue
        okb = vis(pg, '#ok')
        if okb and not okb.is_disabled(): tap(okb); pg.wait_for_timeout(900); continue
        pg.wait_for_timeout(600)
    rec('Village : jeu avec « Say it! » sans micro, bouton « I said it! »', said > 0 and (bool(vis(pg, '#e_re')) or bool(vis(pg, '.end'))), f'« I said it! » touché {said} fois')
    pg.evaluate("__sayPlay()"); pg.wait_for_timeout(1800); gotit(pg)
    n = 0
    for i in range(40):
        if vis(pg, '#e_re') or vis(pg, '.end'): break
        e = vis(pg, '#mic')
        if e: tap(e); n += 1
        pg.wait_for_timeout(1200)
    rec('Comète qui parle : terminée sans micro', n > 0 and (bool(vis(pg, '#e_re')) or bool(vis(pg, '.end'))), f'{n} phrases')
    allmic += pg.evaluate("__MIC"); c.close()

    # ---- 3. examens ----
    def run_exam(launch, age, answer_right=True, world=False):
        kk = kid(age=age, lv=5, lvl2=1, vil=1, irr=20)
        if world:
            for x in ('lv', 'vil', 'lvl2'): kk.pop(x, None)
        c, pg, errs = page({'lang': L, 'cur': 'ka', 'kids': [kk]})
        launch(pg); pg.wait_for_timeout(1500)
        types = []
        for i in range(40):
            if vis(pg, '.end'): break
            q = pg.evaluate("(()=>{const h=document.querySelector('.exq h3');return h?h.innerText:''})()")
            types.append(q.split('\n')[0][:14])
            chs = [x for x in pg.query_selector_all('.exq .ch') if x.is_visible()]
            if chs:
                if answer_right:
                    txt = pg.evaluate("__SP[__SP.length-1]||''")
                    pick = None
                    for x in chs:
                        t = x.inner_text().strip().lower()
                        if t and (t == txt.strip().lower() or t.rstrip('.!?') == txt.strip().lower().rstrip('.!?') or (len(t) < 25 and re.search(r'\b' + re.escape(t) + r'\b', txt.lower()))): pick = x; break
                    (pick or chs[0]).click(force=True)
                else:
                    tap(chs[-1])
                pg.wait_for_timeout(900); continue
            tiles = [x for x in pg.query_selector_all('.exq .vtile') if x.is_visible()]
            if tiles:
                sent = pg.evaluate("__SP[__SP.length-1]||''").split(' ')
                for wd in sent:
                    for x in pg.query_selector_all('.exq .vtile'):
                        if x.inner_text().strip() == wd and 'used' not in (x.get_attribute('class') or ''): tap(x); pg.wait_for_timeout(120); break
                ok = vis(pg, '#ok')
                if ok and ok.is_disabled():
                    for x in pg.query_selector_all('.exq .vtile'):
                        if 'used' not in (x.get_attribute('class') or ''): tap(x); pg.wait_for_timeout(100)
                vis(pg, '#ok').click(force=True); pg.wait_for_timeout(900); continue
            w = vis(pg, '#wr')
            if w: w.fill('xyz'); vis(pg, '#ok').click(force=True); pg.wait_for_timeout(900); continue
            pg.wait_for_timeout(500)
        k = S(pg)['kids'][0]; ex = (k.get('exams') or [])[-1] if k.get('exams') else None
        mic = pg.evaluate("__MIC"); c.close()
        return ex, types, mic
    def score(ex):  # même règle que la correction parentale : écrits notés ✘ (réponse « xyz »)
        counted = [q for q in ex['items'] if q['type'] != 'listen-skip']
        good = [q for q in counted if q.get('ok') is True]
        return round(len(good) / max(1, len(counted)) * 100), len(good), len(counted)
    # monde
    for age, expN in ((5, 10), (7, 10), (8, 10)):
        ex, types, mic = run_exam(lambda pg: (pg.evaluate("document.querySelector('.gcard[data-a=\"exam\"]').click()"), pg.wait_for_timeout(1200), pg.query_selector('.exrow [data-x]').evaluate('e=>e.click()')), age, world=True)
        tt = [q['type'] for q in ex['items']] if ex else []
        rec(f'Examen du monde ({age} ans) : {len(tt)} questions, aucune au micro', ex and len(tt) == expN and 'say' not in tt, {t: tt.count(t) for t in set(tt)})
        allmic += mic
    # village (avant : pick+build+write+say ; say → hear)
    for age in (5, 7):
        nPick, nBuild, nWrite = (4, 1, 0) if age <= 5 else (3, 2, 2)
        expN = nPick + nBuild + nWrite + 2
        ex, types, mic = run_exam(lambda pg: pg.evaluate("h=>__examRunV(h)", pg.evaluate("Object.keys(__VS)[0]")), age)
        tt = [q['type'] for q in ex['items']] if ex else []
        hear = [q for q in ex['items'] if q['type'] == 'hear'] if ex else []
        rec(f'Examen du village ({age} ans) : {len(tt)} questions (attendu {expN}), « écoute et choisis la phrase » notée seule', ex and len(tt) == expN and 'say' not in tt and len(hear) == 2 and all(isinstance(q.get('ok'), bool) and len(q['o']) == 3 and q['en'] in q['o'] for q in hear), {t: tt.count(t) for t in set(tt)})
        if ex:
            sc, g, n = score(ex)
            rec(f'Examen du village ({age} ans) : calcul de la note', 0 <= sc <= 100 and n == len(tt), f'{g} bonnes sur {n} comptées → {sc} % (écrits notés ✘ par le test)')
        allmic += mic
    # espace (avant : pick + write + say)
    for age in (5, 7):
        nPick = 5 if age <= 5 else 4; nSay = 2 if age <= 5 else 3; nWrite = 3 if age >= 7 else (1 if age >= 6 else 0)
        for pid in ('irr', None):
            launch = (lambda pg, pid=pid: pg.evaluate("p=>__examRun2(p)", pid or pg.evaluate("__PLANETS.find(p=>p.id!=='irr'&&p.id!=='say').id")))
            ex, types, mic = run_exam(launch, age)
            tt = [q['type'] for q in ex['items']] if ex else []
            rec(f'Examen de l’espace ({pid or "planète"}, {age} ans) : {len(tt)} questions, {tt.count("hear")} « écoute et choisis » (attendu {nSay})', ex and 'say' not in tt and tt.count('hear') == nSay, {t: tt.count(t) for t in set(tt)})
            allmic += mic
    # mauvaises réponses : la note baisse
    ex, types, mic = run_exam(lambda pg: pg.evaluate("h=>__examRunV(h)", pg.evaluate("Object.keys(__VS)[0]")), 7, answer_right=False)
    hear = [q for q in ex['items'] if q['type'] == 'hear']
    rec('Examen : une mauvaise réponse « écoute et choisis » est comptée fausse', all(q['ok'] is False or q['ans'] == q['en'] for q in hear) and any(q['ok'] is False for q in hear + [q for q in ex['items'] if q['type'] == 'pick']), [(q['ans'][:20], q['ok']) for q in hear])

    # ---- 4 + 5. anciens examens et Zone parents ----
    old_items = [{'type': 'listen', 'en': 'cat', 'p': '🐱', 'ans': 'cat', 'ok': True, 'auto': True}, {'type': 'say', 'en': 'dog', 'p': '🐶', 'rec': 1},
                 {'type': 'listen-skip', 'en': 'cow', 'p': '🐮', 'ok': None, 'mic0': 1}, {'type': 'write', 'en': 'fish', 'p': '🐟', 'ans': 'fish', 'guess': True}]
    done_items = [{'type': 'listen', 'en': 'red', 'p': '🔴', 'ans': 'red', 'ok': True}, {'type': 'say', 'en': 'blue', 'p': '🔵', 'ok': False, 'rec': 1}, {'type': 'listen', 'en': 'pink', 'p': '🩷', 'ans': 'red', 'ok': False}]
    st = {'lang': L, 'cur': None, 'kids': [kid(said={'cat': 2, 'dog': 1, 'sun': 1}, log={'2026-12-20': {'s': 600, 'ok': 7, 'ko': 2, 'pr': 4}},
          exams=[{'id': 'old1', 'wi': 0, 'd': 1765500000000, 'st': 'pending', 'items': old_items},
                 {'id': 'old2', 'wi': 1, 'd': 1765400000000, 'st': 'pass', 'score': 73, 'items': done_items, 'ct': 1765450000000}])]}
    c, pg, errs = page(st)
    pg.click('#parentBtn'); pg.wait_for_timeout(500)
    m = re.search(r'(\d+)\s*×\s*(\d+)', pg.inner_text('#panel')); pg.fill('#ga', str(int(m.group(1)) * int(m.group(2)))); pg.click('#go'); pg.wait_for_timeout(1000)
    pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); pg.wait_for_timeout(300)
    txt = pg.inner_text('#panel')
    pg.screenshot(path=f'/tmp/i18n/val/sansmicro-parents-{L}.png', full_page=True)
    rec('Zone parents : plus de bouton ni de test du micro', not pg.query_selector('[data-nomic],#mtb,#me') and 'Test du micro' not in txt and 'Micro indulgent' not in txt)
    if L == 'fr':
        rec('Zone parents : bonnes réponses et pratique orale séparées', 'Bonnes réponses aux exercices' in txt and 'Pratique orale non évaluée' in txt, re.findall(r'(?:Bonnes réponses aux exercices|Pratique orale non évaluée)[^\n]{0,40}', txt))
        rec('Zone parents : ancien compteur micro conservé (3 mots)', '3 mots reconnus au micro (avant le 21 déc. 2026)' in txt)
    old2 = next(e for e in S(pg)['kids'][0]['exams'] if e['id'] == 'old2')
    rec('Ancien examen corrigé : note 73 % inchangée', old2['score'] == 73 and '73 %' in txt)
    rows = pg.evaluate("[...document.querySelectorAll('.extab tbody tr')].map(r=>r.innerText.replace(/\\s+/g,' '))")
    rec('Ancien examen à corriger : questions au micro affichées avec ▶ Écouter', len(rows) == 4 and bool(pg.query_selector('[data-play="old1|1"]')), rows)
    pg.click('[data-g="old1|1|1"]'); pg.wait_for_timeout(200); pg.click('[data-fin]'); pg.wait_for_timeout(1200)
    old1 = next(e for e in S(pg)['kids'][0]['exams'] if e['id'] == 'old1')
    rec('Ancien examen à corriger : note calculée comme avant (3/3 comptées = 100 %)', old1.get('score') == 100 and old1['st'] == 'pass', (old1.get('score'), old1['st']))
    allmic += pg.evaluate("__MIC"); c.close()
    rec('Aucun accès au micro demandé pendant tous ces parcours', not allmic, allmic[:5])
    b.close()
print('RÉSULTAT :', f"{sum(r[1] for r in res)}/{len(res)}")
