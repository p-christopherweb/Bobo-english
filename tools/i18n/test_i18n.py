#!/usr/bin/env python3
"""Tests de non-régression des langues de départ (Bobo English).
Usage : python3 test_i18n.py index.html keys.json
Vérifie, pour es, pt, ar, zh, th :
  1. traductions manquantes (clés sans traduction alors qu'elles devraient en avoir) et textes de l'audit ;
  2. paramètres : chaque clé avec {} se remplit sans laisser { } ou | ;
  3. fragments assemblés (sauvegarde/clé ElevenLabs, micro refusé) rendus dans la page ;
  4. compteurs : pluriels es/pt (0, 1, 2) et arabe (0, 1, 2, 3, 11, 27) ;
  5. pas de « Windows » ni de drapeau français ajoutés par la traduction ;
  6. français inchangé.
Sortie : lignes OK/ÉCHEC, code de retour 1 s'il y a un échec."""
import json, re, sys
from playwright.sync_api import sync_playwright
FILE, KEYS = sys.argv[1], sys.argv[2]
K = [k['k'] for k in json.load(open(KEYS))]
html = open(FILE, encoding='utf-8').read()
m = re.search(r"const PL_AR=.*?\nfunction plr\(n,a,b\)\{.*?return n\+' '\+BT\([^\n]*?\)\}", html, re.S)
PLR = m.group(0) if m else None
AUDIT = ['Rejouer', '← Chansons', 'Reprendre', 'Chansons', 'Jeux', 'Accueil', 'Arrêter', 'Retour', '🎒 Inventaire', '🎒 Inventaire (3)',
         'Lits', 'Sièges', 'Tables', 'Rangement', 'Lumières', 'Plantes', 'Jouets', 'Déco murale', 'Murs et sols', 'Animaux',
         'La chambre de Bobo', 'Le vaisseau de Bobo', '🔒 Il manque :', 'un jeu de « La ferme »', 'et', 'un jeu', '✨ Prêt!', 'Commencer',
         'Refaire', '⏳ En attente de correction', 'Carte à jouer', 'Carte à découvrir', '✏️ Recorriger', '🔁 Relire', 'Question', 'Correct?',
         'Réviser « vache » · La ferme', '· La jungle des animaux', 'A comme apple', '(vide pour l’instant)',
         'La ferme · Mémoire · ★★', 'niv. 2 : 3/4',
         'Pas de voix dans cette langue sur cet appareil : Bobo affiche le texte.']
FRAG = {  # morceaux que le jeu colle autour d'un <b>…</b>
    'sauvegarde (742 + pas + 1686)': f'{K[742]} <b>{K[25]}</b> {K[1686]}',
    'sauvegarde courte (1685 + pas + 1686)': f'{K[1685]} <b>{K[25]}</b> {K[1686]}',
    'micro refusé (425 + 1689 + 1690)': f'{K[425]} <b>{K[1689]}</b>{K[1690]} <b>Autoriser</b>.',
}
COUNT_KEYS = [7, 8, 444, 459, 984, 1209, 1212, 1213, 1275, 1278]
fails = 0
def res(ok, msg):
    global fails
    fails += 0 if ok else 1
    print(('OK    ' if ok else 'ÉCHEC ') + msg)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--disable-webgl'])
    for lang in ['fr', 'es', 'pt', 'ar', 'zh', 'th']:
        pg = b.new_page()
        pg.add_init_script(f"localStorage.setItem('bobo-english-v2',JSON.stringify({{lang:'{lang}',kids:[],cur:null}}))")
        pg.goto('file://' + FILE); pg.wait_for_timeout(900)
        print(f'\n=== {lang} ===')
        if lang == 'fr':
            out = pg.evaluate("a=>a.map(s=>BT(s))", AUDIT)
            res(out == AUDIT, 'français : aucun texte modifié par le traducteur')
            pg.close(); continue
        # 1. manquants
        miss = pg.evaluate("K=>K.filter(k=>k.indexOf('{')<0&&/[A-Za-zÀ-ÿ]{2}/.test(k)&&BT(k)===k)", K)
        ref = json.load(open(__import__('os').path.join(__import__('os').path.dirname(__file__),'no_tr_ok.json'))).get(lang, [])
        miss2 = [x for x in miss if x not in ref]
        res(not miss2, f'clés sans traduction : {len(miss)} (dont {len(miss)-len(miss2)} voulues : noms propres/anglais) {miss2[:8]}')
        out = pg.evaluate("a=>a.map(s=>BT(s))", AUDIT)
        bad = [(a, o) for a, o in zip(AUDIT, out) if a == o or re.search(r"\b(comme|Il manque|un jeu|Prêt|Recorriger|Relire|Réviser|jungle|vide pour|niv\.|Mémoire|ferme)\b", o)]
        res(not bad, f'textes de l’audit traduits ({len(AUDIT)}) {bad[:4]}')
        print('       ex.:', ' | '.join(out[:3] + out[20:22] + out[22:26] + out[34:42]))
        # 2. paramètres
        pk = [k for k in K if '{}' in k]
        outs = pg.evaluate("""K=>K.map(k=>{let i=0;const s=k.replace(/\\{\\}/g,()=>['7','La ferme','3','2','1','5','4','6'][i++]||'9');return [s,BT(s)]})""", pk)
        badp = [(k, o[1]) for k, o in zip(pk, outs) if re.search(r'[{}|]', o[1].replace('{','',0)) and not re.search(r'[{}|]', o[0])]
        untr = [k for k, o in zip(pk, outs) if o[0] == o[1]]
        res(not badp, f'paramètres : {len(pk)} clés remplies sans {{ }} ni | restants {badp[:3]}')
        res(len(untr) <= 3, f'paramètres reconnus : {len(pk)-len(untr)}/{len(pk)} {untr[:3]}')
        # 3. fragments assemblés
        for name, frag in FRAG.items():
            t = pg.evaluate("h=>new Promise(r=>{const d=document.createElement('p');d.innerHTML=h;document.body.appendChild(d);setTimeout(()=>{r(d.innerText);d.remove()},300)})", frag)
            neg = lang == 'es' and re.search(r'\bno\b.*\bno\b', t) or lang == 'pt' and re.search(r'\bnão\b.*\bnão\b', t)
            fr_left = re.search(r"\b(pas|incluse|est|refusé|Paramètres|Autoriser|La clé)\b", t)
            res(not neg and not fr_left, f'fragment {name} : « {t[-120:]} »')
        # 4. compteurs
        if PLR:
            arr = pg.evaluate("src=>{eval(src+';window.__plr=plr');return [0,1,2,3,11,27,100].map(n=>__plr(n,'pièce','pièces'))}", PLR)
            print('       plr pièce 0,1,2,3,11,27,100 :', ' | '.join(arr))
            if lang == 'ar':
                exp = ['0 قطع نقدية', '1 قطعة نقدية', 'قطعتان نقديتان', '3 قطع نقدية', '11 قطعة نقدية', '27 قطعة نقدية', '100 قطعة نقدية']
                res(arr == exp, 'arabe : pluriels 0, 1, 2, 3, 11, 27, 100')
            elif lang in ('es', 'pt'):
                res(arr[1].split(' ', 1)[1] != arr[0].split(' ', 1)[1] and arr[0].split(' ', 1)[1] == arr[2].split(' ', 1)[1], f'{lang} : 1 au singulier, 0 et 2 au pluriel')
        cs = []
        for i in COUNT_KEYS:
            k = K[i]
            for n in (0, 1, 2, 3, 11, 27):
                vals = [str(n), '' if n < 2 else 's', '' if n < 2 else 's', 'x', '']
                j = iter(vals); s = re.sub(r'\{\}', lambda _: next(j), k)
                cs.append((i, n, s))
        outc = pg.evaluate("a=>a.map(x=>BT(x[2]))", cs)
        badc = []
        for (i, n, s), o in zip(cs, outc):
            if o == s or re.search(r'[{}|]', o) or (lang == 'es' and re.search(r'\b1 (monedas|estrellas|regalos|cristales|respuestas)\b|\b(0|2|3|11|27) (moneda|estrella|regalo|cristal|respuesta)\b(?!s)', o)) \
               or (lang == 'pt' and re.search(r'\b1 (moedas|estrelas|presentes|cristais|respostas)\b|\b(0|2|3|11|27) (moeda|estrela|presente|cristal|resposta)\b(?!s)|cristau|crista\b', o)):
                badc.append((i, n, o))
        res(not badc, f'compteurs ({len(COUNT_KEYS)} phrases × 0,1,2,3,11,27) {badc[:3]}')
        print('       ex.:', ' | '.join(outc[i] for i in (0, 1, 2, 42, 43, 44, 48, 49, 50)))
        # 5. Windows / drapeau
        allv = pg.evaluate("K=>K.map(k=>[k,BT(k)])", [k for k in K if '{' not in k])
        win = [k for k, v in allv if 'Windows' in v and 'Windows' not in k]
        flag = [k for k, v in allv if '🇫🇷' in v and '🇫🇷' not in k]
        res(not win and not flag, f'aucun « Windows » ni 🇫🇷 ajouté {win[:2]} {flag[:2]}')
        pg.close()
    b.close()
print('\nRÉSULTAT :', 'tout passe' if not fails else f'{fails} échec(s)')
sys.exit(1 if fails else 0)
