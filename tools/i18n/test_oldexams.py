#!/usr/bin/env python3
"""Anciens examens sauvegardés : le nom de chaque monde / maison / planète s'affiche dans la langue de départ
dans la Zone parents (examens à corriger et examens corrigés). Les notes ne changent pas.
Usage : python3 test_oldexams.py index.html"""
import re, sys, json
from playwright.sync_api import sync_playwright
F = sys.argv[1]; s = open(F, encoding='utf-8').read()
ids = lambda name: re.findall(r"\{id:'(\w+)'", s[s.find('const %s=' % name):s.find('const %s=' % name) + 9000])
houses = []
for n in ['VHOUSES', 'RHOUSES', 'CHOUSES', 'KHOUSES']:
    seg = s[s.find('const %s=' % n):]
    seg = seg[:seg.find('\n];') if '\n];' in seg[:20000] else 9000]
    houses += ['V:' + x for x in re.findall(r"^ ?\{id:'(\w+)'", seg, re.M)]
WI = list(range(9)) + houses + ['L2:' + p for p in ids('PLANETS')[:6]]
print('examens simulés :', len(WI))
FRW = re.compile(r"\b(Le|Les|du|des|place|jungle|royaume|maison|atelier|cuisine|planète|village|Niveau|bonjour)\b")
fails = 0
with sync_playwright() as p:
    b = p.chromium.launch()
    for lang in ['es', 'pt', 'ar', 'zh', 'th']:
        bad = []; shown = []
        for start in range(0, len(WI), 14):
            batch = WI[start:start + 14]
            ex = [{'id': 'x%d' % i, 'wi': w, 'd': 1765000000000 + i * 1000, 'st': 'pass' if i % 2 else 'fail', 'score': 80 + i % 20,
                   'items': [{'q': 'cat', 'a': 'cat', 'ok': 1}]} for i, w in enumerate(batch)]
            ex.append({'id': 'pend', 'wi': batch[0], 'd': 1766000000000, 'st': 'pending', 'items': [{'type': 'pick', 'w': 'cat', 'e': '🐱', 'ans': 'cat', 'ok': True}]})
            st = {'lang': lang, 'cur': None, 'kids': [{'id': 'k1', 'name': 'Zoé', 'age': 6, 'av': '🦊', 'stars': 5, 'best': {}, 'words': {}, 'exams': ex}]}
            pg = b.new_page(viewport={'width': 390, 'height': 844})
            pg.add_init_script("if(!sessionStorage.getItem('x')){sessionStorage.setItem('x',1);localStorage.setItem('bobo-english-v2',%s)}" % json.dumps(json.dumps(st)))
            pg.goto('file://' + F); pg.wait_for_timeout(900)
            pg.click('#parentBtn'); pg.wait_for_timeout(500)
            m = re.search(r'(\d+)\s*×\s*(\d+)', pg.inner_text('#panel')); pg.fill('#ga', str(int(m.group(1)) * int(m.group(2)))); pg.click('#go'); pg.wait_for_timeout(900)
            pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); pg.wait_for_timeout(400)
            lines = pg.evaluate("[...document.querySelectorAll('ul.hist li')].filter(l=>l.querySelector('[data-reg]')).map(l=>l.innerText.split('\\n')[0])")
            pend = pg.evaluate("[...document.querySelectorAll('details.exp summary')].map(x=>x.innerText.split('\\n')[0])")
            after = json.loads(pg.evaluate("localStorage.getItem('bobo-english-v2')"))['kids'][0]['exams']
            if [(e['wi'], e['st'], e.get('score')) for e in after] != [(e['wi'], e['st'], e.get('score')) for e in ex]: bad.append(('NOTES MODIFIÉES', start))
            for l in lines + pend:
                shown.append(l)
                if FRW.search(l): bad.append(l)
            if start == 0: pg.screenshot(path='/tmp/i18n/val/oldexams-%s.png' % lang)
            pg.close()
        print(f'{"OK   " if not bad else "ÉCHEC"} {lang} : {len(shown)} lignes, français restant : {bad[:4]}')
        print('      ex. :', ' | '.join(shown[:2] + shown[9:11] + shown[-2:]))
        fails += bool(bad)
    b.close()
sys.exit(1 if fails else 0)
