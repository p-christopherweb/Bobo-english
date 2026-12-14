#!/usr/bin/env python3
"""Ajoute les langues de départ à index.html.
Usage : python3 pi18n.py <index.html source> <dict.js> <sortie>"""
import sys, re
src, dic, out = sys.argv[1:4]
s = open(src, encoding='utf-8').read()

def rep(a, b, n=1):
    global s
    c = s.count(a)
    if c != n:
        sys.exit(f'pi18n : {c} occurrence(s) au lieu de {n} : {a[:80]}')
    s = s.replace(a, b)

runtime = open(__import__('os').path.join(__import__('os').path.dirname(__file__),'runtime.js'), encoding='utf-8').read()
dict_js = open(dic, encoding='utf-8').read()
rep('<meta charset="utf-8">\n', '<meta charset="utf-8">\n<script>' + dict_js + '</script>\n<script>' + runtime + '</script>\n')

rep("function plr(n,a,b){n=+n||0;return n+' '+(Math.abs(n)<2?a:b)}","function plr(n,a,b){n=+n||0;return n+' '+BT(Math.abs(n)<2?a:b)}")
# gloses des mots et noms des thèmes : traduits dans les données
rep("return{en,p,fr,t,alt:alt?alt.split(','):[],art:art||''}", "return{en,p,fr:BT(fr),t,alt:alt?alt.split(','):[],art:art||''}")
rep("const T=(id,fr,en,icon,items,o={})=>({id,fr,en,", "const T=(id,fr,en,icon,items,o={})=>({id,fr:BT(fr),en,")
# mots anglais : jamais traduits à l'écran
rep("\n/* ---------- contenu ---------- */\n", "\n/* ---------- contenu ---------- */\n", 1)
i = s.index('const THEMES=[')
j = s.index('\n];', i) + 3
s = s[:j] + "\nif(window.BOBO_EN)THEMES.forEach(t=>{BOBO_EN.add(String(t.en).toLowerCase());t.items.forEach(x=>BOBO_EN.add(String(x.en).toLowerCase()))});" + s[j:]

# Bobo parle dans la langue de départ
rep("const fr=t=>say(t,'fr-CA');", "const fr=t=>say(BT(t),BL.tts);")
rep("const v=lang.startsWith('fr')&&S.el.vf?S.el.vf:S.el.ve", "const v=!lang.startsWith('en')&&S.el.vf?S.el.vf:S.el.ve")
rep("chosen=b==='en'?S.vEn:S.vFr;", "chosen=b==='en'?S.vEn:(BL.id==='fr'?S.vFr:(S.vL||{})[BL.id]);")
# pas de voix pour cette langue sur l'appareil : Bobo n'invente pas une prononciation, le texte reste affiché
rep("const u=new SpeechSynthesisUtterance(text);u.lang=lang;const v=pick(lang);if(v)u.voice=v;",
    "const u=new SpeechSynthesisUtterance(text);u.lang=lang;const v=pick(lang);if(v)u.voice=v;\n    if(!v&&!lang.startsWith('en')&&voices.length&&!voices.some(x=>String(x.lang).toLowerCase().replace('_','-').startsWith(lang.slice(0,2).toLowerCase()))){slog('🔇 pas de voix '+lang+' : texte seulement');setTimeout(res,900+text.length*40);return}")
# dates dans la langue de départ
rep("toLocaleString('fr-CA'", "toLocaleString(BL.loc")
rep("toLocaleDateString('fr-CA'", "toLocaleDateString(BL.loc")
rep("toLocaleTimeString('fr-CA'", "toLocaleTimeString(BL.loc")

# réglage de la voix de la langue de départ
rep('<label>Voix française <select id="vf">${opt(\'fr\',S.vFr)}</select>',
    '<label>Voix française <select id="vf">${opt(BL.tts.slice(0,2),BL.id===\'fr\'?S.vFr:(S.vL||{})[BL.id])}</select>')
rep("$('#vf').onchange=e=>{S.vFr=e.target.value;persist()};",
    "$('#vf').onchange=e=>{if(BL.id==='fr')S.vFr=e.target.value;else{S.vL=S.vL||{};S.vL[BL.id]=e.target.value}persist()};")

# choix de la langue : écran « Qui joue » et Zone parents
LSEL = ("<select id=\"lgsel\" class=\"lgsel\" data-noi18n aria-label=\"Language\">${Object.keys(BLANGS).map(c=>`<option value=\"${c}\"${c===BL.id?' selected':''}>"
        "${BLANGS[c].flag} ${BLANGS[c].n}</option>`).join('')}</select>")
rep("<p class=\"lead\">Chaque enfant a ses étoiles, son niveau et son album.</p>",
    "<p class=\"lead\">Chaque enfant a ses étoiles, son niveau et son album.</p><p class=\"lgrow\">🌐 " + LSEL + "</p>")
rep('    <label>Voix anglaise <select id="ve">',
    '    <label>🌐 Langue de départ ' + LSEL.replace('id="lgsel"', 'id="lgsel2"') + '</label>\n    <label>Voix anglaise <select id="ve">')
rep("function profiles(){view='profiles';",
    "document.addEventListener('change',e=>{const t=e.target;if(t&&(t.id==='lgsel'||t.id==='lgsel2')&&BLANGS[t.value]){S.lang=t.value;persist();setTimeout(()=>location.reload(),60)}});\nfunction profiles(){view='profiles';")
# style du sélecteur
rep('</style>', '.lgrow{margin:.2em 0 .6em;text-align:center}.lgsel{font:inherit;font-size:1rem;padding:.35em .6em;border-radius:12px;border:2px solid #c9d6ff;background:#fff}\nhtml.lang-ar .lead,html.lang-ar .frs{unicode-bidi:plaintext}\n</style>', 1)
open(out, 'w', encoding='utf-8').write(s)
print('ok', len(s))
